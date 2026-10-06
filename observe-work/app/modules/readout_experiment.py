"""Module contract `ReadoutExperiment` (qua) — the Python IDL (no implementation)."""

import quarc
from quarc_observe import Observe


@quarc.ModuleSpec(language="qua")
class ReadoutExperiment:
    """ReadoutExperiment — a qua module."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
