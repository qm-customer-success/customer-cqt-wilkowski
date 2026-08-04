# %%
#!%load_ext autoreload
#!%autoreload 2
# %%
"""
hello_qua.py: template for basic qua program demonstration
"""

import time
from copy import deepcopy

import matplotlib.pyplot as plt
from configuration import *
from qm import LoopbackInterface, QuantumMachinesManager, SimulationConfig
from qm.qua import *

###################
# The QUA program #
###################
config["elements"]["col_AOD_1_copy"] = deepcopy(config["elements"]["col_AOD_1"])
new_con = ("con1", 1, 1)
config["elements"]["col_AOD_1_copy"]["core"] = "test"
config["elements"]["col_AOD_1_copy"]["singleInput"]["port"] = new_con
original_con = config["elements"]["col_AOD_1"]["singleInput"]["port"]
original_fem = original_con[1]
original_port = original_con[2]
new_fem = new_con[1]
new_port = new_con[2]
config["controllers"]["con1"]["fems"][new_fem]["analog_outputs"][new_port] = config["controllers"]["con1"]["fems"][
    original_fem
]["analog_outputs"][original_port]

print(f"{total_number_of_tweezers=}")
trigger_delay = 21
pulse_duration = 10
with program() as PROG:
    update_frequency("col_AOD_1", 71.45e6)
    update_frequency("col_AOD_1_copy", 71.45e6)
    with infinite_loop_():
        wait(trigger_delay, "trig_1")
        play("const", f"col_AOD_1", duration=pulse_duration)
        play("const", f"col_AOD_1_copy", duration=pulse_duration)
        play("trig", "trig_1", duration=pulse_duration)
        wait(100)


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


# %%
