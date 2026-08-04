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

config["elements"]["col_AOD_1"]["intermediate_frequency"] = 10e6
config["elements"]["col_AOD_1"]["sticky"] = {"analog": True}
with program() as PROG:
    reset_global_phase()
    inp_frame_update = declare_input_stream("client", "frame_update", fixed)
    ramp_to_zero("col_AOD_1")
    # ramping up to (4x4)x0.025=0.4V in (4x4)ns
    play(ramp(0.025), "col_AOD_1", duration=4)
    with infinite_loop_():
        advance_input_stream(inp_frame_update)
        frame_rotation_2pi(inp_frame_update, "col_AOD_1")
    align("col_AOD_1")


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

while True:
    frame_update = input()
    try:
        frame_update = float(frame_update)
    except ValueError:
        print("Quiting...")
        qm.close()
        break
    job.push_to_input_stream("frame_update", frame_update)
# time.sleep(5)
# qm.close()


# %%
