"""AOD on/off check: hold one X tone and one Y tone at their normal amplitude for HOLD_S seconds.

No ARTIQ, no Observe, no sorting -- only the OPX and the AOD chain. Look at the tweezer camera / a scope on
the OPX outputs (X: LF-FEM slot 5 port 3, Y: slot 1 port 4) while it runs:
  light / RF seen  -> OPX + RF chain + AOD work; the problem is in the sequence.
  nothing seen     -> check the RF amplifier (power, enable/interlock), cables, AOD driver, beam path.
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import time

# This test only: X tone at 0.45 V, same as Y (one tone, so no multi-tone sum). Set before configuration is imported.
# os.environ["AOD_X_TONE_AMPLITUDE"] = "0.45"   # OFF: 0.45 V continuous for 60 s is far beyond what the X (multitone)
#                                                # amplifier normally sees (<=0.3 V for <1 ms); suspected in its failure

import quarc
from qm import QuantumMachinesManager
from qm.qua import for_, declare, play, program, ramp_to_zero, wait

from configuration import X_TONE_AMPLITUDE, Y_TONE_AMPLITUDE, config

# HOLD_S = 60          # seconds the tones stay on
HOLD_S = 60           # seconds the tones stay on; keep short: the amplifiers normally see sub-ms bursts, not CW
X_EL, Y_EL = "x_tweezer_1", "y_tweezer_1"   # first column / first row frequency (config IFs)

with program() as prog:
    i = declare(int)
    play("rampup", X_EL)                  # sticky elements: the tone stays at the ramp's end amplitude
    play("rampup", Y_EL)
    with for_(i, 0, i < HOLD_S, i + 1):   # one wait() caps at ~8.6 s, so wait 1 s HOLD_S times
        wait(int(1e9 / 4), X_EL, Y_EL)
    play("rampdown", X_EL)
    play("rampdown", Y_EL)
    ramp_to_zero(X_EL)
    ramp_to_zero(Y_EL)

if __name__ == "__main__":
    target = quarc.target("opx")
    qmm = QuantumMachinesManager(host=target.host, cluster_name=target.cluster_name)
    qm = qmm.open_qm(config, close_other_machines=True)
    print(f"{X_EL} at {X_TONE_AMPLITUDE} V and {Y_EL} at {Y_TONE_AMPLITUDE} V on for {HOLD_S} s -- look now")
    job = qm.execute(prog)
    time.sleep(HOLD_S + 2)   # the program ramps the tones down by itself after HOLD_S
    print("done, tones off")
