"""JSON experiment and camera settings living next to this module."""

import json
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parent
DATA_CONFIG_PATH = CONFIG_DIR / "DATA_CONFIG.json"
TELEDYNE_CONFIG_PATH = CONFIG_DIR / "TELEDYNE_CONFIG.json"


class Config(dict):
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.load()

    def load(self) -> None:
        if self.config_path.exists():
            with open(self.config_path) as f:
                super().__init__(json.load(f))
        else:
            super().__init__()

    def save(self) -> None:
        with open(self.config_path, "w") as f:
            json.dump(self, f, indent=4, sort_keys=True)


TeledyneConfig = Config(TELEDYNE_CONFIG_PATH)
DataConfig = Config(DATA_CONFIG_PATH)
