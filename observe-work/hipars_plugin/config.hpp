#pragma once
/*
 * Minimal standalone Config & silent logger shim for HiPARS sortParallel.cpp
 * Derived from https://github.com/caps-tum/HiPARS (LGPL-2.1, see LICENSE).
 * Modified 2026-12-21: stripped spdlog/file-config dependencies for embedded Observe plugin use.
 */

#include <memory>
#include <optional>
#include <string>

#define DOUBLE_EQUIVALENCE_THRESHOLD 0.00001
#define M_4TH_ROOT_2 1.1892071150027210667
#define M_4TH_ROOT_1_2 (1.0 / M_4TH_ROOT_2)

namespace spdlog {
namespace level {
enum level_enum { trace = 0, debug, info, warn, err, critical, off };
}
struct logger {
    level::level_enum level() const { return level::off; }
    template <typename... Args> void trace(Args&&...) const {}
    template <typename... Args> void debug(Args&&...) const {}
    template <typename... Args> void info(Args&&...) const {}
    template <typename... Args> void warn(Args&&...) const {}
    template <typename... Args> void error(Args&&...) const {}
};
}  // namespace spdlog

class Config {
public:
    static Config& getInstance() {
        static Config instance;
        return instance;
    }

    Config(const Config&) = delete;
    void operator=(const Config&) = delete;

    std::shared_ptr<spdlog::logger> getParallelLogger() { return logger_; }

    double rowSpacing = 1.0;
    double columnSpacing = 1.0;
    double minAodSpacing = 0.001;
    bool allowMovingEmptyTrapOntoOccupied = true;
    bool allowDiagonalMovement = true;
    bool allowMovesBetweenRows = true;
    bool allowMovesBetweenCols = true;
    bool allowMultipleMovesPerAtom = false;
    bool alwaysGenerateAllAODTones = false;
    std::optional<bool> verticalSortingChannel = std::nullopt;
    std::optional<int> runTimeFocus = std::nullopt;
    unsigned int aodTotalLimit = 256;
    unsigned int aodRowLimit = 16;
    unsigned int aodColLimit = 16;
    double moveCostOffset = 150.0;
    double moveCostOffsetSubmove = 0.0;
    double moveCostScalingSqrt = 0.0;
    double moveCostScalingLinear = 0.1;
    double recommendedDistFromOccSites = 1.0;
    double recommendedDistFromEmptySites = 0.1;
    double minDistFromOccSites = 1.0;
    double maxSubmoveDistInPenalizedArea = 1.5;

private:
    Config() : logger_(std::make_shared<spdlog::logger>()) {}
    std::shared_ptr<spdlog::logger> logger_;
};
