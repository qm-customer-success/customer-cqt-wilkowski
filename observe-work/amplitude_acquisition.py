# %%
"""Sweep one tweezer across the AOD band and record the photodetector response.

Run once per axis. The magnitudes are written to
``configuration/{axis}_amplitude_data.csv`` so ``amplitude_calibration.py`` can
fit them, and the plot plus QUA debug script go under
``data_local/YYYYMMDD/HHMMSS_amplitude_acquisition_<axis>/``.

Set ``SWEEP_AXIS`` to ``"x"`` or ``"y"``, or pass that axis on the command line.
"""

import sys

import matplotlib.pyplot as plt
import numpy as np
import quarc
from qm import QuantumMachinesManager, generate_qua_script
from qm.qua import (
    align,
    declare,
    declare_stream,
    demod,
    fixed,
    for_each_,
    integration,
    measure,
    play,
    program,
    ramp_to_zero,
    save,
    stream_processing,
    update_frequency,
    wait,
)

from amplitude_calibration import calibration_csv_paths
from amplitude_calibration import main as fit_calibration
from configuration import (
    DETECTOR_INPUT_PORT,
    DataConfig,
    config,
    make_run_dir,
    u,
    x_tweezer_elements,
    y_tweezer_elements,
)

# ---------------------------------------------------------------------------
# Sweep parameters
# ---------------------------------------------------------------------------

SWEEP_AXIS = "x"  # "x" or "y"
SWEEP_POINTS = 100
INTEGRATION_TIME = 10 * u.us
SIGNAL_IS_DC = False
TARGET_NAME = "cs"

_positionals = [
    arg
    for arg in sys.argv[1:]
    if arg and not arg.startswith("-") and not arg.endswith(".json") and "/" not in arg and "\\" not in arg
]
if _positionals[:1] in (["x"], ["y"]):
    SWEEP_AXIS = _positionals[0]

if SWEEP_AXIS == "x":
    SWEEP_ELEMENT = x_tweezer_elements[0]
    _locations = DataConfig["tweezer_column_location"]
elif SWEEP_AXIS == "y":
    SWEEP_ELEMENT = y_tweezer_elements[0]
    _locations = DataConfig["tweezer_row_location"]
else:
    raise ValueError(f"SWEEP_AXIS must be 'x' or 'y', got {SWEEP_AXIS!r}")

sweep_frequencies = np.linspace(_locations[0], _locations[-1], SWEEP_POINTS, dtype=int)

# A readout pulse whose length is this sweep's integration window. Copies keep
# the shared ``config`` used by the sorting program intact.
_detector = dict(config["elements"]["detector"])
_detector["operations"] = dict(_detector["operations"])
_detector["operations"]["readout"] = "amplitude_sweep_readout_pulse"
# The tone is an RF carrier. Its amplitude is hypot(I, Q) after demodulation at
# that carrier, so a cable delay cannot hide it in one quadrature. A DC detector
# voltage uses a plain integration instead.
if SIGNAL_IS_DC:
    _pulse_weights = {"constant": "dc_weights"}
    _integration_weights = {
        "dc_weights": {
            "cosine": [(1.0, INTEGRATION_TIME)],
            "sine": [(0.0, INTEGRATION_TIME)],
        },
    }
else:
    _pulse_weights = {"cos": "cos_weights", "sin": "sin_weights"}
    _integration_weights = {
        "cos_weights": {
            "cosine": [(1.0, INTEGRATION_TIME)],
            "sine": [(0.0, INTEGRATION_TIME)],
        },
        "sin_weights": {
            "cosine": [(0.0, INTEGRATION_TIME)],
            "sine": [(1.0, INTEGRATION_TIME)],
        },
    }
sweep_config = {
    **config,
    "elements": {**config["elements"], "detector": _detector},
    "pulses": {
        **config["pulses"],
        "amplitude_sweep_readout_pulse": {
            "operation": "measurement",
            "length": INTEGRATION_TIME,
            "waveforms": {"single": "zero_wf"},
            "digital_marker": "ON",
            "integration_weights": _pulse_weights,
        },
    },
    "integration_weights": {**config["integration_weights"], **_integration_weights},
}

with program() as measure_aod:
    freq = declare(int)
    I = declare(fixed)
    Q = declare(fixed)
    adc_st = declare_stream(adc_trace=True)
    I_st = declare_stream()
    Q_st = declare_stream()
    f_st = declare_stream()

    with for_each_(freq, sweep_frequencies.tolist()):
        update_frequency(SWEEP_ELEMENT, freq)
        update_frequency("detector", freq)

        # 100 cycles of tone before the window, then integrate while it is still playing.
        play("const", SWEEP_ELEMENT, duration=INTEGRATION_TIME // 4 + 100)
        wait(100, "detector")
        if SIGNAL_IS_DC:
            measure("readout", "detector", integration.full("constant", I), adc_stream=adc_st)
        else:
            measure(
                "readout",
                "detector",
                demod.full("cos", I, "out1"),
                demod.full("sin", Q, "out1"),
                adc_stream=adc_st,
            )

        save(I, I_st)
        if not SIGNAL_IS_DC:
            save(Q, Q_st)
        save(freq, f_st)

        align(SWEEP_ELEMENT, "detector")
        ramp_to_zero(SWEEP_ELEMENT)
        wait(1000 // 4, SWEEP_ELEMENT)

    with stream_processing():
        I_st.save_all("I")
        if not SIGNAL_IS_DC:
            Q_st.save_all("Q")
        f_st.save_all("frequencies")
        # One trace per sweep point. The tag is the result name, not the port number.
        if DETECTOR_INPUT_PORT == 1:
            adc_st.input1().save_all("raw_data")
        else:
            adc_st.input2().save_all("raw_data")

# %%
if __name__ == "__main__":
    target = quarc.target(TARGET_NAME)
    qmm = QuantumMachinesManager(host=target.host, cluster_name=target.cluster_name)
    run_dir = make_run_dir(f"amplitude_acquisition_{SWEEP_AXIS}")
    debug_path = run_dir / "amplitude_acquisition_debug.py"
    debug_path.write_text(generate_qua_script(measure_aod, sweep_config), encoding="utf-8")
    print(f"Saved QUA debug script to {debug_path}")

    qm = qmm.open_qm(sweep_config, close_other_machines=False)
    try:
        job = qm.execute(measure_aod)
        job.result_handles.wait_for_all_values()
        i_values = np.asarray(job.result_handles.get("I").fetch_all()["value"], dtype=float)
        frequencies = np.asarray(job.result_handles.get("frequencies").fetch_all()["value"], dtype=float)
        q_values = None if SIGNAL_IS_DC else np.asarray(job.result_handles.get("Q").fetch_all()["value"], dtype=float)
    finally:
        qm.close()

    magnitudes = np.abs(i_values) if SIGNAL_IS_DC else np.hypot(i_values, q_values)
    freq_mhz = frequencies / 1e6
    data = np.column_stack([freq_mhz, magnitudes])
    header = "freq, magnitude"
    data_csv, _coefs_csv = calibration_csv_paths(SWEEP_AXIS)
    np.savetxt(data_csv, data, delimiter=", ", header=header, comments="", fmt=["%.3f", "%.8e"])
    np.savetxt(run_dir / data_csv.name, data, delimiter=", ", header=header, comments="", fmt=["%.3f", "%.8e"])
    print(f"Saved {len(frequencies)} points to {data_csv}")

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(freq_mhz, magnitudes, "o-")
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel("Measured amplitude (V)")
    ax.set_title(f"{SWEEP_AXIS.upper()} AOD frequency response")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig_path = run_dir / f"{SWEEP_AXIS}_amplitude_response.png"
    fig.savefig(fig_path, dpi=150)
    print(f"Saved figure to {fig_path}")
    plt.show()

    # this is slow, so skipped
    # raw_adc = job.result_handles.get("raw_data").fetch_all()
    # plt.plot(np.max(raw_adc["value"], axis=1))

    fit_calibration(SWEEP_AXIS)
