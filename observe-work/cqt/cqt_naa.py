"""CQT's own ARTIQ repository (cqt-naa) on the lab PC: where it is, and how to run a sequence from it."""
import importlib
import sys
from pathlib import Path

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
TOF_YAML = CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_sequence.yaml"


def start_artiq_sequence(runner_path) -> None:
    """Run a cqt-naa ARTIQ experiment runner in-process; blocks until the ARTIQ sequence finishes.

    Requires `artiq_session` already running in cqt-naa/controller/ARTIQ. Call this AFTER
    quarc.run has deployed the OPX, so the OPX is already parked waiting for ARTIQ's triggers.

    Needs sipyco/pyyaml/requests in this project's own env. Don't add the Nix ARTIQ site-packages to
    sys.path: it's built for Python 3.13 and its numpy shadows the venv's (3.14) one.
    """
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))
    importlib.import_module(runner_path.stem).run()
