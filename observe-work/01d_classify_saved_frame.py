# %%
"""Classify an already-saved frame (.npy/.raw/.tif/.tiff/.prd) against the current
calibration bundle. No camera, no OPX -- just load_frame + classify_frames + plot_frames
on a file already on disk.

Usage:
    uv run 01d_classify_saved_frame.py /path/to/frame.tiff
"""
from __future__ import annotations

import argparse
from pathlib import Path

from shared import DataConfig, classify_frames, default_output_dir, load_frame, plot_frames

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("frame_path", type=Path, help="path to a saved frame file")
parser.add_argument("--output_dir", type=Path, default=default_output_dir(__file__))
args = parser.parse_args()

frame = load_frame(args.frame_path)
occupancies = classify_frames(frame, DataConfig["calibration_bundle_dir"])
plot_frames(
    frame,
    output_dir=args.output_dir,
    occupancies=occupancies,
    classifier_dir=DataConfig["calibration_bundle_dir"],
)
