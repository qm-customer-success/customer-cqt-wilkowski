"""Module contract `InteractiveDemo` (qua) — records all key presses in order on the OPX."""

import quarc


@quarc.ModuleSpec(language="qua")
class InteractiveDemo:
    """Receive key codes in FIFO order and echo each one back as the OPX processes it."""

    @quarc.subroutine(non_blocking=True)
    def watch(self, keys: quarc.Stream[int]) -> quarc.Stream[int]: ...
