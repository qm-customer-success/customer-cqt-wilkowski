import quarc
import numpy as np
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import CURRENT_DIR, DataConfig, default_output_dir, camera_config, fetch_job_result, calibration_patch_size
import importlib
import sys
from pathlib import Path

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")


# Copied, not imported: importing artiq_test_2 would run its whole experiment at import time.
def _start_artiq_sequence(runner_path) -> None:
    """Run a cqt-naa ARTIQ experiment runner in-process; blocks until the ARTIQ sequence finishes.

    Requires `artiq_session` already running in cqt-naa/controller/ARTIQ. Call this AFTER
    quarc.run has deployed the OPX, so the OPX is already parked waiting for ARTIQ's triggers.
    """
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))

    runner_module = importlib.import_module(runner_path.stem)
    runner_module.run()


root = CURRENT_DIR
import app                      # registers the contracts in app/modules/
quarc.build(root)               # generates TofExperimentBase from app/modules/tof_experiment.py
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / ".quarc" / "build"))

patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)

observe = quarc.module(Observe, target="opc",  # "local" has no OPNIC transport
    transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
    config=ObserveModuleConfig(camera_config=camera_config("teledyne"),        # teledyne camera
                               classifier_config=classifier_cfg,
                               planner_config=ConditionalLoadConfig(), enable_latency_tracking=True))

from app.impl.tof_experiment import TofExperiment

TofExperiment.ATOM_TARGET_LOCATION    = DataConfig["atom_target_location"]
TofExperiment.TWEEZER_COLUMN_LOCATION = DataConfig["tweezer_column_location"]
TofExperiment.TWEEZER_ROW_LOCATION    = DataConfig["tweezer_row_location"]
plan = TofExperiment.build_sort_plan()  # after the targets above: it reads them
experiment = quarc.module(TofExperiment, observe=observe, target="opx")


# Observe calls can exceed the default unary-call budget (same ceiling as 02a).
job = quarc.run(experiment.run, root=root, timeouts=quarc.timeouts(unary_call=120))
try:
    _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")  
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
finally:
    job.stop()
data = fetch_job_result(job, TofExperiment.__name__, quarc.target("opx"), ["atom_location"])
occ = np.asarray(data["atom_location"]["value"]).astype(int).reshape(
    TofExperiment.num_shots, plan.nb_of_rows, plan.nb_of_cols
)

out_dir = default_output_dir(__file__)   # data_local/YYYYMMDD/HHMMSS_final_tof_sequence/
out_dir.mkdir(parents=True, exist_ok=True)
np.save(out_dir / "atom_location.npy", occ)
print(f"Saved occupancy {occ.shape} to {out_dir}")
print("Loading probability per site:\n", occ.mean(0))