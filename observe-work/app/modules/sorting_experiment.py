"""Module contract `SortingExperiment` (qua) — the Python IDL (no implementation)."""

import quarc
from quarc_observe import Observe


@quarc.ModuleSpec(language="qua")
class SortingExperiment:
    """SortingExperiment — a qua module.

    Row-by-row left-compression atom sorting (minimal-jerk chirps on the X/Y tweezer
    AODs), bracketed by two camera captures through `observe` (before/after the sort).
    """

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
