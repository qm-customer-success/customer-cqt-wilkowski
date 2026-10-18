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

# config = {}
with program() as PROG:
    with infinite_loop_():
        # Top edge: row fixed at row_IFs[0], col chirps left -> right.
        align(row_element, col_element)
        play("const", row_element, duration=edge_cycles)
        play("const", col_element, duration=edge_cycles, chirp=(col_chirp_rate, "Hz/nsec"))
# 
        # Right edge: col fixed at column_IFs[-1], row chirps top -> bottom.
        align(row_element, col_element)
        play("const", col_element, duration=edge_cycles)
        play("const", row_element, duration=edge_cycles, chirp=(row_chirp_rate, "Hz/nsec"))
# 
        # Bottom edge: row fixed at row_IFs[-1], col chirps right -> left.
        align(row_element, col_element)
        play("const", row_element, duration=edge_cycles)
        play("const", col_element, duration=edge_cycles, chirp=(-col_chirp_rate, "Hz/nsec"))
# 
        # Left edge: col fixed at column_IFs[0], row chirps bottom -> top.
        align(row_element, col_element)
        play("const", col_element, duration=edge_cycles)
        play("const", row_element, duration=edge_cycles, chirp=(-row_chirp_rate, "Hz/nsec"))
        play("const", row_element, duration=edge_cycles)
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
# time.sleep(5)
# qm.close()

# sourceFile = open('debug.py', 'w')  
# print(generate_qua_script(PROG, config), file=sourceFile) 
# sourceFile.close()
# %%
