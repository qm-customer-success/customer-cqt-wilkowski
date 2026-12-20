"""OpticalPumpingImage: one image before and one after optical pumping, both classified by Observe.

Per shot (ARTIQ scripts/optical_pumping.py with op_only: True):
  OPX sends "go" to ARTIQ -> MOT / PGC / tweezer load
  -> ARTIQ pulse 1 on ttl10 when it opens the imaging shutter for image 1 -> OPX arms the camera, reads and classifies
  -> OP block
  -> ARTIQ pulse 2 at the readout -> OPX arms the camera, reads and classifies
  -> ARTIQ pulse 3 "shot done" (after mot_unload) -> next shot (same handshake as TofExperiment).
"""

from pathlib import Path

import yaml
from configuration import DataConfig
from generated.qua.modules.optical_pumping_image import OpticalPumpingImage as OpticalPumpingImageBase
from qm.qua import align, assign, declare, declare_stream, for_, if_, play, save, stream_processing, wait, wait_for_trigger, while_
from qm_runtime.qua.debug import INFO, qm_debug
from quarc_observe.packets import MAX_CHUNK_ACTIONS

PARAMS_YAML_PATH = Path("/home/opxinterfacepc/Desktop/cqt-naa/experiments/tof_tweezer/tof_tweezer_sequence.yaml")
PARAMS = yaml.safe_load(PARAMS_YAML_PATH.read_text())


def scan_points():
    """(parameter name, value) of every scan point, in the order optical_pumping.py runs them; one entry = no scan."""
    names = ("blowaway_time", "optical_pumping_time", "depumping_time", "pushout_freq")
    points = [(name, float(v)) for name in names for v in (PARAMS["op_scan"][f"{name}_scan"] or [])]
    return points or [("no scan", 0.0)]


class OpticalPumpingImage(OpticalPumpingImageBase):
    num_shots = PARAMS["scan"]["num_shots"]                # per scan point
    n_total = num_shots * len(scan_points())               # = n_total in optical_pumping.py
    IMAGES_PER_SHOT = 2
    array_len = DataConfig["grid_rows"] * DataConfig["grid_cols"]
    SHOT_GAP_CYCLES = int(10e-3 * 1e9 / 4)                 # 10 ms after "shot done": ARTIQ opens its gate for the next go

    def config(self):
        from configuration import config
        return config

    def declarations(self):
        self.n = declare(int)
        self.k = declare(int)
        self.i = declare(int)
        self.num_actions = declare(int)
        self.remaining = declare(int)
        self.pulled = declare(int)
        self.occupancy = declare(int, value=[1] * self.array_len)
        self.atom_location_stream = declare_stream()

    def run(self):
        wait(int(5e9 / 4), "artiq_trigger")   # let ARTIQ compile and open its gate before the first go
        with for_(self.n, 0, self.n < self.n_total, self.n + 1):
            qm_debug(INFO, "shot start n=", self.n)
            play("pulse", "artiq_trigger")   # go
            # Image 1 = before OP, image 2 = after OP
            with for_(self.k, 0, self.k < self.IMAGES_PER_SHOT, self.k + 1):
                wait_for_trigger("y_tweezer_1")   # ARTIQ ttl10: imaging shutter opens
                align()
                self.observe.arm()   # ~0.7 ms; the camera trigger comes >= cam_delay (10 ms) after ttl10
                qm_debug(INFO, "armed, image=", self.k)
                h = self.observe.start_readout()
                assign(self.num_actions, h.result())   # returns when the frame is taken and classified
                qm_debug(INFO, "classified, empty sites=", self.num_actions)
                self.stream_occupancy()
                align()
            wait_for_trigger("y_tweezer_1")   # ARTIQ ttl10: shot done
            align()
            qm_debug(INFO, "shot done n=", self.n)
            wait(self.SHOT_GAP_CYCLES, "artiq_trigger")
        with stream_processing():
            self.atom_location_stream.save_all("atom_location")

    def stream_occupancy(self):
        """Observe's plan = the empty sites: start from all 1, set those to 0, stream the map (as TofExperiment)."""
        with for_(self.i, 0, self.i < self.array_len, self.i + 1):
            assign(self.occupancy[self.i], 1)
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            # Unroll with a Python index. chunk["actions"][qua_var] aborts the process.
            for index in range(MAX_CHUNK_ACTIONS):
                with if_(self.pulled > index):
                    assign(self.occupancy[chunk["actions"][index]], 0)
            assign(self.remaining, self.remaining - self.pulled)
        with for_(self.i, 0, self.i < self.array_len, self.i + 1):
            save(self.occupancy[self.i], self.atom_location_stream)
