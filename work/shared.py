import json
from pathlib import Path

import matplotlib.pyplot as plt

CURRENT_DIR = Path(__file__).parent
DATA_CONFIG_PATH = CURRENT_DIR / "DATA_CONFIG.json"
TELEDYNE_CONFIG_PATH = CURRENT_DIR / "TELEDYNE_CONFIG.json"


class Config(dict):
    def __init__(self, config_path: Path):
        self.config_path = config_path
        self.load()

    def load(self) -> None:
        if self.config_path.exists():
            with open(self.config_path) as f:
                super().__init__(json.load(f))
        else:
            super().__init__()

    def save(self) -> None:
        with open(self.config_path, "w") as f:
            json.dump(self, f, indent=4, sort_keys=True)


TeledyneConfig = Config(TELEDYNE_CONFIG_PATH)
DataConfig = Config(DATA_CONFIG_PATH)


def calibrate_atom_classifier(
    image_dir,
    grid_rows=None,
    grid_cols=None,
    max_images=200,
    train_frac=0.7,
    rng_seed=42,
    reference_frame_idx=0,
    use_cropped_reference=False,
    output_dir=None,
):
    import numpy as np
    from quarc_observe.calibration.bundle import CalibrationBundle, ValidationMetrics
    from quarc_observe.calibration.classifiers import (
        calibrate_matched_filter,
        calibrate_threshold,
        evaluate_classifiers,
    )
    from quarc_observe.calibration.detection import (
        compute_lattice_vectors,
        find_atom_positions,
        select_grid,
    )
    from quarc_observe.calibration.labeling import label_atoms
    from quarc_observe.calibration.patches import crop_to_grid, extract_patches
    from quarc_observe.calibration.visualization import plot_atom_grid, plot_validation_summary

    if output_dir is None:
        output_dir = Path("~/observe/data/calibration_bundle").expanduser()
    else:
        output_dir = Path(output_dir).expanduser()

    img_path = Path(image_dir)
    files = sorted(img_path.glob("*.npy")) or sorted(img_path.glob("*.raw"))
    if not files:
        raise FileNotFoundError(f"No .npy or .raw files in {img_path}")
    print(f"Found {len(files)} image files in {img_path}")
    frames = []
    for f in files[:max_images]:
        if f.suffix == ".npy":
            frames.append(np.load(str(f)))
        else:
            frames.append(np.fromfile(str(f), dtype=np.uint16))
    data = np.stack(frames)[:, np.newaxis, :, :] if frames[0].ndim == 2 else np.stack(frames)
    print(f"  Loaded {data.shape[0]} frames, shape per frame: {data.shape[2:]}")
    data_avg = data.mean(axis=(0, 1))
    plot_frame(data_avg, title="Average frame")

    all_positions = find_atom_positions(data_avg)
    image_center = np.array([data_avg.shape[0] / 2, data_avg.shape[1] / 2])
    a_row, a_col = compute_lattice_vectors(all_positions, image_center, nn_min_dist=1.0, nn_max_dist=100.0)
    spacing = int(round(np.linalg.norm(a_row)))
    print(f"Detected {len(all_positions)} atoms")
    print(f"Lattice: a_row={a_row}, a_col={a_col}, spacing={spacing} px")

    atom_positions = all_positions
    # atom_positions = select_grid(
    #     all_positions, image_center, a_row, a_col,
    #     n_rows=grid_rows, n_cols=grid_cols, match_tolerance=10.0,
    # )

    row_min, row_max, col_min, col_max, local_positions = crop_to_grid(atom_positions)
    print(f"Crop: [{row_min}:{row_max}, {col_min}:{col_max}] = {row_max - row_min}x{col_max - col_min} px")

    patches = extract_patches(data, atom_positions, spacing)
    print(f"Patches: {patches.shape} ({patches.nbytes / 1e6:.1f} MB)")

    labels, _seg_thr = label_atoms(patches)
    print(f"Auto-labelled from histogram: {labels.shape}, bright fraction: {labels.mean():.3f}")

    rng = np.random.default_rng(rng_seed)
    n_images = patches.shape[1]
    n_train = int(train_frac * n_images)
    img_idx = rng.permutation(n_images)
    train_idx, test_idx = img_idx[:n_train], img_idx[n_train:]
    print(f"Train/test split: {n_train}/{n_images - n_train}")

    thresh_values = calibrate_threshold(patches, train_idx)
    mf_envelopes, mf_thresholds = calibrate_matched_filter(patches, labels, train_idx)

    metrics = evaluate_classifiers(
        patches,
        labels,
        test_idx,
        thresh_values=thresh_values,
        mf_envelopes=mf_envelopes,
        mf_thresholds=mf_thresholds,
    )
    for name, acc in metrics.items():
        print(f"  {name}: {acc:.4f}")

    if not (0 <= reference_frame_idx < n_images):
        raise ValueError(f"reference_frame_idx={reference_frame_idx} out of range for n_images={n_images}")

    ref_frame = data[reference_frame_idx, 0].astype(np.float64)

    if use_cropped_reference:
        ref_uint16 = np.clip(ref_frame[row_min:row_max, col_min:col_max], 0, 65535).astype(np.uint16)
        bundle_positions = local_positions.astype(np.float64)
    else:
        ref_uint16 = np.clip(ref_frame, 0, 65535).astype(np.uint16)
        bundle_positions = atom_positions.astype(np.float64)

    print(
        f"Reference: frame {reference_frame_idx}, "
        f"{'cropped' if use_cropped_reference else 'full'} "
        f"{ref_uint16.shape[1]}x{ref_uint16.shape[0]}"
    )

    if grid_rows and grid_cols:
        grid = [grid_rows, grid_cols]
    else:
        grid = [-1.0, -1.0]
    bundle = CalibrationBundle(
        atom_positions=bundle_positions,
        reference_image=ref_uint16,
        patch_size=spacing,
        mf_envelopes=mf_envelopes,
        mf_thresholds=mf_thresholds,
        thresholds=thresh_values,
        labels=labels.ravel(),
        lattice_vectors={
            "a_row": [round(float(x), 4) for x in a_row],
            "a_col": [round(float(x), 4) for x in a_col],
            "grid": grid,
        },
        validation=ValidationMetrics(
            matched_filter_accuracy=metrics.get("matched_filter_accuracy"),
            threshold_accuracy=metrics.get("threshold_accuracy"),
            n_train=n_train,
            n_test=n_images - n_train,
        ),
        description=(f"Static calibration" + ("" if use_cropped_reference else " (full frame)")),
        source_type="static",
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    plot_atom_grid(bundle, ax=axes[0])
    plot_validation_summary(metrics, ax=axes[1])
    plt.tight_layout()
    plt.show()
    print(bundle)

    saved = bundle.save(output_dir)
    print(f"Bundle saved to {saved}")
    print(f"Files: {[f.name for f in saved.iterdir()]}")

    loaded = CalibrationBundle.load(saved)
    print(f"\nLoaded back: {loaded}")
    assert loaded.n_atoms == bundle.n_atoms
    assert loaded.has_matched_filter == bundle.has_matched_filter
    print("Roundtrip OK")

    return bundle


def plot_frame(frame, save_path=None, title=None):
    plt.figure(figsize=(6, 6))
    plt.imshow(frame, cmap="gray", origin="upper")
    plt.colorbar(label="Camera counts", shrink=0.8)
    plt.xlabel("x [pixel]")
    plt.ylabel("y [pixel]")
    if title is not None:
        plt.title(title)
    plt.tight_layout()
    if save_path is not None:
        plt.savefig(save_path)
        plt.close()
    else:
        plt.show()


def default_output_dir(file) -> Path:
    return CURRENT_DIR.parent / "data" / Path(file).stem


def parse_capture_args(description, output_dir):
    import argparse

    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("camera", choices=("mock", "teledyne"), nargs="?", default="mock")
    parser.add_argument("--target", default="local")
    parser.add_argument("--output_dir", type=Path, default=output_dir)
    parser.add_argument("--frames", type=int, default=1, help="number of frames to capture")
    parser.add_argument("--interval", type=float, default=0.2, help="seconds between frames")
    return parser.parse_args()


def camera_config(name: str):
    import random
    import tempfile

    import numpy as np
    from quarc_observe import MockCameraConfig
    from quarc_observe import TeledyneConfig as TeledyneCameraConfig
    from quarc_observe.calibration import DEPLOY_REFERENCE_IMAGE

    if name == "teledyne":
        return TeledyneCameraConfig(**TeledyneConfig)
    try:
        frame_path = Path(DataConfig["calibration_frames_dir"])
        frame_files = list(frame_path.glob("*.npy"))
        frame_file = random.choice(frame_files)
        frame = np.load(frame_file)
        tmp_file = tempfile.NamedTemporaryFile(delete=False)
        frame.astype(np.uint16).tofile(tmp_file.name)
        return MockCameraConfig(
            width=frame.shape[1],
            height=frame.shape[0],
            image_path=tmp_file.name,
        )
    except Exception as e:
        print(f"Error picking random frame: {e}")
        return MockCameraConfig(
            width=88,
            height=87,
            image_path=DEPLOY_REFERENCE_IMAGE,
        )


def frame_as_array(client, camera_index: int = 0):
    """Last captured frame as ``(height, width)`` — shm mmap locally, ``pixels()`` otherwise."""
    from quarc_observe import last_frame

    return last_frame(client, camera_index)


def latest_observe_log(root: Path) -> Path | None:
    logs = list((root / ".quarc" / "build" / ".qmctl" / "logs").glob("*/Observe.log"))
    if not logs:
        return None
    return max(logs, key=lambda path: path.stat().st_mtime)


def print_frame_timing(frames: list[dict]):
    for frame_timing in frames:
        print(
            f"  frame {frame_timing['iteration']}: grab={frame_timing['grab']}µs "
            f"save={frame_timing['save']}µs classify={frame_timing['classify']}µs "
            f"plan={frame_timing['plan']}µs total={frame_timing['total']}µs "
            f"actions={frame_timing['actions']}"
        )


def capture_frames(camera, target, output_dir, n_frames=1, interval=0.2, root=None, classifier_config=None):
    import time

    import numpy as np
    import quarc
    from quarc_observe import MockClassifierConfig, NoOpPlannerConfig, Observe, ObserveModuleConfig
    from quarc_observe.latency import parse_observe_log

    if root is None:
        root = CURRENT_DIR
    if classifier_config is None:
        classifier_config = MockClassifierConfig()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    quarc.build(root)
    observe = quarc.module(
        Observe,
        target=target,
        transport=quarc.Transport.GRPC,
        config=ObserveModuleConfig(
            camera_config=camera_config(camera),
            classifier_config=classifier_config,
            planner_config=NoOpPlannerConfig(),
            enable_latency_tracking=True,
        ),
    )
    with quarc.run(observe, root=root) as client:
        for i in range(n_frames):
            client.arm()
            client.start_readout().result()
            frame = frame_as_array(client)
            np.save(output_dir / f"frame_{i:04d}.npy", frame)
            path = output_dir / f"observe_capture_{i:04d}.png"
            plot_frame(frame, save_path=path, title=f"{camera} capture")
            print(f"Saved frame {i + 1:04d} of {n_frames} to {path}")
            if i != 0:
                time.sleep(interval)

    log_path = latest_observe_log(root)
    if log_path is not None:
        print_frame_timing(parse_observe_log(log_path.read_text()))
    return output_dir
