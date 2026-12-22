"""Module contract `AodSlmTransferExperiment` (qua) — the Python IDL (no implementation)."""

import quarc
from quarc_observe import Observe


@quarc.ModuleSpec(language="qua")
class AodSlmTransferExperiment:
    """SLM -> AOD pickup calibration: load the SLM, image, pick up with offset AOD tweezers, park, image."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
