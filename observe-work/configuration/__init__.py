"""Hardware, camera, and experiment configuration.

``CURRENT_ENV`` (env var or ``.env``) picks the hardware: ``QM`` (default) loads ``opx`` and the JSON files
here, ``CQT`` loads ``OPX_CQT`` and the ``*_CQT`` files here, including its own amplitude-calibration CSVs.
"""

import os

import dotenv

dotenv.load_dotenv()
CURRENT_ENV = os.getenv("CURRENT_ENV", "QM")
print(f"<< Current environment: {CURRENT_ENV} >>")

from .json_config import CONFIG_DIR, Config

if CURRENT_ENV == "QM":
    from .opx import *

    DATA_CONFIG_PATH = CONFIG_DIR / "DATA_CONFIG.json"
    TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG.json"
elif CURRENT_ENV == "CQT":
    from .OPX_CQT import *

    DATA_CONFIG_PATH = CONFIG_DIR / "DATA_CONFIG_CQT.json"
    # 21x21 SLM array at 8 um (13 px pitch, ~315 px across with the 14 deg tilt): 384 x 384 px ROI, same centre
    TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG_CQT_21x21.json"
else:
    raise ValueError(f"Invalid environment: {CURRENT_ENV}")

DataConfig = Config(DATA_CONFIG_PATH)
TeledyneConfig = Config(TELEDYNE_CONFIG_PATH)

__all__ = [
    "CONFIG_DIR",
    "DATA_CONFIG_PATH",
    "TELEDYNE_CONFIG_PATH",
    "Config",
    "DataConfig",
    "TeledyneConfig",
]
