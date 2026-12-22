"""Parameters and action-stream codec for the Observe HiPARS planner plugin."""

from __future__ import annotations

import os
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
    """Row-major '0'/'1' target, or the path of a file holding one (re-read when it changes, see ``write_target_file``).
    A relative path is looked up from the plugin library's directory upwards, so it can point into the deploy."""
    aod_row_limit: int = 1
    aod_col_limit: int = 14
    allow_multiple_moves_per_atom: bool = False
    max_moves_per_cycle: int = 256
    max_action_ints: int = 2048
    eject_excess: bool = False
    reservoir_mask: str = ""
    """Row-major '0'/'1' static sites (disjoint from the target) where excess atoms are parked before any are ejected."""
    eject_sites: int = 2
    """Column spacings past the array edge where an ejected atom is released."""


def encode_target_mask(target_2d: Sequence[Sequence[int]] | np.ndarray) -> str:
    arr = np.asarray(target_2d, dtype=int)
    return "".join("1" if v else "0" for v in arr.ravel())


def write_target_file(path, target_2d) -> None:
    """Atomically replace a planner target file; the plugin picks it up on its next cycle."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(encode_target_mask(target_2d))
    os.replace(tmp, path)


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
        # Label set matching the grid; DATA_CONFIG's calibration_frames_dir may point at another size.
        occ_dir = next(
            repo_root.glob(f"calibration_bundle/synthetic_{cfg['grid_rows']}x{cfg['grid_cols']}_*/labels"),
            repo_root / "missing",
        )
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
        std::cout << std::endl;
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

                def plan_all(params_str):
                    out = subprocess.run(
                        [str(bin_path), str(so_path), params_str],
                        input=stdin,
                        text=True,
                        capture_output=True,
                        check=True,
                    ).stdout.splitlines()
                    return [decode_hipars_actions([int(x) for x in line.split()]) for line in out]

                n_target = int(target_2d.sum())
                base_plans = plan_all(pjson)
                for s, moves in zip(samples, base_plans):
                    after, _ = simulate_hipars_moves(s.reshape(target_2d.shape), moves)
                    assert int((after & target_2d).sum()) == min(int(s.sum()), n_target)

                # Ejection: the sort moves are unchanged and the extra moves leave no atom off-target.
                eject_json = params_json(
                    HiparsPlannerParams(
                        grid_rows=cfg["grid_rows"],
                        grid_cols=cfg["grid_cols"],
                        target_mask=mask,
                        eject_excess=True,
                    )
                )
                n_grid_cols = target_2d.shape[1]
                for s, base, moves in zip(samples, base_plans, plan_all(eject_json)):
                    assert moves[: len(base)] == base
                    state, _ = simulate_hipars_moves(s.reshape(target_2d.shape), base)
                    for move in moves[len(base) :]:
                        (rows0, cols0), (rows1, cols1) = move
                        assert len(move) == 2 and len(rows0) == 1 and rows0 == rows1
                        assert all(c < 0 or c > n_grid_cols - 1 for c in cols1)  # released off the array
                        # no atom's path (they keep their order, so >= 1 spacing apart) meets a static atom
                        static = [c for c in range(n_grid_cols) if state[int(rows0[0]), c] and c not in cols0]
                        for a, b in zip(cols0, cols1):
                            assert not any(min(a, b) <= c <= max(a, b) for c in static), "ejection path is blocked"
                        state, _ = simulate_hipars_moves(state, [move])
                    after, _ = simulate_hipars_moves(s.reshape(target_2d.shape), moves)
                    assert not (after & ~target_2d.astype(bool)).any(), "excess atom left on the array"
                    assert int((after & target_2d).sum()) == min(int(s.sum()), n_target)

                # Reservoir: excess is parked on free reservoir sites, and only the overflow is ejected.
                res_2d = np.asarray(cfg["atom_reservoir_location"], dtype=bool)
                res_json = params_json(
                    HiparsPlannerParams(
                        grid_rows=cfg["grid_rows"],
                        grid_cols=cfg["grid_cols"],
                        target_mask=mask,
                        eject_excess=True,
                        reservoir_mask=encode_target_mask(res_2d),
                    )
                )
                n_parked = n_ejected = n_transferred = 0
                for s, base, moves in zip(samples, base_plans, plan_all(res_json)):
                    assert moves[: len(base)] == base
                    after, _ = simulate_hipars_moves(s.reshape(target_2d.shape), moves)  # raises on a collision
                    assert not (after & ~target_2d.astype(bool) & ~res_2d).any(), "excess atom left outside the reservoir"
                    assert int((after & target_2d).sum()) == min(int(s.sum()), n_target)
                    for move in moves[len(base) :]:
                        rows1, cols1 = move[-1]
                        r = int(rows1[0])
                        # a transfer to another row or side travels only in the .5 channels
                        assert all(x % 1 == 0.5 for step in move[1:-1] for axis in step for x in axis), "off-channel"
                        n_transferred += len(cols1) * (len(move) > 2)
                        if all(0 <= c < n_grid_cols for c in cols1):
                            assert all(res_2d[r, int(c)] for c in cols1), "parked off the reservoir"
                            n_parked += len(cols1)
                        else:  # overflow: the whole reservoir must end up full
                            assert after[res_2d].all(), "ejected with room left"
                            n_ejected += len(cols1)
                assert n_parked and n_ejected and n_transferred, "reservoir test did not exercise parking, transfer and ejection"

                # Dynamic target: a rewritten target file takes effect on the next cycle, with no restart.
                import time

                tgt_file = bin_path.with_suffix(".target")
                shifted = np.roll(target_2d, 1, axis=1)
                write_target_file(tgt_file, target_2d)
                dyn_json = params_json(
                    HiparsPlannerParams(
                        grid_rows=cfg["grid_rows"],
                        grid_cols=cfg["grid_cols"],
                        target_mask=str(tgt_file),
                    )
                )
                dyn = subprocess.Popen(
                    [str(bin_path), str(so_path), dyn_json],
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    text=True,
                )

                def step(sample):
                    dyn.stdin.write("".join(str(int(x)) for x in sample.ravel()) + "\n")
                    dyn.stdin.flush()
                    return decode_hipars_actions([int(x) for x in dyn.stdout.readline().split()])

                for sample, want in ((samples[0], target_2d), (samples[1], shifted)):
                    if want is shifted:
                        time.sleep(0.05)  # mtime resolution, see reload_target_if_changed
                        write_target_file(tgt_file, shifted)
                    after, _ = simulate_hipars_moves(sample.reshape(target_2d.shape), step(sample))
                    assert int((after & want).sum()) == min(int(sample.sum()), int(want.sum())), "target change ignored"
                dyn.stdin.close()
                dyn.wait()
                tgt_file.unlink(missing_ok=True)
                # A relative path resolves from the library's deploy directory, whatever the working directory is.
                import shutil
                import tempfile

                with tempfile.TemporaryDirectory() as deploy:
                    lib_dir = Path(deploy) / "cmake/observe/grpc/build-x/observe_plugins/hipars_plugin"
                    lib_dir.mkdir(parents=True)
                    shutil.copy(so_path, lib_dir)
                    rel = "project_dirs/observe_calibration_bundle/observe_target.txt"
                    (Path(deploy) / rel).parent.mkdir(parents=True)
                    write_target_file(Path(deploy) / rel, target_2d)
                    rel_json = params_json(
                        HiparsPlannerParams(grid_rows=cfg["grid_rows"], grid_cols=cfg["grid_cols"], target_mask=rel)
                    )
                    out = subprocess.run(
                        [str(bin_path), str(lib_dir / so_path.name), rel_json],
                        input=stdin, text=True, capture_output=True, check=True, cwd="/",
                    ).stdout.splitlines()
                    assert [decode_hipars_actions([int(x) for x in line.split()]) for line in out] == base_plans
                # An unreadable target file must stop the planner at startup, not return no moves.
                missing = subprocess.run(
                    [str(bin_path), str(so_path), params_json(HiparsPlannerParams(grid_rows=cfg["grid_rows"], grid_cols=cfg["grid_cols"], target_mask=str(tgt_file)))],
                    input="", text=True, capture_output=True,
                )
                assert missing.returncode != 0 and "no target" in missing.stderr, "unreadable target did not fail"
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
