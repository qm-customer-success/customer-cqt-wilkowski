"""Hardware, camera, and experiment configuration.

OPX wiring and pulse settings live in ``opx``. JSON files
(``DATA_CONFIG.json``, ``TELEDYNE_CONFIG.json``) and the amplitude-calibration
CSVs live in this directory.
"""

from .json_config import (
    CONFIG_DIR,
    DATA_CONFIG_PATH,
    TELEDYNE_CONFIG_PATH,
    Config,
    DataConfig,
    TeledyneConfig,
)
from .opx import *

__all__ = [
    "CONFIG_DIR",
    "DATA_CONFIG_PATH",
    "TELEDYNE_CONFIG_PATH",
    "Config",
    "DataConfig",
    "TeledyneConfig",
]
