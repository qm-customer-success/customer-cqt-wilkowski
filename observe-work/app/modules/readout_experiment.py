"""Module contract `ReadoutExperiment` (qua) — the Python IDL (no implementation)."""

from dataclasses import dataclass

import quarc
from quarc_observe import Observe


@dataclass(frozen=True)
class ReadoutExperimentConfig:
    full_array_len: int = 1


@quarc.ModuleSpec(language="qua", config_class=ReadoutExperimentConfig)
class ReadoutExperiment:
    """ReadoutExperiment — a qua module."""

    observe: quarc.Uses[Observe]

    @quarc.subroutine(entrypoint=True)
    def run(self) -> None: ...
