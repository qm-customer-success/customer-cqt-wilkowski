"""Module contract `SortingExperiment` (qua) — the Python IDL (no implementation)."""

from dataclasses import dataclass

import quarc
from quarc_observe import Observe


@dataclass(frozen=True)
class SortingExperimentConfig:
    # Python-time branches: they include or omit the corresponding QUA.
    check_readout_with_loopback: bool = True
    # 0: start immediately. 1: block on Ext Trig. 2: pulse the digital output cabled to Ext Trig.
    trigger_mode: int = 0
    # "none": ConditionalLoadConfig (QUA computes row compression).
    # "row_local": RowLocalPlannerConfig (row-grouped (src, dst) move pairs).
    # "sorting": SortingPlannerConfig (sequential 2D (src, dst) move pairs).
    # "hipars": ExternalPlannerConfig (multi-step 2D parallel moves parsed simultaneously).
    planner_mode: str = "none"


@quarc.ModuleSpec(language="qua", config_class=SortingExperimentConfig)
class SortingExperiment:
    """SortingExperiment — a qua module.

    Row-by-row left-compression atom sorting (minimal-jerk chirps on the X/Y tweezer
    AODs), bracketed by two camera captures through `observe` (before/after the sort).
    """

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
