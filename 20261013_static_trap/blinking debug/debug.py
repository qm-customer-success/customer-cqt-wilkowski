# %%
# Single QUA script generated at 2026-10-13 10:39:11.541547
# QUA library version: 1.3.1

from configuration import *
from qm import CompilerOptionArguments
from qm.qua import *

with program() as prog:
    frame_rotation_2pi(0.17113963233363683, "col_AOD_1")
    frame_rotation_2pi(0.17113963233363683, "row_AOD_1")
    frame_rotation_2pi(0.10557980849513693, "col_AOD_2")
    frame_rotation_2pi(0.10557980849513693, "row_AOD_2")
    frame_rotation_2pi(0.6161583315084388, "col_AOD_3")
    frame_rotation_2pi(0.6161583315084388, "row_AOD_3")
    frame_rotation_2pi(0.8772713297035499, "col_AOD_4")
    frame_rotation_2pi(0.8772713297035499, "row_AOD_4")
    frame_rotation_2pi(0.10778796483084596, "col_AOD_5")
    frame_rotation_2pi(0.10778796483084596, "row_AOD_5")
    frame_rotation_2pi(0.18641367196089365, "col_AOD_6")
    frame_rotation_2pi(0.18641367196089365, "row_AOD_6")
    frame_rotation_2pi(0.605755602175364, "col_AOD_7")
    frame_rotation_2pi(0.605755602175364, "row_AOD_7")
    frame_rotation_2pi(0.33989525711889435, "col_AOD_8")
    frame_rotation_2pi(0.33989525711889435, "row_AOD_8")
    with infinite_loop_():
        play("const", "col_AOD_1")
        play("const", "col_AOD_2")
        play("const", "col_AOD_3")
        play("const", "col_AOD_4")
        play("const", "col_AOD_5")
        play("const", "col_AOD_6")
        play("const", "col_AOD_7")
        play("const", "col_AOD_8")
        play("const", "row_AOD_1")
        play("const", "row_AOD_2")
        play("const", "row_AOD_3")
        play("const", "row_AOD_4")
        play("const", "row_AOD_5")
        play("const", "row_AOD_6")
        play("const", "row_AOD_7")
        play("const", "row_AOD_8")


from qm import QuantumMachinesManager
from qm.simulate import SimulationConfig

con_ips = {
    "CS_3": "172.16.33.115",
    "CS_4": "172.16.33.114",
    "CS_5": "172.16.33.124",
    "CS_6": "172.16.33.126",
    "CS_OAS": "172.16.33.116",
}

cluster_name = "CS_4"
con_ip = con_ips[cluster_name]
qmm = QuantumMachinesManager(host=con_ip, cluster_name=cluster_name)

simulate = True
simulate_duration_ns = 10_000

# prog = node.namespace["qua_program"]
# config = node.machine.generate_config()
if simulate:
    job = qmm.simulate(
        config,
        prog,
        SimulationConfig(
            duration=int(simulate_duration_ns // 4),  # duration of simulation in units of 4 ns
        ),
    )
    job.wait_until("Done")

    # get DAC and digital samples (optional).
    samples = job.get_simulated_samples()
    # get the waveform report object
    waveform_report = job.get_simulated_waveform_report()
    waveform_report.create_plot(samples, plot=True, save_path=None)
else:
    qm = qmm.open_qm(config, close_other_machines=True)
    job = qm.execute(prog)
