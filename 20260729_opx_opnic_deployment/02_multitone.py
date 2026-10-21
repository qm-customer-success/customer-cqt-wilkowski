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

with program() as PROG:
    for phase, el in zip(col_tone_phases, col_tone_elements):
        frame_rotation_2pi(float(phase), el)     # Newman phases: lower peak of the summed tones
        play("const", el)                        # 16 ns pulse; sticky keeps the tone on afterwards
    pause()                                      # program stays alive -> tones stay on
    for el in col_tone_elements:
        ramp_to_zero(el)                         # tones off after job.resume()
#         play("pulse", "artiq_trigger")       # go
#         wait_for_trigger("detector")         # ARTIQ pulse 1
#         wait(5000, "detector")
#         wait_for_trigger("detector")         # ARTIQ pulse 2
#         wait(5000, "detector")
#         wait_for_trigger("detector")         # ARTIQ pulse 3
#         align("detector", "artiq_trigger")
#         wait(int(200e6 / 4), "artiq_trigger")
# # Previous edge-chirp program, kept for reference:
# with program() as PROG:
#     with infinite_loop_():
#         # Top edge: row fixed at row_IFs[0], col chirps left -> right.
#         align(row_element, col_element)
#         play("const", row_element, duration=edge_cycles)
#         play("const", col_element, duration=edge_cycles, chirp=(col_chirp_rate, "Hz/nsec"))
# 
#         # Right edge: col fixed at column_IFs[-1], row chirps top -> bottom.
#         align(row_element, col_element)
#         play("const", col_element, duration=edge_cycles)
#         play("const", row_element, duration=edge_cycles, chirp=(row_chirp_rate, "Hz/nsec"))
# # 
#         # Bottom edge: row fixed at row_IFs[-1], col chirps right -> left.
#         align(row_element, col_element)
#         play("const", row_element, duration=edge_cycles)
#         play("const", col_element, duration=edge_cycles, chirp=(-col_chirp_rate, "Hz/nsec"))
# # 
#         # Left edge: col fixed at column_IFs[0], row chirps bottom -> top.
#         align(row_element, col_element)
#         play("const", col_element, duration=edge_cycles)
#         play("const", row_element, duration=edge_cycles, chirp=(-row_chirp_rate, "Hz/nsec"))
#         play("const", row_element, duration=edge_cycles)
#print(row_IFs)
# with program() as PROG:
#     for i in range(1, no_of_tones_col + 1):
#         frame_rotation_2pi(phases_list_1[i - 1], f"col_AOD_{i}")
#     for i in range(1, no_of_tones_row + 1):
#         frame_rotation_2pi(phases_list_2[i - 1], f"row_AOD_{i}")

#     with infinite_loop_():
#         # 3 column tones on the col port, 3 row tones on the row port —
#         # matches col_selector_01/02/03 + row_selector_01/02/03 from the
#         # qibolab naa platform's parameters.json.
#         for i in range(1, no_of_tones_col + 1):
#             play("const", f"col_AOD_{i}")
#         for i in range(1, no_of_tones_row + 1):
#             play("const", f"row_AOD_{i}")
            # align(col_element)
#####################################
#  Open Communication with the QOP  #
#####################################


# Earlier infinite-loop version (col_AOD + row_AOD), kept for reference:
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
#             play("const", f"row_AOD_{i}")  
# The 4 x 4 program below is defined last, so it is the PROG that runs.
# 4 x 4 tweezer array as continuous (CW) tones: col_AOD_1..4 on the column port, row_AOD_1..4 on
# the row port (IFs in configuration.py). The elements are sticky, so one short play switches each
# tone on and it stays on while the program waits at pause().
array_elements = [f"col_AOD_{i}" for i in range(1, no_of_tones_col + 1)] + [f"row_AOD_{i}" for i in range(1, no_of_tones_row + 1)]
newman_phases = lambda n: np.arange(n) ** 2 / (2 * n)            # lower peak of the summed tones on each port
array_phases = list(newman_phases(no_of_tones_col)) + list(newman_phases(no_of_tones_row))

with program() as PROG:
    for phase, el in zip(array_phases, array_elements):
        frame_rotation_2pi(float(phase), el)
        play("const", el, duration=4)              # 16 ns; sticky keeps the tone on afterwards
    pause()                                        # program stays alive -> all 8 tones stay on
    for el in array_elements:
        ramp_to_zero(el)                           # tones off after job.resume()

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
print(f"{no_of_tones_col} x {no_of_tones_row} array on: columns", [round(f / 1e6, 3) for f in column_IFs], "MHz, rows", [round(f / 1e6, 3) for f in row_IFs], "MHz")
try:
    input("Tones are on. Press Enter to switch them off... ")
finally:
    job.resume()                                   # leave pause() -> ramp_to_zero on all tones
    job.wait_until("Done", timeout=10)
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
