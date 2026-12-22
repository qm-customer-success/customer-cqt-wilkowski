"""Module contract `AodMoveExperiment` (qua) — the Python IDL (no implementation)."""

import quarc
from quarc_observe import Observe


@quarc.ModuleSpec(language="qua")
class AodMoveExperiment:
    """AOD transport test: hold one AOD tweezer, image, chirp it to a new site, image again."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
