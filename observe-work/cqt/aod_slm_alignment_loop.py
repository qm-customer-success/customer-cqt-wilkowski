"""Closed-loop SLM <-> AOD alignment of every site: raster-scan the pickup, correct every AOD frequency, repeat.

Each round raster-scans the whole grid with aod_slm_transfer_test.py: along a row left to right, 5 tweezers
(COL_GROUPS) per scan, then down to the next row (SCAN_ROWS). Every site gets its own pickup map.
The AOD can only move whole columns (one X tone each) and whole rows (one Y tone each), so:
  X frequency of column c += best dx of the pickup map summed over all sites in column c,
  Y frequency of row r    += best dy of the pickup map summed over all sites in row r.
Summing over a column / row gives each fit ~11x the atoms of one site. Per-site best offsets are also
fitted (rough: few atoms per site) and plotted, to show sites the AOD cannot reach (SLM distortion).
Repeats around the corrected grid; a top beyond the scan edge is walked towards. Stops by itself when every
column and row is within TOLERANCE_KHZ (nothing written if it already was), or when the data can't be trusted.

    python cqt/aod_slm_alignment_loop.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import json
import shutil
import subprocess
import time
import warnings

import numpy as np
import yaml
from scipy.optimize import OptimizeWarning
from aod_slm_transfer_test import COLS, ROW, fit_peak
from configuration import DATA_CONFIG_PATH, Config

warnings.filterwarnings("ignore", category=OptimizeWarning)   # sparse per-site maps: the centre is all we use
ROOT = Path(__file__).resolve().parents[1]
ARTIQ_YAML = Path("/home/opxinterfacepc/Desktop/cqt-naa/experiments/tof_tweezer/tof_tweezer_sequence.yaml")
# Full raster (33 scans, ~4.4 h per round), every column corrected on its own:
# SCAN_ROWS = list(range(11))                                       # top to bottom, every row
# COL_GROUPS = [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9], [6, 7, 8, 9, 10]]   # left to right, 5 X tones per scan
# PER_COLUMN = True
# Current sites only (1 scan, ~8 min per round): corrects columns COLS and row ROW, every other frequency untouched.
SCAN_ROWS = [ROW]      # ROW and COLS (= the X tones) are set in aod_slm_transfer_test.py
COL_GROUPS = [COLS]
# One site per column (~50 atoms) fits to only +-60-100 kHz, so here the scanned columns share one correction
# from all their atoms pooled (~250 atoms, as precise as the row). True = a separate fit per column.
PER_COLUMN = False
MAX_ROUNDS = 4
# Aligned when every column and row is within this of the SLM (1 site ~ 670 kHz). At 100 shots per scan each
# column / row fit has ~15 kHz rms noise, so the worst of 22 fits is ~35 kHz even when aligned: lower it only
# together with more shots, or the loop keeps "correcting" noise.
TOLERANCE_KHZ = 40
MAX_STEP_KHZ = 300        # no frequency moves more than this in one round
MIN_ATOMS_PER_SCAN = 30   # fewer loaded atoms in one scan = MOT / loading problem: stop at once
MIN_ATOMS_PER_LINE = 30   # loaded atoms a column / row needs before it is corrected (1 site x 100 shots ~ 50)
MIN_CONTRAST = 0.3        # pickup max - min over the summed map; below this the map is flat (AOD amplitude wrong)


def check_artiq_yaml() -> None:
    """Refuse to start with ARTIQ settings that break the scan."""
    params = yaml.safe_load(ARTIQ_YAML.read_text())
    flat = {k: v for section in params.values() if isinstance(section, dict) for k, v in section.items()}
    if not flat.get("wait_for_opx"):
        sys.exit(f"Set wait_for_opx: true in {ARTIQ_YAML}: without it ARTIQ ignores the OPX go.")
    if len(flat.get("tof_list", [])) != 2:
        sys.exit(f"tof_list in {ARTIQ_YAML} must have 2 entries (image 1, image 2).")
    scans = len(SCAN_ROWS) * len(COL_GROUPS)
    print(f"{scans} scans per round x {flat.get('num_shots')} shots ~ "
          f"{scans * (flat.get('num_shots', 0) * 4.2 + 60) / 3600:.1f} h per round")


def run_scan(row, cols) -> Path:
    """One pickup scan of sites (row, cols) in a fresh process (OPX_CQT.py reads the grid at import)."""
    started = time.time()
    env = {**os.environ, "SLM_ALIGN_ROW": str(row), "SLM_ALIGN_COLS": ",".join(map(str, cols))}
    subprocess.run([sys.executable, "cqt/aod_slm_transfer_test.py"], cwd=ROOT, env=env, check=True)
    runs = [p for p in (ROOT / "data").glob("*/*_aod_slm_transfer_test") if p.stat().st_mtime > started]
    if not runs:
        raise RuntimeError("the scan finished but wrote no run folder")
    return max(runs, key=lambda p: p.stat().st_mtime)


def best_offset(loaded, picked, xs, ys):
    """Best (dx, dy) in kHz of one pickup map (counts per scan point), clipped to the scan; and if inside it."""
    with np.errstate(invalid="ignore", divide="ignore"):
        p = (picked / loaded).reshape(len(ys), len(xs))
    if not np.isfinite(p).any():
        return np.nan, np.nan, False
    x0, y0 = fit_peak(xs, ys, p)
    inside = xs.min() <= x0 <= xs.max() and ys.min() <= y0 <= ys.max()
    return float(np.clip(x0, xs.min(), xs.max())), float(np.clip(y0, ys.min(), ys.max())), inside


def plot_sites(site_dx, site_dy, path) -> None:
    """Per-site best dx, dy (kHz) as two 11 x 11 maps."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    for ax, data, name in zip(axes, (site_dx, site_dy), ("best dx (kHz)", "best dy (kHz)")):
        im = ax.imshow(data, cmap="RdBu_r", vmin=-200, vmax=200)
        ax.set_title(name, fontsize=10); ax.set_xlabel("column"); ax.set_ylabel("row")
        fig.colorbar(im, ax=ax, shrink=0.8)
    fig.suptitle("Per-site best AOD offset (rough: few atoms per site; 0 = aligned)", fontsize=10)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main() -> None:
    check_artiq_yaml()
    backup = None   # made only before the first change, so an already aligned AOD leaves no files behind
    for round_no in range(1, MAX_ROUNDS + 1):
        cfg = Config(DATA_CONFIG_PATH)
        n_rows, n_cols = len(cfg["tweezer_row_location"]), len(cfg["tweezer_column_location"])
        L = P = None   # loaded / picked counts [row, col, scan point]
        for row in SCAN_ROWS:
            for cols in COL_GROUPS:
                print(f"\n=== Round {round_no}/{MAX_ROUNDS}: row {row}, columns {cols} ===")
                run_dir = run_scan(row, cols)
                d = np.load(run_dir / "pickup.npz")
                scan = json.loads((run_dir / "scan.json").read_text())
                if d["loaded"].sum() < MIN_ATOMS_PER_SCAN:
                    print(f"STOP: only {d['loaded'].sum()} atoms loaded (need {MIN_ATOMS_PER_SCAN}): check the MOT / "
                          f"loading. Grid not changed this round. {run_dir}")
                    return
                if L is None:
                    L = np.zeros((n_rows, n_cols, len(d["offsets_hz"])), int)
                    P = np.zeros_like(L)
                for j, c in enumerate(d["cols"]):   # overlapping groups add up
                    L[row, c] += d["loaded"][:, j]
                    P[row, c] += d["picked"][:, j]

        xs, ys = np.array(scan["offsets_x_khz"], float), np.array(scan["offsets_y_khz"], float)
        with np.errstate(invalid="ignore", divide="ignore"):
            p_all = P.sum((0, 1)) / L.sum((0, 1))
        if np.nanmax(p_all) - np.nanmin(p_all) < MIN_CONTRAST:
            print(f"STOP: pickup map is flat (high everywhere: AOD far deeper than the SLM; low: too shallow). "
                  f"Adjust X_AMP / Y_AMP in aod_slm_transfer_test.py. Grid not changed.")
            return

        # One fit per column (all its rows summed) and per row (all its columns summed).
        col_fits = [best_offset(L[:, c].sum(0), P[:, c].sum(0), xs, ys) for c in range(n_cols)]
        row_fits = [best_offset(L[r].sum(0), P[r].sum(0), xs, ys) for r in range(n_rows)]
        scanned_cols = sorted({c for g in COL_GROUPS for c in g})   # unscanned lines are left alone silently
        if not PER_COLUMN:   # every scanned column gets the fit of all scanned columns together
            pooled = best_offset(L[:, scanned_cols].sum((0, 1)), P[:, scanned_cols].sum((0, 1)), xs, ys)
            col_fits = [pooled if c in scanned_cols else f for c, f in enumerate(col_fits)]
        col_err = np.array([f[0] if L[:, c].sum() >= MIN_ATOMS_PER_LINE else 0.0 for c, f in enumerate(col_fits)])
        row_err = np.array([f[1] if L[r].sum() >= MIN_ATOMS_PER_LINE else 0.0 for r, f in enumerate(row_fits)])
        col_err, row_err = np.nan_to_num(col_err), np.nan_to_num(row_err)
        inside = all(col_fits[c][2] for c in sorted({c for g in COL_GROUPS for c in g})) and \
                 all(row_fits[r][2] for r in SCAN_ROWS)   # unscanned lines have no data to judge
        print("\nColumn errors (kHz):", " ".join(f"{e:+.0f}" for e in col_err))
        print("Row errors    (kHz):", " ".join(f"{e:+.0f}" for e in row_err))
        thin = [f"col {c}" for c in scanned_cols if L[:, c].sum() < MIN_ATOMS_PER_LINE] + \
               [f"row {r}" for r in SCAN_ROWS if L[r].sum() < MIN_ATOMS_PER_LINE]
        if thin:   # an unmeasured line must not pass as aligned
            print(f"STOP: fewer than {MIN_ATOMS_PER_LINE} atoms on {', '.join(thin)}: raise num_shots. Grid not changed.")
            return

        site = np.array([[best_offset(L[r, c], P[r, c], xs, ys)[:2] for c in range(n_cols)] for r in range(n_rows)])
        out = ROOT / "data" / time.strftime("%Y%m%d") / f"{time.strftime('%H%M%S')}_slm_alignment_round{round_no}"
        out.mkdir(parents=True, exist_ok=True)
        np.savez(out / "site_counts.npz", loaded=L, picked=P, col_err=col_err, row_err=row_err, site_best=site)
        plot_sites(site[:, :, 0], site[:, :, 1], out / "site_offsets.png")
        print(f"Per-site maps -> {out / 'site_offsets.png'}")

        worst = max(np.abs(col_err).max(), np.abs(row_err).max())
        if inside and worst < TOLERANCE_KHZ:   # aligned: nothing is written, the grid stays exactly as it was
            print(f"ALIGNED: every column and row within {TOLERANCE_KHZ} kHz of the SLM after {round_no - 1} "
                  f"correction(s)." + (f" Original grid: {backup}" if backup else " Grid not changed."))
            return

        if backup is None:
            backup = DATA_CONFIG_PATH.with_name(
                f"{DATA_CONFIG_PATH.stem}_before_slm_alignment_{time.strftime('%Y%m%d_%H%M%S')}.json")
            shutil.copy2(DATA_CONFIG_PATH, backup)   # the original grid, to go back to by hand
            print(f"Original grid saved to {backup}")
        cfg = Config(DATA_CONFIG_PATH)   # re-read: the scans write this file too (frame size)
        cfg["tweezer_column_location"] = [int(f + e * 1e3) for f, e in
                                          zip(cfg["tweezer_column_location"], np.clip(col_err, -MAX_STEP_KHZ, MAX_STEP_KHZ))]
        cfg["tweezer_row_location"] = [int(f + e * 1e3) for f, e in
                                       zip(cfg["tweezer_row_location"], np.clip(row_err, -MAX_STEP_KHZ, MAX_STEP_KHZ))]
        cfg.save()
        print(f"Grid corrected in {DATA_CONFIG_PATH.name}; next round scans around it.")

    print(f"\nNot converged after {MAX_ROUNDS} rounds; last correction applied. Original grid: {backup}")


if __name__ == "__main__":
    main()
