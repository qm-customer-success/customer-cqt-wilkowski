"""Hardware, camera, and experiment configuration.

OPX wiring and pulse settings live in ``opx``. JSON files
(``DATA_CONFIG.json``, ``TELEDYNE_CONFIG.json``) and the amplitude-calibration
CSVs live in this directory.
"""

import os

import dotenv

dotenv.load_dotenv()
CURRENT_ENV = os.getenv("CURRENT_ENV", "CQT")
print(f"<< Current environment: {CURRENT_ENV} >>")

from .json_config import (
    CONFIG_DIR,
    JSONConfig,
)

if CURRENT_ENV == "QM":
    from .OPX_QM import *

    DATA_CONFIG_PATH = CONFIG_DIR / "DATA_CONFIG_QM.json"
    TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG_QM.json"
    DataConfig = JSONConfig(DATA_CONFIG_PATH)
    TeledyneConfig = JSONConfig(TELEDYNE_CONFIG_PATH)
elif CURRENT_ENV == "CQT":
    from .OPX_CQT import *

    DATA_CONFIG_PATH = CONFIG_DIR / "DATA_CONFIG_CQT.json"
    TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG_CQT.json"
    DataConfig = JSONConfig(DATA_CONFIG_PATH)
    TeledyneConfig = JSONConfig(TELEDYNE_CONFIG_PATH)
else:
    raise ValueError(f"Invalid environment: {CURRENT_ENV}")

__all__ = [
    "CONFIG_DIR",
    "DataConfig",
    "TeledyneConfig",
]
