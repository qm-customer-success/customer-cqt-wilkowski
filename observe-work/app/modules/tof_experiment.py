"""Module contract `TofExperiment` (qua) — the Python IDL (no implementation)."""

from dataclasses import dataclass

import quarc
from quarc_observe import Observe


@dataclass(frozen=True)
class TofExperimentConfig:
    """Per-run settings. quarc.run re-imports the implementation, so class attributes set by the script are lost."""

    # Calibration runs use a longer gap, so each frame's pixels can be pulled before the next shot, and no sort.
    shot_gap_cycles: int = int(200e6 / 4)   # 200 ms between shots
    do_sort: bool = True
    # Y pass (sort_columns_y) before the row pass: fills the target lines from the other lines.
    do_y_pass: bool = True
    # Round 2+ only (sort_rounds): off the new image, spare atoms of full target columns go sideways
    # to columns with holes (sort_columns_rebalance, before the Y-pass), and spares of full target
    # lines go up/down to lines with holes (sort_rows_rebalance, before the row-pass). Without this a
    # full column's / line's extra atoms are never used. False -> exactly the original sort.
    do_rebalance: bool = True
    # False: bench test without ARTIQ, never block on its TTLs.
    wait_for_ttl: bool = True


@quarc.ModuleSpec(language="qua", config_class=TofExperimentConfig)
class TofExperiment:
    """ReadoutExperiment — a qua module."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
