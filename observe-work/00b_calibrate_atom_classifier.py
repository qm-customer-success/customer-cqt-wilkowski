# %%
#! %load_ext autoreload
#! %autoreload 2
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from shared import DataConfig, calibrate_atom_classifier, default_output_dir, plot_site_patches

MAX_IMAGES = 200
IMAGE_DIR = DataConfig["calibration_frames_dir"]
GRID_ROWS = DataConfig.get("grid_rows", None)
GRID_COLS = DataConfig.get("grid_cols", None)
TRAIN_FRAC = 0.7
RNG_SEED = 42
REFERENCE_FRAME_IDX = None
USE_CROPPED_REFERENCE = False
CAL_OUTPUT_DIR = Path("classical/data/calibration_bundle")  # committed classifier bundle
OUTPUT_DIR = default_output_dir(__file__)

bundle = calibrate_atom_classifier(
    image_dir=IMAGE_DIR,
    grid_rows=GRID_ROWS,
    grid_cols=GRID_COLS,
    max_images=MAX_IMAGES,
    train_frac=TRAIN_FRAC,
    rng_seed=RNG_SEED,
    reference_frame_idx=REFERENCE_FRAME_IDX,
    use_cropped_reference=USE_CROPPED_REFERENCE,
    cal_output_dir=CAL_OUTPUT_DIR,
    output_dir=OUTPUT_DIR,
)

DataConfig["calibration_bundle_dir"] = str(CAL_OUTPUT_DIR)
DataConfig.save()

# %%
# Debugging: reload this run's raw patches/labels (written under bundle.debug_output_dir,
# alongside average_frame.png/atom_grid_validation.png/gmm_site_fits.png) and look at one
# site's actual images — every "label: 1" panel should show a visible atom and every
# "label: 0" panel should be flat noise. If they don't line up, the labeling (or the patch
# extraction/lattice fit feeding it) needs another look before trusting the calibration.
patches = np.load(bundle.debug_output_dir / "patches.npy")
labels = np.load(bundle.debug_output_dir / "labels.npy")

row_idx, col_idx = 6, 7
site_idx = row_idx * GRID_COLS + col_idx
plot_site_patches(
    patches,
    labels,
    site_idx,
    title=f"site ({row_idx}, {col_idx}), atom labelled: {labels[site_idx, :].sum()}",
    # save_path=bundle.debug_output_dir / f"site_{row_idx}_{col_idx}_patches.png",
)

# %%
plt.hist(patches[site_idx, :, 0, :, :].mean(axis=(-1, -2)), bins=100)
plt.title(f"site ({row_idx}, {col_idx}): simple patch average")
plt.savefig(bundle.debug_output_dir / f"site_{row_idx}_{col_idx}_histogram.png", dpi=150)
plt.show()
