# %%
#!%load_ext autoreload
#!%autoreload 2
# %%
"""
Test 7 - Laser stabilization (pulsed PID bursts)

Finite PID loop on detector DC -> sticky ramp correction on col_AOD_1.
Each iteration:
  [optional drift ramp] -> measure detector -> PID -> correction ramp

run_mode:
  open_loop  K_p=K_i=K_d=0  expect drift if drift_per_iter > 0
  pid        feedback on    amplitude should stay near target
  both       run open_loop then pid and compare

Detector voltage: -((adc_integ / readout_len) << 12)  (input polarity)
Requires qm-qua >= 1.3.1. Uses configuration_sticky (sticky ramp on col_AOD_1).
"""

import matplotlib.pyplot as plt
import numpy as np
from configuration_sticky import *
from qm import QuantumMachinesManager, SimulationConfig
from qm.qua import *
from qualang_tools.results import fetching_tool

AOM_ELEMENT = "col_AOD_1"
DETECTOR_ELEMENT = "detector"
IS_LOOPBACK = False

# --- PID / loop parameters ---------------------------------------------------
NUM_POINTS = 100  # iterations per burst
TIME_STEP_CC = 1  # ramp duration (clock cycles, 4 ns each)
TIME_STEP = TIME_STEP_CC * 4
INV_TIME_STEP = 1.0 / TIME_STEP

DRIFT_PER_ITER = 0  # total open-loop drift per iteration (over one TIME_STEP ramp)
# DRIFT_PER_ITER = -0.001  # total open-loop drift per iteration (over one TIME_STEP ramp)
DRIFT_RATE = DRIFT_PER_ITER * INV_TIME_STEP

# None -> capture setpoint from first measurement; float -> fixed target in volts
INIT_VOLTAGE: float = 0.4
TARGET_VOLTAGE: float | None = -0.005
SATURATION_VALUE: float = 0.5

# "open_loop" | "pid" | "both"
RUN_MODE = "pid"

K_P = 5.0
K_I = 0.05
K_D = 0.0
INTEGRAL_STEP = 0.5

# --- How to run --------------------------------------------------------------
simulate = True  # True: simulate on the OPX; False: run on the OPX
SIM_DURATION_NS = TIME_STEP * 10 + 1000
SIM_WAIT_TIMEOUT_S = 120
SAVE_DATA = False


if IS_LOOPBACK:
    config["elements"][AOM_ELEMENT]["intermediate_frequency"] = 0

readout_len = TIME_STEP
config["pulses"]["readout_zero_pulse"]["length"] = readout_len
for key, value in config["integration_weights"].items():
    value["cosine"] = [(1.0, readout_len)]
    value["sine"] = [(0.0, readout_len)]


def PID_derivation(
    present_value,
    setpoint_value,
    k_p,
    k_i,
    k_d,
    integral_step,
    time_step,
    inv_time_step,
):
    """One PID step; returns ramp-rate control for play(ramp(...), duration=TIME_STEP_CC)."""
    error = declare(fixed)
    error_integral = declare(fixed)
    error_derivative = declare(fixed)
    previous_error = declare(fixed)
    control = declare(fixed)
    control_rate = declare(fixed)

    assign(error, setpoint_value - present_value)
    assign(error_integral, error_integral + integral_step * time_step * error)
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

    return control, control_rate, error, error_integral, error_derivative


def get_current_voltage(adc_integ, voltage_curr):
    measure("readout", DETECTOR_ELEMENT, None, integration.full("constant", adc_integ))
    # measure("readout", DETECTOR_ELEMENT, None, integration.full("constant", adc_integ, "out1"))
    # sign is negative due to OPX inverted input polarity
    assign(voltage_curr, -(adc_integ * (1 / readout_len) << 12))


def build_program(k_p: float, k_i: float, k_d: float, target_voltage: float | None = TARGET_VOLTAGE):
    """Build a finite PID burst program for the given gains and optional target."""
    with program() as prog:
        n = declare(int)
        adc_integ = declare(fixed)

        amplitude_st = declare_stream()
        amplitude_target_st = declare_stream()
        error_st = declare_stream()
        error_integral_st = declare_stream()
        error_derivative_st = declare_stream()
        control_st = declare_stream()

        ramp_to_zero(AOM_ELEMENT)
        play(ramp(INIT_VOLTAGE / TIME_STEP), AOM_ELEMENT, duration=TIME_STEP_CC)
        align()

        voltage_curr = declare(fixed)
        get_current_voltage(adc_integ, voltage_curr)

        if target_voltage is None:
            voltage_target = declare(fixed)
            assign(voltage_target, voltage_curr)
        else:
            voltage_target = declare(fixed, value=target_voltage)
        align()

        with for_(n, 0, n < NUM_POINTS, n + 1):
            if DRIFT_RATE != 0:
                play(ramp(DRIFT_RATE), AOM_ELEMENT, duration=TIME_STEP_CC)

            get_current_voltage(adc_integ, voltage_curr)
            control, control_rate, error, error_integral, error_derivative = PID_derivation(
                voltage_curr,
                voltage_target,
                k_p,
                k_i,
                k_d,
                INTEGRAL_STEP,
                TIME_STEP,
                INV_TIME_STEP,
            )
            play(ramp(control_rate), AOM_ELEMENT, duration=TIME_STEP_CC)

            save(voltage_curr, amplitude_st)
            save(voltage_target, amplitude_target_st)
            save(error, error_st)
            save(error_integral, error_integral_st)
            save(error_derivative, error_derivative_st)
            save(control, control_st)

        align()

        with stream_processing():
            amplitude_st.save_all("amplitude")
            amplitude_target_st.save_all("amplitude_target")
            error_st.save_all("error")
            error_integral_st.save_all("error_integral")
            error_derivative_st.save_all("error_derivative")
            control_st.save_all("control")

    return prog


def _flatten_fetch(values) -> np.ndarray:
    return np.asarray(values, dtype=float).ravel()


def fetch_results(job) -> dict[str, np.ndarray | float]:
    results = fetching_tool(
        job,
        data_list=["amplitude", "amplitude_target", "error", "error_integral", "error_derivative", "control"],
        mode="wait_for_all",
    )
    amplitude, amplitude_target, error, error_integral, error_derivative, control = results.fetch_all()
    amplitude = _flatten_fetch(amplitude)
    amplitude_target = _flatten_fetch(amplitude_target)
    control = _flatten_fetch(control)
    return {
        "amplitude": amplitude,
        "amplitude_target": amplitude_target,
        "error": _flatten_fetch(error),
        "error_integral": _flatten_fetch(error_integral),
        "error_derivative": _flatten_fetch(error_derivative),
        "control": control,
        "target": float(amplitude_target[0]) if len(amplitude_target) else 0.0,
    }


def build_run_list() -> list[tuple[str, float, float, float]]:
    if RUN_MODE == "open_loop":
        return [("no_pid", 0.0, 0.0, 0.0)]
    if RUN_MODE == "pid":
        return [("with_pid", K_P, K_I, K_D)]
    if RUN_MODE == "both":
        return [("no_pid", 0.0, 0.0, 0.0), ("with_pid", K_P, K_I, K_D)]
    raise ValueError(f"Unknown RUN_MODE: {RUN_MODE!r}. Use 'open_loop', 'pid', or 'both'.")


def plot_single_run(axs, label: str, data: dict) -> None:
    """Draw five stacked traces on pre-created axes."""
    time_idx = np.arange(len(data["amplitude"]))
    axs[0].plot(time_idx, data["amplitude"], label="Voltage")
    axs[0].axhline(data["target"], color="k", linestyle="--", label="Target")
    axs[0].set_ylabel("Voltage [V]")
    axs[0].set_title(f"Detector ({label})")
    axs[0].legend()
    axs[0].grid(True)

    axs[1].plot(time_idx, data["control"], label="Control")
    axs[1].set_ylabel("Control [V/iter]")
    axs[1].set_title("Control")
    axs[1].legend()
    axs[1].grid(True)

    axs[2].plot(time_idx, data["error"], color="C1")
    axs[2].set_ylabel("Error [V]")
    axs[2].set_title("Error")
    axs[2].grid(True)

    axs[3].plot(time_idx, data["error_integral"], color="C2")
    axs[3].set_ylabel("Integral [V]")
    axs[3].set_title("Integral")
    axs[3].grid(True)

    axs[4].plot(time_idx, data["error_derivative"], color="C3")
    axs[4].set_xlabel("Iteration")
    axs[4].set_ylabel("Derivative [V/iter]")
    axs[4].set_title("Derivative")
    axs[4].grid(True)


def plot_comparison(open_loop: dict, pid: dict):
    time_idx = np.arange(len(open_loop["amplitude"]))
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(time_idx, open_loop["amplitude"], label="No PID (open loop)", color="C0")
    ax.plot(time_idx, pid["amplitude"], label="With PID", color="C1")
    ax.axhline(pid["target"], color="k", linestyle="--", label="Target")
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Voltage [V]")
    ax.set_title("Test 7 - open loop vs PID")
    ax.legend()
    ax.grid(True)
    plt.tight_layout()
    return fig


#####################################
#  Open Communication with the QOP  #
#####################################

qmm = QuantumMachinesManager(host=qop_ip, cluster_name=cluster_name, timeout=300)

if simulate:
    prog = build_program(K_P, K_I, K_D)
    job = qmm.simulate(config, prog, SimulationConfig(duration=SIM_DURATION_NS))
    job.wait_until("Done", timeout=SIM_WAIT_TIMEOUT_S)
    samples = job.get_simulated_samples(include_analog=True, include_digital=True)
    waveform_report = job.get_simulated_waveform_report()
    waveform_report.create_plot(samples, plot=True)
else:
    results_by_label: dict[str, dict] = {}
    qm = qmm.open_qm(config, close_other_machines=True)
    try:
        for label, kp, ki, kd in build_run_list():
            print("-" * 70)
            print(f"Run: {label}  K_p={kp}, K_i={ki}, K_d={kd}")
            print(
                f"  time_step={TIME_STEP}, drift_per_iter={DRIFT_PER_ITER}, "
                f"target={'first measurement' if TARGET_VOLTAGE is None else TARGET_VOLTAGE}"
            )
            print("-" * 70)

            prog = build_program(kp, ki, kd)
            job = qm.execute(prog)
            try:
                results_by_label[label] = fetch_results(job)
            finally:
                try:
                    job.cancel()
                except Exception:
                    pass

            amp = results_by_label[label]["amplitude"]
            err = results_by_label[label]["error"]
            tail = max(10, len(amp) // 5)
            print(f"  target: {results_by_label[label]['target']:.6g} V")
            print(f"  start: {amp[0]:.6g} V, end: {amp[-1]:.6g} V")
            print(f"  amplitude std (last {tail}): {np.std(amp[-tail:]):.6g} V")
            print(f"  mean |error| (last {tail}): {np.mean(np.abs(err[-tail:])):.6g} V")

            fig, axs = plt.subplots(5, 1, sharex=True, figsize=(10, 8))
            plot_single_run(axs, label, results_by_label[label])
            plt.tight_layout()

            if SAVE_DATA:
                t = np.arange(len(amp))
                out_path = save_dir / f"test7_pulsed_{label}.csv"
                data = np.column_stack(
                    (
                        t,
                        amp,
                        err,
                        results_by_label[label]["error_integral"],
                        results_by_label[label]["error_derivative"],
                    )
                )
                np.savetxt(
                    out_path,
                    data,
                    header="iteration,voltage_V,error_V,integral_V,derivative_V_per_iter",
                    comments="",
                    fmt=["%d", "%.6g", "%.6g", "%.6g", "%.6g"],
                )
                print(f"Saved: {out_path}")

        if RUN_MODE == "both":
            plot_comparison(results_by_label["no_pid"], results_by_label["with_pid"])
            no_pid_std = np.std(results_by_label["no_pid"]["amplitude"][-20:])
            pid_std = np.std(results_by_label["with_pid"]["amplitude"][-20:])
            print("-" * 70)
            print(f"Open-loop std (last 20): {no_pid_std:.6g} V")
            print(f"PID std (last 20):       {pid_std:.6g} V")
            if pid_std < no_pid_std:
                print("PID run is more stable than open loop.")
            else:
                print("WARNING: PID did not reduce scatter vs open loop — tune K_p/K_i.")

        plt.show()
    finally:
        qm.close()

# %%
