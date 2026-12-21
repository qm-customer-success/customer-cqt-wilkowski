"""Implementation of `SortingExperiment`, a **qua** module.

This file is yours. `quarc build` writes it once and never overwrites it, so re-running after you
edit is safe.

Row-by-row left-compression atom sorting (ported from the standalone
``20260915_amp_mod_sorting/04_arb_tone_MJ_row_sort.py`` script) wrapped as a quarc module so it can
be bracketed by two camera captures through `observe` (one before the sort, one after) the same way
`ReadoutExperiment` captures its frames. The row-compression assignment, minimal-jerk chirp
playback, and detector-ADC loopback are unchanged from the original script. The occupation the
sort moves comes from the camera capture instead of a seeded matrix.

`build_sort_plan()` and `load_amp_calibration()` are plain-Python classmethods (no QUA). The host
script (``03a_end_to_end_sorting.py``) parses the target occupation and tweezer frequencies out of
`DataConfig` and sets them here before the program is built. The initial occupation is not known
then: `run` writes it from the camera capture, the same way `ReadoutExperiment` fills
`atom_location`.
"""

from types import SimpleNamespace
from typing import Any

import quarc
from generated.qua.modules.sorting_experiment import SortingExperiment as SortingExperimentBase
from qm.qua import (
    align,
    assign,
    declare,
    declare_stream,
    else_,
    fixed,
    for_,
    frame_rotation_2pi,
    if_,
    measure,
    play,
    save,
    stream_processing,
    while_,
)
from qm_runtime.qua.debug import INFO, qm_debug

from qua_macros.long_wait import long_wait


class SortingExperiment(SortingExperimentBase):
    # Observe keeps only the latest frame, so frame 0's pixels must be fully pulled off
    # the host's gRPC connection before frame 1 overwrites the slot. Remote pixel pulls
    # over gRPC have been observed up to ~40 s under load.
    FRAME_GAP_CYCLES = 12_500_000_000  # ~50 s total — margin over ~40 s remote pixel-pull time

    def config(self) -> dict[str, Any]:
        from configuration import config as qua_config

        return qua_config

    @classmethod
    def build_sort_plan(cls) -> SimpleNamespace:
        """Python-only (no QUA): target occupation and tweezer frequencies (from `DataConfig`) the
        QUA program is built from. The initial occupation comes from the camera capture inside `run`."""
        from configuration import NUM_X_TWEEZERS, DataConfig

        total_number_of_tweezers = NUM_X_TWEEZERS
        assert total_number_of_tweezers >= 1

        atom_target_list = [[int(value) for value in row] for row in DataConfig["atom_target_location"]]
        column_IFs = [int(value) for value in DataConfig["tweezer_column_location"]]
        row_IFs = [int(value) for value in DataConfig["tweezer_row_location"]]
        nb_of_rows = len(atom_target_list)
        nb_of_cols = len(atom_target_list[0]) if nb_of_rows else 0
        if nb_of_rows == 0 or nb_of_cols == 0:
            raise ValueError("atom_target_location is empty")
        if any(len(row) != nb_of_cols for row in atom_target_list):
            raise ValueError("atom_target_location must be rectangular")
        if len(column_IFs) != nb_of_cols:
            raise ValueError(
                f"tweezer_column_location has {len(column_IFs)} entries, atom target has {nb_of_cols} columns"
            )
        if len(row_IFs) != nb_of_rows:
            raise ValueError(f"tweezer_row_location has {len(row_IFs)} entries, atom target has {nb_of_rows} rows")

        atom_target_1d = [value for row in atom_target_list for value in row]
        target_frequencies_full = [
            [column_IFs[col] if atom_target_list[row][col] else 0 for col in range(nb_of_cols)]
            for row in range(nb_of_rows)
        ]
        target_frequencies_1d = [value for row in target_frequencies_full for value in row]

        half_offset = 32
        half_table_size = 96

        def _half_step_ifs(ifs: list[int]) -> list[int]:
            n = len(ifs)
            lo_step = (ifs[1] - ifs[0]) // 2 if n > 1 else 0
            hi_step = (ifs[-1] - ifs[-2]) // 2 if n > 1 else 0
            out: list[int] = []
            for k in range(half_table_size):
                h = k - half_offset
                if h < 0:
                    out.append(ifs[0] + h * lo_step)
                elif h >= 2 * (n - 1):
                    out.append(ifs[-1] + (h - 2 * (n - 1)) * hi_step)
                elif h % 2 == 0:
                    out.append(ifs[h // 2])
                else:
                    out.append((ifs[h // 2] + ifs[h // 2 + 1]) // 2)
            return out

        return SimpleNamespace(
            total_number_of_tweezers=total_number_of_tweezers,
            nb_of_cols=nb_of_cols,
            nb_of_rows=nb_of_rows,
            array_len=nb_of_rows * nb_of_cols,
            column_IFs=column_IFs,
            row_IFs=row_IFs,
            half_offset=half_offset,
            half_col_IFs=_half_step_ifs(column_IFs),
            half_row_IFs=_half_step_ifs(row_IFs),
            atom_target_list=atom_target_list,
            atom_target_1d=atom_target_1d,
            target_frequencies_full=target_frequencies_full,
            target_frequencies_1d=target_frequencies_1d,
        )

    @classmethod
    def load_amp_calibration(cls):
        """X/Y `Calibration` objects, loaded (or defaulted) exactly like the host script needs
        them for `check_tweezer_computation_latency` after the job completes."""
        from amplitude_calibration import load_xy_amp_calibration

        return load_xy_amp_calibration(file_name=cls.__name__)

    def declarations(self) -> None:
        self.plan = self.build_sort_plan()
        self.x_amp_calibration, self.y_amp_calibration = self.load_amp_calibration()

        mode = self.module_config.planner_mode
        if mode not in ("none", "row_local", "sorting", "hipars"):
            raise ValueError(f"unknown planner_mode: {mode!r}")

        self.raw_adc = declare_stream(adc_trace=True)
        self.row_frequencies_qua = declare(int, value=self.plan.row_IFs)
        self.column_frequencies_qua = declare(int, value=self.plan.column_IFs)

        self.frame_queue_count = declare(int)
        self.remaining = declare(int)
        self.pulled = declare(int)
        self.site_index = declare(int)

        if mode == "none":
            self.current_row = declare(int)
            self.atom_target_full_qua = declare(int, value=self.plan.atom_target_1d)
            self.target_frequencies_full_qua = declare(int, value=self.plan.target_frequencies_1d)
            # Occupied until the capture marks empty sites, matching ReadoutExperiment.
            self.atom_location_full_qua = declare(int, value=[1] * self.plan.array_len)
            self.atom_location_stream = declare_stream()
            self.atom_index = declare(int)
        elif mode == "hipars":
            from configuration import NUM_X_TWEEZERS, NUM_Y_TWEEZERS

            self.max_actions = 2048
            self.actions_qua = declare(int, value=[0] * self.max_actions)
            self.total_actions = declare(int)
            self.action_val = declare(int)
            self.moves_stream = declare_stream()
            self.half_col_freq_qua = declare(int, value=self.plan.half_col_IFs)
            self.half_row_freq_qua = declare(int, value=self.plan.half_row_IFs)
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
            self.x_h0 = [declare(int) for _ in range(NUM_X_TWEEZERS)]
            self.x_h1 = [declare(int) for _ in range(NUM_X_TWEEZERS)]
            self.x_start_freqs = [declare(int) for _ in range(NUM_X_TWEEZERS)]
            self.x_dets = [declare(int) for _ in range(NUM_X_TWEEZERS)]
            self.x_cumsums = [declare(fixed) for _ in range(NUM_X_TWEEZERS)]
            self.y_h0 = [declare(int) for _ in range(NUM_Y_TWEEZERS)]
            self.y_h1 = [declare(int) for _ in range(NUM_Y_TWEEZERS)]
            self.y_start_freqs = [declare(int) for _ in range(NUM_Y_TWEEZERS)]
            self.y_dets = [declare(int) for _ in range(NUM_Y_TWEEZERS)]
            self.y_cumsums = [declare(fixed) for _ in range(NUM_Y_TWEEZERS)]
        else:
            # 2x array_len leaves headroom for LSAP cycle-parking moves.
            self.max_moves = self.plan.array_len * 2
            nb_cols = self.plan.nb_of_cols
            self.site_row_qua = declare(int, value=[s // nb_cols for s in range(self.plan.array_len)])
            self.site_x_freq_qua = declare(
                int, value=[self.plan.column_IFs[s % nb_cols] for s in range(self.plan.array_len)]
            )
            self.site_y_freq_qua = declare(
                int, value=[self.plan.row_IFs[s // nb_cols] for s in range(self.plan.array_len)]
            )
            self.move_src_qua = declare(int, value=[0] * self.max_moves)
            self.move_dst_qua = declare(int, value=[0] * self.max_moves)
            self.num_moves = declare(int)
            self.src_site = declare(int)
            self.dst_site = declare(int)
            self.moves_stream = declare_stream()
            if mode == "row_local":
                self.current_row = declare(int)
                self.move_cursor = declare(int)
                self.row_move_count = declare(int)
                self.row_active = declare(bool)
                self.row_freqs_qua = declare(int, size=self.plan.total_number_of_tweezers)
                self.row_detunings_qua = declare(int, size=self.plan.total_number_of_tweezers)
            else:
                self.move_idx = declare(int)
                self.x_freq = declare(int)
                self.x_det = declare(int)
                self.y_freq = declare(int)
                self.y_det = declare(int)

    def capture_frame(self) -> None:
        """Trigger one Observe camera capture and block until it is queued."""
        from configuration import CAMERA_TRIGGER_ELEMENT

        self.observe.arm()
        play("trigger", CAMERA_TRIGGER_ELEMENT)
        handle = self.observe.start_readout()
        assign(self.frame_queue_count, handle.result())
        qm_debug(INFO, "frame captured, queued=", self.frame_queue_count)

    def populate_atom_locations(self) -> None:
        """Write the Observe classification into ``atom_location_full_qua`` and stream it.

        Planner actions are the empty-site indices. Occupied sites stay 1.
        """
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            with for_(self.site_index, 0, self.site_index < self.pulled, self.site_index + 1):
                assign(self.atom_index, chunk["actions"][self.site_index])
                assign(self.atom_location_full_qua[self.atom_index], 0)
                qm_debug(INFO, "empty atom index=", self.atom_index)
            assign(self.remaining, self.remaining - self.pulled)

        with for_(self.site_index, 0, self.site_index < self.plan.array_len, self.site_index + 1):
            save(self.atom_location_full_qua[self.site_index], self.atom_location_stream)

    def populate_moves(self) -> None:
        """Pull (source, target) site-index pairs from Observe and stream them."""
        assign(self.num_moves, 0)
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            with for_(self.site_index, 0, self.site_index + 1 < self.pulled, self.site_index + 2):
                with if_(self.num_moves < self.max_moves):
                    assign(self.src_site, chunk["actions"][self.site_index])
                    assign(self.dst_site, chunk["actions"][self.site_index + 1])
                    assign(self.move_src_qua[self.num_moves], self.src_site)
                    assign(self.move_dst_qua[self.num_moves], self.dst_site)
                    save(self.src_site, self.moves_stream)
                    save(self.dst_site, self.moves_stream)
                    assign(self.num_moves, self.num_moves + 1)
            assign(self.remaining, self.remaining - self.pulled)
        qm_debug(INFO, "moves pulled=", self.num_moves)

    def populate_hipars_actions(self) -> None:
        """Pull flat HiPARS parallel-move buffer from Observe and stream it."""
        assign(self.total_actions, 0)
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            with for_(self.site_index, 0, self.site_index < self.pulled, self.site_index + 1):
                with if_(self.total_actions < self.max_actions):
                    assign(self.action_val, chunk["actions"][self.site_index])
                    assign(self.actions_qua[self.total_actions], self.action_val)
                    save(self.action_val, self.moves_stream)
                    assign(self.total_actions, self.total_actions + 1)
            assign(self.remaining, self.remaining - self.pulled)
        qm_debug(INFO, "hipars action ints pulled=", self.total_actions)

    def discard_actions(self) -> None:
        """Drain the plan so the next arm() does not fail on a non-empty queue."""
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.remaining, self.remaining - chunk["num_actions"])

    def run(self) -> None:
        from configuration import (
            DETECTOR_INPUT_PORT,
            all_tweezer_elements,
            number_of_segments,
            segment_length,
            x_tweezer_elements,
            x_tweezer_phases,
            y_tweezer_elements,
            y_tweezer_phases,
        )
        from qua_macros.array_sorting_macros import assign_tweezers_to_atoms, find_number_of_tweezers, get_current_row
        from qua_macros.minimal_jerk import play_minimal_jerk_chirp, play_minimal_jerk_submove
        from qua_macros.triggers import wait_for_external_trigger

        plan = self.plan
        mode = self.module_config.planner_mode

        # 0: start immediately. 1: block on Ext Trig 2. 2: loopback trigger, then wait.
        wait_for_external_trigger(self.module_config.trigger_mode)

        # Frame 0 (before sorting): Observe supplies either empty sites, (src, dst) moves, or HiPARS parallel moves.
        self.capture_frame()
        if mode == "none":
            self.populate_atom_locations()
        elif mode == "hipars":
            self.populate_hipars_actions()
        else:
            self.populate_moves()

        if mode == "hipars":
            for index, element in enumerate(x_tweezer_elements):
                frame_rotation_2pi(float(x_tweezer_phases[index]), element)
            for index, element in enumerate(y_tweezer_elements):
                frame_rotation_2pi(float(y_tweezer_phases[index]), element)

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

                    # Every dedicated tweezer core parses its own start/end half-step tone in O(1) simultaneously.
                    for index, _element in enumerate(x_tweezer_elements):
                        with if_(self.n_cols > index):
                            assign(
                                self.x_h0[index],
                                self.actions_qua[self.sub_base + self.n_rows + index] + plan.half_offset,
                            )
                            assign(
                                self.x_h1[index],
                                self.actions_qua[self.next_base + self.n_rows + index] + plan.half_offset,
                            )
                            assign(self.x_start_freqs[index], self.half_col_freq_qua[self.x_h0[index]])
                            assign(
                                self.x_dets[index],
                                self.half_col_freq_qua[self.x_h1[index]] - self.x_start_freqs[index],
                            )
                    for index, _element in enumerate(y_tweezer_elements):
                        with if_(self.n_rows > index):
                            assign(self.y_h0[index], self.actions_qua[self.sub_base + index] + plan.half_offset)
                            assign(self.y_h1[index], self.actions_qua[self.next_base + index] + plan.half_offset)
                            assign(self.y_start_freqs[index], self.half_row_freq_qua[self.y_h0[index]])
                            assign(
                                self.y_dets[index],
                                self.half_row_freq_qua[self.y_h1[index]] - self.y_start_freqs[index],
                            )

                    align(*all_tweezer_elements, "detector")

                    for index, element in enumerate(x_tweezer_elements):
                        with if_(self.n_cols > index):
                            play_minimal_jerk_submove(
                                element,
                                self.x_start_freqs[index],
                                self.x_dets[index],
                                self.is_first_sub,
                                self.is_last_sub,
                                self.x_cumsums[index],
                                segment_length,
                                number_of_segments,
                                amp_calibration=self.x_amp_calibration,
                            )
                    for index, element in enumerate(y_tweezer_elements):
                        with if_(self.n_rows > index):
                            play_minimal_jerk_submove(
                                element,
                                self.y_start_freqs[index],
                                self.y_dets[index],
                                self.is_first_sub,
                                self.is_last_sub,
                                self.y_cumsums[index],
                                segment_length,
                                number_of_segments,
                                amp_calibration=self.y_amp_calibration,
                            )

                    if self.module_config.check_readout_with_loopback:
                        measure("readout", "detector", adc_stream=self.raw_adc)
                    align(*all_tweezer_elements, "detector")

                assign(self.move_cursor, self.move_cursor + 3 + self.n_steps * self.step_stride)
        elif mode == "sorting":
            frame_rotation_2pi(float(x_tweezer_phases[0]), x_tweezer_elements[0])
            frame_rotation_2pi(float(y_tweezer_phases[0]), y_tweezer_elements[0])
            with for_(self.move_idx, 0, self.move_idx < self.num_moves, self.move_idx + 1):
                assign(self.src_site, self.move_src_qua[self.move_idx])
                assign(self.dst_site, self.move_dst_qua[self.move_idx])
                assign(self.x_freq, self.site_x_freq_qua[self.src_site])
                assign(self.x_det, self.site_x_freq_qua[self.dst_site] - self.x_freq)
                assign(self.y_freq, self.site_y_freq_qua[self.src_site])
                assign(self.y_det, self.site_y_freq_qua[self.dst_site] - self.y_freq)
                align()

                play_minimal_jerk_chirp(
                    x_tweezer_elements[0],
                    self.x_freq,
                    self.x_det,
                    segment_length,
                    number_of_segments,
                    amp_calibration=self.x_amp_calibration,
                )
                play_minimal_jerk_chirp(
                    y_tweezer_elements[0],
                    self.y_freq,
                    self.y_det,
                    segment_length,
                    number_of_segments,
                    amp_calibration=self.y_amp_calibration,
                )

                if self.module_config.check_readout_with_loopback:
                    measure("readout", "detector", adc_stream=self.raw_adc)
                align(x_tweezer_elements[0], y_tweezer_elements[0], "detector")
        else:
            for index, element in enumerate(x_tweezer_elements):
                frame_rotation_2pi(float(x_tweezer_phases[index]), element)
            for index, element in enumerate(y_tweezer_elements):
                frame_rotation_2pi(float(y_tweezer_phases[index]), element)

            if mode == "row_local":
                assign(self.move_cursor, 0)

            with for_(self.current_row, 0, self.current_row < plan.nb_of_rows, self.current_row + 1):
                if mode == "none":
                    atom_location_qua, atom_target_qua, target_frequencies_qua = get_current_row(
                        self.current_row,
                        plan.nb_of_cols,
                        self.atom_location_full_qua,
                        self.atom_target_full_qua,
                        self.target_frequencies_full_qua,
                    )
                    number_of_tweezers = find_number_of_tweezers(
                        atom_location_qua, atom_target_qua, plan.total_number_of_tweezers
                    )
                    frequencies_qua, detunings_qua = assign_tweezers_to_atoms(
                        number_of_tweezers,
                        plan.total_number_of_tweezers,
                        atom_location_qua,
                        self.column_frequencies_qua,
                        target_frequencies_qua,
                        plan.nb_of_cols,
                    )
                else:
                    assign(self.row_move_count, 0)
                    assign(self.row_active, self.move_cursor < self.num_moves)
                    with while_(self.row_active):
                        assign(self.src_site, self.move_src_qua[self.move_cursor])
                        with if_(self.site_row_qua[self.src_site] == self.current_row):
                            with if_(self.row_move_count < plan.total_number_of_tweezers):
                                assign(self.dst_site, self.move_dst_qua[self.move_cursor])
                                assign(self.row_freqs_qua[self.row_move_count], self.site_x_freq_qua[self.src_site])
                                assign(
                                    self.row_detunings_qua[self.row_move_count],
                                    self.site_x_freq_qua[self.dst_site] - self.site_x_freq_qua[self.src_site],
                                )
                                assign(self.row_move_count, self.row_move_count + 1)
                            assign(self.move_cursor, self.move_cursor + 1)
                            assign(self.row_active, self.move_cursor < self.num_moves)
                        with else_():
                            assign(self.row_active, False)
                    number_of_tweezers = self.row_move_count
                    frequencies_qua = self.row_freqs_qua
                    detunings_qua = self.row_detunings_qua

                # force to wait until the calculation is completed
                align()

                for index, element in enumerate(x_tweezer_elements):
                    with if_(number_of_tweezers > index):
                        play_minimal_jerk_chirp(
                            element,
                            frequencies_qua[index],
                            detunings_qua[index],
                            segment_length,
                            number_of_segments,
                            amp_calibration=self.x_amp_calibration,
                        )

                        # play the y-tweezer along if there is any x-tweezer assigned
                        if index == 0:
                            play_minimal_jerk_chirp(
                                y_tweezer_elements[0],
                                self.row_frequencies_qua[self.current_row],
                                0,
                                segment_length,
                                number_of_segments,
                                amp_calibration=self.y_amp_calibration,
                            )

                if self.module_config.check_readout_with_loopback:
                    measure("readout", "detector", adc_stream=self.raw_adc)
                align(*all_tweezer_elements, "detector")

        with stream_processing():
            if mode == "none":
                self.atom_location_stream.save_all("atom_location")
            else:
                self.moves_stream.save_all("moves")
            if self.module_config.check_readout_with_loopback:
                if DETECTOR_INPUT_PORT == 1:
                    self.raw_adc.input1().save_all("raw_data")
                else:
                    self.raw_adc.input2().save_all("raw_data")

        # Frame 1 (after sorting): give the host time to pull frame 0's pixels before
        # Observe's buffer is overwritten, the same margin as `ReadoutExperiment`.
        long_wait(self.FRAME_GAP_CYCLES)
        self.capture_frame()
        self.discard_actions()
