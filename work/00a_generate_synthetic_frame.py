# %%
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from shared import DataConfig, plot_frame


def generate_atom_frame(
    m,
    n,
    filling_ratio=0.6,
    angle_deg=5,
    image_size=(256, 256),
    spacing=20,
    sigma=2.0,
    noise_std=0.1,
    max_intensity=24,
    warp=None,
    pos_shift_std=0.5,
    rng=None,
):
    if rng is None:
        rng = np.random.default_rng()

    H, W = image_size

    # Ideal lattice coordinates, centered at (0, 0)
    x = (np.arange(n) - (n - 1) / 2) * spacing
    y = (np.arange(m) - (m - 1) / 2) * spacing
    xx, yy = np.meshgrid(x, y)

    coords = np.column_stack([xx.ravel(), yy.ravel()])

    # Global lattice rotation
    theta = np.deg2rad(angle_deg)
    R = np.array(
        [
            [np.cos(theta), -np.sin(theta)],
            [np.sin(theta), np.cos(theta)],
        ]
    )
    coords = coords @ R.T

    # Optional global optical/geometric aberration
    if warp is not None:
        coords = warp(coords)

    # Independent atom-position jitter [pixels]
    coords += rng.normal(
        loc=0.0,
        scale=pos_shift_std,
        size=coords.shape,
    )

    # Shift lattice to camera center
    coords[:, 0] += W / 2
    coords[:, 1] += H / 2

    # Random atom occupation
    occupied = rng.random(m * n) < filling_ratio

    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    image = np.zeros((H, W), dtype=float)

    for (x0, y0), is_occupied in zip(coords, occupied):
        if not is_occupied:
            continue

        amplitude = rng.uniform(0.7, 1.0)

        image += amplitude * np.exp(-((X - x0) ** 2 + (Y - y0) ** 2) / (2 * sigma**2))

    # Background + readout noise
    image += 0.05
    image += rng.normal(0, noise_std, image.shape)

    image = np.clip(image, 0, None)

    # Scale camera output to [0, max_intensity]
    image /= image.max()
    image *= max_intensity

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


M = 8
N = 10
RADIAL_DISTORTION_K = 0  # not supported by the current classifier
FRAMES = 50
IMAGE_H = 256
IMAGE_W = 256

# test frame
frame, occupancy, coords = generate_atom_frame(
    m=M,
    n=N,
    image_size=(IMAGE_H, IMAGE_W),
    warp=lambda xy: radial_warp(xy, k=RADIAL_DISTORTION_K),
)
plot_frame(frame)

# %%
DATA_DIR = Path(f"~/observe/data/synthetic_{M}x{N}_k{RADIAL_DISTORTION_K:.2e}").expanduser()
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
            m=M,
            n=N,
            warp=lambda xy: radial_warp(xy, k=RADIAL_DISTORTION_K),
        )
        np.save(DATA_DIR / f"frame_{i:03d}.npy", frame)
        np.save(DATA_DIR / f"labels/occupancy_{i:03d}.npy", occupancy)
        np.save(DATA_DIR / f"labels/coords_{i:03d}.npy", coords)
        plot_frame(frame, save_path=DATA_DIR / f"frame_{i:03d}.png")
        print(f"Generating frame {i + 1:03d} of {FRAMES}")

DataConfig["calibration_frames_dir"] = str(DATA_DIR)
DataConfig["grid_rows"] = M
DataConfig["grid_cols"] = N
DataConfig.save()
# %%
