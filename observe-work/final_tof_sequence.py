import quarc
import numpy as np
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (CURRENT_DIR, DataConfig, default_output_dir, camera_config, fetch_job_result,
                    calibration_patch_size, capture_frames_async, save_frames, calibrate_atom_classifier)
import importlib
import sys
from pathlib import Path

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")

# Calibration run: slow shots so every frame's pixels get pulled, skip the sort,
# then build a new classifier bundle from this run's own frames.
CALIBRATE = True
CALIBRATION_GAP_S = 0.2                     # > pixel-pull time (10-30 s measured in this repo)
CALIBRATION_BUNDLE_DIR = CURRENT_DIR / "classical/data/calibration_bundle_tof"
# Pulling pixels takes longer than the normal ~1.35 s shot period, so frames are only
# saved on slow (calibration) runs; a normal run would fail with "frame N was overwritten".
SAVE_FRAMES = CALIBRATE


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
                               planner_config=ConditionalLoadConfig(), enable_latency_tracking=True,
                               capture_last_frame=True))  # lets the host pull each frame's pixels

from app.impl.tof_experiment import TofExperiment

TofExperiment.ATOM_TARGET_LOCATION    = DataConfig["atom_target_location"]
TofExperiment.TWEEZER_COLUMN_LOCATION = DataConfig["tweezer_column_location"]
TofExperiment.TWEEZER_ROW_LOCATION    = DataConfig["tweezer_row_location"]
if CALIBRATE:
    TofExperiment.SHOT_GAP_CYCLES = int(CALIBRATION_GAP_S * 1e9 / 4)
    TofExperiment.DO_SORT = False
plan = TofExperiment.build_sort_plan()  # after the targets above: it reads them
experiment = quarc.module(TofExperiment, observe=observe, target="opx")


# The whole run() is one unary call: no ceiling for slow calibration runs.
job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True),
                # explicit ceiling: unary_call=None still hit a server-side timeout on a ~5 min run
                timeouts=quarc.timeouts(unary_call=3600 if CALIBRATE else 120))
try:
    # Start pulling frames before ARTIQ runs; it polls Observe in the background.
    if SAVE_FRAMES:
        # timeout is for ALL frames: every shot (~1.4 s + gap) plus OPX/ARTIQ start-up margin.
        frames = capture_frames_async(job, count=TofExperiment.num_shots,
                                      timeout=TofExperiment.num_shots * (CALIBRATION_GAP_S + 2) + 60)
    _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    if SAVE_FRAMES:
        frames = frames.result(timeout=120)
finally:
    job.stop()

out_dir = default_output_dir(__file__)   # data_local/YYYYMMDD/HHMMSS_final_tof_sequence/
out_dir.mkdir(parents=True, exist_ok=True)
if SAVE_FRAMES:
    save_frames(frames, out_dir / "frames")  # frame_0001.npy ... one per shot

data = fetch_job_result(job, TofExperiment.__name__, quarc.target("opx"), ["atom_location"])
occ = np.asarray(data["atom_location"]["value"]).astype(int).reshape(
    TofExperiment.num_shots, plan.nb_of_rows, plan.nb_of_cols
)
np.save(out_dir / "atom_location.npy", occ)
print(f"Saved occupancy {occ.shape} to {out_dir}")
print("Loading probability per site:\n", occ.mean(0))

if CALIBRATE:
    print("Calibrating atom classifier on this run's frames...")
    calibrate_atom_classifier(
        image_dir=out_dir / "frames",
        grid_rows=DataConfig.get("grid_rows", None),
        grid_cols=DataConfig.get("grid_cols", None),
        output_dir=CALIBRATION_BUNDLE_DIR,
    )
    if input("Accept calibration bundle? (y/n) ").lower() == "y":
        DataConfig["calibration_bundle_dir"] = str(CALIBRATION_BUNDLE_DIR)
        DataConfig.save()
        print("Accepted: next runs use", CALIBRATION_BUNDLE_DIR)
