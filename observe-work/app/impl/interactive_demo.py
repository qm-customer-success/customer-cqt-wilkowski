"""Implementation of `InteractiveDemo` (qua).

Reads every key code in exact FIFO order from ``keys``, logs an OPX debug event, and
echoes the key code back on ``out`` so the client sees the server-confirmed order.
"""

from typing import Any

import quarc
from generated.qua.modules.interactive_demo import InteractiveDemo as InteractiveDemoBase
from qm.qua import assign, declare
from qm_runtime.qua.debug import INFO, qm_debug


class InteractiveDemo(InteractiveDemoBase):
    def config(self) -> dict[str, Any]:
        return quarc.auto_config()

    def declarations(self) -> None:
        self._seq = declare(int, value=0)

    def watch(self, keys, out) -> None:
        assign(self._seq, 0)
        with keys.each() as key_code:
            assign(self._seq, self._seq + 1)
            qm_debug(INFO, "key=", key_code)
            out.push("value", key_code)
