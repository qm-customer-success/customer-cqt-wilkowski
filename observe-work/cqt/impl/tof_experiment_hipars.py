"""Implementation of `TofExperimentHipars`, a **qua** module.

Per shot: image 1 -> Observe's HiPARS planner -> play its parallel moves -> image 2. No sorting rounds,
rebalance or eject. Host script: cqt/final_tof_sequence_hipars.py.
"""

import yaml
from generated.qua.modules.tof_experiment_hipars import TofExperimentHipars as TofExperimentHiparsBase
from qm.qua import align, assign, declare, declare_stream, for_, frame_rotation_2pi, if_, play, save, stream_processing, wait, while_
from qm_runtime.qua.debug import INFO, qm_debug

from app.impl.sorting_experiment import SortingExperiment
from cqt.cqt_naa import TOF_YAML
from cqt.impl.tof_experiment import TofExperiment
from cqt.qua_macros.array_sorting_macros_hipars import aod_half_steps
from qua_macros.long_wait import long_wait
from qua_macros.minimal_jerk import play_minimal_jerk_submove


class TofExperimentHipars(TofExperimentHiparsBase):
    num_shots = yaml.safe_load(TOF_YAML.read_text())["scan"]["num_shots"]

    # Same code as the experiments these come from.
    build_sort_plan = SortingExperiment.build_sort_plan   # half-step frequency tables
    populate_hipars_actions = SortingExperiment.populate_hipars_actions
    discard_actions = TofExperiment.discard_actions
    _wait_ttl = TofExperiment._wait_ttl

    def config(self):
        from configuration import config

        return config

    @classmethod
    def load_amp_calibration(cls):
        """latency_only as in TofExperiment: the coef files do not cover the CQT tweezer band."""
        from amplitude_calibration import load_xy_amp_calibration

        return load_xy_amp_calibration(file_name=cls.__name__, latency_only=True)

    def _tones(self):
        from configuration import x_tweezer_elements, y_tweezer_elements

        return (x_tweezer_elements[:self.module_config.x_tones],
                y_tweezer_elements[:self.module_config.y_tones])

    def declarations(self):
        self.plan = self.build_sort_plan()
        assert self.plan.nb_of_rows == self.plan.nb_of_cols, "the camera -> AOD mapping needs a square grid"
        self.x_amp_calibration, self.y_amp_calibration = self.load_amp_calibration()
        x_elements, y_elements = self._tones()
        assert (len(x_elements), len(y_elements)) == (self.module_config.x_tones, self.module_config.y_tones), (
            "not enough tweezer elements in OPX_CQT.py")

        self.n = declare(int)
        self.num_actions = declare(int)
        self.remaining = declare(int)
        self.pulled = declare(int)
        self.site_index = declare(int)
        self.max_actions = 2048
        self.actions_qua = declare(int, value=[0] * self.max_actions)
        self.total_actions = declare(int)
        self.action_val = declare(int)
        self.moves_stream = declare_stream()
        self.action_counts_stream = declare_stream()
        self.x_half_IFs = declare(int, value=self.plan.half_col_IFs)
        self.y_half_IFs = declare(int, value=self.plan.half_row_IFs)
        self.move_cursor = declare(int)
        self.n_steps = declare(int)
        self.n_rows = declare(int)
        self.n_cols = declare(int)
        self.step_stride = declare(int)
        self.sub_idx = declare(int)
        self.sub_base = declare(int)
        self.next_base = declare(int)
        self.is_first_sub = declare(bool)
        self.is_last_sub = declare(bool)
        self.x_f0 = [declare(int) for _ in x_elements]
        self.x_df = [declare(int) for _ in x_elements]
        self.y_f0 = [declare(int) for _ in y_elements]
        self.y_df = [declare(int) for _ in y_elements]

    def play_moves(self):
        """Play the pulled HiPARS moves. Camera rows are driven by the X tones, camera columns by the Y tones."""
        from configuration import number_of_segments, segment_length

        x_elements, y_elements = self._tones()
        offset, n = self.plan.half_offset, self.plan.nb_of_cols
        assign(self.move_cursor, 0)
        with while_(self.move_cursor + 3 <= self.total_actions):
            assign(self.n_steps, self.actions_qua[self.move_cursor])
            assign(self.n_rows, self.actions_qua[self.move_cursor + 1])
            assign(self.n_cols, self.actions_qua[self.move_cursor + 2])
            assign(self.step_stride, self.n_rows + self.n_cols)
            with for_(self.sub_idx, 0, self.sub_idx < self.n_steps - 1, self.sub_idx + 1):
                assign(self.sub_base, self.move_cursor + 3 + self.sub_idx * self.step_stride)
                assign(self.next_base, self.sub_base + self.step_stride)
                assign(self.is_first_sub, self.sub_idx == 0)
                assign(self.is_last_sub, self.sub_idx == self.n_steps - 2)
                for k in range(len(x_elements)):
                    with if_(self.n_rows > k):
                        start, _ = aod_half_steps(self.actions_qua[self.sub_base + k], 0, n)
                        stop, _ = aod_half_steps(self.actions_qua[self.next_base + k], 0, n)
                        assign(self.x_f0[k], self.x_half_IFs[start + offset])
                        assign(self.x_df[k], self.x_half_IFs[stop + offset] - self.x_f0[k])
                for k in range(len(y_elements)):
                    with if_(self.n_cols > k):
                        _, start = aod_half_steps(0, self.actions_qua[self.sub_base + self.n_rows + k], n)
                        _, stop = aod_half_steps(0, self.actions_qua[self.next_base + self.n_rows + k], n)
                        assign(self.y_f0[k], self.y_half_IFs[start + offset])
                        assign(self.y_df[k], self.y_half_IFs[stop + offset] - self.y_f0[k])

                align(*x_elements, *y_elements)
                for elements, count, f0, df, calibration in (
                        (x_elements, self.n_rows, self.x_f0, self.x_df, self.x_amp_calibration),
                        (y_elements, self.n_cols, self.y_f0, self.y_df, self.y_amp_calibration)):
                    for k, element in enumerate(elements):
                        with if_(count > k):
                            # cumsum is only used by the amplitude-compensated path, which latency_only turns off
                            play_minimal_jerk_submove(
                                element, f0[k], df[k], self.is_first_sub, self.is_last_sub, None,
                                segment_length, number_of_segments, amp_calibration=calibration)
                align(*x_elements, *y_elements)
            assign(self.move_cursor, self.move_cursor + 3 + self.n_steps * self.step_stride)

    def run(self):
        from configuration import newman_phases_2pi

        for elements in self._tones():
            for element, phase in zip(elements, newman_phases_2pi(len(elements))):
                frame_rotation_2pi(float(phase), element)
        wait(int(5e9 / 4), "artiq_trigger")
        with for_(self.n, 0, self.n < self.num_shots, self.n + 1):
            qm_debug(INFO, "shot start n=", self.n)
            self.observe.arm()
            align()
            play("pulse", "artiq_trigger")
            self._wait_ttl()   # ARTIQ: image 1 exposed
            qm_debug(INFO, "trigger 1", self.n)
            align()
            h = self.observe.start_readout()
            assign(self.num_actions, h.result())
            self.populate_hipars_actions()
            save(self.total_actions, self.action_counts_stream)
            align()
            self.play_moves()
            align()
            qm_debug(INFO, "sort done", self.n)
            self.observe.arm()   # every start_readout() needs its own arm()
            self._wait_ttl()   # ARTIQ: shot done (image 2 taken, MOT unloaded)
            h2 = self.observe.start_readout()
            assign(self.num_actions, h2.result())
            align()
            self.discard_actions()   # the planner also planned on image 2
            long_wait(self.module_config.shot_gap_cycles, "artiq_trigger")
        with stream_processing():
            self.moves_stream.save_all("moves")
            self.action_counts_stream.save_all("action_counts")
