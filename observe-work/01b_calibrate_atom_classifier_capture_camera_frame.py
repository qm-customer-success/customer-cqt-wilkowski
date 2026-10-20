# %%
from __future__ import annotations

import os
from pathlib import Path

import matplotlib
from shared import (
    CURRENT_DIR,
    DataConfig,
    calibrate_atom_classifier,
    capture_frames,
    default_output_dir,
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
CAL_OUTPUT_DIR = Path("classical/data/calibration_bundle")
OUTPUT_DIR = default_output_dir(__file__)

# Calibration frames stay under classical/data with the bundle.
args = parse_capture_args(__doc__, CURRENT_DIR / "classical/data" / Path(__file__).stem)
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
    cal_output_dir=CAL_OUTPUT_DIR,
    output_dir=OUTPUT_DIR,
)

if input("Accept calibration bundle? (y/n)").lower() == "y":
    DataConfig["calibration_bundle_dir"] = str(CAL_OUTPUT_DIR)
    DataConfig["calibration_frames_dir"] = os.path.relpath(args.output_dir, CURRENT_DIR)
    DataConfig.save()
    print("Accepted")
else:
    print("Rejected")
