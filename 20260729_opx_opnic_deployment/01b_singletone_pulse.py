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
trigger_delay = 21
pulse_duration = 10
with program() as PROG:
    update_frequency("col_AOD_1", 0.2e6)
    with infinite_loop_():
        wait(trigger_delay, "trig_1")
        play("const", f"col_AOD_1", duration=pulse_duration)
        play("trig", "trig_1", duration=pulse_duration)
        wait(100)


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
