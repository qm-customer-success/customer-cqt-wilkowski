"""final_tof_sequence with HiPARS: image 1 -> one parallel plan -> moves -> image 2, every shot.

No sorting rounds, rebalance or eject. ARTIQ's tof_list needs exactly 2 entries. Build the classifier
bundle with final_tof_sequence.py (CALIBRATE = True); this script only uses it.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

# Tones playing at once on each AOD axis, and volts per tone. X moves camera rows, Y moves camera columns.
# Trap depth goes as X x Y: 0.07 x 0.08 is about 7x shallower than the row pass (0.08 x 0.47).
X_TONES, Y_TONES = 7, 5
X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE = 0.07, 0.08
# The most the existing passes already put on each port.
assert round(X_TONES * X_TONE_AMPLITUDE, 3) <= 0.56 and round(Y_TONES * Y_TONE_AMPLITUDE, 3) <= 0.47
os.environ["AOD_X_TONE_AMPLITUDE"] = str(X_TONE_AMPLITUDE)   # read by OPX_CQT.py: set before it is imported
os.environ["AOD_Y_TONE_AMPLITUDE"] = str(Y_TONE_AMPLITUDE)

import numpy as np
import quarc
import yaml
from quarc_observe import ExternalPlannerConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (CURRENT_DIR, DataConfig, calibration_patch_size, camera_config, capture_frames_async,
                    classify_frames, default_output_dir, fetch_job_result, plot_hipars_moves,
                    plot_sorting_camera_frames, print_frame_timing, save_frames)

from cqt.cqt_naa import CQT_NAA_ROOT, TOF_YAML, start_artiq_sequence
from hipars_plugin.params import HiparsPlannerParams, decode_hipars_actions, encode_target_mask

# False = bench test without ARTIQ: no TTL waits, the camera triggers itself. Never use for real data.
USE_ARTIQ = True
if len(yaml.safe_load(TOF_YAML.read_text())["scan"]["tof_list"]) != 2:
    sys.exit("HiPARS takes 2 images per shot: set scan.tof_list to 2 entries in the ARTIQ yaml.")

root = CURRENT_DIR
import app, cqt  # noqa: E401,F401  (registers the contracts in app/modules/ and cqt/modules/)
quarc.build(root)
sys.path.insert(0, str(root / ".quarc" / "build"))

from cqt.impl.tof_experiment_hipars import TofExperimentHipars
from cqt.modules.tof_experiment_hipars import TofExperimentHiparsConfig

plan = TofExperimentHipars.build_sort_plan()
# The planner works on the camera image; the target in DATA_CONFIG is in the AOD frame.
target_cam = np.rot90(np.array(plan.atom_target_list, dtype=bool), -1)
hipars_params = HiparsPlannerParams(
    grid_rows=plan.nb_of_rows,
    grid_cols=plan.nb_of_cols,
    target_mask=encode_target_mask(target_cam.astype(int).tolist()),
    aod_row_limit=X_TONES,
    aod_col_limit=Y_TONES,
)
bundle = DataConfig["calibration_bundle_dir"]
camera_cfg = camera_config("teledyne")
if not USE_ARTIQ:
    camera_cfg.software_trigger = True
observe = quarc.module(Observe, target="opc",
    transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
    config=ObserveModuleConfig(
        camera_config=camera_cfg,
        classifier_config=MatchedFilterConfig(calibration_dir=bundle, patch_size=calibration_patch_size(bundle)),
        planner_config=ExternalPlannerConfig.with_params("libhipars_planner.so", hipars_params, source="hipars_plugin"),
        max_queued_actions=hipars_params.max_action_ints,
        enable_latency_tracking=True,
        capture_last_frame=True))

# The calibrations this program is built with: the latency check below corrects relative to these.
x_amp_calibration, y_amp_calibration = TofExperimentHipars.load_amp_calibration()
experiment = quarc.module(TofExperimentHipars, observe=observe, target="opx",
                          config=TofExperimentHiparsConfig(x_tones=X_TONES, y_tones=Y_TONES, wait_for_ttl=USE_ARTIQ))

# Compiling can take longer than qm's default call timeout (as in final_tof_sequence.py).
import qm
_qmm_init = qm.QuantumMachinesManager.__init__
qm.QuantumMachinesManager.__init__ = lambda self, *a, timeout=None, **k: _qmm_init(self, *a, timeout=max(timeout or 0, 600), **k)

shots = TofExperimentHipars.num_shots
job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True),
                timeouts=quarc.timeouts(unary_call=shots * 40 + 180))
try:
    frames = capture_frames_async(job, count=2 * shots, timeout=shots * 40 + 60, allow_missing=True)
    if USE_ARTIQ:
        start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    try:
        frames = frames.result(timeout=120)
    except Exception as e:   # a slow pixel pull must not cost the run's move data
        print(f"WARNING: frames not saved ({type(e).__name__}: {e})")
        frames = None
finally:
    job.stop()

out_dir = default_output_dir(__file__)   # data/YYYYMMDD/HHMMSS_final_tof_sequence_hipars/
out_dir.mkdir(parents=True, exist_ok=True)
from configuration import (chirp_pulse_length, rampdown_length, rampup_length, segment_length,
                           x_tweezer_elements, y_tweezer_elements)
x_elements, y_elements = x_tweezer_elements[:X_TONES], y_tweezer_elements[:Y_TONES]
captured = fetch_job_result(job, TofExperimentHipars.__name__, quarc.target("opx"),
                            ["moves", "action_counts", *(f"t_{e}" for e in x_elements + y_elements)])
counts = np.asarray(captured["action_counts"]["value"]).astype(int).reshape(-1)
flat = np.asarray(captured["moves"]["value"]).astype(int).reshape(-1)
np.save(out_dir / "moves.npy", flat)
np.save(out_dir / "action_counts.npy", counts)
moves = [decode_hipars_actions(part) for part in np.split(flat, np.cumsum(counts)[:-1])]   # one list per shot

submoves = [sum(len(m) - 1 for m in shot) for shot in moves]
move_ms = max(submoves) * (rampup_length + chirp_pulse_length + rampdown_length) / 1e6
print(f"{np.mean([len(s) for s in moves]):.1f} parallel moves per shot; longest shot moves for about {move_ms:.0f} ms "
      "(ARTIQ must leave more than that between image 1 and image 2)")

# Frames come in shot order (before, after). A shot with a lost frame is left out of the maps.
if frames is not None:
    good = [s for s in range(shots) if frames[2 * s] is not None and frames[2 * s + 1] is not None]
    if good:
        pairs = np.stack([frames[2 * s + k] for s in good for k in (0, 1)])
        save_frames(pairs, out_dir / "frames")
        occ_all = classify_frames(pairs, bundle).reshape(len(good), 2, plan.nb_of_rows, plan.nb_of_cols)
        before, after = occ_all[:, 0], occ_all[:, 1]
        np.save(out_dir / "atom_location.npy", before)
        np.save(out_dir / "atom_location_after_sort.npy", after)

        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), constrained_layout=True)
        for ax, m, title in ((axes[0], before, "before rearrangement"), (axes[1], after, "after rearrangement")):
            fill = (m.astype(bool) & target_cam).sum() / (len(m) * target_cam.sum())
            im = ax.imshow(m.mean(0), vmin=0, vmax=1, cmap="viridis")
            ax.contour(np.arange(-1, plan.nb_of_cols + 1), np.arange(-1, plan.nb_of_rows + 1),
                       np.pad(target_cam, 1), levels=[0.5], colors="red", linewidths=1.5)
            ax.set_title(f"{title}\nmean {m.sum((1, 2)).mean():.1f} atoms, target fill {fill:.2f}")
            print(f"{title}: target fill {fill:.3f}")
        fig.colorbar(im, ax=axes, label="loading probability")
        fig.suptitle(f"{out_dir.name}  ({len(good)} shots, red = target)")
        fig.savefig(out_dir / "loading_before_after.png", dpi=120)
        plt.close(fig)

        first = good[0]
        plot_sorting_camera_frames(pairs[0], pairs[1], before[0], after[0], save_path=out_dir / "first_shot.png")
        plot_hipars_moves(pairs[0], before[0], moves[first], target_cam.astype(int), bundle,
                          save_path=out_dir / "first_shot_moves.png")
    else:
        print("WARNING: no shot has both frames; no occupancy maps")
print("Saved to", out_dir)
print_frame_timing(root)

# Writes computation_latency_cc_TofExperimentHipars for the next run.
if submoves and max(submoves):
    from amplitude_calibration import check_tweezer_computation_latency
    try:
        check_tweezer_computation_latency(None, x_elements + y_elements, segment_length,
                                          x_amp_calibration, y_amp_calibration, tolerance_cc=10,
                                          file_name=TofExperimentHipars.__name__, streams=captured)
    except Exception as e:   # the run's data is already saved
        print(f"WARNING: chirp latency check failed ({e})")
