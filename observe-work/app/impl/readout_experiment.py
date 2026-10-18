"""Implementation of `ReadoutExperiment`, a **qua** module.

This file is yours. `quarc build` writes it once and never overwrites it, so re-running after you
edit is safe.

A qua implementation differs from a python one:

  * `config()` returns the QUA config dict describing the OPX this module runs on; Quarc calls it
    to open the quantum machine before deploying. It defaults to `quarc.auto_config()`, which reads
    the controllers and FEMs off your target and synthesizes a config with one placeholder element
    — enough to run a module that computes in QUA. Return your own config once you play real
    pulses, on real elements.
  * Every subroutine below is a QUA **macro**. It runs once at program-build time and *emits*
    QUA, so its arguments arrive as QUA variables, not plain Python values — use `assign`,
    `play`, `measure`, `for_`, and return a QUA variable (or a dict of them for named results).
    The annotations match the generated base (flattened wire types); they are documentation.
  * Declare any QUA variable that must outlive a single call in `declarations()`. A macro must
    not call `declare()` itself, and must not touch IO1/IO2 or the boundary streams.
"""

from typing import Any

import quarc
from generated.qua.modules.readout_experiment import ReadoutExperiment as ReadoutExperimentBase
from qm.qua import assign, declare, declare_stream, for_, if_, save, stream_processing, while_
from qm_runtime.qua.debug import INFO, qm_debug
from quarc_observe.packets import MAX_CHUNK_ACTIONS

from qua_macros.long_wait import long_wait


class ReadoutExperiment(ReadoutExperimentBase):
    FULL_ARRAY_LEN = 1
    # Observe keeps only the latest frame, so frame 0's pixels must be fully pulled off
    # the host's gRPC connection before frame 1 overwrites the slot — pulling a frame
    # remotely (not shm-local) measured ~30 s on hardware, so the gap needs margin over that.
    FRAME_GAP_CYCLES = 5_000_000_000  # ~20 s total — margin over the ~10 s observed pixel-pull time
    

    def config(self) -> dict[str, Any]:
        return quarc.auto_config()

    def declarations(self) -> None:
        """Declare QUA variables shared across macros — runs once, before the dispatch loop."""
        self.atom_location_full_qua = declare(int, value=[1] * self.FULL_ARRAY_LEN)
        self.num_actions = declare(int)
        self.remaining = declare(int)
        self.pulled = declare(int)
        self.i = declare(int)
        self.atom_location_stream = declare_stream()

    def capture_frame(self) -> None:
        """Trigger one Observe camera capture and block until it is queued."""
        self.observe.arm()
        h = self.observe.start_readout()
        assign(self.num_actions, h.result())
        qm_debug(INFO, "frame captured, queued=", self.num_actions)

    def populate_atom_locations(self) -> None:
        """Write the Observe classification into ``atom_location_full_qua`` and stream it.

        Planner actions are the empty-site indices. Occupied sites stay 1.
        """
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.pulled, chunk["num_actions"])
            # Unroll with a Python index. chunk["actions"][qua_var] is built here,
            # inside quarc.run, and aborts the process.
            for i in range(MAX_CHUNK_ACTIONS):
                with if_(self.pulled > i):
                    atom_index = chunk["actions"][i]
                    assign(self.atom_location_full_qua[atom_index], 0)
                    qm_debug(INFO, "empty atom index=", atom_index)
            assign(self.remaining, self.remaining - self.pulled)

        with for_(self.i, 0, self.i < self.FULL_ARRAY_LEN, self.i + 1):
            save(self.atom_location_full_qua[self.i], self.atom_location_stream)

        with stream_processing():
            self.atom_location_stream.save_all("atom_location")

    def discard_actions(self) -> None:
        """Drain the plan so the next arm() does not fail on a non-empty queue."""
        assign(self.remaining, self.observe.available_actions())
        with while_(self.remaining > 0):
            chunk = self.observe.pull_next_actions(self.remaining)
            assign(self.remaining, self.remaining - chunk["num_actions"])

    def run(self) -> None:
        # Frame 0 (beginning): also the readout the occupancy array uses.
        self.capture_frame()
        self.populate_atom_locations()
        long_wait(self.FRAME_GAP_CYCLES)
        # Frame 1 (end): same Observe, no planner output needed from it.
        self.capture_frame()
        self.discard_actions()
