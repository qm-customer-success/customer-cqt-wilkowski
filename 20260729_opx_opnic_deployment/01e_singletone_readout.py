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
set_freqeuncy = 100e6
with program() as PROG:
    raw_adc = declare_stream(adc_trace=True)
    update_frequency("col_AOD_1", set_freqeuncy)
    play("const", f"col_AOD_1")
    measure("readout", "detector", adc_stream=raw_adc)

    with stream_processing():
        if LF_RO[1] == 1:
            raw_adc.input1().save_all("raw_data")
        else:
            raw_adc.input2().save_all("raw_data")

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

job.wait_until("Done")
adc = job.result_handles.get("raw_data").fetch_all()

# %%
import numpy as np
from qualang_tools.units import unit

u = unit()

for _adc in adc:
    fig, axs = plt.subplots(2, 1, figsize=(10, 8))
    adc_V = u.raw2volts(_adc[0])
    t_us = np.arange(len(adc_V)) * 1e6 / 1e9
    axs[0].plot(t_us, adc_V)
    axs[0].set_xlabel("Time (us)")
    axs[0].set_ylabel("Voltage (V)")
    axs[0].set_title("ADC Trace")

    adc_V = u.raw2volts(_adc[0])
    print(f"Vp~={(max(adc_V) - min(adc_V)) / 2:.3f}V")
    print(f"expecting Vp={chirp_pulse_amplitude:.3f}V")

    fs = 1e9  # sampling frequency [Hz]
    n = len(adc_V)

    # Remove DC offset and compute one-sided FFT
    x = adc_V - np.mean(adc_V)
    fft_V = np.fft.rfft(x)
    freq_Hz = np.fft.rfftfreq(n, d=1 / fs)

    # Single-sided amplitude spectrum
    amplitude_V = np.abs(fft_V) * 2 / n
    amplitude_V[0] /= 2

    axs[1].plot(freq_Hz / 1e6, amplitude_V)
    axs[1].axvline(set_freqeuncy / 1e6, color="red", linestyle="--")
    axs[1].set_xlim(0, set_freqeuncy * 2 / 1e6)
    axs[1].set_xlabel("Frequency (MHz)")
    axs[1].set_ylabel("Amplitude (V)")
plt.show()

plt.plot(adc_V[500:620])
plt.show()

# %%
