"""Module contract `OpticalPumpingImage` (qua) — the Python IDL (no implementation)."""

import quarc
from quarc_observe import Observe


@quarc.ModuleSpec(language="qua")
class OpticalPumpingImage:
    """One image before and one after optical pumping, both classified by Observe."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
