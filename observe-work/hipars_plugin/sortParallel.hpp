#pragma once
/*
 * Minimal standalone header for HiPARS ParallelMove & sortParallelCpp
 * Derived from https://github.com/caps-tum/HiPARS (LGPL-2.1, see LICENSE).
 * Modified 2026-12-21: stripped pybind11 declarations for standalone Observe plugin build.
 */

#define _USE_MATH_DEFINES
#include <cmath>
#include <optional>
#include <vector>

#include "sort.hpp"

class ParallelMove {
public:
    struct Step {
        std::vector<double> colSelection;
        std::vector<double> rowSelection;
    };
    std::vector<Step> steps;
    ParallelMove() = default;
    static ParallelMove fromStartAndEnd(ArrayAccessor& stateArray, ParallelMove::Step start,
                                        ParallelMove::Step end,
                                        std::shared_ptr<spdlog::logger> logger);
    double cost() const;
    bool execute(ArrayAccessor& stateArray, std::shared_ptr<spdlog::logger> logger,
                 std::optional<Eigen::Ref<Eigen::Array<bool, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor>>>
                     alreadyMoved = std::nullopt,
                 double minDist = DOUBLE_EQUIVALENCE_THRESHOLD) const;
    bool extendToUseAllTones(unsigned int stateArrayRows, unsigned int stateArrayCols,
                             std::shared_ptr<spdlog::logger> logger, bool considerSpacing,
                             std::optional<std::vector<int>> bufferRows = std::nullopt,
                             std::optional<std::vector<int>> bufferCols = std::nullopt);
};

std::optional<std::vector<ParallelMove>> sortParallelCpp(ArrayAccessor& stateArray,
                                                         size_t compZoneRowStart,
                                                         size_t compZoneRowEnd,
                                                         size_t compZoneColStart,
                                                         size_t compZoneColEnd,
                                                         ArrayAccessor& targetGeometry);
