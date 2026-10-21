import quarc
import numpy as np
import yaml
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (CURRENT_DIR, DataConfig, default_output_dir, camera_config, fetch_job_result,
                    calibration_patch_size, capture_frames_async, save_frames, calibrate_atom_classifier,
                    print_frame_timing, plot_frames)
import importlib
import sys
import time
from pathlib import Path

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
PARAMS_YAML_PATH = Path("experiments/tof_tweezer/tof_tweezer_sequence.yaml")

# Calibration run: slow shots so every frame's pixels get pulled, skip the sort,
# then build a new classifier bundle from this run's own frames.
CALIBRATE = False
CALIBRATION_GAP_S = 0.2                     # > pixel-pull time (10-30 s measured in this repo)
CALIBRATION_BUNDLE_DIR = CURRENT_DIR / "classical/data/calibration_bundle_tof"
# Pull every camera frame to the PC and save it (always needed for calibration).
SAVE_FRAMES = True
FRAMES_PER_SHOT = 2      # readouts per shot in TofExperiment.run(): before and after the sort
PNG_SHOTS = yaml.safe_load((CQT_NAA_ROOT / PARAMS_YAML_PATH).read_text())["scan"]["num_shots"]           # write PNGs (frame + classifier overlay) for this many shots; 0 = none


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
                timeouts=quarc.timeouts(unary_call=TofExperiment.num_shots
                                        * ((CALIBRATION_GAP_S if CALIBRATE else 0.2) + 4) + 120))
try:
    # Start pulling frames before ARTIQ runs; it polls Observe in the background.
    if SAVE_FRAMES:
        # timeout is for ALL frames: every shot (~1.4 s + gap) plus OPX/ARTIQ start-up margin.
        frames = capture_frames_async(job, count=TofExperiment.num_shots * FRAMES_PER_SHOT,
                                      timeout=TofExperiment.num_shots * (CALIBRATION_GAP_S + 2) + 60)
    _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    if SAVE_FRAMES:
        try:
            frames = frames.result(timeout=120)
        except Exception as e:   # a slow pixel pull must not cost the run's occupancy data
            print(f"WARNING: frames not saved ({e})")
            frames = None
    # The OPX's qm_debug timestamps; only readable before job.stop().
    timing_rows = []
    for _ in range(100):
        records = job.timing()
        timing_rows = [r for g in records.values() for r in g] if isinstance(records, dict) else list(records)
        if any(r.get("kind") == "call" for r in timing_rows):
            break
        time.sleep(0.1)
finally:
    job.stop()

out_dir = default_output_dir(__file__)   # data_local/YYYYMMDD/HHMMSS_final_tof_sequence/
out_dir.mkdir(parents=True, exist_ok=True)
if SAVE_FRAMES and frames is not None:
    save_frames(frames, out_dir / "frames")  # frame_0001.raw ... FRAMES_PER_SHOT per shot

# Per-step timing on the OPX: time between consecutive qm_debug lines, per shot.
steps = [r for r in timing_rows if r.get("kind") == "qm_debug" and not r["message"].startswith("empty atom")]
if steps:
    import collections
    durations = collections.defaultdict(list)
    for prev, cur in zip(steps, steps[1:]):
        if not cur["message"].startswith("shot start"):
            durations[f"{prev['message'].rstrip('= n')} -> {cur['message'].rstrip('= n')}"].append(
                (cur["ts_ns"] - prev["ts_ns"]) / 1e6)
    print("OPX step durations per shot (ms): median [min - max]")
    for name, d in durations.items():
        print(f"  {name:60s} {np.median(d):9.3f}  [{np.min(d):.3f} - {np.max(d):.3f}]")
    np.save(out_dir / "opx_timing.npy", np.array([(r["message"], r["value"], r["ts_ns"]) for r in steps], dtype=object))
print("Observe per-frame timing (camera grab / save / classify / plan):")
print_frame_timing(root)

data = fetch_job_result(job, TofExperiment.__name__, quarc.target("opx"), ["atom_location"])
values = np.asarray(data["atom_location"]["value"]).astype(int)
per_shot = values.size // (TofExperiment.num_shots * plan.array_len)
occ_all = values.reshape(TofExperiment.num_shots, per_shot, plan.nb_of_rows, plan.nb_of_cols)
occ = occ_all[:, 0]
np.save(out_dir / "atom_location.npy", occ)
print(f"Saved occupancy {occ.shape} to {out_dir}")
print("Loading probability per site:\n", occ.mean(0))
if per_shot > 1:
    occ_after = occ_all[:, 1]
    np.save(out_dir / "atom_location_after_sort.npy", occ_after)
    print("After sort, probability per site:\n", occ_after.mean(0))

# PNGs of the first PNG_SHOTS shots: camera frame + which sites the classifier called occupied.
# Frames come in the same order as the occupancy maps: shot 0 frame 1, shot 0 frame 2, shot 1 ...
if SAVE_FRAMES and frames is not None and PNG_SHOTS:
    frame_list = np.asarray(frames).reshape(-1, *np.asarray(frames).shape[-2:])
    n = min(len(frame_list), PNG_SHOTS * per_shot)
    plot_frames(frame_list[:n], output_dir=out_dir / "png",
                occupancies=occ_all.reshape(-1, plan.array_len)[:n],
                classifier_dir=DataConfig["calibration_bundle_dir"], camera="teledyne")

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
