"""AodSlmTransferExperiment: SLM -> AOD pickup calibration, to find the AOD frequencies that overlap the SLM.

Per shot (ARTIQ tof_tweezer_sequence, 2 pulses back per shot, SLM on all the time):
  AOD off -> "go" to ARTIQ -> MOT / PGC / tweezer load (atoms load into the SLM only) -> image 1
  -> ARTIQ pulse "frame 1 ready" -> OPX ramps the AOD up on SLM row ROW, columns START_COLS, offset by
  (dx, dy) from the DataConfig grid -> chirps the Y tone to half a row (between two SLM rows) -> image 2
  -> ARTIQ pulse "shot done" -> OPX ramps the tones down.
An atom seen at the parking spot in image 2 was picked up; one still on the SLM site was not.
Each shot uses the next (dx, dy) of the OFFSETS_X_KHZ x OFFSETS_Y_KHZ grid, cycling. The pickup
probability vs (dx, dy) peaks where the AOD tweezer overlaps the SLM trap.
"""

import os

from generated.qua.modules.aod_slm_transfer_experiment import \
    AodSlmTransferExperiment as AodSlmTransferExperimentBase
from qm.qua import (Cast, align, assign, declare, for_, frame_rotation_2pi, if_, play, ramp_to_zero,
                    update_frequency, wait, wait_for_trigger)

from cqt.impl.aod_move_experiment import AodMoveExperiment
from configuration import DataConfig, newman_phases_2pi, segment_length, y_tweezer_elements
from qm_runtime.qua.debug import INFO, qm_debug
from qua_macros.long_wait import long_wait

# ======== All AOD settings of the SLM pickup scan: set them here only ========
# aod_slm_transfer_test.py reads X_AMP, Y_AMP, ROW and COLS from this file as text (they must reach the OPX
# config before it loads), so keep these as plain numbers / lists. The AOD move test and the TOF sort keep
# X/Y_TONE_AMPLITUDE from cqt/configuration/OPX_CQT.py.
X_AMP = 0.49    # V per X tone. The X tones share one amplifier: peak ~2.9 x X_AMP for 5 tones (Newman phases)
Y_AMP = 0.03     # V, the single Y tone. Trap depth ~ (X_AMP x Y_AMP)^2
ROW = 0          # SLM row the AOD picks up from (one Y tone)
# All rows in one run: shot n uses row ROWS[n % len(ROWS)] (rows interleaved, so slow drifts hit every row
# alike); the (dx, dy) offset steps once every row has had a shot. ROWS = [ROW] = the old one-row scan.
# num_shots should be a multiple of len(ROWS) x number of offsets. aod_slm_alignment_loop.py uses ROW only.
# ROWS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
# ROWS = [ROW]   # single-row offset scan
# Row check: first, middle and last row -> row offset, its slope over the grid, and whether the spacing is straight.
ROWS = [6]
COLS = [0,5,10,15,20]#number of X tones = len(COLS), at most X_TWEEZERS = 7
# True: a line along Y -- one Y tone per row in ROWS, all on at once, on the single column COLS[0] (one X tone);
# the X tone moves half a column to park (the Y tones stay on their rows). Multitone phases go on the Y tones.
# Y_AMP is then per Y tone: keep len(ROWS) x Y_AMP under ~0.49 V.
# Several columns in COLS: aod_slm_transfer_test.py runs the line on each column in turn, one run and folder each.
# False: one row per shot (ROWS interleaved), one X tone per column in COLS, the Y tone moves half a row.
# ROW_LINE = True
ROW_LINE = False   # False = several X tones at once (a line across columns); True = the Y-tone line above
# Used when ROW_LINE = False. The X tones add up on one port, so X is low and Y high (the reverse of the Y-tone line).
COL_LINE_COLS = [0, 5, 10, 15, 20]   # X tones played together, on each row in ROWS in turn
COL_LINE_X_AMP = 0.08  # V per X tone: len(COL_LINE_COLS) x this must stay under 0.49 V
COL_LINE_Y_AMP = 0.45   # V, the single Y tone
if not ROW_LINE:
    COLS = COL_LINE_COLS
# Scan grid of AOD frequency offsets from the DataConfig site frequencies (kHz). 1 site ~ 670 kHz.
# One (dx, dy) per shot, cycling: shots = repeats x len(X) x len(Y), e.g. 25 points -> num_shots >= 250.
# OFFSETS_X_KHZ = [0]   # X tones = columns
# OFFSETS_Y_KHZ = [0]   # Y tone = rows
# Row calibration: dy scan on every row (run 19:13: dy +-200 kHz already gives ~0 % back, so stay within +-100).
# 11 rows x 5 dy = 55 points -> num_shots 550 (10 per point, ~16 min). Columns next: swap the two lists.
# OFFSETS_X_KHZ = [-50]                       # X tones = columns
OFFSETS_X_KHZ = [0]   # the -50 kHz is now in DATA_CONFIG tweezer_column_location: keep 0 or it counts twice
# OFFSETS_Y_KHZ = [0]   # Y tone = rows
# Single-row dy scan on ROW: 5 points, num_shots a multiple [of 5 in the ARTIQ yaml (100 -> 20 per point).
# OFFSETS_Y_KHZ = [0]   # Y tone = rows
# Row check: wider than one row (~673 kHz) so a whole-row shift shows up, in steps finer than the ~+-100 kHz
# pickup peak. 3 rows x 15 dy = 45 points -> num_shots 450 (10 per point).
# OFFSETS_Y_KHZ = [-45]
OFFSETS_Y_KHZ = [0]   # the -45 kHz is now in DATA_CONFIG tweezer_row_location: keep 0 or it counts twice
# Row / column scan switch: "row" scans dy (Y tones) over SCAN_OFFSETS_KHZ, "col" scans dx (X tones) over it,
# "off" plays OFFSETS_X_KHZ / OFFSETS_Y_KHZ above as they are. The axis not scanned keeps its value from above.
# num_shots in the ARTIQ yaml should be a multiple of len(SCAN_OFFSETS_KHZ).
SCAN_AXIS = "off"
SCAN_OFFSETS_KHZ = [0]
assert SCAN_AXIS in ("off", "row", "col"), 'SCAN_AXIS must be "off", "row" or "col"'
if SCAN_AXIS == "row":
    OFFSETS_Y_KHZ = SCAN_OFFSETS_KHZ
elif SCAN_AXIS == "col":
    OFFSETS_X_KHZ = SCAN_OFFSETS_KHZ
# Spacing scan of the multitone axis (Y tones in ROW_LINE, else X tones), kHz added per tone step: tone i plays
# its DataConfig frequency + i x ds, so the first tone (row ROWS[0] / column COLS[0]) stays put and the line
# stretches or shrinks away from it. Best ds -> new step = DataConfig step + ds. [0] = no spacing scan. The last
# tone moves (len - 1) x ds = 10 x ds for 11 tones: keep that inside the ~+-100 kHz pickup peak, e.g. [-10, -5, 0, 5, 10].
# Shots cycle offsets first, then spacings: num_shots a multiple of len(SPACINGS_KHZ) x offsets (x rows).
SPACINGS_KHZ = [0]
# How far the AOD moves to park after pickup (and back on the round trip): None = half a site (X half a column in
# ROW_LINE, else Y half a row), parked between two SLM sites. A number = that many kHz instead. Below ~1/3 site
# (~200 kHz) the parked atom still sits on its SLM site in image 2, so the analysis scores round-trip survival
# (loaded -> back on its site in image 3) instead of "left the site in image 2".
PARK_KHZ = 300
MOVE_TIME_US = 100          # pickup move: half a row in this time (minimal jerk)
# Round trip: after image 2 (atom parked in the AOD) move back, ramp the AOD down so the SLM takes the atom
# back, then image 3 (AOD off): survival = back on the SLM site. Needs 3 entries in tof_list in the ARTIQ yaml,
# e.g. [10.0e-3, 110.0e-3, 210.0e-3]. False = pickup only, 2 images.
ROUND_TRIP = True
# Phases of the X tones, which share one amplifier. "off": all 0 (peak = len(COLS) x X_AMP).
# "newman": textbook pi k^2 / N (5 tones: peak 2.94 x). "optimised": searched for the frequencies actually played,
# lowest peak (5 tones: 2.74 x). Runs 14:14 / 14:16 lost every atom with "newman" - compare against "off".
# Or a list, one phase per tone in units of 2 pi, e.g. the best set from aod_phase_search.py: [0.0, 0.97, ...].
PHASES = "optimised"
CHIRP_LATENCY_CC = 41         # clock cycles per 1 us chirp segment for the chirp-rate maths (as AodMoveExperiment)
SHOT_GAP_CYCLES = int(200e6 / 4)   # 200 ms between shots
# Not here (shared by every experiment, in cqt/configuration/OPX_CQT.py): rampup_length / rampdown_length (600 us).


def multitone_peak(freqs_hz, phases_2pi) -> float:
    """Peak of the summed tones relative to one tone (equal amplitudes), from the beat envelope.

    The carrier (~70 MHz) only fills in under the envelope, so the peak is the envelope maximum of
    sum exp(i (2 pi (f_k - f_0) t + 2 pi phase_k)), sampled over 10 periods of the smallest spacing.
    """
    import numpy as np

    df = np.asarray(freqs_hz, float) - freqs_hz[0]
    spacing = np.min(np.diff(np.sort(freqs_hz))) if len(freqs_hz) > 1 else 1.0
    t = np.linspace(0, 10 / spacing, 8000)
    return float(np.abs(np.exp(1j * 2 * np.pi * (np.outer(t, df) + np.asarray(phases_2pi))).sum(1)).max())


def optimised_phases_2pi(freqs_hz, restarts=40):
    """Tone phases (units of 2 pi) that minimise multitone_peak for these frequencies. Deterministic (fixed seed)."""
    import numpy as np
    from scipy.optimize import minimize

    n = len(freqs_hz)
    if n < 2:
        return [0.0] * n
    rng = np.random.default_rng(0)
    start = (np.arange(n) ** 2 / (2 * n))[1:]   # Newman as the first start, then random ones
    best = None
    for i in range(restarts):
        x0 = start if i == 0 else rng.uniform(0, 1, n - 1)
        res = minimize(lambda p: multitone_peak(freqs_hz, np.r_[0, p]), x0, method="Nelder-Mead",
                       options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 3000})
        if best is None or res.fun < best.fun:
            best = res
    return np.mod(np.r_[0, best.x], 1).tolist()   # first tone fixed at 0: only relative phases matter


# Phases found once per tone setting are saved here and reused, so the search only runs for new frequencies.
# Delete the file (or one entry) to search again.
PHASE_CACHE = os.path.join(os.path.dirname(__file__), "..", "..", "data", "optimised_phases.json")


def cached_optimised_phases_2pi(freqs_hz):
    """optimised_phases_2pi, but looked up in PHASE_CACHE first (key = the tone frequencies in Hz)."""
    import json

    key = ",".join(str(int(round(f))) for f in freqs_hz)
    cache = json.load(open(PHASE_CACHE)) if os.path.exists(PHASE_CACHE) else {}
    if key in cache:
        print(f"X tone phases: reusing the saved optimised set for these {len(freqs_hz)} tones ({PHASE_CACHE})")
        return cache[key]
    cache[key] = optimised_phases_2pi(freqs_hz)
    os.makedirs(os.path.dirname(PHASE_CACHE), exist_ok=True)
    with open(PHASE_CACHE, "w") as f:
        json.dump(cache, f, indent=1)
    print(f"X tone phases: optimised set saved to {PHASE_CACHE}")
    return cache[key]


class AodSlmTransferExperiment(AodSlmTransferExperimentBase):
    num_shots = AodMoveExperiment.num_shots   # from the ARTIQ yaml, same as the AOD move test
    # # AOD tweezers on SLM row ROW, columns START_COLS (indices into DATA_CONFIG, same as AodMoveExperiment).
    # # aod_slm_alignment_loop.py sets them per scan through these environment variables.
    # ROW = int(os.environ.get("SLM_ALIGN_ROW", 5))
    # START_COLS = [int(c) for c in os.environ.get("SLM_ALIGN_COLS", "1,2,3,4,5").split(",")]
    # # Scan grid of AOD frequency offsets from the DataConfig site frequencies (kHz). 1 site ~ 670 kHz.
    # # One (dx, dy) per shot, cycling: shots = repeats x len(X) x len(Y), e.g. 25 points -> num_shots >= 250.
    # OFFSETS_X_KHZ = [-200, -100, 0, 100, 200]   # X tones = columns
    # OFFSETS_Y_KHZ = [-200, -100, 0, 100, 200]   # Y tone = rows
    # MOVE_TIME_US = 200   # pickup move: half a row in this time (minimal jerk)
    # The settings above the class; the full raster in aod_slm_alignment_loop.py overrides ROW / COLS per scan.
    ROWS = [int(os.environ["SLM_ALIGN_ROW"])] if os.environ.get("SLM_ALIGN_ROW") else ROWS   # loop: one row
    ROW_LINE = ROW_LINE
    ROW = int(os.environ.get("SLM_ALIGN_ROW", ROW))
    START_COLS = [int(c) for c in os.environ.get("SLM_ALIGN_COLS", ",".join(map(str, COLS))).split(",")]
    OFFSETS_X_KHZ = OFFSETS_X_KHZ
    OFFSETS_Y_KHZ = OFFSETS_Y_KHZ
    SPACINGS_KHZ = SPACINGS_KHZ
    PARK_KHZ = PARK_KHZ
    MOVE_TIME_US = MOVE_TIME_US
    ROUND_TRIP = ROUND_TRIP
    # PHASES = PHASES
    # aod_phase_search.py tries phase sets through this environment variable ("0,0.97,0.585,..."), else the setting.
    PHASES = ([float(p) for p in os.environ["SLM_PHASES"].split(",")] if os.environ.get("SLM_PHASES") else PHASES)
    # Used by the reused AodMoveExperiment methods: one move towards ROW + 1, chirp latency as calibrated there.
    # The last row has no row + 1, so it parks half a row towards ROW - 1 instead.
    SHIFT_ROWS = 1 if ROW + 1 < len(DataConfig["tweezer_row_location"]) else -1
    NUM_MOVES = 1
    # CHIRP_LATENCY_CC = AodMoveExperiment.CHIRP_LATENCY_CC
    # SHOT_GAP_CYCLES = AodMoveExperiment.SHOT_GAP_CYCLES
    CHIRP_LATENCY_CC = CHIRP_LATENCY_CC
    SHOT_GAP_CYCLES = SHOT_GAP_CYCLES

    @classmethod
    def offsets_hz(cls):
        """(dx, dy) in Hz of every scan point; shot n uses point n % len(...)."""
        return [(int(x * 1e3), int(y * 1e3)) for y in cls.OFFSETS_Y_KHZ for x in cls.OFFSETS_X_KHZ]

    @classmethod
    def scan_points(cls):
        """(row, dx, dy, ds) of every shot in the cycle: row changes every shot, the offset every len(ROWS) shots,
        the spacing ds (Hz per tone step) once every offset has been done.
        ROW_LINE: every shot has all rows, so the offset steps every shot (row = ROWS[0], for its parking jump)."""
        spacings = [int(s * 1e3) for s in cls.SPACINGS_KHZ]
        if cls.ROW_LINE:
            return [(cls.ROWS[0], dx, dy, ds) for ds in spacings for dx, dy in cls.offsets_hz()]
        return [(r, dx, dy, ds) for ds in spacings for dx, dy in cls.offsets_hz() for r in cls.ROWS]

    def config(self):
        from configuration import config
        return config

    def declarations(self):
        AodMoveExperiment.declarations(self)   # tones, rows/cols frequencies, chirp variables
        # points = self.offsets_hz()
        # self.dx_list = declare(int, value=[dx for dx, _ in points])
        # self.dy_list = declare(int, value=[dy for _, dy in points])
        # self.k = declare(int, value=0)   # scan point of this shot
        # self.dx = declare(int)
        # self.dy = declare(int)
        # self.half_row = int((self.f_row_end - self.f_row_start) / 2)   # parking spot: between rows ROW and ROW + 1
        rows = DataConfig["tweezer_row_location"]
        # Parking spot of row r: half a row towards r + 1 (the last row: towards r - 1, so half_row < 0).
        half = {r: int((rows[r + 1 if r + 1 < len(rows) else r - 1] - rows[r]) / 2) for r in self.ROWS}
        if self.PARK_KHZ is not None:   # fixed park distance instead of half a row
            half = {r: int(self.PARK_KHZ * 1e3) for r in self.ROWS}
        points = self.scan_points()
        self.dx_list = declare(int, value=[dx for _, dx, _, _ in points])
        self.dy_list = declare(int, value=[dy for _, _, dy, _ in points])
        self.ds_list = declare(int, value=[ds for _, _, _, ds in points])
        self.f_row_list = declare(int, value=[int(rows[r]) for r, _, _, _ in points])
        self.half_row_list = declare(int, value=[half[r] for r, _, _, _ in points])
        self.ds = declare(int)   # this shot's extra spacing, Hz per tone step
        self.k = declare(int, value=0)   # scan point of this shot
        self.dx = declare(int)
        self.dy = declare(int)
        self.f_row = declare(int)      # Y frequency of this shot's SLM row
        self.half_row = declare(int)   # this row's parking jump (Hz)
        # The Y tones played: one per row in ROWS (ROW_LINE), else the single tone that steps through ROWS.
        if self.ROW_LINE:
            assert len(self.ROWS) <= len(y_tweezer_elements), (
                f"{len(self.ROWS)} Y tones need Y_TWEEZERS >= {len(self.ROWS)} in OPX_CQT.py")
            assert len(self.START_COLS) == 1, "ROW_LINE: one X tone, so COLS must hold one column"
            self.y_els = y_tweezer_elements[:len(self.ROWS)]
            self.f_rows = [int(rows[r]) for r in self.ROWS]
            # Parking spot: half a column towards COLS[0] + 1 (the last column: towards COLS[0] - 1).
            cols, c = DataConfig["tweezer_column_location"], self.START_COLS[0]
            self.half_col = int((cols[c + 1 if c + 1 < len(cols) else c - 1] - cols[c]) / 2)
            if self.PARK_KHZ is not None:   # fixed park distance instead of half a column
                self.half_col = int(self.PARK_KHZ * 1e3)
        else:
            self.y_els = [self.y_el]

    def run(self):
        # Newman phases on the X tones (as AodMoveExperiment): in phase, the tones peak at len(COLS) x X_AMP on the
        # shared X amplifier (5 tones: 5x); with these ~2.9x, so weaker intermodulation ghost tweezers.
        # Once only: frame rotations add up. Phases for the tones actually played.
        # OFF for now: with them (runs 14:14, 14:16) every picked atom was lost in all 5 columns; without them
        # columns 2-4 picked up fine. Turn back on only after a run without them confirms they are the cause.
        # for phase, el in zip(newman_phases_2pi(len(self.x_els)), self.x_els):
        #     frame_rotation_2pi(float(phase), el)
        # Phases of the multitone axis (X tones, or the Y tones in ROW_LINE) from PHASES (Python, at build time).
        tone_els, tone_fs, axis = (self.y_els, self.f_rows, "Y") if self.ROW_LINE else (self.x_els, self.f_cols, "X")
        if self.PHASES == "newman":
            phases = newman_phases_2pi(len(tone_els))
        elif self.PHASES == "optimised":
            # phases = optimised_phases_2pi(self.f_cols)
            phases = cached_optimised_phases_2pi(tone_fs)   # searched once per tone setting, then reused
        else:
            phases = [0.0] * len(tone_els)
        print(f"{axis} tone phases ({self.PHASES}, units of 2 pi): {[round(float(p), 3) for p in phases]}, "
              f"peak {multitone_peak(tone_fs, phases):.2f} x one tone")
        spacings = {b - a for a, b in zip(sorted(tone_fs), sorted(tone_fs)[1:])}
        if len(spacings) > 1:   # phases only fix the peak while the beat pattern repeats exactly
            print(f"WARNING: {axis} tones are not evenly spaced ({sorted(spacings)} Hz): their relative phases drift, "
                  f"so within ~1 / (spacing difference) the tones line up again and any phase choice stops helping.")
        if self.PHASES != "off":
            for phase, el in zip(phases, tone_els):
                frame_rotation_2pi(float(phase), el)
        wait(int(5e9 / 4), "artiq_trigger")   # let ARTIQ compile and open its gate before the first go
        with for_(self.n, 0, self.n < self.num_shots, self.n + 1):
            assign(self.dx, self.dx_list[self.k])
            assign(self.dy, self.dy_list[self.k])
            assign(self.ds, self.ds_list[self.k])
            assign(self.f_row, self.f_row_list[self.k])
            assign(self.half_row, self.half_row_list[self.k])
            qm_debug(INFO, "shot start n=", self.n)
            self.observe.arm()
            play("pulse", "artiq_trigger")   # go: AOD is off, so atoms load into the SLM only
            wait_for_trigger("y_tweezer_1")   # ARTIQ: image 1 exposed (SLM occupancy)
            align()
            h = self.observe.start_readout()
            assign(self.num_actions, h.result())   # only to pull frame 1 through Observe
            self.discard_actions()
            self.observe.arm()   # every start_readout() needs its own arm()
            # Pickup: ramp the AOD up on top of the SLM sites, offset by (dx, dy). rampup takes rampup_length.
            # The multitone axis also gets the spacing scan: tone i + i x ds (the first tone stays put).
            for i, (el, f) in enumerate(zip(self.x_els, self.f_cols)):
                step = 0 if self.ROW_LINE else i
                update_frequency(el, f + self.dx + step * self.ds)
                play("rampup", el)
            # update_frequency(self.y_el, self.f_row_start + self.dy)
            if self.ROW_LINE:   # one Y tone per row, all at once
                for i, (el, f) in enumerate(zip(self.y_els, self.f_rows)):
                    update_frequency(el, f + self.dy + i * self.ds)
                    play("rampup", el)
            else:
                update_frequency(self.y_el, self.f_row + self.dy)   # this shot's row
                play("rampup", self.y_el)
            align()   # all tones at full depth before the move
            # Park at the same spot for every offset, so it never lands within a few px of an SLM site.
            if self.ROW_LINE:   # the X tone moves half a column; the Y tones stay on their rows
                assign(self.df, self.half_col - self.dx)
                self.chirp_tones(self.x_els)
                update_frequency(self.x_els[0], self.f_cols[0] + self.half_col, keep_phase=True)
            else:
                assign(self.df, self.half_row - self.dy)
                self.chirp_y()
                # update_frequency(self.y_el, self.f_row_start + self.half_row, keep_phase=True)
                update_frequency(self.y_el, self.f_row + self.half_row, keep_phase=True)
            qm_debug(INFO, "parked", self.n)
            # wait_for_trigger("y_tweezer_1")   # ARTIQ: shot done (image 2 taken, AOD still on)
            wait_for_trigger("y_tweezer_1")   # ARTIQ: image 2 taken, AOD still on (round trip: "image 2 ready")
            h2 = self.observe.start_readout()
            assign(self.num_actions, h2.result())
            self.discard_actions()
            align()
            # for el in self.x_els:
            #     play("rampdown", el)
            #     ramp_to_zero(el)
            # play("rampdown", self.y_el)
            # ramp_to_zero(self.y_el)
            if self.ROUND_TRIP:   # Python-level switch: decides which QUA is compiled, not a run-time branch
                self.observe.arm()   # for frame 3
                # Back to the pickup frequency, then release the atom into the SLM trap under it.
                if self.ROW_LINE:
                    assign(self.df, self.dx - self.half_col)
                    self.chirp_tones(self.x_els)
                    update_frequency(self.x_els[0], self.f_cols[0] + self.dx, keep_phase=True)
                else:
                    assign(self.df, self.dy - self.half_row)
                    self.chirp_y()
                    # update_frequency(self.y_el, self.f_row_start + self.dy, keep_phase=True)
                    update_frequency(self.y_el, self.f_row + self.dy, keep_phase=True)
                align()
                self.aod_off()   # rampdown_length: slow enough for the SLM to take the atom back
                qm_debug(INFO, "released", self.n)
                wait_for_trigger("y_tweezer_1")   # ARTIQ: shot done (image 3 taken, AOD off)
                h3 = self.observe.start_readout()
                assign(self.num_actions, h3.result())
                self.discard_actions()
                align()
            else:
                self.aod_off()
            long_wait(self.SHOT_GAP_CYCLES, "artiq_trigger")
            assign(self.k, self.k + 1)
            # with if_(self.k == len(self.offsets_hz())):
            with if_(self.k == len(self.scan_points())):
                assign(self.k, 0)

    def aod_off(self) -> None:
        """Ramp every AOD tone down to zero. Once per shot only: on a tone already at 0, rampdown would
        swing it to -A (sticky), i.e. switch the tweezer back on."""
        for el in self.x_els:
            play("rampdown", el)   # 0 -> -A on top of the held +A
            ramp_to_zero(el)       # clear what is left
        for el in self.y_els:
            play("rampdown", el)
            ramp_to_zero(el)

    def chirp_tones(self, els) -> None:
        """AodMoveExperiment.chirp_y's minimal-jerk chirp by self.df, played on the given tones instead of the
        Y tone (each tone has its own core, so several move together)."""
        steps = int(self.MOVE_TIME_US * 1000 // segment_length) + 1
        play_ns = segment_length - 4 * self.CHIRP_LATENCY_CC
        scaling_mhz_ns = 30 * 1e3 / (steps * segment_length)
        with for_(self.tau, 1 / steps, self.tau < (1 - 0.5 / steps), self.tau + 1 / steps):
            assign(self.tau2, self.tau * self.tau)
            assign(self.shape, scaling_mhz_ns * self.tau2 * (1 - 2 * self.tau + self.tau2))
            assign(self.chirp_rate, Cast.mul_int_by_fixed(self.df, self.shape))
            for el in els:
                play("hold", el, duration=play_ns // 4, chirp=(self.chirp_rate, "mHz/nsec"), continue_chirp=True)
        for el in els:
            play("hold", el, duration=4, chirp=(0, "mHz/nsec"), continue_chirp=False)

    # Same QUA as the AOD move test: drain Observe's plan, and the minimal-jerk chirp of the Y tone by self.df.
    discard_actions = AodMoveExperiment.discard_actions
    chirp_y = AodMoveExperiment.chirp_y
