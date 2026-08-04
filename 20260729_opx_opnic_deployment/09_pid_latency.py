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
readout_len = 4
config["elements"]["detector"]["time_of_flight"] = 100
config["pulses"]["const_pulse"]["length"] = readout_len
config["pulses"]["readout_zero_pulse"]["length"] = readout_len
for key, value in config["integration_weights"].items():
    value["cosine"] = [(1.0, readout_len)]
    value["sine"] = [(0.0, readout_len)]

setpoint_v: float | None = -0.005
k_p = 5.0
k_i = 0.05
k_d = 0.0
integral_step = 0.5
inv_time_step = 1 / readout_len

with program() as PROG:
    present_v = declare(fixed)
    adc_integ = declare(fixed)
    # play("const", "col_AOD_1")
    measure("readout", "detector", None, integration.full("constant", adc_integ), timestamp_stream="measure_time")
    play(
        ramp(adc_integ),
        "col_AOD_1",
        duration=readout_len,
        timestamp_stream="play_time",
    )
    assign(present_v, -(adc_integ * (1 / readout_len) << 12))

    error = declare(fixed)
    error_integral = declare(fixed)
    error_derivative = declare(fixed)
    previous_error = declare(fixed)
    control = declare(fixed)
    control_rate = declare(fixed)

    assign(error, setpoint_v - present_v)
    assign(error_integral, error_integral + integral_step * readout_len * error)
    assign(error_derivative, inv_time_step * (previous_error - error))
    assign(previous_error, error)
    assign(control, k_p * error + k_i * error_integral + k_d * error_derivative)

    with if_(Cast.to_bool(control)):
        # next_value = declare(fixed)
        # assign(next_value, present_value + control)
        # with if_((next_value > SATURATION_VALUE) & (control > 0)):
        #     assign(control_rate, (SATURATION_VALUE - present_value) * inv_time_step)
        # with elif_((next_value < -SATURATION_VALUE) & (control < 0)):
        #     assign(control_rate, (-SATURATION_VALUE - present_value) * inv_time_step)
        # with else_():
        #     assign(control_rate, control * inv_time_step)
        assign(control_rate, control * inv_time_step)
    with else_():
        assign(control_rate, 0)

    play(
        ramp(control_rate),
        "col_AOD_1",
        duration=readout_len,
        timestamp_stream="play_time",
    )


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

measure_time = job.result_handles.get("measure_time").fetch_all()["value"] * 4
play_time = job.result_handles.get("play_time").fetch_all()["value"] * 4
print(f"{measure_time} ns")
print(f"{play_time} ns")
tof = config["elements"]["detector"]["time_of_flight"]
print(f"{tof=} ns")
latency = play_time - measure_time - tof
print(f"{latency} ns")

# %%
