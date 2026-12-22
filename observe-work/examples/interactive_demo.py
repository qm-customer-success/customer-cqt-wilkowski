"""Interactive key-press demo over a Quarc input/output stream.

Sends every key press (arrow keys and all regular keys) to the OPX in FIFO order for 60 s
and records the server-confirmed order and timestamps.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages

import argparse
import os
import select
import termios
import threading
import time
import tty

import quarc

from app.modules.interactive_demo import InteractiveDemo

SPECIAL_KEYS: dict[bytes, tuple[int, str]] = {
    b"\x1b[A": (1001, "UP"),
    b"\x1b[B": (1002, "DOWN"),
    b"\x1b[C": (1003, "RIGHT"),
    b"\x1b[D": (1004, "LEFT"),
}
CODE_TO_NAME: dict[int, str] = {
    **{code: name for code, name in SPECIAL_KEYS.values()},
    10: "ENTER",
    13: "ENTER",
    9: "TAB",
    27: "ESC",
    32: "SPACE",
    127: "BACKSPACE",
    8: "BACKSPACE",
}


def encode_key(raw: bytes) -> int | None:
    if raw in SPECIAL_KEYS:
        return SPECIAL_KEYS[raw][0]
    if len(raw) == 1:
        return raw[0]
    return None


def decode_key(code: int) -> str:
    if code in CODE_TO_NAME:
        return CODE_TO_NAME[code]
    if 33 <= code <= 126:
        return chr(code)
    return f"KEY({code})"


def _read_key(fd: int, timeout: float = 0.05) -> bytes | None:
    ready, _, _ = select.select([fd], [], [], timeout)
    if not ready:
        return None
    first = os.read(fd, 1)
    if first != b"\x1b":
        return first
    seq = first
    for _ in range(2):
        ready, _, _ = select.select([fd], [], [], 0.01)
        if not ready:
            break
        seq += os.read(fd, 1)
    return seq


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opx", default="opx", help="Quarc QUA target name (default: opx)")
    parser.add_argument("--duration", type=int, default=60, help="Run duration in seconds (default: 60)")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    quarc.build(root)

    demo = quarc.module(InteractiveDemo, target=args.opx)
    recorded: list[tuple[int, str, float]] = []

    with quarc.run(demo, root=root, timeouts=quarc.timeouts(stream_idle=None)) as client:
        keys = quarc.Stream()
        t0 = time.perf_counter()
        handle = client.watch(keys=keys)

        def _drain() -> None:
            for code in handle.streams:
                elapsed = time.perf_counter() - t0
                name = decode_key(int(code))
                idx = len(recorded) + 1
                recorded.append((idx, name, elapsed))
                print(f"\r[{idx:3d}] {name:<9} at {elapsed:6.3f} s\r", flush=True)

        reader = threading.Thread(target=_drain, daemon=True)
        reader.start()

        print(f"Running for {args.duration}s on target '{args.opx}'. Press any keys (Ctrl-C to quit).")
        fd = sys.stdin.fileno()
        old_attrs = termios.tcgetattr(fd)
        deadline = t0 + args.duration
        try:
            tty.setcbreak(fd)
            while time.perf_counter() < deadline:
                raw = _read_key(fd, timeout=min(0.05, max(0.0, deadline - time.perf_counter())))
                if raw is None:
                    continue
                if raw == b"\x03":  # Ctrl-C
                    break
                code = encode_key(raw)
                if code is not None:
                    keys.push(code)
        except KeyboardInterrupt:
            pass
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_attrs)
            keys.close()

        reader.join(timeout=10.0)
        handle.wait()

    print(f"\nRecorded {len(recorded)} key(s) in order:")
    for idx, name, elapsed in recorded:
        print(f"  {idx:3d}. {name:<9}  {elapsed:6.3f} s")


if __name__ == "__main__":
    main()
