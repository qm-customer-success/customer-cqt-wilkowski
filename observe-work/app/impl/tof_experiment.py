
from pathlib import Path
import yaml
from configuration import *
from typing import Any
from types import SimpleNamespace
import quarc
from generated.qua.modules.tof_experiment import TofExperiment as TofExperimentBase
from qm.qua import align, assign, declare, declare_stream, for_, frame_rotation_2pi, if_, play, save, stream_processing, wait, while_, wait_for_trigger
from qm_runtime.qua.debug import INFO, qm_debug
from quarc_observe.packets import MAX_CHUNK_ACTIONS
from qua_macros.array_sorting_macros import assign_tweezers_to_atoms, find_number_of_tweezers, get_current_row
from configuration import (NUM_X_TWEEZERS, all_tweezer_elements, number_of_segments, segment_length,
                           x_tweezer_elements, x_tweezer_phases, y_tweezer_elements, y_tweezer_phases)

from qua_macros.minimal_jerk import play_minimal_jerk_chirp
from amplitude_calibration import load_xy_amp_calibration

from qua_macros.long_wait import long_wait

PARAMS_YAML_PATH = Path("experiments/tof_tweezer/tof_tweezer_sequence.yaml")
CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa") 

class TofExperiment(TofExperimentBase):
    ATOM_TARGET_LOCATION = None
    TWEEZER_COLUMN_LOCATION = None
    TWEEZER_ROW_LOCATION = None

    num_shots = yaml.safe_load((CQT_NAA_ROOT / PARAMS_YAML_PATH).read_text())["scan"]["num_shots"]
    # Calibration runs set these from the host script: a longer gap so each frame's
    # pixels can be pulled before the next shot overwrites it, and no sort.
    SHOT_GAP_CYCLES = int(200e6 / 4)   # 200 ms between shots (normal runs)
    DO_SORT = True

    def config(self):
        from configuration import config
        return config 

    def declarations(self):
        self.n = declare(int)
        self.num_actions = declare(int)
        self.plan = self.build_sort_plan()
        self.x_amp_calibration, self.y_amp_calibration = self.load_amp_calibration()
        self.remaining = declare(int)
        self.pulled = declare(int)
        self.i = declare(int)
        self.atom_location_full_qua = declare(int, value=[1] * self.plan.array_len)
        self.atom_location_stream = declare_stream()
        self.current_row = declare(int)
        self.atom_target_full_qua = declare(int, value=self.plan.atom_target_1d)
        self.target_frequencies_full_qua = declare(int, value=self.plan.target_frequencies_1d)
        self.row_frequencies_qua = declare(int, value=self.plan.row_IFs)
        self.column_frequencies_qua = declare(int, value=self.plan.column_IFs)

    def run(self):
        for index, element in enumerate(x_tweezer_elements):      # once, lines 204-207
            frame_rotation_2pi(float(x_tweezer_phases[index]), element)
        for index, element in enumerate(y_tweezer_elements):
            frame_rotation_2pi(float(y_tweezer_phases[index]), element)
        wait(int(5e9 / 4), "artiq_trigger")
        with for_(self.n, 0, self.n < self.num_shots, self.n + 1):
            # qm_debug lines also keep the steps in order on the OPX (the handshake needs them);
            # their timestamps land in TofExperiment.timing.jsonl, summarised by the host script.
            qm_debug(INFO, "shot start n=", self.n)
            self.observe.arm()
            qm_debug(INFO, "armed", self.n)
            play("pulse", "artiq_trigger")
            qm_debug(INFO, "go sent", self.n)
            wait_for_trigger("y_tweezer_1")
            qm_debug(INFO, "trigger 1", self.n)
            wait(5000, "y_tweezer_1")
            wait_for_trigger("y_tweezer_1")
            qm_debug(INFO, "trigger 2", self.n)
            align() 
            # wait() #camera latency wait, to be written here\
            h = self.observe.start_readout() 
            assign(self.num_actions, h.result())
            qm_debug(INFO, "frame 1 classified, empty sites=", self.num_actions)
            self.populate_atom_locations()
            qm_debug(INFO, "occupancy loaded", self.n)
            if self.DO_SORT:
                self.sort_rows()
            qm_debug(INFO, "sort done", self.n)
            self.observe.arm()   # every start_readout() needs its own arm(); without it h2 returns -2
            wait_for_trigger("y_tweezer_1")  
            h2 = self.observe.start_readout() 
            assign(self.num_actions, h2.result())
            align()
            qm_debug(INFO, "frame 2 classified, empty sites=", self.num_actions)
            self.populate_atom_locations()
            long_wait(self.SHOT_GAP_CYCLES, "artiq_trigger")   # a single wait() caps at ~8.6 s
            with stream_processing(): 
                self.atom_location_stream.save_all("atom_location")

    @classmethod
    def build_sort_plan(cls) -> SimpleNamespace:
        """Python-only (no QUA): target occupation and tweezer frequencies the QUA program is
        built from. The initial occupation comes from the camera capture inside `run`."""
        from configuration import NUM_X_TWEEZERS

        if cls.ATOM_TARGET_LOCATION is None or cls.TWEEZER_COLUMN_LOCATION is None or cls.TWEEZER_ROW_LOCATION is None:
            raise RuntimeError(
                "Set ATOM_TARGET_LOCATION, TWEEZER_COLUMN_LOCATION, and TWEEZER_ROW_LOCATION "
                "from DataConfig before building the program"
            )

        total_number_of_tweezers = NUM_X_TWEEZERS
        assert total_number_of_tweezers >= 1

        atom_target_list = [[int(value) for value in row] for row in cls.ATOM_TARGET_LOCATION]
        column_IFs = [int(value) for value in cls.TWEEZER_COLUMN_LOCATION]
        row_IFs = [int(value) for value in cls.TWEEZER_ROW_LOCATION]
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

        return SimpleNamespace(
            total_number_of_tweezers=total_number_of_tweezers,
            nb_of_cols=nb_of_cols,
            nb_of_rows=nb_of_rows,
            array_len=nb_of_rows * nb_of_cols,
            column_IFs=column_IFs,
            row_IFs=row_IFs,
            atom_target_list=atom_target_list,
            atom_target_1d=atom_target_1d,
            target_frequencies_full=target_frequencies_full,
            target_frequencies_1d=target_frequencies_1d,
        )
    def populate_atom_locations(self):
        with for_(self.i, 0, self.i < self.plan.array_len, self.i + 1):
            assign(self.atom_location_full_qua[self.i], 1)
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            # Unroll with a Python index. chunk["actions"][qua_var] aborts the process.
            for index in range(MAX_CHUNK_ACTIONS):
                with if_(self.pulled > index):
                    atom_index = chunk["actions"][index]
                    assign(self.atom_location_full_qua[atom_index], 0)
                    qm_debug(INFO, "empty atom index=", atom_index)
            assign(self.remaining, self.remaining - self.pulled)

        with for_(self.i, 0, self.i < self.plan.array_len, self.i + 1):
                save(self.atom_location_full_qua[self.i], self.atom_location_stream)

    def discard_actions(self) -> None:
        """Drain the plan so the next arm() does not fail on a non-empty queue."""
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.remaining, self.remaining - chunk["num_actions"])

    @classmethod
    def load_amp_calibration(cls):
        """X/Y `Calibration` objects, loaded (or defaulted) exactly like the host script needs
        them for `check_tweezer_computation_latency` after the job completes."""
        from amplitude_calibration import load_xy_amp_calibration

        return load_xy_amp_calibration(file_name=cls.__name__)

    def sort_rows(self):
        plan = self.plan
        with for_(self.current_row, 0, self.current_row < plan.nb_of_rows, self.current_row + 1):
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
            align(*all_tweezer_elements, "detector")