"""Parameters and action-stream codec for the Observe HiPARS planner plugin."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np


@dataclass
class HiparsPlannerParams:
    """Settings passed to ``libhipars_planner.so`` at deploy time."""

    grid_rows: int = 11
    grid_cols: int = 11
    target_mask: str = ""
    aod_row_limit: int = 1
    aod_col_limit: int = 14
    allow_multiple_moves_per_atom: bool = False
    max_moves_per_cycle: int = 256
    max_action_ints: int = 2048


def encode_target_mask(target_2d: Sequence[Sequence[int]] | np.ndarray) -> str:
    arr = np.asarray(target_2d, dtype=int)
    return "".join("1" if v else "0" for v in arr.ravel())


def decode_hipars_actions(
    raw_actions: Sequence[int] | np.ndarray,
) -> list[list[tuple[list[float], list[float]]]]:
    """Decode flat HiPARS action ints into ``moves[m][step] = (row_coords, col_coords)``."""
    vals = [int(v) for v in np.asarray(raw_actions).ravel()]
    moves: list[list[tuple[list[float], list[float]]]] = []
    i = 0
    n = len(vals)
    while i + 3 <= n:
        n_steps, n_rows, n_cols = vals[i], vals[i + 1], vals[i + 2]
        if n_steps < 2 or n_rows <= 0 or n_cols <= 0:
            break
        need = 3 + n_steps * (n_rows + n_cols)
        if i + need > n:
            break
        cur = i + 3
        steps: list[tuple[list[float], list[float]]] = []
        for _ in range(n_steps):
            rows = [vals[cur + r] * 0.5 for r in range(n_rows)]
            cur += n_rows
            cols = [vals[cur + c] * 0.5 for c in range(n_cols)]
            cur += n_cols
            steps.append((rows, cols))
        moves.append(steps)
        i += need
    return moves


def simulate_hipars_moves(
    occ_2d: np.ndarray,
    moves: Sequence[Sequence[tuple[Sequence[float], Sequence[float]]]],
) -> tuple[np.ndarray, list[list[list[tuple[float, float]]]]]:
    """Simulate parallel moves on ``occ_2d`` and return ``(occ_after, atom_paths_per_move)``."""
    state = np.asarray(occ_2d, dtype=np.int8).copy()
    n_rows, n_cols = state.shape
    paths_per_move: list[list[list[tuple[float, float]]]] = []

    for m_idx, steps in enumerate(moves):
        r0s, c0s = steps[0]
        rfs, cfs = steps[-1]
        picked: list[tuple[int, int]] = []
        move_paths: list[list[tuple[float, float]]] = []

        for ri, r0 in enumerate(r0s):
            for ci, c0 in enumerate(c0s):
                ir0, ic0 = int(round(r0)), int(round(c0))
                if 0 <= ir0 < n_rows and 0 <= ic0 < n_cols and state[ir0, ic0]:
                    picked.append((ir0, ic0))
                    move_paths.append([(float(s[0][ri]), float(s[1][ci])) for s in steps])

        for ir0, ic0 in picked:
            state[ir0, ic0] = 0

        # Intermediate integer grid crossings must not hit remaining static atoms.
        for path in move_paths:
            for rw, cw in path[1:-1]:
                if abs(rw - round(rw)) < 1e-6 and abs(cw - round(cw)) < 1e-6:
                    irw, icw = int(round(rw)), int(round(cw))
                    if 0 <= irw < n_rows and 0 <= icw < n_cols and state[irw, icw]:
                        raise ValueError(f"Move {m_idx} collides with static atom at ({irw}, {icw})")

        for ri, r0 in enumerate(r0s):
            for ci, c0 in enumerate(c0s):
                ir0, ic0 = int(round(r0)), int(round(c0))
                if (ir0, ic0) not in picked:
                    continue
                rf, cf = rfs[ri], cfs[ci]
                irf, icf = int(round(rf)), int(round(cf))
                if 0 <= irf < n_rows and 0 <= icf < n_cols:
                    if state[irf, icf]:
                        raise ValueError(f"Move {m_idx} lands two atoms on ({irf}, {icf})")
                    state[irf, icf] = 1

        paths_per_move.append(move_paths)

    return state, paths_per_move


def self_check() -> None:
    """Assert-based self-check for codec, collision simulator, and built C++ plugin."""
    import ctypes
    import json
    import subprocess

    repo_root = Path(__file__).resolve().parent.parent
    cfg = json.loads((repo_root / "configuration" / "DATA_CONFIG.json").read_text())
    target_2d = np.asarray(cfg["atom_target_location"], dtype=np.int8)
    mask = encode_target_mask(target_2d)
    assert len(mask) == cfg["grid_rows"] * cfg["grid_cols"]

    # Roundtrip + collision detection check.
    raw = [3, 1, 2, 0, 0, 2, 1, 1, 3, 2, 4, 6]
    decoded = decode_hipars_actions(raw)
    assert decoded == [[([0.0], [0.0, 1.0]), ([0.5], [0.5, 1.5]), ([1.0], [2.0, 3.0])]]
    occ0 = np.zeros((4, 4), dtype=np.int8)
    occ0[0, 0] = occ0[0, 1] = 1
    occ1, paths = simulate_hipars_moves(occ0, decoded)
    assert occ1[1, 2] == 1 and occ1[1, 3] == 1 and int(occ1.sum()) == 2
    assert len(paths[0]) == 2

    so_path = Path(__file__).resolve().parent / "build" / "libhipars_planner.so"
    if so_path.exists():
        lib = ctypes.CDLL(str(so_path))
        lib.observe_plugin_abi_version.restype = ctypes.c_int
        assert lib.observe_plugin_abi_version() == 3

        from quarc_observe.plugin import params_json

        pjson = params_json(
            HiparsPlannerParams(
                grid_rows=cfg["grid_rows"],
                grid_cols=cfg["grid_cols"],
                target_mask=mask,
                aod_row_limit=1,
                aod_col_limit=14,
            )
        )
        occ_dir = repo_root / cfg["calibration_frames_dir"] / "labels"
        if occ_dir.exists():
            cpp_harness = r"""
#include "observe/plugin_loader.hpp"
#include <iostream>
#include <vector>
struct Sink : observe::IActionSink {
    std::vector<int> v;
    void push(int a) override { v.push_back(a); }
};
int main(int argc, char** argv) {
    auto p = observe::load_planner_plugin(argv[1], argv[2]);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        observe::OccupationResult o;
        o.num_sites = static_cast<int>(line.size());
        o.occupation.resize(o.num_sites);
        for (int i = 0; i < o.num_sites; ++i) o.occupation[i] = (line[i] == '1') ? 1 : 0;
        Sink s;
        p->plan(o, s);
        for (size_t i = 0; i < s.v.size(); ++i) std::cout << (i ? " " : "") << s.v[i];
        std::cout << "\n";
    }
}
"""
            bin_path = Path("/tmp/hipars_self_check")
            inc = str(
                next((repo_root / ".venv").glob("lib/python*/site-packages/quarc_observe/classical/include"))
            )
            subprocess.run(
                ["g++", "-O2", "-std=c++20", f"-I{inc}", "-ldl", "-x", "c++", "-", "-o", str(bin_path)],
                input=cpp_harness,
                text=True,
                check=True,
            )
            try:
                samples = [np.load(occ_dir / f"occupancy_{i:03d}.npy").ravel() for i in range(10)]
                samples.append(target_2d.ravel())
                stdin = "\n".join("".join(str(int(x)) for x in s) for s in samples) + "\n"
                out = subprocess.run(
                    [str(bin_path), str(so_path), pjson],
                    input=stdin,
                    text=True,
                    capture_output=True,
                    check=True,
                ).stdout.splitlines()
                n_target = int(target_2d.sum())
                for s, line in zip(samples, out):
                    raw_ints = [int(x) for x in line.split()] if line.strip() else []
                    moves = decode_hipars_actions(raw_ints)
                    after, _ = simulate_hipars_moves(s.reshape(target_2d.shape), moves)
                    assert int((after & target_2d).sum()) == min(int(s.sum()), n_target)
            finally:
                bin_path.unlink(missing_ok=True)
    print("self_check passed")


if __name__ == "__main__":
    import sys
    from quarc_observe.plugin import generate_params_header

    out = generate_params_header(
        HiparsPlannerParams, Path(__file__).parent / "generated" / "hipars_params.hpp"
    )
    print(f"wrote {out}")
    if "--check" in sys.argv:
        self_check()
