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
print(f"{total_number_of_tweezers=}")
diff_half = 1e3 / 2
center_frequency = 60.5e6
with program() as PROG:
    update_frequency("col_AOD_1", center_frequency - diff_half)
    update_frequency("col_AOD_2", center_frequency + diff_half)
    with infinite_loop_():
        play("const", f"col_AOD_1")
        play("const", f"col_AOD_2")


#####################################
#  Open Communication with the QOP  #
#####################################

qmm = QuantumMachinesManager(host=qop_ip, cluster_name=cluster_name, timeout=300)

# sim_config = SimulationConfig(duration=1000)
# job_sim = qmm.simulate(config, PROG, sim_config)
# job_sim.get_simulated_samples().con1.plot()
# plt.show()

qm = qmm.open_qm(config, close_other_machines=True)
job = qm.execute(PROG)
# time.sleep(5)
# qm.close()


# %%
