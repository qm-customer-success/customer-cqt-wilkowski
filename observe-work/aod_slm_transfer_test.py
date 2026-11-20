"""SLM -> AOD pickup calibration: find the AOD frequencies that best overlap the SLM traps.

Runs AodSlmTransferExperiment on the OPX with the cqt-naa tof_tweezer ARTIQ sequence (2 pulses back per
shot, tof_list with 2 entries). Each shot: image 1 = SLM occupancy, then the AOD ramps up on SLM row ROW
at (site frequency + dx, + dy), drags its atoms half a row away, image 2. Pickup probability vs (dx, dy)
peaks at the best overlap; the script fits that peak per tweezer and prints corrected frequencies.
All AOD settings (amplitudes, ROW, COLS = the X tones, offset grid, move time) are in
app/impl/aod_slm_transfer_experiment.py.

    python aod_slm_transfer_test.py                     # run on hardware, then analyse
    python aod_slm_transfer_test.py --analyse <run_dir>   # re-analyse a saved run, no hardware
"""

import importlib
import json
import os
import sys
from pathlib import Path

# # AOD tone amplitudes for this scan (V per tone; trap depth ~ (X x Y)^2). Handed to configuration/OPX_CQT.py
# # through environment variables, so they must be set before `shared` / `configuration` is imported below.
# # Only this scan (and aod_slm_alignment_loop.py, which runs it) uses them; the AOD move test and the TOF sort
# # keep x_amp / y_amp from app/impl/aod_move_experiment.py.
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
# All AOD settings live in app/impl/aod_slm_transfer_experiment.py. X_AMP / Y_AMP are read from it as text and
# handed to configuration/OPX_CQT.py through environment variables, before `shared` / `configuration` loads
# below (importing that file here would load the config first). ROW / COLS are re-exported for the loop.
import ast
_EXPERIMENT_FILE = Path(__file__).resolve().parent / "app" / "impl" / "aod_slm_transfer_experiment.py"
_settings = {node.targets[0].id: ast.literal_eval(node.value)
             for node in ast.parse(_EXPERIMENT_FILE.read_text()).body
             if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
             and node.targets[0].id in ("X_AMP", "Y_AMP", "ROW", "COLS", "ROUND_TRIP")}
X_AMP, Y_AMP, ROW, COLS = _settings["X_AMP"], _settings["Y_AMP"], _settings["ROW"], _settings["COLS"]
os.environ["AOD_X_TONE_AMPLITUDE"] = str(X_AMP)
os.environ["AOD_Y_TONE_AMPLITUDE"] = str(Y_AMP)
# Enough X tone channels on the OPX for COLS (configuration/OPX_CQT.py defaults to 7; only this run gets more).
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
                park = site + dx * px_per_hz_col + half_row * px_per_hz_row   # the Y tone always parks at half a row
                # got = atom_at(spots2, park)
                if spots3 is not None:   # round trip: taken = the atom has left its SLM site in image 2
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
        shots = range(i, len(frames) // fps, len(rows))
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
    """One figure per run: success per site (row x column), success vs dy per row, best dy per row + line fit.

    Success = back in the SLM / loaded (round trip) or picked up / loaded (pickup only), all offsets pooled in
    the site map. Reads the pickup.npz / correction.json that analyse_pickup() wrote in each row_dir.
    """
    import matplotlib.pyplot as plt

    round_trip = scan.get("frames_per_shot", 2) == 3
    what = "back in SLM / loaded" if round_trip else "picked up / loaded"
    cols = scan["cols"]
    offsets = np.array(scan["offsets_hz"], float) / 1e3   # (dx, dy) kHz per scan point
    dys = np.unique(offsets[:, 1])
    n_grid = len(DataConfig["tweezer_row_location"])
    site_p = np.full((n_grid, len(cols)), np.nan)
    site_n = np.zeros((n_grid, len(cols)), int)
    tot_ok, tot_loaded = 0, 0

    fig, (ax_map, ax_dy, ax_fit) = plt.subplots(1, 3, figsize=(16, 5), layout="constrained")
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
        c = json.loads((d / "correction.json").read_text())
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

    frac = tot_ok / tot_loaded if tot_loaded else float("nan")
    err = np.sqrt(frac * (1 - frac) / tot_loaded) if tot_loaded else float("nan")
    fig.suptitle(f"{path.parent.name}: rows {[r for r, _ in row_dirs]}, {len(cols)} columns, "
                 f"x_amp {scan.get('x_amp')}, y_amp {scan.get('y_amp')}, "
                 f"phases {'list' if isinstance(scan.get('phases'), list) else scan.get('phases')} | "
                 f"total {tot_ok}/{tot_loaded} {what} = {frac:.3f} +- {err:.3f}", fontsize=10)
    fig.savefig(path, dpi=120)
    plt.close(fig)
    print(f"Summary plot -> {path}")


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
    import app                   # registers the contracts in app/modules/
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

    from app.impl.aod_slm_transfer_experiment import AodSlmTransferExperiment as E

    experiment = quarc.module(E, observe=observe, target="opx")
    scan = {"row": E.ROW, "cols": E.START_COLS, "offsets_x_khz": E.OFFSETS_X_KHZ, "offsets_y_khz": E.OFFSETS_Y_KHZ,
            "offsets_hz": E.offsets_hz(), "move_time_us": E.MOVE_TIME_US, "shift_rows": E.SHIFT_ROWS,
            "frames_per_shot": FRAMES_PER_SHOT, "phases": E.PHASES, "rows": E.ROWS}
    from configuration import X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE   # what the OPX will actually play
    scan["x_amp"], scan["y_amp"] = X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE
    # print(f"SLM pickup scan: row {E.ROW}, columns {E.START_COLS}, {len(E.offsets_hz())} offsets, "
    #       f"{E.num_shots // len(E.offsets_hz())} shots per offset, x_amp {X_TONE_AMPLITUDE}, y_amp {Y_TONE_AMPLITUDE}")
    print(f"SLM pickup scan: rows {E.ROWS}, columns {E.START_COLS}, {len(E.offsets_hz())} offsets, "
          f"{E.num_shots // len(E.scan_points())} shots per (row, offset), "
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

    out_dir = default_output_dir(__file__)   # data_local/YYYYMMDD/HHMMSS_aod_slm_transfer_test/
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scan.json").write_text(json.dumps(scan, indent=1))   # lets --analyse redo this run later
    if frames is not None:
        save_frames(frames, out_dir / "frames")   # per shot: SLM loaded, AOD parked [, back in the SLM (round trip)]
        plot_frames(frames, output_dir=out_dir / "png", camera="teledyne")
        print(f"Saved {len(frames)} frames to {out_dir}")
        # analyse_pickup(frames, scan, out_dir)
        analyse_all_rows(frames, scan, out_dir)   # one row: same as analyse_pickup


# Importable (aod_slm_alignment_loop.py reuses fit_peak); only runs when started as a script.
if __name__ == "__main__":
    if "--analyse" in sys.argv:
        run_dir = Path(sys.argv[sys.argv.index("--analyse") + 1])
        # analyse_pickup(*load_run(run_dir), run_dir)
        analyse_all_rows(*load_run(run_dir), run_dir)   # old runs have no "rows": one-row analysis as before
    else:
        run_on_hardware()
