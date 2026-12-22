# %%
"""
03_aod_slm_freq_map.py: map AOD tweezer frequencies onto the SLM tweezers with the Ximea camera.

Built on 02_multitone.py (same configuration.py, same DATA_CONFIG_CQT.json frequencies). Instead of
chirping a square, ONE AOD spot (one X tone + one Y tone) is stepped through fine frequency offsets
around every site of the 21x21 DATA_CONFIG grid, and the Ximea camera (which sees both the SLM and
the AOD light) takes a frame at every step. When the AOD spot sits on an SLM spot the two add up,
so the brightness at the AOD spot peaks: the offset of that peak is the frequency correction.

  1. Row scan:    Y tone steps through every tweezer_row_location +- offsets, X tone held on column HOLD_COL.
  2. Column scan: X tone steps through every tweezer_column_location +- offsets, Y tone held on row HOLD_ROW
                  (at the row frequency just found in step 1).

Naming: in configuration.py "row_AOD" is the X port (3) and "col_AOD" the Y port (4), i.e. swapped
with respect to observe-work. Here everything is called X / Y and DATA_CONFIG rows / columns:
  Y tone = DATA_CONFIG rows    = col_AOD_1 (slot 1, port 4)
  X tone = DATA_CONFIG columns = row_AOD_1 (slot 5, port 3)

Per step (OPX <-> Python handshake with QUA pause / job.resume):
  OPX sets the frequency -> pause (AOD off) -> Python resumes -> OPX plays both tones for HOLD_MS
  -> Python waits SETTLE_MS, grabs a frame -> OPX loops to the next frequency and pauses again.

Nothing is written to DATA_CONFIG_CQT.json. The results (per-site corrections, evenly spaced fit and
plots) go to Data/freq_map/<date_time>/; copy the suggested lists in by hand if you trust them.

Needs: the ximea python package in this venv (`ximea.xiapi`), and the camera seeing the atom plane.
"""

import json
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from configuration import *
from qm import QuantumMachinesManager
from qm.qua import *

# Lab camera classes (cqt-naa/instruments): generic Camera + XimeaCamera.
sys.path.insert(0, "/home/opxinterfacepc/Desktop/cqt-naa/instruments")
from camera_base import ROI, CameraConfig  # noqa: E402
from ximea_camera import XimeaCamera  # noqa: E402

# ======== Settings ========
DATA_CONFIG_PATH = Path("/home/opxinterfacepc/Desktop/customer-cqt-wilkowski/observe-work/configuration/DATA_CONFIG_CQT.json")
X_EL = "row_AOD_1"   # X tone: DATA_CONFIG columns (configuration.py's "row" element, port 3)
Y_EL = "col_AOD_1"   # Y tone: DATA_CONFIG rows (configuration.py's "col" element, port 4)

# Fine scan around every DATA_CONFIG site frequency. 1 site ~ 670 kHz, so +-300 kHz covers almost
# half a site each way: the SLM spot is found even if DATA_CONFIG is off by up to ~half a site.
OFFSETS_KHZ = np.arange(-300, 301, 20)   # kHz, 31 steps per site
HOLD_ROW = 10        # DATA_CONFIG row the Y tone sits on during the column scan (centre of 21)
HOLD_COL = 10        # DATA_CONFIG column the X tone sits on during the row scan (centre of 21)
SCAN_ROWS = True     # step 1
SCAN_COLS = True     # step 2

# Timing of one step. The tones are on for HOLD_MS; Python grabs its frame SETTLE_MS after resuming.
HOLD_MS = 200        # ms, tones on per step (must cover settle + frame grab, checked below)
SETTLE_MS = 30       # ms, wait after resume before the frame (RF on, AOD acoustic fill, old frames out)

# Ximea camera
CAMERA_SERIAL = None       # None = the only connected Ximea; else its serial number (string)
EXPOSURE_US = 2000         # us. Lower it if the overlap spot saturates (a warning is printed)
GAIN_DB = 0.0
CAMERA_ROI = None          # None = full sensor; else ROI(width, height, offset_x, offset_y) in pixels

# A peak counts as an overlap only if it stands this much above the median of its scan (fraction).
MIN_CONTRAST = 0.10

assert HOLD_MS >= SETTLE_MS + 3 * EXPOSURE_US / 1e3 + 50, "HOLD_MS too short for settle + frame grab"
HOLD_CYCLES = int(HOLD_MS * 1e6 / 4)   # play() duration is in 4 ns clock cycles

data_config = json.loads(DATA_CONFIG_PATH.read_text())
ROW_FREQS = np.array(data_config["tweezer_row_location"], dtype=float)      # Hz, Y tone
COL_FREQS = np.array(data_config["tweezer_column_location"], dtype=float)   # Hz, X tone
print(f"{len(ROW_FREQS)} rows {ROW_FREQS[0] / 1e6:.4f}-{ROW_FREQS[-1] / 1e6:.4f} MHz, "
      f"{len(COL_FREQS)} cols {COL_FREQS[0] / 1e6:.4f}-{COL_FREQS[-1] / 1e6:.4f} MHz, "
      f"{len(OFFSETS_KHZ)} offsets {OFFSETS_KHZ[0]}..{OFFSETS_KHZ[-1]} kHz")

OUT_DIR = Path(__file__).parent / "Data" / "freq_map" / time.strftime("%Y%m%d_%H%M%S")
OUT_DIR.mkdir(parents=True, exist_ok=True)


###################
# The QUA program #
###################
def scan_program(scan_el, scan_freqs_hz, hold_el, hold_freq_hz):
    """Step scan_el through scan_freqs_hz with hold_el fixed; pause before every step for the camera."""
    with program() as prog:
        freqs = declare(int, value=[int(round(f)) for f in scan_freqs_hz])
        i = declare(int)
        update_frequency(hold_el, int(round(hold_freq_hz)))
        with for_(i, 0, i < len(scan_freqs_hz), i + 1):
            update_frequency(scan_el, freqs[i])
            align(scan_el, hold_el)
            pause()   # AOD off here: Python resumes when it is ready for the next frame
            play("const", scan_el, duration=HOLD_CYCLES)
            play("const", hold_el, duration=HOLD_CYCLES)
    return prog


#################
# Camera helpers #
#################
def smooth(frame):
    """3x3 box average: one hot pixel can't win the peak search."""
    f = frame.astype(float)
    p = np.pad(f, 1, mode="edge")
    return sum(p[1 + dy:1 + dy + f.shape[0], 1 + dx:1 + dx + f.shape[1]]
               for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9


def grab(camera):
    """A fresh frame: the first one may have started exposing before the RF changed, so drop it."""
    camera.get_frame()
    return camera.get_frame()


def aod_spot_brightness(frame, background):
    """(brightness, y, x) at the AOD spot.

    The AOD spot is where the frame differs most from the SLM-only background; its brightness is read
    from the raw frame there, so it includes the SLM light under it and peaks on overlap.
    """
    diff = smooth(frame) - smooth(background)
    y, x = np.unravel_index(np.argmax(diff), diff.shape)
    return float(smooth(frame)[y, x]), int(y), int(x)


def find_peak(offsets_khz, brightness):
    """Best offset (kHz, 3-point parabola around the maximum) and contrast (peak / median - 1)."""
    b = np.asarray(brightness, float)
    k = int(np.argmax(b))
    best = float(offsets_khz[k])
    if 0 < k < len(b) - 1:
        denom = b[k - 1] - 2 * b[k] + b[k + 1]
        if denom < 0:
            step = offsets_khz[1] - offsets_khz[0]
            best += 0.5 * (b[k - 1] - b[k + 1]) / denom * step
    contrast = b[k] / max(np.median(b), 1e-9) - 1
    return best, float(contrast)


#############
# One scan  #
#############
def run_scan(qm, camera, name, scan_el, site_freqs, hold_el, hold_freq):
    """Scan every site of one axis; returns per-site best offset (kHz) and contrast."""
    n_sites, n_off = len(site_freqs), len(OFFSETS_KHZ)
    scan_freqs = (site_freqs[:, None] + OFFSETS_KHZ[None, :] * 1e3).ravel()   # site-major order
    print(f"\n=== {name} scan: {n_sites} sites x {n_off} offsets = {len(scan_freqs)} frames, "
          f"~{len(scan_freqs) * (HOLD_MS + 20) / 1e3 / 60:.1f} min. {hold_el} held at {hold_freq / 1e6:.4f} MHz ===")

    job = qm.execute(scan_program(scan_el, scan_freqs, hold_el, hold_freq))
    brightness = np.zeros(len(scan_freqs))
    spot_yx = np.zeros((len(scan_freqs), 2), int)
    background = None
    saturated = 0
    try:
        for k in range(len(scan_freqs)):
            while not job.is_paused():   # wait for the OPX to finish the previous step
                time.sleep(0.002)
            if background is None:
                background = grab(camera)   # AOD off: SLM light only
            job.resume()
            time.sleep(SETTLE_MS / 1e3)
            frame = grab(camera)
            saturated += int(frame.max() >= np.iinfo(frame.dtype).max)
            brightness[k], y, x = aod_spot_brightness(frame, background)
            spot_yx[k] = (y, x)   # camera pixel of the AOD spot: the frequency -> position map
            if (k + 1) % n_off == 0:
                print(f"  {name} {k // n_off:2d} done")
    finally:
        job.cancel()   # stop the tones also on Ctrl+C / errors
    if saturated:
        print(f"WARNING: {saturated} of {len(scan_freqs)} frames saturated: lower EXPOSURE_US, the peak may be flat-topped")

    brightness = brightness.reshape(n_sites, n_off)
    best_khz, contrast = np.zeros(n_sites), np.zeros(n_sites)
    for s in range(n_sites):
        best_khz[s], contrast[s] = find_peak(OFFSETS_KHZ, brightness[s])
    np.savez(OUT_DIR / f"{name}_scan.npz", site_freqs_hz=site_freqs, offsets_khz=OFFSETS_KHZ,
             brightness=brightness, spot_yx=spot_yx.reshape(n_sites, n_off, 2), background=background,
             best_khz=best_khz, contrast=contrast, hold_freq_hz=hold_freq)
    return best_khz, contrast, brightness


def summarise(name, site_freqs, best_khz, contrast, brightness):
    """Print per-site corrections + an evenly spaced fit, save a plot, return the result dict."""
    ok = contrast >= MIN_CONTRAST
    print(f"\n{name}: site  DATA_CONFIG (MHz)  best offset (kHz)  contrast")
    for s in range(len(site_freqs)):
        flag = "" if ok[s] else "   <- no clear overlap, kept DATA_CONFIG value"
        print(f"  {s:3d}   {site_freqs[s] / 1e6:10.4f}   {best_khz[s]:+8.1f}   {contrast[s]:6.2f}{flag}")
    per_site = np.where(ok, site_freqs + best_khz * 1e3, site_freqs)
    result = {"per_site_hz": [int(round(f)) for f in per_site],
              "best_offset_khz": best_khz.round(1).tolist(), "contrast": contrast.round(3).tolist()}
    if ok.sum() >= 2:
        idx = np.arange(len(site_freqs))
        slope, start = np.polyfit(idx[ok], per_site[ok], 1)   # Hz per site, Hz at site 0
        fit = start + slope * idx
        result["evenly_spaced_hz"] = [int(round(f)) for f in fit]
        print(f"{name} evenly spaced fit: start {fit[0]:.0f} Hz, end {fit[-1]:.0f} Hz, spacing {slope:.0f} Hz "
              f"(residual rms {np.std(per_site[ok] - fit[ok]) / 1e3:.1f} kHz over {ok.sum()} sites)")
    else:
        print(f"WARNING: {name}: fewer than 2 sites overlapped. Check the held tone first (it may sit between "
              f"SLM spots), or widen OFFSETS_KHZ.")

    n = len(site_freqs)
    cols = int(np.ceil(np.sqrt(n)))
    fig, axes = plt.subplots(int(np.ceil(n / cols)), cols, figsize=(2.4 * cols, 1.8 * np.ceil(n / cols)),
                             sharex=True, squeeze=False)
    for s, ax in enumerate(axes.flat):
        if s >= n:
            ax.axis("off")
            continue
        ax.plot(OFFSETS_KHZ, brightness[s], ".-", lw=1, ms=3)
        if ok[s]:
            ax.axvline(best_khz[s], color="r", lw=1)
        ax.set_title(f"{name} {s}: {best_khz[s]:+.0f} kHz" if ok[s] else f"{name} {s}: none", fontsize=8)
        ax.tick_params(labelsize=6)
    fig.supxlabel("offset from DATA_CONFIG (kHz)")
    fig.supylabel("brightness at AOD spot")
    fig.tight_layout()
    fig.savefig(OUT_DIR / f"{name}_scan.png", dpi=110)
    return result


#####################################
#  Open Communication with the QOP  #
#####################################
qmm = QuantumMachinesManager(host=qop_ip, cluster_name=cluster_name, timeout=300)
qm = qmm.open_qm(config, close_other_machines=True)

camera = XimeaCamera(serial=CAMERA_SERIAL)
camera.open()
roi = CAMERA_ROI or ROI(width=camera._cam.get_width_maximum(), height=camera._cam.get_height_maximum())
camera.configure(CameraConfig(roi=roi, exposure_us=EXPOSURE_US, gain=GAIN_DB, image_format="mono8"))
camera.start_acquisition()

results = {"data_config": str(DATA_CONFIG_PATH), "offsets_khz": OFFSETS_KHZ.tolist(),
           "hold_row": HOLD_ROW, "hold_col": HOLD_COL}
try:
    hold_row_freq = ROW_FREQS[HOLD_ROW]
    if SCAN_ROWS:
        best, contrast, brightness = run_scan(qm, camera, "row", Y_EL, ROW_FREQS, X_EL, COL_FREQS[HOLD_COL])
        results["rows"] = summarise("row", ROW_FREQS, best, contrast, brightness)
        hold_row_freq = results["rows"]["per_site_hz"][HOLD_ROW]   # column scan on the row just found
    if SCAN_COLS:
        best, contrast, brightness = run_scan(qm, camera, "col", X_EL, COL_FREQS, Y_EL, hold_row_freq)
        results["cols"] = summarise("col", COL_FREQS, best, contrast, brightness)
finally:
    camera.stop_acquisition()
    camera.close()
    (OUT_DIR / "results.json").write_text(json.dumps(results, indent=1))
    print(f"\nSaved to {OUT_DIR}")

for axis, key in (("rows", "tweezer_row_location"), ("cols", "tweezer_column_location")):
    if axis in results and "evenly_spaced_hz" in results[axis]:
        print(f'\nSuggested "{key}" (evenly spaced fit, NOT written to DATA_CONFIG):\n{results[axis]["evenly_spaced_hz"]}')
plt.show()
# %%
