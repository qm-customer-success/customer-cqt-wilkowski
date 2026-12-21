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

#include <algorithm>
#include <chrono>
#include <cmath>
#include <memory>
#include <vector>

namespace {

class HiparsPlanner final : public observe::IActionPlanner {
public:
    explicit HiparsPlanner(const observe::plugin::HiparsPlannerParams& params)
        : params_(params),
          rows_(static_cast<size_t>(std::max<int64_t>(1, params.grid_rows))),
          cols_(static_cast<size_t>(std::max<int64_t>(1, params.grid_cols))) {
        const size_t total = rows_ * cols_;
        std::vector<uint8_t> mask(total, 1);
        if (params_.target_mask.size() == total) {
            for (size_t i = 0; i < total; ++i) {
                mask[i] = (params_.target_mask[i] != '0') ? 1 : 0;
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

    observe::PlanSummary plan(const observe::OccupationResult& occupation,
                              observe::IActionSink& out) override {
        const auto t0 = std::chrono::high_resolution_clock::now();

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
    observe::plugin::HiparsPlannerParams params_;
    size_t rows_ = 0;
    size_t cols_ = 0;
    size_t r0_ = 0;
    size_t r1_ = 0;
    size_t c0_ = 0;
    size_t c1_ = 0;
    size_t target_rows_ = 0;
    size_t target_cols_ = 0;
    std::unique_ptr<bool[]> target_buf_;
};

}  // namespace

extern "C" {

int observe_plugin_abi_version() {
    return OBSERVE_PLUGIN_ABI_VERSION;
}

observe::IActionPlanner* observe_make_planner(const char* params_json) {
    return new HiparsPlanner(
        observe::parse_params<observe::plugin::HiparsPlannerParams>(params_json));
}

}  // extern "C"
