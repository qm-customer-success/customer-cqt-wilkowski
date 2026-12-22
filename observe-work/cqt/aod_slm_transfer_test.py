"""SLM -> AOD pickup calibration: find the AOD frequencies that best overlap the SLM traps.

Runs AodSlmTransferExperiment on the OPX with the cqt-naa tof_tweezer ARTIQ sequence (2 pulses back per
shot, tof_list with 2 entries). Each shot: image 1 = SLM occupancy, then the AOD ramps up on SLM row ROW
at (site frequency + dx, + dy), drags its atoms half a row away, image 2. Pickup probability vs (dx, dy)
peaks at the best overlap; the script fits that peak per tweezer and prints corrected frequencies.
All AOD settings (amplitudes, ROW, COLS = the X tones, offset grid, move time) are in
cqt/impl/aod_slm_transfer_experiment.py.

    python cqt/aod_slm_transfer_test.py                     # run on hardware, then analyse
    python cqt/aod_slm_transfer_test.py --analyse <run_dir>   # re-analyse a saved run, no hardware
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import importlib
import json

# # AOD tone amplitudes for this scan (V per tone; trap depth ~ (X x Y)^2). Handed to cqt/configuration/OPX_CQT.py
# # through environment variables, so they must be set before `shared` / `configuration` is imported below.
# # Only this scan (and aod_slm_alignment_loop.py, which runs it) uses them; the AOD move test and the TOF sort
# # keep X/Y_TONE_AMPLITUDE from cqt/configuration/OPX_CQT.py.
# X_AMP = 0.07   # each of the 5 X tones; they share one amplifier (peak ~2.9 x X_AMP with Newman phases)
# Y_AMP = 0.1    # the single Y tone
# os.environ["AOD_X_TONE_AMPLITUDE"] = str(X_AMP)
# os.environ["AOD_Y_TONE_AMPLITUDE"] = str(Y_AMP)
# # Sites the AOD picks up from: one X tone per column in COLS (number of X tones = len(COLS), at most
# # X_TWEEZERS = 7 in OPX_CQT.py) and one Y tone on ROW. More tones = higher summed peak on the X amplifier,
# # so lower X_AMP when adding tones. aod_slm_alignment_loop.py scans these same sites.
# ROW = 5
# COLS = [1, 2, 3, 4, 5]
# os.environ.setdefault("SLM_ALIGN_ROW", str(ROW))   # setdefault: a full raster in the loop passes its own
# os.environ.setdefault("SLM_ALIGN_COLS", ",".join(map(str, COLS)))
# All AOD settings live in cqt/impl/aod_slm_transfer_experiment.py. X_AMP / Y_AMP are read from it as text and
# handed to cqt/configuration/OPX_CQT.py through environment variables, before `shared` / `configuration` loads
# below (importing that file here would load the config first). ROW / COLS are re-exported for the loop.
import ast
_EXPERIMENT_FILE = Path(__file__).resolve().parent / "impl" / "aod_slm_transfer_experiment.py"
_settings = {node.targets[0].id: ast.literal_eval(node.value)
             for node in ast.parse(_EXPERIMENT_FILE.read_text()).body
             if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
             and node.targets[0].id in ("X_AMP", "Y_AMP", "ROW", "COLS", "ROUND_TRIP", "ROW_LINE",
                                        "COL_LINE_COLS", "COL_LINE_X_AMP", "COL_LINE_Y_AMP")}
X_AMP, Y_AMP, ROW, COLS = _settings["X_AMP"], _settings["Y_AMP"], _settings["ROW"], _settings["COLS"]
if not _settings["ROW_LINE"]:   # several X tones at once: their own columns and amplitudes
    COLS, X_AMP, Y_AMP = _settings["COL_LINE_COLS"], _settings["COL_LINE_X_AMP"], _settings["COL_LINE_Y_AMP"]
    assert len(COLS) * X_AMP <= 0.49, f"{len(COLS)} X tones x {X_AMP} V exceeds 0.49 V on the shared X port"
os.environ["AOD_X_TONE_AMPLITUDE"] = str(X_AMP)
os.environ["AOD_Y_TONE_AMPLITUDE"] = str(Y_AMP)
# Enough X tone channels on the OPX for COLS (cqt/configuration/OPX_CQT.py defaults to 7; only this run gets more).
os.environ["AOD_X_TWEEZERS"] = str(max(7, len(COLS)))

import numpy as np
from shared import CURRENT_DIR, DataConfig

CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
# FRAMES_PER_SHOT = 2
FRAMES_PER_SHOT = 3 if _settings.get("ROUND_TRIP") else 2   # round trip adds image 3 (atom back in the SLM)
SPOT_SIGMAS = 7      # an atom = a pixel this many noise sigmas above background, as in aod_move_test.py
SPOT_RADIUS_PX = 3   # search radius around an expected position: sites are ~13 px apart, AOD spots drift ~2 px


# Copied from final_tof_sequence.py: runs the cqt-naa ARTIQ runner in-process, blocks until done.
def _start_artiq_sequence(runner_path) -> None:
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))
    runner_module = importlib.import_module(runner_path.stem)
    runner_module.run()


def find_spots(frame):
    """True at the centre pixel of every atom spot, as count_atoms() in aod_move_test.py."""
    from scipy.ndimage import gaussian_filter, maximum_filter

    img = gaussian_filter(np.asarray(frame, float), 1.2)
    img -= np.median(img)
    noise = 1.4826 * np.median(np.abs(img))   # robust noise sigma of the (mostly empty) frame
    return (img == maximum_filter(img, 7)) & (img > SPOT_SIGMAS * noise)


def atom_at(spots, yx) -> bool:
    """True if a spot centre lies within SPOT_RADIUS_PX of camera position yx = (y, x).

    Uses spot centres, not brightness: the tail of an atom on a neighbouring site (~7 px away) is
    bright enough to fake an atom in the window.
    """
    y, x = np.round(yx).astype(int)
    r = SPOT_RADIUS_PX
    return bool(spots[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1].any())


def fit_peak(xs, ys, p, counts=None):
    """Centre (kHz) of a 2D Gaussian fitted to probability p[y, x]; the best scan point if the fit fails.

    counts[y, x] = atoms behind each p (optional): then a map whose spread is no bigger than counting
    noise counts as flat (no peak), and the fallback best point is weighted by those atoms.
    """
    from scipy.optimize import curve_fit

    X, Y = np.meshgrid(xs, ys)
    ok = np.isfinite(p)
    if not np.nanmax(p) > 0:   # never picked up: there is no peak (argmax would just return the first corner)
        return float("nan"), float("nan")
    if np.nanmax(p) - np.nanmin(p) < 0.15:   # flat (e.g. 100 % everywhere): no peak either, same first-corner trap
        return float("nan"), float("nan")
    if counts is not None:   # binomial chi^2 of the cells around the mean: within ~2 sigma of noise = flat
        big = ok & (np.asarray(counts, float) >= 3)   # 1-2 atom cells: chi^2 is meaningless (one miss = "peak")
        n_ok = np.asarray(counts, float)[big]
        mean = (p[big] * n_ok).sum() / n_ok.sum() if n_ok.sum() else float("nan")
        if not 0 < mean < 1:
            return float("nan"), float("nan")
        chi2 = (n_ok * (p[big] - mean) ** 2).sum() / (mean * (1 - mean))
        dof = big.sum() - 1
        if dof < 1 or chi2 < dof + 2 * np.sqrt(2 * dof):
            return float("nan"), float("nan")
    weight = p if counts is None else np.where(ok, p * np.sqrt(np.asarray(counts, float)), np.nan)
    iy, ix = np.unravel_index(np.nanargmax(weight), p.shape)

    def gauss(xy, a, x0, y0, s, b):
        return a * np.exp(-((xy[0] - x0) ** 2 + (xy[1] - y0) ** 2) / (2 * s ** 2)) + b

    try:
        popt, _ = curve_fit(gauss, (X[ok], Y[ok]), p[ok], p0=[np.nanmax(p), xs[ix], ys[iy], 150, 0], maxfev=5000)
        span_x, span_y = np.ptp(xs) or 1.0, np.ptp(ys) or 1.0
        if abs(popt[1] - xs.mean()) > span_x or abs(popt[2] - ys.mean()) > span_y:   # wandered off: noise
            return float(xs[ix]), float(ys[iy])
        return float(popt[1]), float(popt[2])
    except (RuntimeError, TypeError):   # too few points or no peak: fall back to the best point
        return float(xs[ix]), float(ys[iy])


def at_scan_edge(x0, y0, xs, ys) -> bool:
    """True if the best offset sits on (or beyond) the edge of a scanned axis. An axis with one value is not
    scanned, so it never counts as an edge."""
    def edge(v, axis):
        return len(axis) > 1 and (v <= axis.min() or v >= axis.max())
    return edge(x0, xs) or edge(y0, ys)


def plot_maps(p_all, p, cols, xs, ys, centres, label, title, path) -> None:
    """One map per tweezer (p[dy, dx, tweezer]) plus all tweezers together; red + at each centre."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(cols) + 1, figsize=(3 * (len(cols) + 1), 3.3), sharey=True,
                             layout="constrained")
    extent = [xs[0] - (xs[1] - xs[0]) / 2, xs[-1] + (xs[1] - xs[0]) / 2,
              ys[0] - (ys[1] - ys[0]) / 2, ys[-1] + (ys[1] - ys[0]) / 2] if len(xs) > 1 and len(ys) > 1 else None
    for ax, data, name, c in zip(axes, [p_all] + [p[:, :, j] for j in range(len(cols))],
                                 ["all tweezers"] + [f"col {c}" for c in cols], [None] + centres):
        im = ax.imshow(data, origin="lower", extent=extent, cmap="Blues", vmin=0, vmax=1, aspect="auto")
        if c is not None and np.isfinite(c[0]):
            ax.plot(*c, "+", color="#d62728", ms=12, mew=2)
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("dx (kHz)")
    axes[0].set_ylabel("dy (kHz)")
    fig.colorbar(im, ax=axes, label=label, shrink=0.8)
    fig.suptitle(title, fontsize=10)
    fig.savefig(path, dpi=120)
    plt.close(fig)


def analyse_pickup(frames, scan, out_dir) -> None:
    """Pickup probability per scan point and tweezer, fitted overlap centres, pickup.png + pickup.npz."""
    import matplotlib.pyplot as plt
    from quarc_observe.calibration import CalibrationBundle

    row, cols = scan["row"], scan["cols"]
    xs, ys = np.array(scan["offsets_x_khz"], float), np.array(scan["offsets_y_khz"], float)
    offsets = np.array(scan["offsets_hz"], float)   # (dx, dy) of scan point k, Hz
    col_hz = np.array(DataConfig["tweezer_column_location"], float)
    row_hz = np.array(DataConfig["tweezer_row_location"], float)
    n = len(row_hz)
    sites = np.asarray(CalibrationBundle.load(CURRENT_DIR / DataConfig["calibration_bundle_dir"]).atom_positions,
                       float)
    grid = sites.reshape(n, n, 2)   # grid[c, n-1-r] = camera (y, x) of site (row r, col c); see aod_move_test.py
    px_per_hz_col = np.diff(grid, axis=0).mean((0, 1)) / np.diff(col_hz).mean()    # (y, x) px per Hz of X tone
    px_per_hz_row = -np.diff(grid, axis=1).mean((0, 1)) / np.diff(row_hz).mean()   # (y, x) px per Hz of Y tone
    shift = scan.get("shift_rows", 1)   # -1 on the last row: parks towards the row above
    half_row = int((row_hz[row + shift] - row_hz[row]) / 2)   # same parking spot as the experiment
    row_line = scan.get("row_line", False)   # row line: the X tone parks half a column away, the Y tones stay
    c0 = cols[0]
    half_col = int((col_hz[c0 + 1 if c0 + 1 < len(col_hz) else c0 - 1] - col_hz[c0]) / 2)
    if scan.get("park_khz") is not None:   # the experiment parked a fixed distance instead of half a site
        half_row = half_col = int(scan["park_khz"] * 1e3)
    park_px = float(np.linalg.norm(half_col * px_per_hz_col if row_line else half_row * px_per_hz_row))
    # Parked within a spot radius or so of the site: image 2 cannot show the move, so it can't tell picked from not.
    park_unseen = park_px < 2 * SPOT_RADIUS_PX
    if park_unseen:
        print(f"Park move {park_px:.1f} px (< {2 * SPOT_RADIUS_PX} px): image 2 can't show it. "
              + ("Scoring round-trip survival (loaded -> back on its site in image 3)." if scan.get("frames_per_shot", 2) == 3
                 else "WARNING: pickup-only run, so 'picked up' is meaningless here; use ROUND_TRIP = True."))

    frames_per_shot = scan.get("frames_per_shot", 2)   # 3 = round trip: image 3 shows if the atom is back in the SLM
    loaded = np.zeros((len(offsets), len(cols)), int)
    picked = np.zeros((len(offsets), len(cols)), int)
    returned = np.zeros((len(offsets), len(cols)), int)   # picked up AND back on its SLM site in image 3
    for s in range(len(frames) // frames_per_shot):
        k = s % len(offsets)   # the OPX steps one scan point per shot
        dx, dy = offsets[k]
        first = frames_per_shot * s
        spots1, spots2 = find_spots(frames[first]), find_spots(frames[first + 1])
        spots3 = find_spots(frames[first + 2]) if frames_per_shot == 3 else None
        for j, c in enumerate(cols):
            site = grid[c, n - 1 - row]
            if atom_at(spots1, site):
                loaded[k, j] += 1
                park = (site + half_col * px_per_hz_col + dy * px_per_hz_row if row_line   # X parks at half a column
                        else site + dx * px_per_hz_col + half_row * px_per_hz_row)   # the Y tone parks at half a row
                # got = atom_at(spots2, park)
                if spots3 is not None and park_unseen:   # tiny move: count every loaded atom, survival = image 3
                    got = True
                elif spots3 is not None:   # round trip: taken = the atom has left its SLM site in image 2
                    got = not atom_at(spots2, site)
                else:                    # pickup only: the atom must be seen in the parked AOD tweezer
                    got = atom_at(spots2, park)
                picked[k, j] += got
                if got and spots3 is not None:
                    returned[k, j] += atom_at(spots3, site)   # released into the SLM trap it came from
    with np.errstate(invalid="ignore", divide="ignore"):
        p = (picked / loaded).reshape(len(ys), len(xs), len(cols))   # [dy, dx, tweezer]
        p_all = (picked.sum(1) / loaded.sum(1)).reshape(len(ys), len(xs))
        r = (returned / picked).reshape(len(ys), len(xs), len(cols))   # survival of the round trip, given pickup
        r_all = (returned.sum(1) / picked.sum(1)).reshape(len(ys), len(xs))

    centres = [fit_peak(xs, ys, p[:, :, j], loaded[:, j].reshape(len(ys), len(xs)))
               if np.isfinite(p[:, :, j]).any() else (np.nan, np.nan)
               for j in range(len(cols))]
    inside = bool(all(xs.min() <= x <= xs.max() and ys.min() <= y <= ys.max() for x, y in centres if np.isfinite(x)))
    # A top beyond the scan is a wild extrapolation: use the scan edge, so the loop steps towards it.
    centres = [(float(np.clip(x, xs.min(), xs.max())), float(np.clip(y, ys.min(), ys.max()))) for x, y in centres]
    contrast = float(np.nanmax(p_all) - np.nanmin(p_all)) if np.isfinite(p_all).any() else 0.0   # ~0 = flat map
    plot_maps(p_all, p, cols, xs, ys, centres, "pickup probability",
              f"SLM -> AOD pickup, row {row}, {loaded.sum()} atoms loaded", out_dir / "pickup.png")
    np.savez(out_dir / "pickup.npz", loaded=loaded, picked=picked, returned=returned, offsets_hz=offsets,
             cols=cols, row=row)
    if frames_per_shot == 3:
        # Round trip: "picked" = left its SLM site in image 2 (the AOD tweezer itself is not checked).
        # The drop-off is where alignment shows: fit the return map, + = best offset to release the atom at.
        ret_centres = [fit_peak(xs, ys, r[:, :, j], picked[:, j].reshape(len(ys), len(xs)))
                       if np.isfinite(r[:, :, j]).any() else (np.nan, np.nan)
                       for j in range(len(cols))]
        plot_maps(r_all, r, cols, xs, ys, ret_centres, "back in the SLM / left the site",
                  f"Round trip SLM -> AOD -> SLM, row {row}, {picked.sum()} atoms left their site in image 2",
                  out_dir / "return.png")
        n_p, n_r = picked.sum(), returned.sum()
        surv = n_r / n_p if n_p else float("nan")
        err = np.sqrt(max(surv * (1 - surv), 0) / n_p) if n_p else float("nan")
        print(f"Round trip: {n_r}/{n_p} atoms that left their SLM site (image 2) are back on it (image 3) = "
              f"transfer success {surv:.3f} +- {err:.3f} -> {out_dir / 'return.png'}")
        for j, c in enumerate(cols):
            x0, y0 = ret_centres[j]
            # edge = np.isfinite(x0) and (x0 in (xs.min(), xs.max()) or y0 in (ys.min(), ys.max())
            #                             or not (xs.min() <= x0 <= xs.max() and ys.min() <= y0 <= ys.max()))
            edge = np.isfinite(x0) and at_scan_edge(x0, y0, xs, ys)
            best = (f", best return at dx {x0:+.0f}, dy {y0:+.0f} kHz" + (" (at/over the scan edge: widen it)" if edge else "")
                    if np.isfinite(x0) else ", same at every offset (no peak)")
            print(f"  col {c}: {loaded[:, j].sum()} loaded, {picked[:, j].sum()} left the site, "
                  f"{returned[:, j].sum()} back in the SLM" + best)

    print(f"Pickup probability at the DataConfig grid (0, 0) and best overlap, -> {out_dir / 'pickup.png'}")
    for j, c in enumerate(cols):
        x0, y0 = centres[j]
        if not np.isfinite(x0):   # left out of the shifts below
            # print(f"  col {c}: {picked[:, j].sum()}/{loaded[:, j].sum()} picked up: NO pickup at any offset, not used")
            why = "NO pickup at any offset" if picked[:, j].sum() == 0 else "same at every offset, no peak"
            print(f"  col {c}: {picked[:, j].sum()}/{loaded[:, j].sum()} picked up: {why}, not used")
            continue
        # edge = x0 in (xs.min(), xs.max()) or y0 in (ys.min(), ys.max())
        edge = at_scan_edge(x0, y0, xs, ys)
        print(f"  col {c}: {picked[:, j].sum()}/{loaded[:, j].sum()} picked up, best dx {x0:+.0f} kHz, "
              f"dy {y0:+.0f} kHz -> X {col_hz[c] + x0 * 1e3:.0f} Hz" + ("  (at the scan edge: top may be further)" if edge else ""))
    x0s = np.array([c[0] for c in centres])
    ok = np.isfinite(x0s)
    if ok.sum() >= 2:
        slope, offset = np.polyfit(np.array(cols)[ok], x0s[ok], 1)   # kHz per column, kHz at column 0
        print(f"Columns: shift {offset:+.0f} kHz {slope:+.1f} kHz per column -> 00c_setup_data_config.py "
              f"IF_START_COL = {col_hz[0] + offset * 1e3:.0f}, IF_STOP_COL = {col_hz[-1] + (offset + slope * (n - 1)) * 1e3:.0f}")
    y0 = np.nanmean([c[1] for c in centres]) if ok.any() else float("nan")
    if ok.any():
        print(f"Row {row}: shift {y0:+.0f} kHz -> Y {row_hz[row] + y0 * 1e3:.0f} Hz "
              f"(repeat with another ROW to get the row spacing)")
    else:
        print(f"Row {row}: no pickup peak in any column, no shift to report")
    # Machine-readable result for aod_slm_alignment_loop.py. Column error (kHz) = offset + slope * column index.
    if ok.sum() < 2:   # one column: no slope
        slope, offset = 0.0, float(np.nanmean(x0s)) if ok.any() else float("nan")
    (out_dir / "correction.json").write_text(json.dumps({
        "col_offset_khz": float(offset), "col_slope_khz_per_col": float(slope), "row": row,
        "row_offset_khz": float(y0), "atoms_loaded": int(loaded.sum()), "peak_inside_scan": inside,
        "peak_contrast": contrast}, indent=1))


def analyse_all_rows(frames, scan, out_dir) -> None:
    """Several rows in one run (scan["rows"]): analyse_pickup() per row into out_dir/row_<r>/, then one table.

    Shot s used row rows[s % len(rows)], so row r's shots are every len(rows)-th one; within them the offset
    steps once per shot, exactly as in a one-row run.
    """
    rows = scan.get("rows", [scan["row"]])
    if len(rows) == 1:
        analyse_pickup(frames, scan, out_dir)
        return plot_summary([(rows[0], out_dir)], scan, out_dir / "summary.png")
    fps = scan.get("frames_per_shot", 2)
    n_rows_grid = len(DataConfig["tweezer_row_location"])
    summary = []
    for i, r in enumerate(rows):
        # Row line (one Y tone per row, all at once): every shot holds every row. Else rows are interleaved.
        shots = range(len(frames) // fps) if scan.get("row_line") else range(i, len(frames) // fps, len(rows))
        row_frames = [frames[fps * s + f] for s in shots for f in range(fps)]
        row_dir = out_dir / f"row_{r}"
        row_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n===== Row {r} ({len(shots)} shots) =====")
        analyse_pickup(row_frames, {**scan, "row": r, "shift_rows": 1 if r + 1 < n_rows_grid else -1}, row_dir)
        d = np.load(row_dir / "pickup.npz")
        summary.append((r, d["loaded"].sum(), d["picked"].sum(), d["returned"].sum(),
                        json.loads((row_dir / "correction.json").read_text())))
    print("\n===== All rows =====  (row offset = best dy; col offset = best dx at column 0, nan = no peak)")
    for r, nl, npk, nr, c in summary:
        back = f"{nr}/{npk} back = {nr / npk:.3f}" if fps == 3 and npk else f"{npk}/{nl} picked"
        print(f"  row {r:2d}: {nl:4d} loaded, {back},  row offset {c['row_offset_khz']:+.0f} kHz, "
              f"col offset {c['col_offset_khz']:+.0f} kHz")
    row_hz = np.array(DataConfig["tweezer_row_location"], float)
    ys = np.array([c["row_offset_khz"] for *_, c in summary])
    ok = np.isfinite(ys)
    if ok.sum() >= 2:   # same straight-line fit as the columns, now over rows
        rr = np.array(rows)[ok]
        slope, offset = np.polyfit(rr, ys[ok], 1)
        print(f"Rows: shift {offset:+.0f} kHz {slope:+.1f} kHz per row -> 00c_setup_data_config.py "
              f"IF_START_ROW = {row_hz[0] + offset * 1e3:.0f}, "
              f"IF_STOP_ROW = {row_hz[-1] + (offset + slope * (n_rows_grid - 1)) * 1e3:.0f}")
    else:
        print("Rows: fewer than 2 rows with a dy peak (scan dy to get one), no row correction")
    plot_summary([(r, out_dir / f"row_{r}") for r in rows], scan, out_dir / "summary.png")


def plot_summary(row_dirs, scan, path) -> None:
    """One figure per run: success per site (row x column); success vs dy per row and best dy per row + line fit;
    success vs dx per column and best dx per column + line fit.

    Success = back in the SLM / loaded (round trip) or picked up / loaded (pickup only), all offsets pooled in
    the site map. Reads the pickup.npz / correction.json that analyse_pickup() wrote in each row_dir.
    """
    import matplotlib.pyplot as plt

    round_trip = scan.get("frames_per_shot", 2) == 3
    what = "back in SLM / loaded" if round_trip else "picked up / loaded"
    cols = scan["cols"]
    offsets = np.array(scan["offsets_hz"], float) / 1e3   # (dx, dy) kHz per scan point
    dys = np.unique(offsets[:, 1])
    dxs = np.unique(offsets[:, 0])
    n_grid = len(DataConfig["tweezer_row_location"])
    site_p = np.full((n_grid, len(cols)), np.nan)
    site_n = np.zeros((n_grid, len(cols)), int)
    tot_ok, tot_loaded = 0, 0
    ok_dx = np.zeros((len(cols), len(dxs)))   # [column, dx], all rows and dy pooled
    n_dx = np.zeros((len(cols), len(dxs)))
    fit_dx = [[] for _ in cols]               # pickup only: fitted dx of each column, one per row

    fig, axd = plt.subplot_mosaic([["map", "dy", "fit"], ["map", "dx", "fit_dx"]], figsize=(16, 9),
                                  layout="constrained")
    ax_map, ax_dy, ax_fit, ax_dx, ax_fit_dx = axd["map"], axd["dy"], axd["fit"], axd["dx"], axd["fit_dx"]
    best = []   # (row, best dy kHz)
    shades = plt.cm.viridis(np.linspace(0, 0.9, len(row_dirs)))   # ordered rows: one ordered colour scale
    for (r, d), shade in zip(row_dirs, shades):
        z = np.load(d / "pickup.npz")
        ok = z["returned"] if round_trip else z["picked"]   # [scan point, column]
        loaded = z["loaded"]
        with np.errstate(invalid="ignore", divide="ignore"):
            site_p[r] = ok.sum(0) / loaded.sum(0)
            per_dy = [ok[offsets[:, 1] == y].sum() / loaded[offsets[:, 1] == y].sum() for y in dys]
        site_n[r] = loaded.sum(0)
        tot_ok, tot_loaded = tot_ok + ok.sum(), tot_loaded + loaded.sum()
        ax_dy.plot(dys, per_dy, "o-", color=shade, lw=2, ms=6, label=f"row {r}")
        for i, x in enumerate(dxs):
            ok_dx[:, i] += ok[offsets[:, 0] == x].sum(0)
            n_dx[:, i] += loaded[offsets[:, 0] == x].sum(0)
        c = json.loads((d / "correction.json").read_text())
        if np.isfinite(c["col_offset_khz"]):
            for j, col in enumerate(cols):
                fit_dx[j].append(c["col_offset_khz"] + c["col_slope_khz_per_col"] * col)
        if round_trip:   # round trip: the drop-off (return map) is where alignment shows, as in analyse_pickup
            per_dy_arr = np.array(per_dy, float)
            # flat curve (e.g. 0 % everywhere): no best dy, as fit_peak's flat check
            if len(dys) > 1 and np.isfinite(per_dy_arr).any() and np.nanmax(per_dy_arr) - np.nanmin(per_dy_arr) >= 0.15:
                best.append((r, float(dys[np.nanargmax(per_dy_arr)])))
        elif np.isfinite(c["row_offset_khz"]):
            best.append((r, c["row_offset_khz"]))

    im = ax_map.imshow(site_p, cmap="Blues", vmin=0, vmax=1, aspect="auto", origin="lower")
    for (i, j), n in np.ndenumerate(site_n):
        if n:
            ax_map.text(j, i, f"{site_p[i, j]:.2f}\n{n}", ha="center", va="center", fontsize=6,
                        color="white" if site_p[i, j] > 0.6 else "black")
    ax_map.set_xticks(range(len(cols)), cols)
    ax_map.set_yticks(range(n_grid))
    ax_map.set_xlabel("column")
    ax_map.set_ylabel("row")
    ax_map.set_title(f"{what} per site (value, atoms loaded)", fontsize=10)
    fig.colorbar(im, ax=ax_map, shrink=0.8)

    ax_dy.set_ylim(0, 1.05)
    ax_dy.set_xlabel("dy offset (kHz)")
    ax_dy.set_ylabel(what)
    ax_dy.set_title(f"{what} vs dy, per row" + ("" if len(dys) > 1 else " (one dy only: scan dy for a curve)"),
                    fontsize=10)
    ax_dy.grid(alpha=0.3)
    ax_dy.legend(fontsize=7, ncol=2)

    ax_fit.set_xlabel("row")
    ax_fit.set_xlim(-0.5, n_grid - 0.5)
    ax_fit.set_ylabel("best dy (kHz)")
    ax_fit.grid(alpha=0.3)
    if best:
        br, by = np.array(best).T
        ax_fit.plot(br, by, "o", color="#1f77b4", ms=8, label="best dy (scan point)" if round_trip else "fitted dy")
        if len(best) >= 2:
            slope, offset = np.polyfit(br, by, 1)
            xx = np.array([0, n_grid - 1])
            ax_fit.plot(xx, offset + slope * xx, "-", color="#d62728", lw=2,
                        label=f"{offset:+.0f} kHz {slope:+.1f} kHz/row")
        ax_fit.legend(fontsize=8)
    else:
        ax_fit.text(0.5, 0.5, "no row with a dy peak\n(scan OFFSETS_Y_KHZ)", ha="center", va="center",
                    transform=ax_fit.transAxes, color="gray")
    ax_fit.set_title("Row alignment: best dy per row", fontsize=10)

    with np.errstate(invalid="ignore", divide="ignore"):
        per_dx = ok_dx / n_dx   # [column, dx]
    best_dx = []   # (column, best dx kHz)
    for j, (col, shade) in enumerate(zip(cols, plt.cm.viridis(np.linspace(0, 0.9, len(cols))))):
        ax_dx.plot(dxs, per_dx[j], "o-", color=shade, lw=2, ms=6, label=f"col {col}")
        if round_trip:   # same rule as best dy: the scan point with the most returns, if the curve isn't flat
            curve = per_dx[j]
            if len(dxs) > 1 and np.isfinite(curve).any() and np.nanmax(curve) - np.nanmin(curve) >= 0.15:
                best_dx.append((col, float(dxs[np.nanargmax(curve)])))
        elif fit_dx[j]:
            best_dx.append((col, float(np.mean(fit_dx[j]))))
    ax_dx.set_ylim(0, 1.05)
    ax_dx.set_xlabel("dx offset (kHz)")
    ax_dx.set_ylabel(what)
    ax_dx.set_title(f"{what} vs dx, per column" + ("" if len(dxs) > 1 else " (one dx only: scan dx for a curve)"),
                    fontsize=10)
    ax_dx.grid(alpha=0.3)
    ax_dx.legend(fontsize=7, ncol=2)

    ax_fit_dx.set_xlabel("column")
    ax_fit_dx.set_ylabel("best dx (kHz)")
    ax_fit_dx.grid(alpha=0.3)
    if best_dx:
        bc, bx = np.array(best_dx).T
        ax_fit_dx.plot(bc, bx, "o", color="#1f77b4", ms=8,
                       label="best dx (scan point)" if round_trip else "fitted dx")
        if len(best_dx) >= 2:
            slope, offset = np.polyfit(bc, bx, 1)
            xx = np.array([min(cols), max(cols)])
            ax_fit_dx.plot(xx, offset + slope * xx, "-", color="#d62728", lw=2,
                           label=f"{offset:+.0f} kHz {slope:+.1f} kHz/col")
        ax_fit_dx.legend(fontsize=8)
    else:
        ax_fit_dx.text(0.5, 0.5, "no column with a dx peak\n(scan OFFSETS_X_KHZ)", ha="center", va="center",
                       transform=ax_fit_dx.transAxes, color="gray")
    ax_fit_dx.set_title("Column alignment: best dx per column", fontsize=10)

    frac = tot_ok / tot_loaded if tot_loaded else float("nan")
    err = np.sqrt(frac * (1 - frac) / tot_loaded) if tot_loaded else float("nan")
    fig.suptitle(f"{path.parent.name}: rows {[r for r, _ in row_dirs]}, {len(cols)} columns, "
                 f"x_amp {scan.get('x_amp')}, y_amp {scan.get('y_amp')}, "
                 f"phases {'list' if isinstance(scan.get('phases'), list) else scan.get('phases')} | "
                 f"total {tot_ok}/{tot_loaded} {what} = {frac:.3f} +- {err:.3f}", fontsize=10)
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print(f"Summary plot -> {path}")


def analyse_run(frames, scan, out_dir) -> None:
    """analyse_all_rows, once per spacing when the run scanned SPACINGS_KHZ (into out_dir/spacing_<ds>kHz/),
    then spacing.png: success vs spacing, pooled and per tone, and the best spacing.

    Shots cycle the (row, offset) points first and the spacing last, so spacing j owns every shot s with
    (s % (block x n_spacings)) // block == j; within those, the (row, offset) order is that of a normal run.
    """
    spacings = scan.get("spacings_khz", [0])
    if len(spacings) <= 1:
        # return analyse_all_rows(frames, scan, out_dir)
        analyse_all_rows(frames, scan, out_dir)
        return analyse_loss(frames, scan, out_dir)
    fps = scan.get("frames_per_shot", 2)
    rows = scan.get("rows", [scan["row"]])
    block = len(scan["offsets_hz"]) * (1 if scan.get("row_line") else len(rows))
    n_shots = len(frames) // fps
    results = []
    for j, ds in enumerate(spacings):
        shots = [s for s in range(n_shots) if (s % (block * len(spacings))) // block == j]
        d = out_dir / f"spacing_{ds:+g}kHz"
        d.mkdir(parents=True, exist_ok=True)
        print(f"\n######## spacing {ds:+g} kHz per tone step ({len(shots)} shots) ########")
        analyse_all_rows([frames[fps * s + f] for s in shots for f in range(fps)], {**scan, "spacings_khz": [ds]}, d)
        results.append((ds, d))
    plot_spacing_summary(results, scan, out_dir / "spacing.png")
    analyse_loss(frames, scan, out_dir)


def analyse_loss(frames, scan, out_dir) -> None:
    """Where the atoms at the AOD sites go, from images 1-3 of a round trip. Prints a table, writes loss.json.

    Image 2 says whether the atom is at the AOD parking spot, still on its SLM site, or gone; image 3 says
    whether it is back on its SLM site. Sites the AOD did not touch in that shot are the imaging-loss baseline.
    """
    from quarc_observe.calibration import CalibrationBundle

    if scan.get("frames_per_shot", 2) != 3:
        print("Loss analysis needs a round trip (3 images): skipped")
        return
    col_hz = np.array(scan.get("tweezer_column_location", DataConfig["tweezer_column_location"]), float)
    row_hz = np.array(scan.get("tweezer_row_location", DataConfig["tweezer_row_location"]), float)
    n = len(row_hz)
    sites = np.asarray(CalibrationBundle.load(CURRENT_DIR / DataConfig["calibration_bundle_dir"]).atom_positions,
                       float)
    grid = sites.reshape(n, n, 2)   # grid[c, n-1-r] = camera (y, x) of site (row r, col c)
    px_per_hz_col = np.diff(grid, axis=0).mean((0, 1)) / np.diff(col_hz).mean()
    px_per_hz_row = -np.diff(grid, axis=1).mean((0, 1)) / np.diff(row_hz).mean()
    rows, cols, row_line = scan.get("rows", [scan["row"]]), scan["cols"], scan.get("row_line", False)
    park_hz = None if scan.get("park_khz") is None else scan["park_khz"] * 1e3
    c0 = cols[0]
    half_col = park_hz if park_hz is not None else (col_hz[c0 + 1 if c0 + 1 < n else c0 - 1] - col_hz[c0]) / 2
    half_row = {r: park_hz if park_hz is not None else (row_hz[r + 1 if r + 1 < n else r - 1] - row_hz[r]) / 2
                for r in rows}
    park_px = float(np.linalg.norm(half_col * px_per_hz_col if row_line else half_row[rows[0]] * px_per_hz_row))
    can_tell = park_px >= 3   # a smaller park move can't separate "at the parking spot" from "on the SLM site"

    # The order of the shots, as AodSlmTransferExperiment.scan_points().
    spacings = [s * 1e3 for s in scan.get("spacings_khz", [0])]
    offsets = scan["offsets_hz"]
    points = ([(rows, dx, dy, ds) for ds in spacings for dx, dy in offsets] if row_line else
              [([r], dx, dy, ds) for ds in spacings for dx, dy in offsets for r in rows])
    outcomes = ("moved_back", "moved_lost", "stayed_back", "stayed_lost", "gone", "unseen_back")
    total = dict.fromkeys(outcomes, 0)
    per_row = {r: dict.fromkeys(outcomes, 0) for r in rows}
    per_col = {c: dict.fromkeys(outcomes, 0) for c in cols}
    base_loaded = base_img2 = base_img3 = 0
    for s in range(len(frames) // 3):
        shot_rows, dx, dy, ds = points[s % len(points)]
        spots1, spots2, spots3 = (find_spots(frames[3 * s + i]) for i in range(3))
        centres2 = np.argwhere(spots2)
        for r in range(n):
            for c in range(n):
                site = grid[c, n - 1 - r]
                if not atom_at(spots1, site):
                    continue
                back = atom_at(spots3, site)
                if not (r in shot_rows and c in cols):   # the AOD did not touch this site in this shot
                    base_loaded += 1
                    base_img2 += atom_at(spots2, site)
                    base_img3 += back
                    continue
                i_r, i_c = shot_rows.index(r), cols.index(c)
                park = (site + half_col * px_per_hz_col + (dy + i_r * ds) * px_per_hz_row if row_line
                        else site + (dx + i_c * ds) * px_per_hz_col + half_row[r] * px_per_hz_row)
                d_site = np.linalg.norm(centres2 - site, axis=1).min() if len(centres2) else np.inf
                d_park = np.linalg.norm(centres2 - park, axis=1).min() if len(centres2) else np.inf
                if min(d_site, d_park) > SPOT_RADIUS_PX + 1:   # +1: the search window's corners
                    outcome = "unseen_back" if back else "gone"
                elif can_tell and d_park < d_site:
                    outcome = "moved_back" if back else "moved_lost"
                else:
                    outcome = "stayed_back" if back else "stayed_lost"
                total[outcome] += 1
                per_row[r][outcome] += 1
                per_col[c][outcome] += 1

    loaded = sum(total.values())
    labels = {"moved_back": "Moved by the AOD, back on its SLM site (success)",
              "moved_lost": "Moved by the AOD, lost on the way back / at drop-off",
              "stayed_back": "Not picked up: stayed on the SLM site, survived",
              "stayed_lost": "Not picked up: on the SLM site in image 2, lost by image 3",
              "gone": "Not seen in image 2, lost by image 3 (pickup, move or drop-off)",
              "unseen_back": "Not seen in image 2, back in image 3 (likely dark in the AOD during image 2)"}
    if not can_tell:   # the two "stayed" lines then hold every atom seen in image 2
        labels["stayed_back"] = f"Seen in image 2, back in image 3 (park {park_px:.1f} px: can't tell if it moved)"
        labels["stayed_lost"] = f"Seen in image 2, lost by image 3 (park {park_px:.1f} px: can't tell if it moved)"
    print(f"\n===== Where the atoms go: {loaded} loaded at AOD sites =====")
    for k in outcomes:
        print(f"  {total[k]:5d}  {100 * total[k] / max(loaded, 1):5.1f} %  {labels[k]}")
    base_lost = 1 - base_img3 / base_loaded if base_loaded else float("nan")
    print(f"  Baseline, {base_loaded} atoms at sites the AOD did not touch: {100 * base_lost:.1f} % lost by image 3 "
          f"(imaging / hold loss, not the AOD)")
    if base_lost > 0.05:
        print("  WARNING: atoms the AOD never touched are being lost too: fix imaging / hold before blaming the AOD.")
    failures = ["moved_lost", "stayed_lost", "gone"] + (["stayed_back"] if can_tell else [])
    worst = max(failures, key=total.get)
    if total[worst]:
        print(f"  Biggest problem: {labels[worst]} ({100 * total[worst] / max(loaded, 1):.1f} %)")
    for name, table in (("row", per_row), ("col", per_col)):
        if len(table) > 1:
            print(f"  Per {name}:  loaded  " + ("success  not picked" if can_tell else "   back  seen img 2")
                  + "  unseen + lost  lost on return")
            for key, t in table.items():
                nl = max(sum(t.values()), 1)
                good = t["moved_back"] if can_tell else t["moved_back"] + t["stayed_back"] + t["unseen_back"]
                print(f"    {name} {key:2d}: {sum(t.values()):6d}  {good / nl:7.2f}  "
                      f"{(t['stayed_back'] + t['stayed_lost']) / nl:10.2f}  {t['gone'] / nl:14.2f}  "
                      f"{t['moved_lost'] / nl:14.2f}")
    (out_dir / "loss.json").write_text(json.dumps({
        "loaded": loaded, "park_px": park_px, "can_tell_moved": can_tell, "total": total,
        "per_row": {str(k): v for k, v in per_row.items()}, "per_col": {str(k): v for k, v in per_col.items()},
        "baseline_loaded": base_loaded, "baseline_in_image2": base_img2, "baseline_in_image3": base_img3}, indent=1))


def plot_spacing_summary(results, scan, path) -> None:
    """Success vs spacing ds (pooled over every tone, and per tone) and the best ds from a parabola through the
    top point and its neighbours. Tones = rows (ROW_LINE) or columns. Prints the corrected grid for the axis."""
    import matplotlib.pyplot as plt

    round_trip = scan.get("frames_per_shot", 2) == 3
    rows = scan.get("rows", [scan["row"]])
    row_line = scan.get("row_line", False)
    tones = rows if row_line else scan["cols"]
    ok = np.zeros((len(results), len(tones)))
    loaded = np.zeros_like(ok)
    for j, (ds, d) in enumerate(results):
        dirs = [d] if len(rows) == 1 else [d / f"row_{r}" for r in rows]
        for i_row, rd in enumerate(dirs):
            z = np.load(rd / "pickup.npz")
            good = (z["returned"] if round_trip else z["picked"]).sum(0)   # per column
            if row_line:
                ok[j, i_row] += good.sum()
                loaded[j, i_row] += z["loaded"].sum()
            else:
                ok[j] += good
                loaded[j] += z["loaded"].sum(0)
    dss = np.array([ds for ds, _ in results], float)
    with np.errstate(invalid="ignore", divide="ignore"):
        pooled = ok.sum(1) / loaded.sum(1)
        per_tone = ok / loaded
    i = int(np.nanargmax(pooled))
    best = dss[i]
    if 0 < i < len(dss) - 1:
        y0, y1, y2 = pooled[i - 1], pooled[i], pooled[i + 1]
        if y0 - 2 * y1 + y2 < 0:   # a real top: refine between the scan points
            best = dss[i] + (dss[i + 1] - dss[i]) * (y0 - y2) / (2 * (y0 - 2 * y1 + y2))

    fig, (ax_p, ax_t) = plt.subplots(1, 2, figsize=(13, 5), layout="constrained")
    ax_p.plot(dss, pooled, "o-", color="#1f77b4", lw=2, ms=7)
    for x, p, n in zip(dss, pooled, loaded.sum(1)):
        ax_p.annotate(f"{int(n)}", (x, p), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7)
    ax_p.axvline(best, color="#d62728", ls="--", label=f"best {best:+.1f} kHz per tone step")
    ax_p.set_ylim(0, 1.05)
    ax_p.set_xlabel("extra spacing ds (kHz per tone step)")
    ax_p.set_ylabel("back in SLM / loaded" if round_trip else "picked up / loaded")
    ax_p.set_title("All tones pooled (labels: atoms loaded)", fontsize=10)
    ax_p.grid(alpha=0.3)
    ax_p.legend(fontsize=8)
    for k, (t, shade) in enumerate(zip(tones, plt.cm.viridis(np.linspace(0, 0.9, len(tones))))):
        ax_t.plot(dss, per_tone[:, k], "o-", color=shade, lw=1.5, ms=4, label=f"{'row' if row_line else 'col'} {t}")
    ax_t.set_ylim(0, 1.05)
    ax_t.set_xlabel("extra spacing ds (kHz per tone step)")
    ax_t.set_title(f"Per tone: tone i moves i x ds ({'row' if row_line else 'col'} {tones[0]} fixed)", fontsize=10)
    ax_t.grid(alpha=0.3)
    ax_t.legend(fontsize=7, ncol=2)
    fig.suptitle(f"{path.parent.name}: spacing scan, {'rows' if row_line else 'columns'} {tones}", fontsize=10)
    fig.savefig(path, dpi=120)
    plt.close(fig)

    # Corrected grid for this axis: the first tone keeps its frequency, every line moves (line - first) x ds.
    key = "tweezer_row_location" if row_line else "tweezer_column_location"
    grid = np.array(scan.get(key, DataConfig[key]), float)
    g_mid = tones[0]   # the anchor line (name kept for the print below)
    new = grid + (np.arange(len(grid)) - g_mid) * best * 1e3
    print(f"\nSpacing scan -> {path}")
    print("  pooled: " + "  ".join(f"{ds:+g}:{int(a)}/{int(b)}" for ds, a, b in zip(dss, ok.sum(1), loaded.sum(1))))
    print(f"  best ds {best:+.1f} kHz per step: {key} step {np.diff(grid).mean() / 1e3:.1f} -> "
          f"{np.diff(new).mean() / 1e3:.1f} kHz, start {grid[0]:.0f} -> {new[0]:.0f} Hz, "
          f"stop {grid[-1]:.0f} -> {new[-1]:.0f} Hz (line {g_mid} kept)")


def load_run(run_dir):
    """Frames and scan settings of a saved run."""
    run_dir = Path(run_dir)
    h, w = DataConfig["frame_height"], DataConfig["frame_width"]
    frames = [np.fromfile(f, np.uint16).reshape(h, w) for f in sorted((run_dir / "frames").glob("frame_*.raw"))]
    return frames, json.loads((run_dir / "scan.json").read_text())


def run_on_hardware() -> None:
    """One pickup scan on the OPX + ARTIQ, then analyse_pickup()."""
    import yaml
    artiq_yaml = CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_sequence.yaml"
    if not yaml.safe_load(artiq_yaml.read_text()).get("trigger", {}).get("wait_for_opx", True):
        # Without it ARTIQ free-runs (~1.5 s/shot), the OPX misses pulses and job.wait() hangs forever.
        sys.exit(f"Set wait_for_opx: true in {artiq_yaml} first.")
    params = yaml.safe_load(artiq_yaml.read_text())
    tof_list = next((v["tof_list"] for v in params.values() if isinstance(v, dict) and "tof_list" in v), [])
    if len(tof_list) != FRAMES_PER_SHOT:   # one ARTIQ image (and pulse) per frame, or the OPX waits forever
        sys.exit(f"tof_list in {artiq_yaml} has {len(tof_list)} entries; ROUND_TRIP = {_settings.get('ROUND_TRIP')} "
                 f"needs {FRAMES_PER_SHOT}, e.g. [10.0e-3, 110.0e-3, 210.0e-3][:{FRAMES_PER_SHOT}].")
    import quarc
    from quarc_observe import ConditionalLoadConfig, MatchedFilterConfig, Observe, ObserveModuleConfig
    from quarc_observe.interfaces import FrameTransferInterface, ObserveInterface
    from shared import (calibration_patch_size, camera_config, capture_frames_async, default_output_dir,
                        plot_frames, save_frames)

    root = CURRENT_DIR
    import app, cqt              # registers the contracts in app/modules/ and cqt/modules/
    quarc.build(root)
    sys.path.insert(0, str(root)); sys.path.insert(0, str(root / ".quarc" / "build"))

    # Observe is only used to pull the camera frames; its classification is ignored here.
    patch_size = calibration_patch_size(DataConfig["calibration_bundle_dir"])
    classifier_cfg = MatchedFilterConfig(calibration_dir=DataConfig["calibration_bundle_dir"], patch_size=patch_size)
    observe = quarc.module(Observe, target="opc",
        transport={ObserveInterface: quarc.Transport.OPNIC, FrameTransferInterface: quarc.Transport.GRPC},
        config=ObserveModuleConfig(camera_config=camera_config("teledyne"), classifier_config=classifier_cfg,
                                   planner_config=ConditionalLoadConfig(), enable_latency_tracking=True,
                                   capture_last_frame=True))

    from cqt.impl.aod_slm_transfer_experiment import AodSlmTransferExperiment as E

    experiment = quarc.module(E, observe=observe, target="opx")
    scan = {"row": E.ROW, "cols": E.START_COLS, "offsets_x_khz": E.OFFSETS_X_KHZ, "offsets_y_khz": E.OFFSETS_Y_KHZ,
            "offsets_hz": E.offsets_hz(), "move_time_us": E.MOVE_TIME_US, "shift_rows": E.SHIFT_ROWS,
            "frames_per_shot": FRAMES_PER_SHOT, "phases": E.PHASES, "rows": E.ROWS, "row_line": E.ROW_LINE,
            "spacings_khz": E.SPACINGS_KHZ, "park_khz": E.PARK_KHZ,
            # The grid this run actually played: offsets are relative to it, even if DATA_CONFIG changes later.
            "tweezer_column_location": DataConfig["tweezer_column_location"],
            "tweezer_row_location": DataConfig["tweezer_row_location"]}
    from configuration import X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE   # what the OPX will actually play
    scan["x_amp"], scan["y_amp"] = X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE
    # print(f"SLM pickup scan: row {E.ROW}, columns {E.START_COLS}, {len(E.offsets_hz())} offsets, "
    #       f"{E.num_shots // len(E.offsets_hz())} shots per offset, x_amp {X_TONE_AMPLITUDE}, y_amp {Y_TONE_AMPLITUDE}")
    print(f"SLM pickup scan: rows {E.ROWS}, columns {E.START_COLS}, {len(E.offsets_hz())} offsets, "
          f"spacings {E.SPACINGS_KHZ} kHz, {E.num_shots // len(E.scan_points())} shots per (row, offset, spacing), "
          f"x_amp {X_TONE_AMPLITUDE}, y_amp {Y_TONE_AMPLITUDE}")
    if E.num_shots % len(E.scan_points()):
        print(f"NOTE: num_shots {E.num_shots} is not a multiple of {len(E.scan_points())} (rows x offsets): "
              f"some (row, offset) points get one shot fewer")

    num_shots = E.num_shots
    job = quarc.run(experiment.run, root=root, debug=quarc.Debug(level=quarc.INFO, timing=True),
                    timeouts=quarc.timeouts(unary_call=num_shots * 4.2 + 120))
    try:
        frames = capture_frames_async(job, count=num_shots * FRAMES_PER_SHOT, timeout=num_shots * 4.2 + 60)
        _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
        job.wait(timeout=float("inf"))
        if job.status.trigger_error:
            raise RuntimeError(job.status.trigger_error)
        try:
            frames = frames.result(timeout=120)
        except Exception as e:   # keep the run's other output even if the pixel pull is slow
            print(f"WARNING: frames not saved ({e})")
            frames = None
    finally:
        job.stop()

    out_dir = default_output_dir(__file__)   # data/YYYYMMDD/HHMMSS_aod_slm_transfer_test/
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scan.json").write_text(json.dumps(scan, indent=1))   # lets --analyse redo this run later
    if frames is not None:
        save_frames(frames, out_dir / "frames")   # per shot: SLM loaded, AOD parked [, back in the SLM (round trip)]
        plot_frames(frames, output_dir=out_dir / "png", camera="teledyne")
        print(f"Saved {len(frames)} frames to {out_dir}")
        # analyse_pickup(frames, scan, out_dir)
        # analyse_all_rows(frames, scan, out_dir)   # one row: same as analyse_pickup
        analyse_run(frames, scan, out_dir)   # one spacing: same as analyse_all_rows


# Importable (aod_slm_alignment_loop.py reuses fit_peak); only runs when started as a script.
if __name__ == "__main__":
    if "--analyse" in sys.argv:
        run_dir = Path(sys.argv[sys.argv.index("--analyse") + 1])
        # analyse_pickup(*load_run(run_dir), run_dir)
        # analyse_all_rows(*load_run(run_dir), run_dir)   # old runs have no "rows": one-row analysis as before
        analyse_run(*load_run(run_dir), run_dir)   # old runs have no "spacings_khz": analysed as before
    elif _settings.get("ROW_LINE") and len(COLS) > 1 and "SLM_ALIGN_COLS" not in os.environ:
        # ROW_LINE plays one X tone at the full X_AMP, so each column in COLS is its own run (fresh process + folder).
        import subprocess
        for c in COLS:
            print(f"\n=== Column {c} ({COLS.index(c) + 1} of {len(COLS)}) ===")
            subprocess.run([sys.executable, str(Path(__file__).resolve())],
                           env={**os.environ, "SLM_ALIGN_COLS": str(c)}, check=True)
    else:
        run_on_hardware()
