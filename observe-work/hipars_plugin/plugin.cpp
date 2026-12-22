/**
 * Observe external planner plugin wrapping HiPARS (sortParallelCpp).
 *
 * Action wire format per ParallelMove:
 *   [n_steps, n_rows, n_cols,
 *    step0_rows..., step0_cols...,
 *    ...,
 *    step{n_steps-1}_rows..., step{n_steps-1}_cols...]
 * Every coordinate u is encoded as exact integer half-steps round(u * 2.0),
 * so QUA cores can index their own tone directly in parallel with O(1) lookup.
 */

#include "observe/plugin.hpp"
#include "observe/plugin_params.hpp"

#include "hipars_params.hpp"
#include "sortParallel.hpp"

#include <dlfcn.h>

#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <vector>

namespace {

// Relative paths are looked up from this library's directory upwards: Observe's working directory is not the
// deploy root, but the library is built inside the deploy that also holds project_dirs/.
std::filesystem::path resolve_path(const std::filesystem::path& path) {
    Dl_info info{};
    if (path.is_relative() && dladdr(reinterpret_cast<void*>(&resolve_path), &info) && info.dli_fname) {
        std::error_code ec;
        auto dir = std::filesystem::absolute(info.dli_fname, ec).parent_path();
        for (; !dir.empty(); dir = dir.parent_path()) {
            if (std::filesystem::exists(dir / path, ec)) return dir / path;
            if (dir == dir.root_path()) break;
        }
    }
    return path;
}

class HiparsPlanner final : public observe::IActionPlanner {
public:
    explicit HiparsPlanner(const observe::plugin::HiparsPlannerParams& params)
        : params_(params),
          rows_(static_cast<size_t>(std::max<int64_t>(1, params.grid_rows))),
          cols_(static_cast<size_t>(std::max<int64_t>(1, params.grid_cols))) {
        const size_t total = rows_ * cols_;
        reservoir_.assign(total, 0);
        if (params_.reservoir_mask.size() == total) {
            for (size_t i = 0; i < total; ++i) {
                reservoir_[i] = (params_.reservoir_mask[i] != '0') ? 1 : 0;
            }
        }
        // target_mask is either the '0'/'1' mask itself or the path of a file holding one.
        target_from_file_ = params_.target_mask.find_first_not_of("01") != std::string::npos;
        if (target_from_file_) {
            target_path_ = resolve_path(params_.target_mask);
            reload_target_if_changed();
        } else {
            set_target(params_.target_mask);
        }
    }

    bool ready() const { return target_buf_ != nullptr; }

    void set_target(const std::string& bits) {
        const size_t total = rows_ * cols_;
        std::vector<uint8_t>& mask = mask_;
        mask.assign(total, 1);
        if (bits.size() == total) {
            for (size_t i = 0; i < total; ++i) {
                mask[i] = (bits[i] != '0') ? 1 : 0;
            }
        }

        r0_ = rows_;
        r1_ = 0;
        c0_ = cols_;
        c1_ = 0;
        for (size_t r = 0; r < rows_; ++r) {
            for (size_t c = 0; c < cols_; ++c) {
                if (mask[r * cols_ + c]) {
                    r0_ = std::min(r0_, r);
                    r1_ = std::max(r1_, r + 1);
                    c0_ = std::min(c0_, c);
                    c1_ = std::max(c1_, c + 1);
                }
            }
        }

        if (r0_ < r1_ && c0_ < c1_) {
            target_rows_ = r1_ - r0_;
            target_cols_ = c1_ - c0_;
            target_buf_ = std::make_unique<bool[]>(target_rows_ * target_cols_);
            for (size_t r = 0; r < target_rows_; ++r) {
                for (size_t c = 0; c < target_cols_; ++c) {
                    target_buf_[r * target_cols_ + c] =
                        mask[(r0_ + r) * cols_ + (c0_ + c)] != 0;
                }
            }
        }
    }

    // Re-reads the target_mask file when its mtime changes, so the target can change between planning cycles.
    // shortcut: keyed on mtime, so a second write within the same kernel timestamp tick is missed, and a
    // malformed file keeps the previous target. Upgrade: compare a content hash.
    void reload_target_if_changed() {
        std::error_code ec;
        const auto mtime = std::filesystem::last_write_time(target_path_, ec);
        if (ec) {
            std::fprintf(stderr, "hipars: cannot read target_mask file %s: %s\n", target_path_.c_str(),
                         ec.message().c_str());
            return;
        }
        if (mtime == target_mtime_) return;
        target_mtime_ = mtime;
        std::ifstream in(target_path_);
        std::string bits;
        for (char ch; in.get(ch);) {
            if (ch == '0' || ch == '1') bits.push_back(ch);
        }
        if (bits.size() == rows_ * cols_) set_target(bits);
    }

    observe::PlanSummary plan(const observe::OccupationResult& occupation,
                              observe::IActionSink& out) override {
        const auto t0 = std::chrono::high_resolution_clock::now();
        if (target_from_file_) reload_target_if_changed();

        if (target_buf_ && static_cast<size_t>(occupation.num_sites) >= rows_ * cols_) {
            auto& cfg = Config::getInstance();
            cfg.aodRowLimit = static_cast<unsigned int>(std::max<int64_t>(1, params_.aod_row_limit));
            cfg.aodColLimit = static_cast<unsigned int>(std::max<int64_t>(1, params_.aod_col_limit));
            cfg.aodTotalLimit = cfg.aodRowLimit + cfg.aodColLimit;
            cfg.allowMultipleMovesPerAtom = params_.allow_multiple_moves_per_atom;

            auto state_buf = std::make_unique<bool[]>(rows_ * cols_);
            for (size_t i = 0; i < rows_ * cols_; ++i) {
                state_buf[i] = occupation.occupation[i] != 0;
            }

            CStyle1DArrayAccessor state_acc(state_buf.get(), rows_, cols_);
            CStyle1DArrayAccessor target_acc(target_buf_.get(), target_rows_, target_cols_);

            auto moves_opt = sortParallelCpp(state_acc, r0_, r1_, c0_, c1_, target_acc);
            if (moves_opt.has_value()) {
                // sortParallelCpp executed its moves on state_buf, so it now holds the post-sort occupation.
                if (params_.eject_excess) {
                    append_ejection_moves(state_buf.get(), moves_opt.value());
                }
                int emitted_moves = 0;
                int emitted_ints = 0;
                const int max_moves = static_cast<int>(params_.max_moves_per_cycle);
                const int max_ints = static_cast<int>(params_.max_action_ints);

                for (const auto& move : moves_opt.value()) {
                    if (emitted_moves >= max_moves || move.steps.size() < 2) {
                        break;
                    }
                    const int n_steps = static_cast<int>(move.steps.size());
                    const int n_rows = static_cast<int>(move.steps[0].rowSelection.size());
                    const int n_cols = static_cast<int>(move.steps[0].colSelection.size());
                    if (n_rows <= 0 || n_cols <= 0) {
                        continue;
                    }
                    const int move_ints = 3 + n_steps * (n_rows + n_cols);
                    if (emitted_ints + move_ints > max_ints) {
                        break;
                    }

                    out.push(n_steps);
                    out.push(n_rows);
                    out.push(n_cols);
                    for (const auto& step : move.steps) {
                        for (double r : step.rowSelection) {
                            out.push(static_cast<int>(std::lround(r * 2.0)));
                        }
                        for (double c : step.colSelection) {
                            out.push(static_cast<int>(std::lround(c * 2.0)));
                        }
                    }
                    ++emitted_moves;
                    emitted_ints += move_ints;
                }
            }
        }

        const auto t1 = std::chrono::high_resolution_clock::now();
        observe::PlanSummary summary;
        summary.plan_us = static_cast<int>(
            std::chrono::duration_cast<std::chrono::microseconds>(t1 - t0).count());
        return summary;
    }

private:
    // Excess = occupation minus target. Priority: the target (the sort), then the reservoir, then ejection;
    // moves are emitted in that order wherever the geometry allows. Per row, each side of the target is
    // planned on its own and in order, so no atom crosses another. All non-target atoms on a side are
    // interchangeable. A side with more atoms than reservoir sites first sends its surplus through the .5
    // channels to free sites on other rows or sides, so nothing is ejected while the reservoir has room. Then
    // the innermost atoms take the side's sites (moving outward or inward, the least in total) and what is
    // still surplus, the outermost atoms, is ejected, i.e. moved along X off the array and released
    // eject_sites past the edge where no static trap is. Without a reservoir everything is ejected.
    // shortcut: only atoms beyond the row's first and last target atom are handled; one boxed in between
    // target atoms stays. Upgrade: route it through a .5 channel.
    void append_ejection_moves(bool* state, std::vector<ParallelMove>& moves) const {
        using Pairs = std::vector<std::pair<double, double>>;  // source col -> destination col
        const size_t limit = static_cast<size_t>(std::max<int64_t>(1, params_.aod_col_limit));
        const double edge_gap = static_cast<double>(std::max<int64_t>(1, params_.eject_sites));
        const int cols = static_cast<int>(cols_);
        std::vector<ParallelMove> reservoir_moves, ejection_moves;  // appended in this order
        auto emit = [&](std::vector<ParallelMove>& out, size_t r, Pairs pairs) {
            std::sort(pairs.begin(), pairs.end());
            ParallelMove move;
            ParallelMove::Step from, to;
            from.rowSelection = {static_cast<double>(r)};
            to.rowSelection = from.rowSelection;
            for (const auto& p : pairs) {
                from.colSelection.push_back(p.first);
                to.colSelection.push_back(p.second);
            }
            move.steps = {std::move(from), std::move(to)};
            out.push_back(std::move(move));
        };
        // Order-preserving assignment of atoms at ku to sites (both ascending, ku.size() <= sites.size())
        // with the least total displacement.
        auto assign = [](const std::vector<int>& ku, const std::vector<int>& sites) {
            const size_t t = ku.size(), n = sites.size();
            const int inf = 1 << 28;
            std::vector<std::vector<int>> cost(t, std::vector<int>(n, inf)), from(t, std::vector<int>(n, -1));
            for (size_t i = 0; i < t; ++i) {
                int best = inf, arg = -1;  // cheapest cost[i - 1][j'] over j' < j
                for (size_t j = 0; j < n; ++j) {
                    if (i == 0) {
                        cost[i][j] = std::abs(ku[i] - sites[j]);
                    } else if (arg >= 0) {
                        cost[i][j] = best + std::abs(ku[i] - sites[j]);
                        from[i][j] = arg;
                    }
                    if (i > 0 && cost[i - 1][j] < best) {
                        best = cost[i - 1][j];
                        arg = static_cast<int>(j);
                    }
                }
            }
            std::vector<int> dst(t);
            int j = static_cast<int>(std::min_element(cost[t - 1].begin(), cost[t - 1].end()) - cost[t - 1].begin());
            for (size_t i = t; i-- > 0;) {
                dst[i] = sites[j];
                j = from[i][j];
            }
            return dst;
        };
        // run: non-target atom columns of one side, nearest the target first. Sites must lie at inward
        // coordinate u < bound, where u counts columns inward from this side's edge.
        auto handle_side = [&](size_t r, const std::vector<int>& run, bool left, int bound, std::vector<Pairs>& batches,
                               bool& ejects) {
            auto flip = [&](int x) { return left ? x : cols - 1 - x; };  // column <-> inward coordinate u
            std::vector<int> us;  // atoms by u, outermost first
            for (auto it = run.rbegin(); it != run.rend(); ++it) us.push_back(flip(*it));
            std::vector<int> sites;  // usable reservoir sites, outermost first
            for (int v = 0; v < bound; ++v) {
                const size_t j = r * cols_ + flip(v);
                if (reservoir_[j] && !mask_[j]) sites.push_back(v);
            }
            const size_t n_eject = us.size() > sites.size() ? us.size() - sites.size() : 0;  // the outermost
            Pairs outward, inward;  // outward movers are emitted outermost first, inward movers innermost first
            if (us.size() > n_eject) {
                const std::vector<int> ku(us.begin() + n_eject, us.end());
                const std::vector<int> dst = assign(ku, sites);
                for (size_t k = 0; k < ku.size(); ++k) {
                    if (dst[k] < ku[k]) outward.push_back({double(flip(ku[k])), double(flip(dst[k]))});
                    if (dst[k] > ku[k]) inward.push_back({double(flip(ku[k])), double(flip(dst[k]))});
                }
                std::reverse(inward.begin(), inward.end());
            }
            ejects = ejects || n_eject > 0;
            std::vector<int> ejected;
            for (size_t i = 0; i < n_eject; ++i) ejected.push_back(flip(us[i]));
            std::sort(ejected.begin(), ejected.end());
            for (size_t n = ejected.size(); n > 0;) {  // the ejected leave first, outermost batch first
                const size_t count = std::min(limit, n);
                const size_t begin = left ? ejected.size() - n : n - count;
                Pairs batch;
                for (size_t k = 0; k < count; ++k) {
                    batch.push_back({double(ejected[begin + k]),
                                     left ? -edge_gap - double(count - 1 - k) : double(cols - 1) + edge_gap + double(k)});
                }
                batches.push_back(std::move(batch));
                n -= count;
            }
            for (const Pairs* group : {&outward, &inward}) {
                for (size_t i = 0; i < group->size(); i += limit) {
                    batches.emplace_back(group->begin() + i, group->begin() + std::min(group->size(), i + limit));
                }
            }
        };

        struct RowSplit {
            std::vector<int> atoms;  // occupied columns, ascending
            size_t left_end;         // atoms [0, left_end) lie left of the first target atom
            size_t right_begin;      // atoms [right_begin, size) lie right of the last one
            int left_bound, right_bound;
        };
        auto split_row = [&](size_t r) {
            RowSplit split;
            auto& [atoms, left_end, right_begin, left_bound, right_bound] = split;
            for (int c = 0; c < cols; ++c) {
                if (state[r * cols_ + c]) atoms.push_back(c);
            }
            auto excess = [&](size_t i) { return !mask_[r * cols_ + atoms[i]]; };
            left_end = 0;
            while (left_end < atoms.size() && excess(left_end)) ++left_end;
            right_begin = atoms.size();
            if (left_end == atoms.size()) {
                // No target atom on this row: split at the centre, each atom takes the nearer side.
                left_end = 0;
                while (left_end < atoms.size() && atoms[left_end] <= cols / 2) ++left_end;
                right_begin = left_end;
                left_bound = cols / 2 + 1;
                right_bound = cols - 1 - cols / 2;
            } else {
                while (right_begin > left_end && excess(right_begin - 1)) --right_begin;
                left_bound = atoms[left_end];
                right_bound = cols - 1 - atoms[right_begin - 1];
            }
            return split;
        };

        // Surplus atoms and spare (empty, not needed by the side's own atoms) reservoir sites, as columns per row.
        std::vector<std::vector<int>> surplus(rows_), spare(rows_);
        for (size_t r = 0; r < rows_; ++r) {
            const RowSplit split = split_row(r);
            auto tally = [&](size_t n_atoms, bool left, int bound) {
                std::vector<int> empty, loose;  // empty sites, atoms off the reservoir; both nearest the target first
                int n_sites = 0;
                for (int u = bound - 1; u >= 0; --u) {
                    const int c = left ? u : cols - 1 - u;
                    const size_t j = r * cols_ + c;
                    const bool site = reservoir_[j] && !mask_[j];
                    n_sites += site;
                    if (site && !state[j]) empty.push_back(c);
                    if (!site && state[j]) loose.push_back(c);
                }
                const int over = static_cast<int>(n_atoms) - n_sites;
                if (over > 0) surplus[r].insert(surplus[r].end(), loose.begin(), loose.begin() + over);
                if (over < 0) spare[r].insert(spare[r].end(), empty.begin(), empty.begin() - over);
            };
            tally(split.left_end, true, split.left_bound);
            tally(split.atoms.size() - split.right_begin, false, split.right_bound);
        }
        // Each transfer takes atoms of one row to the nearest row with spare sites: diagonally into the channel,
        // along X, along Y, diagonally onto the sites. Columns keep their order, so the atoms never cross.
        for (size_t r = 0; r < rows_; ++r) {
            while (!surplus[r].empty()) {
                size_t to = rows_;
                for (size_t q = 0; q < rows_; ++q) {
                    auto dist = [&](size_t x) { return x > r ? x - r : r - x; };
                    if (!spare[q].empty() && (to == rows_ || dist(q) < dist(to))) to = q;
                }
                if (to == rows_) break;  // reservoir full
                const size_t n = std::min({limit, surplus[r].size(), spare[to].size()});
                std::vector<double> src(surplus[r].end() - n, surplus[r].end());
                std::vector<double> dst(spare[to].end() - n, spare[to].end());
                surplus[r].resize(surplus[r].size() - n);
                spare[to].resize(spare[to].size() - n);
                std::sort(src.begin(), src.end());
                std::sort(dst.begin(), dst.end());
                for (size_t i = 0; i < n; ++i) {
                    state[r * cols_ + static_cast<size_t>(src[i])] = false;
                    state[to * cols_ + static_cast<size_t>(dst[i])] = true;
                }
                auto shifted = [](std::vector<double> v) {  // the channel on the inner side of the array edge
                    const double h = v.front() > 0 ? -0.5 : 0.5;
                    for (double& x : v) x += h;
                    return v;
                };
                const double y0 = static_cast<double>(r), y1 = static_cast<double>(to);
                const double dy = to > r || (to == r && r == 0) ? 0.5 : -0.5;
                const double y_in = to == r ? y0 + dy : y1 - dy;
                ParallelMove move;
                auto step = [&](double y, std::vector<double> x) {
                    ParallelMove::Step st;
                    st.rowSelection = {y};
                    st.colSelection.assign(x.begin(), x.end());
                    move.steps.push_back(std::move(st));
                };
                step(y0, src);
                step(y0 + dy, shifted(src));
                step(y0 + dy, shifted(dst));
                if (y_in != y0 + dy) step(y_in, shifted(dst));
                step(y1, dst);
                moves.push_back(std::move(move));
            }
        }

        for (size_t r = 0; r < rows_; ++r) {
            const auto [atoms, left_end, right_begin, left_bound, right_bound] = split_row(r);
            std::vector<Pairs> batches;
            bool ejects = false;
            handle_side(r, std::vector<int>(atoms.rbegin() + (atoms.size() - left_end), atoms.rend()), true, left_bound,
                        batches, ejects);
            handle_side(r, std::vector<int>(atoms.begin() + right_begin, atoms.end()), false, right_bound, batches,
                        ejects);
            size_t total = 0;
            for (const auto& b : batches) total += b.size();
            if (total == 0) continue;
            auto& out = ejects ? ejection_moves : reservoir_moves;
            if (total <= limit) {
                // Atoms keep their order, so everything on the row moves at once and nothing crosses.
                Pairs all;
                for (const auto& b : batches) all.insert(all.end(), b.begin(), b.end());
                emit(out, r, std::move(all));
            } else {
                for (auto& b : batches) emit(out, r, std::move(b));
            }
        }
        for (auto* list : {&reservoir_moves, &ejection_moves}) {
            for (auto& move : *list) moves.push_back(std::move(move));
        }
    }

    observe::plugin::HiparsPlannerParams params_;
    std::vector<uint8_t> mask_;
    std::vector<uint8_t> reservoir_;
    size_t rows_ = 0;
    size_t cols_ = 0;
    size_t r0_ = 0;
    size_t r1_ = 0;
    size_t c0_ = 0;
    size_t c1_ = 0;
    size_t target_rows_ = 0;
    size_t target_cols_ = 0;
    std::unique_ptr<bool[]> target_buf_;
    std::filesystem::file_time_type target_mtime_{};
    std::filesystem::path target_path_;
    bool target_from_file_ = false;
};

}  // namespace

extern "C" {

int observe_plugin_abi_version() {
    return OBSERVE_PLUGIN_ABI_VERSION;
}

observe::IActionPlanner* observe_make_planner(const char* params_json) {
    auto* planner = new HiparsPlanner(
        observe::parse_params<observe::plugin::HiparsPlannerParams>(params_json));
    if (!planner->ready()) {  // fail at startup, not as a silent no-op on every cycle
        std::fprintf(stderr, "hipars: planner has no target (target_mask file unreadable or all zeros)\n");
        delete planner;
        return nullptr;
    }
    return planner;
}

}  // extern "C"
