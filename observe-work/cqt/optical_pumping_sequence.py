"""Image -> optical pumping -> image, both images classified by Observe.

Deploys OpticalPumpingImage on the OPX, then submits ARTIQ's scripts/optical_pumping.py (optical_pumping_run.py).
Saves both occupancy maps of every shot, the camera frames and before/after + survival plots.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import importlib

import matplotlib.pyplot as plt
import numpy as np
import quarc
from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
from shared import (CURRENT_DIR, DataConfig, calibration_patch_size, camera_config, capture_frames_async,
                    default_output_dir, fetch_job_result, plot_frames, save_frames)

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
SAVE_FRAMES = True   # pull every camera frame to the PC and save it
PNG_SHOTS = 10       # PNGs (frame + classifier overlay) of this many shots; 0 = none

root = CURRENT_DIR
import app, cqt                 # registers the contracts in app/modules/ and cqt/modules/
quarc.build(root)               # generates OpticalPumpingImageBase
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / ".quarc" / "build"))
from cqt.impl.optical_pumping_image import PARAMS, OpticalPumpingImage, scan_points

# Without these the OPX and ARTIQ shots do not line up: stop before anything is deployed.
if not PARAMS["op_scan"]["op_only"]:
    sys.exit("Set op_scan: op_only: True in the yaml (2 images per shot).")
if not PARAMS["trigger"]["wait_for_opx"]:
    sys.exit("Set trigger: wait_for_opx: True in the yaml (the OPX starts every ARTIQ shot).")
n_total, n_img = OpticalPumpingImage.n_total, OpticalPumpingImage.IMAGES_PER_SHOT
rows, cols = DataConfig["grid_rows"], DataConfig["grid_cols"]
print(f"{n_total} shots ({len(scan_points())} scan points x {OpticalPumpingImage.num_shots})")

bundle = DataConfig["calibration_bundle_dir"]
observe = quarc.module(Observe, target="opc",
    transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
    config=ObserveModuleConfig(camera_config=camera_config("teledyne"),
                               classifier_config=MatchedFilterConfig(calibration_dir=bundle,
                                                                     patch_size=calibration_patch_size(bundle)),
                               planner_config=ConditionalLoadConfig(), enable_latency_tracking=True,
                               capture_last_frame=True))
experiment = quarc.module(OpticalPumpingImage, observe=observe, target="opx")

job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True),
                timeouts=quarc.timeouts(unary_call=n_total * 3 + 180))
try:
    if SAVE_FRAMES:
        frames_future = capture_frames_async(job, count=n_total * n_img, timeout=n_total * 3 + 120, allow_missing=True)
    runner = CQT_NAA_ROOT / "experiments/tof_tweezer/optical_pumping_run.py"
    sys.path.insert(0, str(runner.parent))
    importlib.import_module(runner.stem).run()   # blocks until ARTIQ is done
    job.wait(timeout=float("inf"))
    if job.status.trigger_error:
        raise RuntimeError(job.status.trigger_error)
    frames = None
    if SAVE_FRAMES:
        try:
            frames = frames_future.result(timeout=120)
            blank = np.zeros_like(np.asarray(next(f for f in frames if f is not None)))
            frames = [blank if f is None else f for f in frames]   # a missing frame stays blank: shot order kept
        except Exception as e:   # a slow pixel pull must not cost the run's occupancy data
            print(f"WARNING: frames not saved ({type(e).__name__}: {e})")
            frames = None
finally:
    job.stop()

out_dir = default_output_dir(__file__)
out_dir.mkdir(parents=True, exist_ok=True)
if frames is not None:
    save_frames(frames, out_dir / "frames")   # frame_0001 = shot 0 before OP, frame_0002 = shot 0 after OP, ...

data = fetch_job_result(job, OpticalPumpingImage.__name__, quarc.target("opx"), ["atom_location"])
occ = np.asarray(data["atom_location"]["value"]).astype(int).reshape(n_total, n_img, rows, cols)
before, after = occ[:, 0].astype(bool), occ[:, 1].astype(bool)
np.save(out_dir / "atom_location.npy", occ)   # [shot, image (0 = before OP, 1 = after OP), row, col]

# Survival = atoms seen in both images / atoms in image 1, per scan point.
points = scan_points()
point = np.arange(n_total) // OpticalPumpingImage.num_shots
print(f"Mean atoms: before OP {before.sum((1, 2)).mean():.1f}, after OP {after.sum((1, 2)).mean():.1f}")
survival = []
for p, (name, value) in enumerate(points):
    loaded, kept = before[point == p].sum(), (before & after)[point == p].sum()
    s = kept / loaded if loaded else np.nan
    survival.append((s, np.sqrt(s * (1 - s) / loaded) if loaded else np.nan))
    print(f"  {name} = {value:g}: survival {s:.3f} +- {survival[-1][1]:.3f} ({kept}/{loaded})")
survival = np.array(survival)
np.savez(out_dir / "survival.npz", name=[n for n, _ in points], value=[v for _, v in points], survival=survival)

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), constrained_layout=True)
for ax, m, title in zip(axes, (before, after), ("before OP", "after OP")):
    im = ax.imshow(m.mean(0), vmin=0, vmax=1, cmap="viridis")
    ax.set_title(f"{title}, mean {m.sum((1, 2)).mean():.1f} atoms")
    ax.set_xlabel("classifier column"); ax.set_ylabel("classifier row")
fig.colorbar(im, ax=axes, label="occupation probability")
fig.suptitle(f"{out_dir.name} ({n_total} shots)")
fig.savefig(out_dir / "before_after.png", dpi=120)
plt.close(fig)

for name in dict.fromkeys(n for n, _ in points if n != "no scan"):   # one plot per scanned parameter
    idx = [p for p, (n, _) in enumerate(points) if n == name]
    fig, ax = plt.subplots(figsize=(6, 4), constrained_layout=True)
    ax.errorbar([points[p][1] for p in idx], survival[idx, 0], survival[idx, 1], fmt="o", capsize=3)
    ax.set_xlabel(name + (" (Hz)" if "freq" in name else " (s)")); ax.set_ylabel("survival"); ax.set_ylim(-0.05, 1.05)
    fig.savefig(out_dir / f"survival_{name}.png", dpi=120)
    plt.close(fig)

if frames is not None and PNG_SHOTS:
    n = min(len(frames), PNG_SHOTS * n_img)
    plot_frames(np.asarray(frames[:n]), output_dir=out_dir / "png", occupancies=occ.reshape(-1, rows * cols)[:n],
                classifier_dir=bundle, camera="teledyne")
print("Saved to", out_dir)
