# %%
#!%load_ext autoreload
#!%autoreload 2
# %%
"""
hello_qua.py: template for basic qua program demonstration
"""

import time

import matplotlib.pyplot as plt
from configuration import *
import importlib
import sys
from pathlib import Path
import yaml
from qm import LoopbackInterface, QuantumMachinesManager, SimulationConfig
from qm.qua import *

###################
# The QUA program #
###################
# A single spot traces the lattice boundary: one row element and one column
# element. Each edge is one continuous chirp on the moving axis while the
# other axis holds its corner frequency — a chirp leaves the element's
# running frequency exactly at the far end, so no per-site stepping or
# update_frequency bookkeeping is needed between edges.
# row_element = "row_AOD_1"
col_element = "col_AOD_1"
row_element = "row_AOD_1"
edge_duration = 700 * u.us  # time to sweep across one edge
edge_cycles = edge_duration // 4

col_span = column_IFs[-1] - column_IFs[0]
row_span = row_IFs[-1] - row_IFs[0]
col_chirp_rate = float(col_span / edge_duration)  # Hz/nsec, left -> right
row_chirp_rate = float(row_span / edge_duration)  # Hz/nsec, top -> bottom
print(row_chirp_rate)
print(col_chirp_rate)
# row_chirp_rate = 1
# col_chirp_rate = 1
# edge_duration = col_span / col_chirp_rate  # time to sweep across one edge
# print(edge_duration)
# edge_duration = 739 * u.us  # time to sweep across one edge
# edge_cycles = edge_duration // 4
PARAMS_YAML_PATH = Path("experiments/tof_tweezer/tof_tweezer_sequence.yaml")
CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa") 


def _start_artiq_sequence(runner_path) -> None:
    """Run a cqt-naa ARTIQ experiment runner in-process -- imports its module and
    calls its own `run()` directly, no subprocess, no separate interpreter.
    `run()` submits with `wait=True` internally, so this call blocks until the
    ARTIQ sequence actually finishes before returning.

    Needs sipyco/pyyaml/requests importable in THIS process -- all come from
    this project's own env. Don't add the Nix ARTIQ site-packages to sys.path:
    it's built for Python 3.13 and its numpy shadows the venv's (3.14) one.

    Requires `artiq_session` already running in cqt-naa/controller/ARTIQ in a
    separate terminal -- this only submits to that master's scheduler, it does
    not start one.

    Call this AFTER `job = quarc.run(experiment.run, ...)` has deployed the OPX,
    not before and not from inside the QUA module -- the OPX needs to already be
    running and parked at its own `wait_for_trigger` before ARTIQ can usefully be
    kicked off, otherwise there is no real-time window where the two can actually
    exchange trigger edges. See the conversation history.
    """
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))

    runner_module = importlib.import_module(runner_path.stem)
    runner_module.run()


# with program() as PROG:
#     # Column AOD: all col_AOD tones on for the whole run, while the OPX keeps the ARTIQ handshake.
#     for i in range(1, no_of_tones_col + 1):
#         frame_rotation_2pi(phases_list_1[i - 1], f"col_AOD_{i}")
#     # wait(int(5e9 / 4), "artiq_trigger")
#     # One infinite loop, two independent parts (each element runs on its own core): the col_AOD
#     # cores repeat their 20 ms const pulses back to back, artiq_trigger/detector repeat the
#     # handshake, paced by ARTIQ. No plain align() in here -- it would pause the tones each shot.
#     with infinite_loop_():
#         for i in range(1, no_of_tones_col + 1):
#             play("const", f"col_AOD_{i}")
#         # play("const", f"row_AOD_{i}")
#         for i in range(1, no_of_tones_row + 1):
#             play("const", f"row_AOD_{i}")

#         play("pulse", "artiq_trigger")       # go
#         wait_for_trigger("detector")         # ARTIQ pulse 1
#         wait(5000, "detector")
#         wait_for_trigger("detector")         # ARTIQ pulse 2
#         wait(5000, "detector")
#         wait_for_trigger("detector")         # ARTIQ pulse 3
#         align("detector", "artiq_trigger")
#         wait(int(200e6 / 4), "artiq_trigger")
# # Previous edge-chirp program, kept for reference:

#for square frequency to point mapping
# with program() as PROG:
#     with infinite_loop_():
#         #Top edge: row fixed at row_IFs[0], col chirps left -> right.
#         align(row_element, col_element)
#         play("const", row_element, duration=edge_cycles)
#         play("const", col_element, duration=edge_cycles, chirp=(col_chirp_rate, "Hz/nsec"))

# # #         # Right edge: col fixed at column_IFs[-1], row chirps top -> bottom.
#         # align(row_element, col_element)
#         # play("const", col_element, duration=edge_cycles)
#         # play("const", row_element, duration=edge_cycles, chirp=(row_chirp_rate, "Hz/nsec"))
# # # #
# #         #Bottom edge: row fixed at row_IFs[-1], col chirps right -> left.
#         align(row_element, col_element)
#         play("const", row_element, duration=edge_cycles)
#         play("const", col_element, duration=edge_cycles)
# # # #
#         # Left edge: col fixed at column_IFs[0], row chirps bottom -> top.
        # align(row_element, col_element)
        # play("const", col_element, duration=edge_cycles)
        # play("const", row_element, duration=edge_cycles, chirp=(-row_chirp_rate, "Hz/nsec"))
        # play("const", row_element, duration=edge_cycles)
# print(row_IFs)

# --- Line of 15 tones: every col_AOD tone (15, set by column_IFs in configuration.py) held on at
# once, crossed with one row tone (centre row) -> a line of 15 spots. No chirp.
# The col tones share one port and add up: each is scaled to col_pulse_amplitude / 15 (0.4 V total).
# To use it: comment out the square-mapping `with program() as PROG:` block above, uncomment this one.
#line_row_element = f"row_AOD_{no_of_tones_row // 2 + 1}"   # centre row of row_IFs
# with program() as PROG:
#     for i in range(no_of_tones_col):
#         frame_rotation_2pi(phases_list_1[i], f"col_AOD_{i + 1}")   # random phases: lower peak of the summed tones
#     with infinite_loop_():
#         for i in range(no_of_tones_col):
#             play("const" * amp(1 / no_of_tones_col), f"col_AOD_{i + 1}")
#         play("const", line_row_element)

# --- 5x5 static-grid alternative (added for the "5x5 AOD array" request) ---
# Every row_AOD_i / col_AOD_j tone held on at once, no chirp -- the crossing of
# N row tones x M col tones is the grid, size set by configuration.py's
# column_IFs/row_IFs slices (currently [0:5]). Left commented so the edge-chirp
# PROG above stays the active one; to use this instead, comment out the
# `with program() s PROG:` block above and uncomment this one.
no_of_tones_row = 1
no_of_tones_col = 3
row_phases = phases_list(no_of_tones_row)
col_phases = phases_list(no_of_tones_col)
with program() as PROG:
    for i in range(1, no_of_tones_col + 1):
        frame_rotation_2pi(col_phases[i - 1], f"col_AOD_{i}")
        # frame_rotation_2pi(row_phases[i - 1], f"row_AOD_{i}")
    with infinite_loop_():
        for i in range(1, no_of_tones_col + 1):
            play("const"* amp(1 / no_of_tones_col), f"col_AOD_{i}")
        for i in range(1, no_of_tones_row + 1):
            play("const"* amp(1 / no_of_tones_row), f"row_AOD_{i}")

#  Open Communication with the QOP  #
#####################################

qmm = QuantumMachinesManager(host=qop_ip, cluster_name=cluster_name, timeout=300)

# sim_config = SimulationConfig(duration=1000)
# job_sim = qmm.simulate(config, PROG, sim_config)
# job_sim.wait_until("Done")
# # get DAC and digital samples (optional).
# samples = job_sim.get_simulated_samples()
# # get the waveform report object
# waveform_report = job_sim.get_simulated_waveform_report()
# waveform_report.create_plot(samples, plot=True, save_path=None)

qm = qmm.open_qm(config, close_other_machines=True)
job = qm.execute(PROG)
# try:
#     _start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")   # blocks until ARTIQ is done
# finally:
#     job.cancel()   # PROG loops forever: stop it (and the tones) once ARTIQ has finished or on Ctrl+C
# time.sleep(5)
# qm.close()

# sourceFile = open('debug.py', 'w')  
# print(generate_qua_script(PROG, config), file=sourceFile) 
# sourceFile.close()
# %%
