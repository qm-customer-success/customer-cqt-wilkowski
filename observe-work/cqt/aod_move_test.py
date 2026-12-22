"""AOD transport test: one AOD tweezer held during loading, image 1, chirp to a new site, image 2.

Runs AodMoveExperiment on the OPX with the cqt-naa tof_tweezer ARTIQ sequence (2 pulses back per
shot: frame 1 ready, shot done). Saves both frames of every shot plus PNGs. Set the sites with
AodMoveExperiment.ROW / START_COL / END_COL below (indices into DATA_CONFIG).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import importlib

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


SITE_THRESHOLD = 10   # counts above background (3x3 mean, 1 px blur) that mean "atom"; background tops out ~7.5


def plot_survival(frames, out_dir) -> None:
    """Count atoms on the grid sites in image 1 and image 2 of every shot, plot survival = after / before.

    Image 2 is counted over the whole grid, so moved atoms count wherever they land. Streaky (still moving)
    atoms can light several sites and push a shot above 1.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    from quarc_observe.calibration import CalibrationBundle
    from scipy.ndimage import gaussian_filter

    sites = np.asarray(CalibrationBundle.load(CURRENT_DIR / DataConfig["calibration_bundle_dir"]).atom_positions, int)
    counts = []
    for frame in frames:
        img = gaussian_filter(np.asarray(frame, float), 1)
        img -= np.median(img)
        counts.append(sum(img[y - 1:y + 2, x - 1:x + 2].mean() > SITE_THRESHOLD for y, x in sites))
    before, after = np.array(counts[0::2]), np.array(counts[1::2])
    total = after.sum() / before.sum() if before.sum() else float("nan")
    err = np.sqrt(min(total, 1) * (1 - min(total, 1)) / before.sum()) if before.sum() else float("nan")
    per_shot = np.where(before > 0, after / np.maximum(before, 1), np.nan)

    E = AodMoveExperiment
    plt.figure(figsize=(7, 4))
    plt.plot(np.arange(1, len(per_shot) + 1), per_shot, "o", color="#2a6fdb", label="per shot")
    plt.axhline(total, color="#2a6fdb", lw=2, label=f"average {total:.2f} ± {err:.2f} ({after.sum()}/{before.sum()} atoms)")
    plt.xlabel("shot"); plt.ylabel("survival (atoms after / before)"); plt.ylim(-0.05, 1.05)
    plt.title(f"NUM_MOVES={E.NUM_MOVES}, MOVE_TIME_US={E.MOVE_TIME_US}, ROW={E.ROW}, SHIFT_ROWS={E.SHIFT_ROWS}",
              fontsize=10)
    plt.legend(fontsize=8); plt.grid(axis="y", color="#ddd"); plt.tight_layout()
    plt.savefig(out_dir / "survival.png", dpi=120); plt.close()
    print(f"Survival {total:.2f} ± {err:.2f} ({after.sum()}/{before.sum()} atoms) -> {out_dir / 'survival.png'}")


def plot_survival_per_site(frames, out_dir) -> None:
    """Per-site survival: an atom at start site k in image 1 counts as survived only if image 2 has an atom at
    k's end site (start row if NUM_MOVES is even, ROW + SHIFT_ROWS if odd). Other grid sites are ignored, so
    survival cannot exceed 1. Shots with no atom found in image 1 carry no survival information and are skipped.

    Site index of AOD (row r, column c) in the classifier = c * n + (n - 1 - r): AOD (r, c) = camera (c, n-1-r).
    Checked on the 17:45 run of 17 Nov: ROW 5 -> sites 16, 27, 38, 49, 60; one row on -> 15, 26, 37, 48, 59.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    from quarc_observe.calibration import CalibrationBundle
    from scipy.ndimage import gaussian_filter

    E = AodMoveExperiment
    sites = np.asarray(CalibrationBundle.load(CURRENT_DIR / DataConfig["calibration_bundle_dir"]).atom_positions, int)
    n = len(DataConfig["tweezer_row_location"])
    end_row = E.ROW + E.SHIFT_ROWS if E.NUM_MOVES % 2 else E.ROW
    start_idx = [c * n + (n - 1 - E.ROW) for c in E.START_COLS]
    end_idx = [c * n + (n - 1 - end_row) for c in E.START_COLS]

    def atoms(frame, idx):   # True where the site holds an atom
        img = gaussian_filter(np.asarray(frame, float), 1)
        img -= np.median(img)
        return np.array([img[sites[i, 0] - 1:sites[i, 0] + 2, sites[i, 1] - 1:sites[i, 1] + 2].mean() > SITE_THRESHOLD
                         for i in idx])

    loaded = np.array([atoms(f, start_idx) for f in frames[0::2]])      # shots x tweezers
    kept = np.array([atoms(f, end_idx) for f in frames[1::2]]) & loaded
    n_loaded, n_kept = loaded.sum(), kept.sum()
    p = n_kept / n_loaded if n_loaded else float("nan")
    err = np.sqrt(p * (1 - p) / n_loaded) if n_loaded else float("nan")
    shots = np.arange(1, len(loaded) + 1)
    has_atom = loaded.sum(1) > 0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    ax1.plot(shots[has_atom], kept.sum(1)[has_atom] / loaded.sum(1)[has_atom], "o", color="#2a6fdb", label="per shot")
    ax1.axhline(p, color="#2a6fdb", lw=2, label=f"average {p:.2f} ± {err:.2f} ({n_kept}/{n_loaded} atoms)")
    ax1.set_ylabel("survival (per site)"); ax1.set_ylim(-0.05, 1.05); ax1.legend(fontsize=8); ax1.grid(axis="y", color="#ddd")
    ax1.set_title(f"NUM_MOVES={E.NUM_MOVES}, MOVE_TIME_US={E.MOVE_TIME_US}, ROW={E.ROW}, SHIFT_ROWS={E.SHIFT_ROWS}",
                  fontsize=10)
    ax2.plot(shots, loaded.sum(1), "o", color="#2a6fdb")
    ax2.set_ylabel(f"atoms loaded (of {len(E.START_COLS)})"); ax2.set_xlabel("shot")
    ax2.set_ylim(-0.3, len(E.START_COLS) + 0.3); ax2.grid(axis="y", color="#ddd")
    fig.tight_layout(); fig.savefig(out_dir / "survival.png", dpi=120); plt.close(fig)
    print(f"Survival per site {p:.2f} ± {err:.2f} ({n_kept}/{n_loaded} atoms, {has_atom.sum()} shots with atoms) "
          f"-> {out_dir / 'survival.png'}")


SPOT_SIGMAS = 7   # an atom = a local maximum this many noise sigmas above background (6-8 give the same counts)


def count_atoms(frame) -> int:
    """Atoms in one frame, found as bright spots wherever they are (no fixed site positions).

    The calibrated site positions are not used: the AOD spots drift ~2 px across a run, enough to fall
    outside a 3x3 window on the calibration grid and be missed.
    """
    import numpy as np
    from scipy.ndimage import gaussian_filter, maximum_filter

    img = gaussian_filter(np.asarray(frame, float), 1.2)
    img -= np.median(img)
    noise = 1.4826 * np.median(np.abs(img))   # robust noise sigma of the (mostly empty) frame
    peaks = (img == maximum_filter(img, 7)) & (img > SPOT_SIGMAS * noise)
    peaks[:5, :] = peaks[-5:, :] = peaks[:, :5] = peaks[:, -5:] = False   # ignore edge pixels
    return int(peaks.sum())


def plot_survival_spots(frames, out_dir) -> None:
    """Survival = atoms in image 2 / atoms in image 1, both counted with count_atoms(), per shot and overall."""
    import matplotlib.pyplot as plt
    import numpy as np

    E = AodMoveExperiment
    before = np.array([count_atoms(f) for f in frames[0::2]])
    after = np.array([count_atoms(f) for f in frames[1::2]])
    p = after.sum() / before.sum() if before.sum() else float("nan")
    err = np.sqrt(max(p * (1 - p), 0) / before.sum()) if before.sum() else float("nan")
    shots = np.arange(1, len(before) + 1)
    has_atom = before > 0

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    ax1.plot(shots[has_atom], after[has_atom] / before[has_atom], "o", color="#2a6fdb", label="per shot")
    ax1.axhline(p, color="#2a6fdb", lw=2, label=f"average {p:.3f} ± {err:.3f} ({after.sum()}/{before.sum()} atoms)")
    ax1.set_ylabel("survival (after / before)")
    ax1.set_ylim(-0.05, max(1.05, np.nanmax(after[has_atom] / before[has_atom]) + 0.05) if has_atom.any() else 1.05)
    ax1.legend(fontsize=8); ax1.grid(axis="y", color="#ddd")
    ax1.set_title(f"NUM_MOVES={E.NUM_MOVES}, MOVE_TIME_US={E.MOVE_TIME_US}, ROW={E.ROW}, SHIFT_ROWS={E.SHIFT_ROWS}",
                  fontsize=10)
    ax2.plot(shots, before, "o", color="#2a6fdb")
    ax2.set_ylabel("atoms in image 1"); ax2.set_xlabel("shot"); ax2.grid(axis="y", color="#ddd")
    fig.tight_layout(); fig.savefig(out_dir / "survival.png", dpi=120); plt.close(fig)
    print(f"Survival {p:.3f} ± {err:.3f} ({after.sum()}/{before.sum()} atoms) -> {out_dir / 'survival.png'}")


root = CURRENT_DIR
import app, cqt              # registers the contracts in app/modules/ and cqt/modules/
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

from cqt.impl.aod_move_experiment import AodMoveExperiment

# ROW, START_COLS and SHIFT_ROWS are set in cqt/impl/aod_move_experiment.py (only there).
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

out_dir = default_output_dir(__file__)   # data/YYYYMMDD/HHMMSS_aod_move_test/
out_dir.mkdir(parents=True, exist_ok=True)
if frames is not None:
    save_frames(frames, out_dir / "frames")              # odd = before the chirp, even = after
    plot_frames(frames, output_dir=out_dir / "png", camera="teledyne")
    print(f"Saved {len(frames)} frames to {out_dir}")
    # plot_survival(frames, out_dir)   # all-grid count: misses in image 1 can push it above 1
    # plot_survival_per_site(frames, out_dir)   # fixed grid sites: misses atoms that drift off the site
    plot_survival_spots(frames, out_dir)

# Chirp latency check: each 1 us chirp step should start exactly segment_length after the previous one.
# The most common gap between step start times is the real step length; any extra is latency not budgeted
# for in CHIRP_LATENCY_CC, and the chirp sweeps through it (overshoot).
if AodMoveExperiment.NUM_MOVES > 0:
    import numpy as np
    from configuration import segment_length
    from shared import fetch_job_result
    try:
        t = np.asarray(fetch_job_result(job, AodMoveExperiment.__name__, quarc.target("opx"), ["t_y_chirp"])
                       ["t_y_chirp"]).reshape(-1).astype(np.int64)   # clock cycles (4 ns)
        dt = np.diff(t)
        dt = dt[dt > 0]
        values, counts = np.unique(dt, return_counts=True)
        step_cc = int(values[np.argmax(counts)])
        extra = step_cc - segment_length // 4
        print(f"Chirp step: {step_cc} cycles (target {segment_length // 4}). CHIRP_LATENCY_CC = "
              f"{AodMoveExperiment.CHIRP_LATENCY_CC} -> " + ("correct" if extra == 0 else
              f"set it to {AodMoveExperiment.CHIRP_LATENCY_CC + extra} ({extra:+d} cycles)"))
    except Exception as e:   # the frames are already saved; a failed check must not hide that
        print(f"WARNING: chirp latency check failed ({e})")
