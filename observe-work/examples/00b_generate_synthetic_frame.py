# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import shutil

import matplotlib.pyplot as plt
import numpy as np

from shared import CURRENT_DIR, DataConfig, plot_frame


def generate_atom_frame(
    m,
    n,
    filling_ratio=0.6,
    angle_deg=5,
    image_size=(256, 256),
    spacing=20,
    sigma=2.0,
    atom_photons_mean=100.0,
    atom_photons_std=10.0,
    background_photons=0.1,
    read_noise_std=0.2,
    camera_gain=1.0,
    max_intensity=65535,
    warp=None,
    pos_shift_std=0.5,
    rng=None,
):
    """
    Generate a simulated fluorescence image of atoms on a lattice.

    Occupied sites produce fluorescence photons distributed according to
    a Gaussian PSF. Photon shot noise is Poisson distributed, followed by
    Gaussian camera readout noise.

    Empty and occupied sites therefore produce two different distributions
    in site-integrated fluorescence counts.
    """

    if rng is None:
        rng = np.random.default_rng()

    H, W = image_size

    # ------------------------------------------------------------------
    # Ideal lattice
    # ------------------------------------------------------------------

    x = (np.arange(n) - (n - 1) / 2) * spacing
    y = (np.arange(m) - (m - 1) / 2) * spacing
    xx, yy = np.meshgrid(x, y)

    coords = np.column_stack([xx.ravel(), yy.ravel()])

    # Global rotation
    theta = np.deg2rad(angle_deg)
    R = np.array(
        [
            [np.cos(theta), -np.sin(theta)],
            [np.sin(theta), np.cos(theta)],
        ]
    )
    coords = coords @ R.T

    # Optical/geometric distortion
    if warp is not None:
        coords = warp(coords)

    # Atom-position jitter
    coords += rng.normal(
        loc=0.0,
        scale=pos_shift_std,
        size=coords.shape,
    )

    # Shift to camera coordinates
    coords[:, 0] += W / 2
    coords[:, 1] += H / 2

    # ------------------------------------------------------------------
    # Occupancy
    # ------------------------------------------------------------------

    occupied = rng.random(m * n) < filling_ratio

    # ------------------------------------------------------------------
    # Expected photon image
    # ------------------------------------------------------------------

    X, Y = np.meshgrid(np.arange(W), np.arange(H))

    # Background photon expectation per pixel
    expected_photons = np.full(
        (H, W),
        background_photons,
        dtype=float,
    )

    atom_photons = np.zeros(m * n)

    for i, ((x0, y0), is_occupied) in enumerate(zip(coords, occupied)):
        if not is_occupied:
            continue

        # Total fluorescence emitted into the detected image.
        #
        # A Gaussian distribution is reasonable when atom-to-atom
        # fluorescence varies slowly around a mean.
        photons = rng.normal(
            atom_photons_mean,
            atom_photons_std,
        )

        photons = max(0.0, photons)
        atom_photons[i] = photons

        # Gaussian PSF
        psf = np.exp(-((X - x0) ** 2 + (Y - y0) ** 2) / (2 * sigma**2))

        # Normalize so `photons` is the total expected photon count
        psf /= psf.sum()

        expected_photons += photons * psf

    # ------------------------------------------------------------------
    # Photon shot noise
    #
    # N_pixel ~ Poisson(lambda_pixel)
    # ------------------------------------------------------------------

    detected_photons = rng.poisson(expected_photons)

    # ------------------------------------------------------------------
    # Camera conversion + readout noise
    # ------------------------------------------------------------------

    image = camera_gain * detected_photons.astype(float)

    image += rng.normal(
        loc=0.0,
        scale=read_noise_std,
        size=image.shape,
    )

    image = np.clip(
        image,
        0,
        max_intensity,
    )

    return (
        np.round(image).astype(np.uint16),
        occupied.reshape(m, n),
        coords.reshape(m, n, 2),
    )


def radial_warp(coords, k=2e-5):
    """
    Radial distortion:
        r -> r * (1 + k r^2)
    """
    x = coords[:, 0]
    y = coords[:, 1]

    r2 = x**2 + y**2
    scale = 1 + k * r2

    return np.column_stack(
        [
            x * scale,
            y * scale,
        ]
    )


GRID_ROWS = DataConfig["grid_rows"]
GRID_COLS = DataConfig["grid_cols"]
RADIAL_DISTORTION_K = 0  # not supported by the current classifier
FRAMES = 100
IMAGE_H = 256
IMAGE_W = 256
SPACING = 10
SIGMA = 1.2

# test frame
frame, occupancy, coords = generate_atom_frame(
    m=GRID_ROWS,
    n=GRID_COLS,
    image_size=(IMAGE_H, IMAGE_W),
    spacing=SPACING,
    sigma=SIGMA,
    warp=lambda xy: radial_warp(xy, k=RADIAL_DISTORTION_K),
)
plot_frame(frame)

# %%
FRAMES_DIR = Path("calibration_bundle") / f"synthetic_{GRID_ROWS}x{GRID_COLS}_k{RADIAL_DISTORTION_K:.2e}"
DATA_DIR = CURRENT_DIR / FRAMES_DIR
GENERATE_NEW_DATA = True
if DATA_DIR.exists():
    GENERATE_NEW_DATA = input(f"Replace existing data in {DATA_DIR}? (y/n)").lower() == "y"
    if GENERATE_NEW_DATA:
        # delete all files in the directory
        shutil.rmtree(DATA_DIR)

if GENERATE_NEW_DATA:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "labels").mkdir(parents=True, exist_ok=True)

    for i in range(FRAMES):
        frame, occupancy, coords = generate_atom_frame(
            m=GRID_ROWS,
            n=GRID_COLS,
            image_size=(IMAGE_H, IMAGE_W),
            spacing=SPACING,
            sigma=SIGMA,
            warp=lambda xy: radial_warp(xy, k=RADIAL_DISTORTION_K),
        )
        frame.astype(np.uint16).ravel().tofile(DATA_DIR / f"frame_{i:03d}.raw")
        np.save(DATA_DIR / f"labels/occupancy_{i:03d}.npy", occupancy)
        np.save(DATA_DIR / f"labels/coords_{i:03d}.npy", coords)
        plot_frame(frame, save_path=DATA_DIR / f"frame_{i:03d}.png")
        print(f"Generating frame {i + 1:03d} of {FRAMES}")

DataConfig["calibration_frames_dir"] = str(FRAMES_DIR)
DataConfig["grid_rows"] = GRID_ROWS
DataConfig["grid_cols"] = GRID_COLS
DataConfig["frame_height"] = IMAGE_H
DataConfig["frame_width"] = IMAGE_W
DataConfig.save()
# %%
