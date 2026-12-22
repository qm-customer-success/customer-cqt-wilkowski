#pragma once

#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <string>
#include <variant>

#include <nlohmann/json.hpp>

namespace observe::plugin {

struct HiparsPlannerParams {
    int64_t grid_rows = 11;
    int64_t grid_cols = 11;
    std::string target_mask = "";
    int64_t aod_row_limit = 1;
    int64_t aod_col_limit = 14;
    bool allow_multiple_moves_per_atom = false;
    int64_t max_moves_per_cycle = 256;
    int64_t max_action_ints = 2048;
    bool eject_excess = false;
    std::string reservoir_mask = "";
    int64_t eject_sites = 2;
};

inline void from_json(const nlohmann::json& j, HiparsPlannerParams& v) {
    if (j.contains("grid_rows")) j.at("grid_rows").get_to(v.grid_rows);
    if (j.contains("grid_cols")) j.at("grid_cols").get_to(v.grid_cols);
    if (j.contains("target_mask")) j.at("target_mask").get_to(v.target_mask);
    if (j.contains("aod_row_limit")) j.at("aod_row_limit").get_to(v.aod_row_limit);
    if (j.contains("aod_col_limit")) j.at("aod_col_limit").get_to(v.aod_col_limit);
    if (j.contains("allow_multiple_moves_per_atom")) j.at("allow_multiple_moves_per_atom").get_to(v.allow_multiple_moves_per_atom);
    if (j.contains("max_moves_per_cycle")) j.at("max_moves_per_cycle").get_to(v.max_moves_per_cycle);
    if (j.contains("max_action_ints")) j.at("max_action_ints").get_to(v.max_action_ints);
    if (j.contains("eject_excess")) j.at("eject_excess").get_to(v.eject_excess);
    if (j.contains("reservoir_mask")) j.at("reservoir_mask").get_to(v.reservoir_mask);
    if (j.contains("eject_sites")) j.at("eject_sites").get_to(v.eject_sites);
}

inline void to_json(nlohmann::json& j, const HiparsPlannerParams& v) {
    j = nlohmann::json{};
    j["grid_rows"] = v.grid_rows;
    j["grid_cols"] = v.grid_cols;
    j["target_mask"] = v.target_mask;
    j["aod_row_limit"] = v.aod_row_limit;
    j["aod_col_limit"] = v.aod_col_limit;
    j["allow_multiple_moves_per_atom"] = v.allow_multiple_moves_per_atom;
    j["max_moves_per_cycle"] = v.max_moves_per_cycle;
    j["max_action_ints"] = v.max_action_ints;
    j["eject_excess"] = v.eject_excess;
    j["reservoir_mask"] = v.reservoir_mask;
    j["eject_sites"] = v.eject_sites;
}

template <typename T>
inline T load(const std::string& path) {
    std::ifstream f(path);
    if (!f.is_open()) throw std::runtime_error("Cannot open config: " + path);
    nlohmann::json j = nlohmann::json::parse(f);
    T cfg;
    from_json(j, cfg);
    return cfg;
}

}  // namespace observe::plugin
