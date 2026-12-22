"""Where the atoms are lost in the full TOF sort (final_tof_sequence.py).

The OPX does not report its moves, so this replays them from each image: sort_rows_rebalance (spare atoms along
Y) then sort_rows (first N atoms of a line onto its first N targets), the same logic as cqt/impl/tof_experiment.py.
Each atom's expected position is then compared with the next image. Works in the AOD frame: AOD (r, c) is
camera / classifier (c, n-1-r).
"""

import collections
import json

import numpy as np

GROUPS = {"idle": "Not moved, nothing moved on its line",
          "line": "Not moved, other atoms moved on its line",
          "row": "Moved by the row pass",
          "rebalance": "Moved by the Y rebalance only",
          "both": "Moved by the Y rebalance, then the row pass"}
DISTANCE_BINS = ((1, 2), (3, 5), (6, 10), (11, 20))


def lane_pairs(spares, holes, x_tones):
    """(from, to) columns of one line in sort_rows_lane: k consecutive spares onto k consecutive holes, in order."""
    k = min(len(spares), len(holes), x_tones)
    if k == 0:
        return []
    def best_start(sliding, other):
        costs = [sum(abs(sliding[s + j] - other[j]) for j in range(k)) for s in range(len(sliding) - k + 1)]
        return costs.index(min(costs))   # first minimum, like the strict < in QUA
    base = best_start(spares, holes)
    off = best_start(holes, spares[base:])
    return [(int(spares[base + j]), int(holes[off + j])) for j in range(k)]


def replay_round(occ, target, x_tones, y_tones, do_rebalance, lane=False, pre_row=False):
    """The moves the OPX makes from occupancy occ (AOD frame). Returns (atoms, lines that had a row-pass move)."""
    n = len(occ)
    grid = occ.astype(bool).copy()
    atoms = [{"start": (int(r), int(c)), "pos": (int(r), int(c)), "via": [], "y": False, "x": False, "dist": 0,
              "tones": 0} for r, c in np.argwhere(grid)]
    at = {a["pos"]: a for a in atoms}

    pre_lines = set()
    if do_rebalance and pre_row and lane:   # ROW_PASS_BEFORE_REBALANCE: a lane row pass before the rebalance
        for r in range(n):
            pairs = lane_pairs(np.flatnonzero(grid[r] & ~target[r]), np.flatnonzero(target[r] & ~grid[r]), x_tones)
            moving = [at.pop((r, int(s))) for s, d in pairs]
            for (s, d), a in zip(pairs, moving):
                grid[r, s] = False
                a["x"], a["dist"], a["tones"] = True, abs(d - s), len(pairs)
                a["via"].append(a["pos"])
                a["pos"] = (r, int(d))
            for a in moving:
                grid[a["pos"]] = True
                at[a["pos"]] = a
            if pairs:
                pre_lines.add(r)

    if do_rebalance:   # sort_rows_rebalance
        lines = np.flatnonzero(target.any(1))
        target_cols = np.flatnonzero(target.any(0))
        spare_cols = [c for c in range(n) if c not in target_cols]
        take, room = {}, {}
        for r in lines:
            off, need = int(grid[r, spare_cols].sum()), int((~grid[r, target_cols]).sum())
            take[r], room[r] = max(off - need, 0), max(need - off, 0)
        for c in spare_cols:
            src, dst = [], []
            for r in lines:
                if grid[r, c]:
                    if take[r] > 0 and len(src) < y_tones:
                        src.append(r)
                elif room[r] > 0 and len(dst) < y_tones:
                    dst.append(r)
            k = min(len(src), len(dst))
            moving = [at.pop((int(s), c)) for s in src[:k]]
            for s, d, a in zip(src[:k], dst[:k], moving):
                take[s] -= 1
                room[d] -= 1
                grid[s, c], a["y"] = False, True
                a["via"].append(a["pos"])
                a["pos"] = (int(d), c)
            for d, a in zip(dst[:k], moving):
                grid[d, c] = True
                at[a["pos"]] = a

    # moved_lines = set()
    moved_lines = set(pre_lines)
    for r in range(n):   # sort_rows
        cols, targets = np.flatnonzero(grid[r]), np.flatnonzero(target[r])
        count = min(len(cols), len(targets), x_tones)
        pairs = [(int(s), int(d)) for s, d in zip(cols[:count], targets[:count]) if s != d]   # on target: no tone
        if lane:   # sort_rows_lane: only spares move, onto holes
            pairs = lane_pairs(np.flatnonzero(grid[r] & ~target[r]), np.flatnonzero(target[r] & ~grid[r]), x_tones)
        if pairs:
            moved_lines.add(r)
        for s, d in pairs:
            a = at[(r, s)]
            a["x"], a["dist"], a["tones"] = True, abs(d - s), len(pairs)
            a["via"].append(a["pos"])
            a["pos"] = (r, d)
    return atoms, moved_lines


def score_round(atoms, moved_lines, next_occ):
    """Compare every replayed atom with the next image (AOD frame)."""
    next_occ = next_occ.astype(bool)
    landing = collections.Counter(a["pos"] for a in atoms)
    claimed, used = set(landing), set()
    stats = {g: {"n": 0, "ok": 0, "left": 0, "lost": 0} for g in GROUPS}
    collided = {"atoms": 0, "survivors": 0}
    distance = {b: [0, 0] for b in DISTANCE_BINS}   # [moved, arrived]
    tones = collections.defaultdict(lambda: [0, 0])
    for site, count in landing.items():
        if count > 1:
            collided["atoms"] += count
            collided["survivors"] += int(next_occ[site])
            used.add(site)
    for a in atoms:
        if landing[a["pos"]] > 1:
            continue
        moved = a["x"] or a["y"]
        group = ("both" if a["x"] and a["y"] else "row" if a["x"] else "rebalance" if a["y"]
                 else "line" if a["start"][0] in moved_lines else "idle")
        s = stats[group]
        s["n"] += 1
        arrived = bool(next_occ[a["pos"]])
        if arrived:
            s["ok"] += 1
            used.add(a["pos"])
        elif moved:   # still where it started (or where the rebalance left it): the tweezer did not carry it
            behind = next((p for p in a["via"] if next_occ[p] and p not in claimed and p not in used), None)
            if behind is not None:
                s["left"] += 1
                used.add(behind)
            else:
                s["lost"] += 1
        else:
            s["lost"] += 1
        if a["x"]:
            tones[a["tones"]][0] += 1
            tones[a["tones"]][1] += arrived
            for b in DISTANCE_BINS:
                if b[0] <= a["dist"] <= b[1]:
                    distance[b][0] += 1
                    distance[b][1] += arrived
    appeared = int(next_occ.sum()) - len(used)
    return stats, collided, distance, tones, appeared


def analyse_sort_loss(occ_all, target, out_dir, x_tones, y_tones, do_rebalance, lane=False, pre_row=False) -> None:
    """Print where atoms are lost in each sorting round and write sort_loss.json. occ_all: [shot, image, y, x]."""
    target = np.array(target, dtype=bool)
    to_aod = lambda m: np.rot90(m, 1)   # camera (c, n-1-r) -> AOD (r, c), the inverse of the rot90(-1) used for plots
    result = []
    print("\n===== Where the atoms are lost in the sort (moves replayed from each image) =====")
    for k in range(occ_all.shape[1] - 1):
        total = {g: {"n": 0, "ok": 0, "left": 0, "lost": 0} for g in GROUPS}
        coll = {"atoms": 0, "survivors": 0}
        dist = {b: [0, 0] for b in DISTANCE_BINS}
        tones = collections.defaultdict(lambda: [0, 0])
        appeared = 0
        for shot in occ_all:
            # atoms, lines = replay_round(to_aod(shot[k]), target, x_tones, y_tones, do_rebalance, lane)
            # The OPX skips the row rebalance in round 1 (sort_rounds: if_(round > 0)), so the replay does too.
            atoms, lines = replay_round(to_aod(shot[k]), target, x_tones, y_tones, do_rebalance and k > 0, lane,
                                        pre_row)
            s, c, d, t, a = score_round(atoms, lines, to_aod(shot[k + 1]))
            for g in GROUPS:
                for key in total[g]:
                    total[g][key] += s[g][key]
            coll["atoms"] += c["atoms"]
            coll["survivors"] += c["survivors"]
            for b in DISTANCE_BINS:
                dist[b][0] += d[b][0]
                dist[b][1] += d[b][1]
            for key, v in t.items():
                tones[key][0] += v[0]
                tones[key][1] += v[1]
            appeared += a

        before, after = int(occ_all[:, k].sum()), int(occ_all[:, k + 1].sum())
        print(f"\n Round {k + 1} (image {k + 1} -> {k + 2}): {before} -> {after} atoms ({100 * (after - before) / max(before, 1):+.1f} %)")
        print(f"   {'':46s} atoms   arrived/kept  left behind   lost")
        for g, label in GROUPS.items():
            t = total[g]
            nn = max(t["n"], 1)
            print(f"   {label:46s} {t['n']:5d}   {100 * t['ok'] / nn:9.1f} %  {100 * t['left'] / nn:9.1f} %  {100 * t['lost'] / nn:5.1f} %")
        coll_lost = coll["atoms"] - coll["survivors"]
        print(f"   Sent onto the same site as another atom: {coll['atoms']} atoms, {coll_lost} gone")
        print(f"   Atoms in the next image that the replay does not explain: {appeared}")
        losses = {GROUPS[g]: total[g]["lost"] for g in GROUPS}
        losses["Same-site collisions"] = coll_lost
        worst = max(losses, key=losses.get)
        print(f"   Biggest source of lost atoms: {worst} ({losses[worst]} of {sum(losses.values())} lost)")
        print("   Row-pass arrival by distance (sites): " + ",  ".join(
            f"{b[0]}-{b[1]}: {100 * v[1] / v[0]:.0f} % ({v[0]})" for b, v in dist.items() if v[0]))
        print("   Row-pass arrival by tones moving together: " + ",  ".join(
            f"{key}: {100 * tones[key][1] / tones[key][0]:.0f} % ({tones[key][0]})" for key in sorted(tones)))
        result.append({"round": k + 1, "atoms_before": before, "atoms_after": after, "groups": total,
                       "collisions": coll, "unexplained_atoms": appeared,
                       "distance": {f"{b[0]}-{b[1]}": v for b, v in dist.items()},
                       "tones": {str(key): v for key, v in sorted(tones.items())}})
    (out_dir / "sort_loss.json").write_text(json.dumps(result, indent=1))
    print(f"\n Saved {out_dir / 'sort_loss.json'}")


if __name__ == "__main__":   # self-check of the lane pairing: python sort_loss_analysis.py
    rng = np.random.default_rng(0)
    for _ in range(2000):
        line, wanted = rng.random(21) < 0.5, np.zeros(21, bool)
        wanted[5:15] = True
        spares, holes = np.flatnonzero(line & ~wanted), np.flatnonzero(wanted & ~line)
        pairs = lane_pairs(spares, holes, 10)
        assert len(pairs) == min(len(spares), len(holes), 10)
        assert all(s in spares and d in holes for s, d in pairs)   # atoms on a target never move, holes are empty
        assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(pairs, pairs[1:]))   # tones never cross
    print("lane_pairs self-check passed")
