# %%
import importlib

import configuration
from qm.qua import *

importlib.reload(configuration)
import matplotlib.pyplot as plt
import numpy as np
from configuration import *
from matplotlib.ticker import FuncFormatter
from qm import LoopbackInterface, SimulationConfig


def plot_multitone_spectrum(
    ax,
    signal,
    sampling_rate,
    period_ns,
    frequencies,
    amplitudes,
    title,
):
    signal = np.asarray(signal, dtype=float)
    frequencies = np.asarray(frequencies, dtype=float)
    amplitudes = np.asarray(amplitudes, dtype=float)

    # Drop the leading zeros before the first play, then use all complete periods.
    signal = signal[np.argmax(np.abs(signal) > 0) :]
    samples_per_period = round(period_ns * 1e-9 * sampling_rate)
    n_periods = len(signal) // samples_per_period

    if n_periods < 1:
        raise ValueError("Simulation must contain at least one complete period.")

    n = n_periods * samples_per_period
    signal = signal[:n]

    print(f"{title}:")
    print(f"  Observation time: {n / sampling_rate * 1e6:.2f} us")
    print(f"  FFT resolution:   {sampling_rate / n / 1e3:.2f} kHz")

    # Single-sided FFT with peak amplitude normalization.
    spectrum = np.fft.rfft(signal)
    fft_frequencies = np.fft.rfftfreq(n, d=1 / sampling_rate)

    fft_amplitudes = 2 * np.abs(spectrum) / n
    fft_amplitudes[0] /= 2

    if n % 2 == 0:
        fft_amplitudes[-1] /= 2

    # Frequency range of interest.
    fmin = np.min(frequencies) - 2e6
    fmax = np.max(frequencies) + 2e6

    mask = (fft_frequencies >= fmin) & (fft_frequencies <= fmax)

    # Simulated FFT: discrete frequency components.
    ax.stem(
        fft_frequencies[mask] / 1e6,
        fft_amplitudes[mask] * 1e3,
        linefmt="C0-",
        markerfmt="C0.",
        basefmt=" ",
        label="Simulated",
    )

    # Configured frequency components.
    ax.scatter(
        frequencies / 1e6,
        amplitudes * 1e3,
        color="C1",
        marker="x",
        s=70,
        linewidths=2,
        zorder=5,
        label="Configured",
    )

    ax.set_xlim(fmin / 1e6, fmax / 1e6)
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("Peak amplitude (mV)")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend()


# %%
with program() as prog:
    with infinite_loop_():
        play("multitone", "AOD_horizontal")
    with infinite_loop_():
        play("multitone", "AOD_vertical")


# ============================================================
# Network configuration
# ============================================================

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

# ============================================================
# Run the program
# ============================================================

if not simulate:
    qm = qmm.open_qm(config, close_other_machines=True)
    job = qm.execute(prog)
else:
    job = qmm.simulate(
        config,
        prog,
        SimulationConfig(
            duration=int(simulate_duration_ns // 4),  # duration of simulation in units of 4 ns
        ),
    )
    job.wait_until("Done")

    samples = job.get_simulated_samples()
    waveform_report = job.get_simulated_waveform_report()
    waveform_report.create_plot(samples, plot=True, save_path=None)

    # ============================================================
    # Extract simulated outputs
    # ============================================================

    horizontal_label = f"{FEM_SLOT}-{HORIZONTAL_PORT}"
    vertical_label = f"{FEM_SLOT}-{VERTICAL_PORT}"

    sample_horizontal = np.asarray(samples[CON].analog[horizontal_label])
    sample_vertical = np.asarray(samples[CON].analog[vertical_label])

    sampling_rate_horizontal = samples[CON].analog_sampling_rate[horizontal_label]
    sampling_rate_vertical = samples[CON].analog_sampling_rate[vertical_label]

    horizontal_frequencies = CARRIER_FREQUENCY + np.asarray(horizontal_detuning)
    vertical_frequencies = CARRIER_FREQUENCY + np.asarray(vertical_detuning)

    # ============================================================
    # Plot FFTs
    # ============================================================
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(11, 8),
        constrained_layout=True,
    )

    plot_multitone_spectrum(
        axes[0],
        sample_horizontal,
        sampling_rate_horizontal,
        config["pulses"]["AOD_horizontal_pulse"]["length"],
        horizontal_frequencies,
        horizontal_amplitudes,
        "Horizontal AOD",
    )

    plot_multitone_spectrum(
        axes[1],
        sample_vertical,
        sampling_rate_vertical,
        config["pulses"]["AOD_vertical_pulse"]["length"],
        vertical_frequencies,
        vertical_amplitudes,
        "Vertical AOD",
    )

    plt.show()

# %%
