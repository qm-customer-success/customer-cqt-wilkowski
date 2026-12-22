# %%
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import os

import matplotlib
from shared import (
    CURRENT_DIR,
    DataConfig,
    calibrate_atom_classifier,
    capture_frames,
    parse_capture_args,
    plot_frames,
    save_frames,
)

matplotlib.use("TkAgg")


MAX_IMAGES = 200
TRAIN_FRAC = 0.7
RNG_SEED = 42
REFERENCE_FRAME_IDX = 0
USE_CROPPED_REFERENCE = False
OUTPUT_DIR = Path("calibration_bundle")


# Calibration frames go inside the bundle, so every deploy ships them.
args = parse_capture_args(__doc__, CURRENT_DIR / "calibration_bundle" / Path(__file__).stem)
frames = capture_frames(
    camera=args.camera,
    target=args.opc,
    n_frames=args.frames,
    interval=args.interval,
)
save_frames(frames, args.output_dir)
plot_frames(frames, output_dir=args.output_dir, camera=args.camera)

print("Calibrating atom classifier...")
calibrate_atom_classifier(
    image_dir=args.output_dir,
    grid_rows=DataConfig.get("grid_rows", None),
    grid_cols=DataConfig.get("grid_cols", None),
    max_images=MAX_IMAGES,
    rng_seed=RNG_SEED,
    reference_frame_idx=REFERENCE_FRAME_IDX,
    use_cropped_reference=USE_CROPPED_REFERENCE,
    output_dir=CURRENT_DIR / OUTPUT_DIR,
)

if input("Accept calibration bundle? (y/n)").lower() == "y":
    DataConfig["calibration_bundle_dir"] = str(OUTPUT_DIR)
    DataConfig["calibration_frames_dir"] = os.path.relpath(args.output_dir, CURRENT_DIR)
    DataConfig.save()
    print("Accepted")
else:
    print("Rejected")
