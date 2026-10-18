import time

import matplotlib.pyplot as plt
from configuration import *
from qm import LoopbackInterface, QuantumMachinesManager, SimulationConfig
from qm.qua import *


with program() as PROG:
    for i in range(1, no_of_tones_col + 1):
        frame_rotation_2pi(phases_list_1[i - 1], f"col_AOD2_{i}")
    for i in range(1, no_of_tones_row + 1):
        frame_rotation_2pi(phases_list_2[i - 1], f"row_AOD2_{i}")

    with infinite_loop_():
        # 3 column tones on the col port, 3 row tones on the row port —
        # matches col_selector_01/02/03 + row_selector_01/02/03 from the
        # qibolab naa platform's parameters.json.
        for i in range(1, no_of_tones_col + 1):
            play("const", f"col_AOD2_{i}")
        for i in range(1, no_of_tones_row + 1):
            play("const", f"row_AOD2_{i}")
            # align(col_element)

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