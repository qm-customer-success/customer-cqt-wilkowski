import math

import numpy as np
from qm.qua import *

# ============================================================
# Hardware
# ============================================================

CON = "con1"
FEM_SLOT = 5

HORIZONTAL_PORT = 1
VERTICAL_PORT = 3

SAMPLING_RATE = int(2e9)
MAX_AMPLITUDE = 0.499
MAX_PERIOD_NS = 10_000

number_of_horizontal_tweezers = 100
number_of_vertical_tweezers = 100


# ============================================================
# Frequencies
# ============================================================

CARRIER_FREQUENCY = 75e6
horizontal_detuning = 1e6 * np.arange(1, number_of_horizontal_tweezers + 1)
vertical_detuning = 1e6 * np.arange(1, number_of_vertical_tweezers + 1)


# ============================================================
# Initial phases (radians)
# ============================================================

newman_phases = lambda N: np.arange(N) ** 2 / (2 * N) * 2 * np.pi

horizontal_initial_phases = newman_phases(number_of_horizontal_tweezers)
vertical_initial_phases = newman_phases(number_of_vertical_tweezers)


# ============================================================
# Amplitudes
# ============================================================

horizontal_relative_amplitudes = (
    np.ones(number_of_horizontal_tweezers) + np.arange(number_of_horizontal_tweezers) / number_of_horizontal_tweezers
)
vertical_relative_amplitudes = np.ones(number_of_vertical_tweezers)

horizontal_amplitudes = MAX_AMPLITUDE / np.sum(horizontal_relative_amplitudes) * horizontal_relative_amplitudes
vertical_amplitudes = MAX_AMPLITUDE / np.sum(vertical_relative_amplitudes) * vertical_relative_amplitudes

# ============================================================
# Waveform generator
# ============================================================


def generate_multitone_waveform(
    frequencies_hz,
    amplitudes,
    phases_rad,
    sampling_rate=SAMPLING_RATE,
    max_amplitude=MAX_AMPLITUDE,
    max_period_ns=MAX_PERIOD_NS,
):
    """
    Generate the shortest phase-continuous repeating waveform.

    Frequencies are absolute DAC output frequencies (Hz).
    Phases are in radians.

    Returns
    -------
    waveform : list[float]
        One complete period of the multitone signal.
    length_ns : int
        Duration of that period in nanoseconds.
    """

    frequencies = np.asarray(frequencies_hz, dtype=float)
    amplitudes = np.asarray(amplitudes, dtype=float)
    phases = np.asarray(phases_rad, dtype=float)

    if (
        frequencies.ndim != 1
        or frequencies.size == 0
        or frequencies.shape != amplitudes.shape
        or frequencies.shape != phases.shape
    ):
        raise ValueError("Frequencies, amplitudes and phases must have matching 1D shapes.")

    if not all(np.all(np.isfinite(x)) for x in (frequencies, amplitudes, phases)):
        raise ValueError("All input values must be finite.")

    if np.any(np.abs(frequencies) >= sampling_rate / 2):
        raise ValueError("Frequency exceeds the Nyquist limit.")

    # Exact integer-Hz frequency representation.
    f_int = np.rint(frequencies).astype(np.int64)

    if not np.allclose(frequencies, f_int, rtol=0, atol=1e-6):
        raise ValueError("Frequencies must be specified on a 1 Hz grid.")

    fs_int = int(sampling_rate)

    # The sampled waveform repeats after:
    # N = fs / gcd(fs, f1, f2, ..., fN).
    gcd_hz = int(np.gcd.reduce(np.r_[fs_int, f_int]))
    period_samples = fs_int // gcd_hz

    # Round up to an integer multiple of 4 ns,
    # maintaining exact phase periodicity.
    clock_samples = int(round(sampling_rate * 4e-9))
    n_samples = math.lcm(period_samples, clock_samples)

    # Minimum pulse duration: 16 ns.
    min_samples = int(round(16e-9 * sampling_rate))
    n_samples *= math.ceil(min_samples / n_samples)

    length_ns = int(round(n_samples * 1e9 / sampling_rate))

    if length_ns > max_period_ns:
        raise ValueError(
            f"Required repeating period is {length_ns} ns, "
            f"exceeding the maximum {max_period_ns} ns. "
            "Quantize the frequencies to a coarser common grid."
        )

    # Exclude the final endpoint to ensure correct duplication.
    t = np.arange(n_samples) / sampling_rate

    if round(np.sum(np.abs(amplitudes)), 10) > max_amplitude:
        raise ValueError("Combined tone amplitudes may exceed DAC full scale.")

    waveform = np.zeros(n_samples, dtype=float)

    for f, a, phi in zip(frequencies, amplitudes, phases):
        waveform += a * np.cos(2 * np.pi * f * t + phi)

    return waveform.tolist(), length_ns


# ============================================================
# Generate AOD waveforms
# ============================================================

AOD_horizontal_wf, horizontal_length_ns = generate_multitone_waveform(
    frequencies_hz=CARRIER_FREQUENCY + horizontal_detuning,
    amplitudes=horizontal_amplitudes,
    phases_rad=horizontal_initial_phases,
)

AOD_vertical_wf, vertical_length_ns = generate_multitone_waveform(
    frequencies_hz=CARRIER_FREQUENCY + vertical_detuning,
    amplitudes=vertical_amplitudes,
    phases_rad=vertical_initial_phases,
)

print(f"horizontal waveform: {horizontal_length_ns} ns")
print(f"vertical waveform:   {vertical_length_ns} ns")


# ============================================================
# OPX1000 LF-FEM configuration
# ============================================================

_port_cfg = {
    "offset": 0.0,
    "sampling_rate": SAMPLING_RATE,
    "output_mode": "direct",
    "upsampling_mode": "mw",
}
if SAMPLING_RATE != int(1e9):
    del _port_cfg["upsampling_mode"]

config = {
    "version": 1,
    "controllers": {
        CON: {
            "type": "opx1000",
            "fems": {
                FEM_SLOT: {
                    "type": "LF",
                    "analog_outputs": {
                        HORIZONTAL_PORT: dict(_port_cfg),
                        VERTICAL_PORT: dict(_port_cfg),
                    },
                },
            },
        },
    },
    "elements": {
        "AOD_horizontal": {
            "singleInput": {
                "port": (CON, FEM_SLOT, HORIZONTAL_PORT),
            },
            "intermediate_frequency": 0,
            "operations": {
                "multitone": "AOD_horizontal_pulse",
            },
        },
        "AOD_vertical": {
            "singleInput": {
                "port": (CON, FEM_SLOT, VERTICAL_PORT),
            },
            "intermediate_frequency": 0,
            "operations": {
                "multitone": "AOD_vertical_pulse",
            },
        },
    },
    "pulses": {
        "AOD_horizontal_pulse": {
            "operation": "control",
            "length": horizontal_length_ns,
            "waveforms": {
                "single": "AOD_horizontal_wf",
            },
        },
        "AOD_vertical_pulse": {
            "operation": "control",
            "length": vertical_length_ns,
            "waveforms": {
                "single": "AOD_vertical_wf",
            },
        },
    },
    "waveforms": {
        "AOD_horizontal_wf": {
            "type": "arbitrary",
            "samples": AOD_horizontal_wf,
        },
        "AOD_vertical_wf": {
            "type": "arbitrary",
            "samples": AOD_vertical_wf,
        },
    },
}
