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
from qm.qua import (align, assign, declare, for_, frame_rotation_2pi, if_, play, ramp_to_zero, update_frequency,
                    wait, wait_for_trigger)

from app.impl.aod_move_experiment import AodMoveExperiment
from configuration import DataConfig, newman_phases_2pi
from qm_runtime.qua.debug import INFO, qm_debug
from qua_macros.long_wait import long_wait

# ======== All AOD settings of the SLM pickup scan: set them here only ========
# aod_slm_transfer_test.py reads X_AMP, Y_AMP, ROW and COLS from this file as text (they must reach the OPX
# config before it loads), so keep these as plain numbers / lists. The AOD move test and the TOF sort keep
# x_amp / y_amp from app/impl/aod_move_experiment.py.
X_AMP = 0.04      # V per X tone. The X tones share one amplifier: peak ~2.9 x X_AMP for 5 tones (Newman phases)
Y_AMP = 0.4       # V, the single Y tone. Trap depth ~ (X_AMP x Y_AMP)^2
ROW = 6           # SLM row the AOD picks up from (one Y tone)
# All rows in one run: shot n uses row ROWS[n % len(ROWS)] (rows interleaved, so slow drifts hit every row
# alike); the (dx, dy) offset steps once every row has had a shot. ROWS = [ROW] = the old one-row scan.
# num_shots should be a multiple of len(ROWS) x number of offsets. aod_slm_alignment_loop.py uses ROW only.
ROWS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
COLS = [0,1,2,3,4,5, 6, 7, 8, 9 ,10]   # one X tone per column: number of X tones = len(COLS), at most X_TWEEZERS = 7
# Scan grid of AOD frequency offsets from the DataConfig site frequencies (kHz). 1 site ~ 670 kHz.
# One (dx, dy) per shot, cycling: shots = repeats x len(X) x len(Y), e.g. 25 points -> num_shots >= 250.
# OFFSETS_X_KHZ = [0]   # X tones = columns
# OFFSETS_Y_KHZ = [0]   # Y tone = rows
# Row calibration: dy scan on every row (run 19:13: dy +-200 kHz already gives ~0 % back, so stay within +-100).
# 11 rows x 5 dy = 55 points -> num_shots 550 (10 per point, ~16 min). Columns next: swap the two lists.
OFFSETS_X_KHZ = [-20, -10, 0, 10, 20]                       # X tones = columns
OFFSETS_Y_KHZ = [0]   # Y tone = rows
MOVE_TIME_US = 200            # pickup move: half a row in this time (minimal jerk)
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
# Not here (shared by every experiment, in configuration/OPX_CQT.py): rampup_length / rampdown_length (600 us).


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
    ROW = int(os.environ.get("SLM_ALIGN_ROW", ROW))
    START_COLS = [int(c) for c in os.environ.get("SLM_ALIGN_COLS", ",".join(map(str, COLS))).split(",")]
    OFFSETS_X_KHZ = OFFSETS_X_KHZ
    OFFSETS_Y_KHZ = OFFSETS_Y_KHZ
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
        """(row, dx, dy) of every shot in the cycle: row changes every shot, the offset every len(ROWS) shots."""
        return [(r, dx, dy) for dx, dy in cls.offsets_hz() for r in cls.ROWS]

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
        points = self.scan_points()
        self.dx_list = declare(int, value=[dx for _, dx, _ in points])
        self.dy_list = declare(int, value=[dy for _, _, dy in points])
        self.f_row_list = declare(int, value=[int(rows[r]) for r, _, _ in points])
        self.half_row_list = declare(int, value=[half[r] for r, _, _ in points])
        self.k = declare(int, value=0)   # scan point of this shot
        self.dx = declare(int)
        self.dy = declare(int)
        self.f_row = declare(int)      # Y frequency of this shot's SLM row
        self.half_row = declare(int)   # this row's parking jump (Hz)

    def run(self):
        # Newman phases on the X tones (as AodMoveExperiment): in phase, the tones peak at len(COLS) x X_AMP on the
        # shared X amplifier (5 tones: 5x); with these ~2.9x, so weaker intermodulation ghost tweezers.
        # Once only: frame rotations add up. Phases for the tones actually played.
        # OFF for now: with them (runs 14:14, 14:16) every picked atom was lost in all 5 columns; without them
        # columns 2-4 picked up fine. Turn back on only after a run without them confirms they are the cause.
        # for phase, el in zip(newman_phases_2pi(len(self.x_els)), self.x_els):
        #     frame_rotation_2pi(float(phase), el)
        # X tone phases from the PHASES setting above (Python, at program build time).
        if self.PHASES == "newman":
            phases = newman_phases_2pi(len(self.x_els))
        elif self.PHASES == "optimised":
            phases = optimised_phases_2pi(self.f_cols)
        else:
            phases = [0.0] * len(self.x_els)
        print(f"X tone phases ({self.PHASES}, units of 2 pi): {[round(float(p), 3) for p in phases]}, "
              f"peak {multitone_peak(self.f_cols, phases):.2f} x one tone")
        spacings = {b - a for a, b in zip(sorted(self.f_cols), sorted(self.f_cols)[1:])}
        if len(spacings) > 1:   # phases only fix the peak while the beat pattern repeats exactly
            print(f"WARNING: X tones are not evenly spaced ({sorted(spacings)} Hz): their relative phases drift, "
                  f"so within ~1 / (spacing difference) the tones line up again and any phase choice stops helping.")
        if self.PHASES != "off":
            for phase, el in zip(phases, self.x_els):
                frame_rotation_2pi(float(phase), el)
        wait(int(5e9 / 4), "artiq_trigger")   # let ARTIQ compile and open its gate before the first go
        with for_(self.n, 0, self.n < self.num_shots, self.n + 1):
            assign(self.dx, self.dx_list[self.k])
            assign(self.dy, self.dy_list[self.k])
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
            for el, f in zip(self.x_els, self.f_cols):
                update_frequency(el, f + self.dx)
                play("rampup", el)
            # update_frequency(self.y_el, self.f_row_start + self.dy)
            update_frequency(self.y_el, self.f_row + self.dy)   # this shot's row
            play("rampup", self.y_el)
            align()   # all tones at full depth before the move
            # Park at the same spot for every dy, so it never lands within a few px of an SLM site.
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
        play("rampdown", self.y_el)
        ramp_to_zero(self.y_el)

    # Same QUA as the AOD move test: drain Observe's plan, and the minimal-jerk chirp of the Y tone by self.df.
    discard_actions = AodMoveExperiment.discard_actions
    chirp_y = AodMoveExperiment.chirp_y
