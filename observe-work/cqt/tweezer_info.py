"""Readable per-tweezer summary of a calibration bundle, in CQT's camera orientation."""

from pathlib import Path

import numpy as np


def save_tweezer_info_txt(bundle_dir):
    """Write tweezer_info.txt into a calibration bundle: one line per tweezer site with its camera position,
    its AOD (row, col), the two classifier thresholds and how often it was bright in the calibration frames.
    Only adds this text file; the bundle's own files are not touched. Square grid assumed for the AOD columns.
    """
    from quarc_observe.calibration.bundle import CalibrationBundle

    bundle_dir = Path(bundle_dir)
    bundle = CalibrationBundle.load(bundle_dir)
    n_sites = bundle.n_atoms
    n_rows, n_cols = (int(v) for v in bundle.lattice_vectors["grid"])
    y_px, x_px = np.asarray(bundle.atom_positions, dtype=float).T   # positions are stored as (y, x) pixels
    bright_fraction = np.asarray(bundle.labels).reshape(n_sites, -1).mean(axis=1)
    acc = bundle.validation
    lines = [
        f"# Tweezer sites of {bundle_dir.name}: {n_rows} x {n_cols} grid, patch {bundle.patch_size} px",
        f"# Bundle accuracy (all sites): matched filter {acc.matched_filter_accuracy:.4f}, "
        f"threshold {acc.threshold_accuracy:.4f}",
        "# site = classifier index (row-major camera grid). AOD tweezer (aod_row, aod_col) sits at camera "
        "(cam_row, cam_col) = (aod_col, n-1-aod_row).",
        "# threshold: raw camera counts (mean over the patch, NOT normalised); occupied if the patch mean is ABOVE it.",
        "# mf_threshold: matched-filter score (arbitrary units, NOT normalised); occupied if the score is BELOW it.",
        "# bright_fraction: 0-1, share of the calibration frames this site was labelled occupied.",
        "# Load with np.loadtxt(path): every line starting with # is skipped.",
        f"#{'site':>4}{'cam_row':>9}{'cam_col':>9}{'aod_row':>9}{'aod_col':>9}{'x_px':>9}{'y_px':>9}"
        f"{'threshold':>11}{'mf_threshold':>14}{'bright_fraction':>17}",
    ]
    for site in range(n_sites):
        cam_row, cam_col = divmod(site, n_cols)
        aod_row, aod_col = n_cols - 1 - cam_col, cam_row   # classifier (c, n-1-r) <- AOD (r, c)
        lines.append(f"{site:>5}{cam_row:>9}{cam_col:>9}{aod_row:>9}{aod_col:>9}{x_px[site]:>9.2f}{y_px[site]:>9.2f}"
                     f"{bundle.thresholds[site]:>11.3f}{bundle.mf_thresholds[site]:>14.3f}{bright_fraction[site]:>17.3f}")
    out_file = bundle_dir / "tweezer_info.txt"
    out_file.write_text("\n".join(lines) + "\n")
    print(f"Per-tweezer info saved to {out_file}")
    return out_file
