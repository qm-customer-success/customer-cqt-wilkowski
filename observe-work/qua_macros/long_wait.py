"""Wait longer than a single ``wait()`` call allows, given the total in cycles."""

from qm.qua import declare, for_, wait

# wait()'s argument is parsed as a Java (signed 32-bit) int, so a single call caps at
# 2_147_483_647 cycles (~8.59 s). Chunk below that, via a real for_ loop (not a
# Python-unrolled one -- back-to-back wait() calls with nothing between them
# collapsed into a single wait in practice, confirmed on hardware).
MAX_WAIT_CYCLES = 2_000_000_000  # 8 s per chunk


def long_wait(total_cycles, *elements) -> None:
    """Wait ``total_cycles`` clock cycles (4 ns each) on *elements*.

    Splits the wait into ``MAX_WAIT_CYCLES``-sized chunks run through a QUA
    for_ loop, plus one remainder chunk, so ``total_cycles`` is not bounded by
    wait()'s signed-32-bit argument.
    """
    chunks = total_cycles // MAX_WAIT_CYCLES
    remainder = total_cycles - chunks * MAX_WAIT_CYCLES
    if chunks:
        gap_index = declare(int)
        with for_(gap_index, 0, gap_index < chunks, gap_index + 1):
            wait(MAX_WAIT_CYCLES, *elements)
    if remainder:
        wait(remainder, *elements)
