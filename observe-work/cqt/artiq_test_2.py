import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import yaml
from cqt.configuration.configuration_artiq import *
from qm import QuantumMachinesManager
from qm.qua import *
from cqt.cqt_naa import CQT_NAA_ROOT, TOF_YAML, start_artiq_sequence


with program() as PROG:
    n = declare(int)
    num_shots = yaml.safe_load(TOF_YAML.read_text())["scan"]["num_shots"]
    wait(int(5e9 / 4), "artiq_trigger") 
    with for_(n, 0, n < num_shots, n + 1):
        play("pulse", "artiq_trigger")
        wait_for_trigger("detector")
        wait(5000, "detector") 
        wait_for_trigger("detector")
        # AOD tone on the first column once ARTIQ's 2nd trigger arrives; align so it waits for that trigger.
        align("detector", "col_AOD_1", "row_AOD_1")
        for op in ("rampup", "const", "rampdown"):
            play(op, "col_AOD_1")
            play(op, "row_AOD_1")
        align()
        wait(int(200e6 / 4), "artiq_trigger")

qmm = QuantumMachinesManager(host=qop_ip, cluster_name=cluster_name, timeout=300)

qm = qmm.open_qm(config, close_other_machines=True)
job = qm.execute(PROG)
start_artiq_sequence(CQT_NAA_ROOT / "experiments/tof_tweezer/tof_tweezer_run.py")
