"""AodMoveExperiment: transport test for a single AOD tweezer, no sorting and no classification use.

Per shot (ARTIQ tof_tweezer_sequence, 2 pulses back per shot):
  OPX ramps one X + one Y tone up at the start site and holds them (sticky)
  -> "go" to ARTIQ -> MOT / PGC / tweezer load (atoms load into the held AOD tweezer) -> image 1
  -> ARTIQ pulse "frame 1 ready" -> OPX chirps the X tone to the end site (minimal jerk)
  -> image 2 -> ARTIQ pulse "shot done" -> OPX ramps the tones down.
"""

from pathlib import Path

import yaml
from configuration import (DataConfig, newman_phases_2pi, number_of_segments, segment_length,
                           x_tweezer_elements, y_tweezer_elements)
from generated.qua.modules.aod_move_experiment import AodMoveExperiment as AodMoveExperimentBase
from qm.qua import Cast, align, assign, declare, fixed, for_, frame_rotation_2pi, play, ramp_to_zero, update_frequency, wait, wait_for_trigger, while_
from qm_runtime.qua.debug import INFO, qm_debug
from qua_macros.long_wait import long_wait
# from configuration import X_TONE_AMPLITUDE as x_amp, Y_TONE_AMPLITUDE as y_amp


PARAMS_YAML_PATH = Path("experiments/tof_tweezer/tof_tweezer_sequence.yaml")
CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa")
config = Path("/home/opxinterfacepc/Desktop/customer-cqt-wilkowski/observe-work/configuration/OPX_CQT.py")
x_amp = 0.07
y_amp = 0.1

class AodMoveExperiment(AodMoveExperimentBase):
    # ARTIQ runs this many shots, so the OPX loops the same number.
    num_shots = yaml.safe_load((CQT_NAA_ROOT / PARAMS_YAML_PATH).read_text())["scan"]["num_shots"]
    # Site indices into DATA_CONFIG: one X tone per column in START_COLS (a line of N tweezers in
    # row ROW). The X tones stay put; the Y tone chirps by SHIFT_ROWS rows, moving the whole line.
    ROW = 5
    START_COLS = [1, 2 ,3 ,4 ,5]
    SHIFT_ROWS = 5
    # One-way moves per shot between image 1 and image 2, alternating there / back.
    # Even -> the line ends back at ROW, odd -> at ROW + SHIFT_ROWS. 0 = no move (control run).
    # Survival per move = (survival over the shot) ** (1 / NUM_MOVES).
    NUM_MOVES = 5
    # Duration of one move (us), in 1 us steps; sets the chirp rate for this test only (the sort keeps
    # chirp_pulse_length). Average rate = row jump / MOVE_TIME_US (1 row ~ 673 kHz); peak = 1.875 x average.
    # Below ~5 us the chirp-rate maths overflows the QUA fixed-point range.
    MOVE_TIME_US = 150
    SHOT_GAP_CYCLES = int(200e6 / 4)   # 200 ms between shots
    CHIRP_LATENCY_CC = 41              # clock cycles per 1 us segment left for the chirp-rate maths

    def config(self):
        from configuration import config
        return config

    def declarations(self):
        self.n = declare(int)
        self.num_actions = declare(int)
        self.remaining = declare(int)
        self.tau = declare(fixed)
        self.tau2 = declare(fixed)
        self.shape = declare(fixed)
        self.chirp_rate = declare(int)
        self.move = declare(int)       # move counter
        self.df = declare(int)         # signed jump of the current move (Hz): + there, - back
        self.f_target = declare(int)   # exact row frequency the current move ends on
        cols = DataConfig["tweezer_column_location"]
        rows = DataConfig["tweezer_row_location"]
        assert len(self.START_COLS) <= len(x_tweezer_elements), (
            f"{len(self.START_COLS)} X tones need X_TWEEZERS >= {len(self.START_COLS)} in OPX_CQT.py")
        assert 0 <= self.ROW + self.SHIFT_ROWS < len(rows), "the shifted row is off the array"
        self.x_els = x_tweezer_elements[:len(self.START_COLS)]
        self.y_el = y_tweezer_elements[0]
        # X = column frequencies (port 3), Y = row frequencies (port 4), as in the sort.
        self.f_cols = [int(cols[c]) for c in self.START_COLS]
        self.f_row_start = int(rows[self.ROW])
        self.f_row_end = int(rows[self.ROW + self.SHIFT_ROWS])
        # All moves must end before image 2 starts: ~50 ms after the "frame 1 ready" pulse, minus the readout.
        # from configuration import chirp_pulse_length
        # assert self.NUM_MOVES * chirp_pulse_length <= 30e6, "NUM_MOVES x chirp_pulse_length must stay under 30 ms"
        assert self.NUM_MOVES * self.MOVE_TIME_US <= 30_000, "NUM_MOVES x MOVE_TIME_US must stay under 30 ms"
        assert self.MOVE_TIME_US >= 5, "MOVE_TIME_US below 5 us overflows the chirp-rate maths"

    def run(self):
        # Newman phases on the X tones (as TofExperiment): the 5 tones share one amplifier, and in phase they
        # peak at 5 x x_amp; with these phases the peak is ~2.9 x x_amp, so less amplifier intermodulation.
        # Once only: frame rotations add up. Phases for the tones actually played, not all NUM_X_TWEEZERS.
        for phase, el in zip(newman_phases_2pi(len(self.x_els)), self.x_els):
            frame_rotation_2pi(float(phase), el)
        wait(int(5e9 / 4), "artiq_trigger")   # let ARTIQ compile and open its gate before the first go
        with for_(self.n, 0, self.n < self.num_shots, self.n + 1):
            qm_debug(INFO, "shot start n=", self.n)
            self.observe.arm()
            # AOD tweezers on at the start sites; sticky holds them at full amplitude afterwards.
            for el, f in zip(self.x_els, self.f_cols):
                update_frequency(el, f)
                play("rampup", el)
            update_frequency(self.y_el, self.f_row_start)
            play("rampup", self.y_el)
            align()
            qm_debug(INFO, "aod on", self.n)
            play("pulse", "artiq_trigger")   # go
            qm_debug(INFO, "go sent", self.n)
            wait_for_trigger("y_tweezer_1")   # ARTIQ: image 1 exposed
            qm_debug(INFO, "frame 1 ready", self.n)
            align()
            h = self.observe.start_readout()
            assign(self.num_actions, h.result())   # only to pull frame 1 through Observe
            self.discard_actions()   # Observe refuses the next arm() while this plan is still queued
            qm_debug(INFO, "frame 1 read", self.n)
            self.observe.arm()   # every start_readout() needs its own arm()
            # self.chirp_y()
            # NUM_MOVES one-way moves, alternating ROW -> ROW + SHIFT_ROWS -> ROW -> ...
            assign(self.df, self.f_row_end - self.f_row_start)
            assign(self.f_target, self.f_row_end)
            with for_(self.move, 0, self.move < self.NUM_MOVES, self.move + 1):
                self.chirp_y()
                # Snap to the exact row frequency so chirp rounding cannot add up over many moves.
                update_frequency(self.y_el, self.f_target, keep_phase=True)
                assign(self.df, -self.df)
                assign(self.f_target, self.f_target + self.df)   # next move ends on the other row
            qm_debug(INFO, "chirp done", self.n)
            wait_for_trigger("y_tweezer_1")   # ARTIQ: shot done (image 2 taken)
            h2 = self.observe.start_readout()
            assign(self.num_actions, h2.result())
            self.discard_actions()
            align()
            qm_debug(INFO, "frame 2 read", self.n)
            # Tones off: rampdown goes 0 -> -A on top of the held +A, then clear what is left.
            for el in self.x_els:
                play("rampdown", el)
                ramp_to_zero(el)
            play("rampdown", self.y_el)
            ramp_to_zero(self.y_el)
            long_wait(self.SHOT_GAP_CYCLES, "artiq_trigger")

    def discard_actions(self) -> None:
        """Drain Observe's plan (same as TofExperiment.discard_actions) so the next arm() is accepted."""
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.remaining, self.remaining - chunk["num_actions"])

    def chirp_y(self):
        """Minimal-jerk chirp of the held Y tone, f_row_start -> f_row_end, over number_of_segments x 1 us.

        f(s) = f_start + (f_end - f_start)(10s^3 - 15s^4 + 6s^5), played as 1 us segments of
        constant chirp rate (f_end - f_start) * 30 s^2 (1 - s)^2 / T. The X tones are not touched,
        so the whole line of tweezers moves together. The "hold" pulse is zero, so the sticky
        amplitude stays where rampup left it while the frequency moves.
        """
        # steps = number_of_segments + 1
        steps = int(self.MOVE_TIME_US * 1000 // segment_length) + 1   # MOVE_TIME_US of 1 us segments
        play_ns = segment_length - 4 * self.CHIRP_LATENCY_CC
        # Scale by the played time per segment, so the chirp ends exactly on f_end.
        scaling_mhz_ns = 30 * 1e3 / (steps * segment_length)
        with for_(self.tau, 1 / steps, self.tau < (1 - 0.5 / steps), self.tau + 1 / steps):
            assign(self.tau2, self.tau * self.tau)
            assign(self.shape, scaling_mhz_ns * self.tau2 * (1 - 2 * self.tau + self.tau2))
            # assign(self.chirp_rate, Cast.mul_int_by_fixed(self.f_row_end - self.f_row_start, self.shape))
            assign(self.chirp_rate, Cast.mul_int_by_fixed(self.df, self.shape))   # df < 0 on the way back
            # play("hold", self.y_el, duration=play_ns // 4, chirp=(self.chirp_rate, "mHz/nsec"), continue_chirp=True)
            # timestamp_stream: start time of every 1 us step, so aod_move_test.py can measure the real step length
            play("hold", self.y_el, duration=play_ns // 4, chirp=(self.chirp_rate, "mHz/nsec"), continue_chirp=True,
                 timestamp_stream="t_y_chirp")
        # play("hold", self.y_el, duration=4, continue_chirp=False)   # stop the chirp at f_row_end
        play("hold", self.y_el, duration=4, chirp=(0, "mHz/nsec"), continue_chirp=False)   # rate 0: a play without chirp= leaves the last rate running
