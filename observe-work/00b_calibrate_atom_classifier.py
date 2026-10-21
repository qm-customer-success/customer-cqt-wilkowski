# %%
#! %load_ext autoreload
#! %autoreload 2
from pathlib import Path

from shared import DataConfig, calibrate_atom_classifier

MAX_IMAGES = 200
IMAGE_DIR = DataConfig["calibration_frames_dir"]
GRID_ROWS = DataConfig.get("grid_rows", None)
GRID_COLS = DataConfig.get("grid_cols", None)
TRAIN_FRAC = 0.7
RNG_SEED = 42
REFERENCE_FRAME_IDX = None
USE_CROPPED_REFERENCE = False
OUTPUT_DIR = Path(__file__).parent / "classical/data/calibration_bundle"

calibrate_atom_classifier(
    image_dir=IMAGE_DIR,
    grid_rows=GRID_ROWS,
    grid_cols=GRID_COLS,
    max_images=MAX_IMAGES,
    train_frac=TRAIN_FRAC,
    rng_seed=RNG_SEED,
    reference_frame_idx=REFERENCE_FRAME_IDX,
    use_cropped_reference=USE_CROPPED_REFERENCE,
    output_dir=OUTPUT_DIR,
)

DataConfig["calibration_bundle_dir"] = str(OUTPUT_DIR)
DataConfig.save()
