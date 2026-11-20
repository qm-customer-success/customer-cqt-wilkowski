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
    # TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG_CQT.json"   # 11x11 array: 208 x 208 px ROI
    # 21x21 SLM array at 8 um (13 px pitch, ~315 px across with the 14 deg tilt): 384 x 384 px ROI, same centre
    TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG_CQT_21x21.json"
    DataConfig = JSONConfig(DATA_CONFIG_PATH)
    TeledyneConfig = JSONConfig(TELEDYNE_CONFIG_PATH)
else:
    raise ValueError(f"Invalid environment: {CURRENT_ENV}")

__all__ = [
    "CONFIG_DIR",
    "DataConfig",
    "TeledyneConfig",
]
