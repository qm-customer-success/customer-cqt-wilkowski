import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import yaml
import importlib
from cqt.configuration.configuration_artiq import *
from qm import LoopbackInterface, QuantumMachinesManager, SimulationConfig
from qm.qua import *
from shared import capture_frames, default_output_dir, parse_capture_args, plot_frames, save_frames
PARAMS_YAML_PATH = Path("experiments/tof_tweezer/tof_tweezer_sequence.yaml")
CQT_NAA_ROOT = Path("/home/opxinterfacepc/Desktop/cqt-naa") 


def _start_artiq_sequence(runner_path) -> None:
    """Run a cqt-naa ARTIQ experiment runner in-process -- imports its module and
    calls its own `run()` directly, no subprocess, no separate interpreter.
    `run()` submits with `wait=True` internally, so this call blocks until the
    ARTIQ sequence actually finishes before returning.

    Needs sipyco/pyyaml/requests importable in THIS process -- all come from
    this project's own env. Don't add the Nix ARTIQ site-packages to sys.path:
    it's built for Python 3.13 and its numpy shadows the venv's (3.14) one.

    Requires `artiq_session` already running in cqt-naa/controller/ARTIQ in a
    separate terminal -- this only submits to that master's scheduler, it does
    not start one.

    Call this AFTER `job = quarc.run(experiment.run, ...)` has deployed the OPX,
    not before and not from inside the QUA module -- the OPX needs to already be
    running and parked at its own `wait_for_trigger` before ARTIQ can usefully be
    kicked off, otherwise there is no real-time window where the two can actually
    exchange trigger edges. See the conversation history.
    """
    runner_path = Path(runner_path)
    sys.path.insert(0, str(runner_path.parent))

    runner_module = importlib.import_module(runner_path.stem)
    runner_module.run()

with program() as PROG:
    n = declare(int)
    num_shots = yaml.safe_load((CQT_NAA_ROOT / PARAMS_YAML_PATH).read_text())["scan"]["num_shots"]
    wait(int(5e9 / 4), "artiq_trigger") 
    with for_(n, 0, n < num_shots, n + 1):
        play("pulse", "artiq_trigger")
        # wait(4000, "artiq_trigger")
        wait_for_trigger("detector")
        wait(5000, "detector") 
        wait_for_trigger("detector")
        # play("pulse", "imaging_trigger")
        # AOD tone on the first column once ARTIQ's 2nd trigger arrives; align so it waits for that trigger.
        align("detector", "col_AOD_1", "row_AOD_1")
        for op in ("rampup", "const", "rampdown"):
            play(op, "col_AOD_1")
            play(op, "row_AOD_1")
        align()
        wait(int(200e6 / 4), "artiq_trigger")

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
_start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
