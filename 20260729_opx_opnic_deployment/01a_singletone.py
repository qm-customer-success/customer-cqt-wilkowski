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
with program() as PROG:
    with infinite_loop_():
        # wait_for_trigger needs an element with an analog core; "trig_1"/"trig_2" are
        # digital-marker-only and the QOP rejects them with an internal error, so we wait
        # on "detector" instead and play the digital pulse on "trig_2".
        wait_for_trigger("detector")  # wait for the external hardware trigger
        play("trig", "trig_2")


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
