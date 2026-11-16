"""AOD transport test: one AOD tweezer held during loading, image 1, chirp to a new site, image 2.

Runs AodMoveExperiment on the OPX with the cqt-naa tof_tweezer ARTIQ sequence (2 pulses back per
shot: frame 1 ready, shot done). Saves both frames of every shot plus PNGs. Set the sites with
AodMoveExperiment.ROW / START_COL / END_COL below (indices into DATA_CONFIG).
"""

import importlib
import sys
from pathlib import Path

import quarc
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (CURRENT_DIR, DataConfig, calibration_patch_size, camera_config, capture_frames_async,
                    default_output_dir, plot_frames, save_frames)

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
FRAMES_PER_SHOT = 2


# Copied from final_tof_sequence.py: runs the cqt-naa ARTIQ runner in-process, blocks until done.
def _start_artiq_sequence(runner_path) -> None:
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))
    runner_module = importlib.import_module(runner_path.stem)
    runner_module.run()


root = CURRENT_DIR
import app                      # registers the contracts in app/modules/
quarc.build(root)
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / ".quarc" / "build"))

# Observe is only used to pull the camera frames; its classification is ignored here.
patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)
observe = quarc.module(Observe, target="opc",
    transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
    config=ObserveModuleConfig(camera_config=camera_config("teledyne"), classifier_config=classifier_cfg,
                               planner_config=ConditionalLoadConfig(), enable_latency_tracking=True,
                               capture_last_frame=True))

from app.impl.aod_move_experiment import AodMoveExperiment

# ROW, START_COLS and SHIFT_ROWS are set in app/impl/aod_move_experiment.py (only there).
experiment = quarc.module(AodMoveExperiment, observe=observe, target="opx")
print(f"AOD tweezers: columns {AodMoveExperiment.START_COLS}, row {AodMoveExperiment.ROW} -> "
      f"{AodMoveExperiment.ROW + AodMoveExperiment.SHIFT_ROWS}")

num_shots = AodMoveExperiment.num_shots
job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True),
                timeouts=quarc.timeouts(unary_call=num_shots * 4.2 + 120))
try:
    frames = capture_frames_async(job, count=num_shots * FRAMES_PER_SHOT, timeout=num_shots * 4.2 + 60)
    _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    try:
        frames = frames.result(timeout=120)
    except Exception as e:   # keep the run's other output even if the pixel pull is slow
        print(f"WARNING: frames not saved ({e})")
        frames = None
finally:
    job.stop()

out_dir = default_output_dir(__file__)   # data_local/YYYYMMDD/HHMMSS_aod_move_test/
out_dir.mkdir(parents=True, exist_ok=True)
if frames is not None:
    save_frames(frames, out_dir / "frames")              # odd = before the chirp, even = after
    plot_frames(frames, output_dir=out_dir / "png", camera="teledyne")
    print(f"Saved {len(frames)} frames to {out_dir}")
