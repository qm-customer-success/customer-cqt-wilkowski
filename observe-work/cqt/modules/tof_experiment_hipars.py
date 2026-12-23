"""Module contract `TofExperimentHipars` (qua) — the Python IDL (no implementation)."""

from dataclasses import dataclass

import quarc
from quarc_observe import Observe


@dataclass(frozen=True)
class TofExperimentHiparsConfig:
    """Per-run settings. quarc.run re-imports the implementation, so class attributes set by the script are lost."""

    x_tones: int = 7   # the planner's row limit
    y_tones: int = 5   # the planner's column limit
    shot_gap_cycles: int = int(10e6 / 4)   # 10 ms between shots
    # False: bench test without ARTIQ, never block on its TTLs.
    wait_for_ttl: bool = True


@quarc.ModuleSpec(language="qua", config_class=TofExperimentHiparsConfig)
class TofExperimentHipars:
    """TOF sequence with one HiPARS parallel rearrangement per shot — a qua module."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
