"""Find X-tone phases that make every AOD tweezer transfer equally well, with the atoms as the judge.

The phases set how the X tones mix in the amplifier / AOD, and so which tweezer comes out weak: the lowest-peak
phases are not automatically the best for the atoms (they just move the weak spot to another tone). This tries
phase sets, each with one round-trip run of aod_slm_transfer_test.py, and keeps the set whose WORST column
brings the most atoms back to the SLM.
  Stage 1: "off", Newman, the lowest-peak set and N_CANDIDATES other low-peak sets (other ways to a low peak).
  Stage 2: REFINE_STEPS small random changes to the best set, each kept only if the worst column improves.
Score = lowest, over the columns, of (atoms back in the SLM / atoms loaded), taken at its 1-sigma lower bound so a
column with few atoms cannot look perfect by luck. Nothing is written into the settings: at the end it prints the
best set to paste into PHASES = [...] in cqt/impl/aod_slm_transfer_experiment.py.

Before running: ROUND_TRIP = True, one offset (OFFSETS_X_KHZ = [best dx], OFFSETS_Y_KHZ = [best dy]),
tof_list with 3 entries, wait_for_opx: true, num_shots 30-50 in the ARTIQ yaml.

    uv run python cqt/aod_phase_search.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # observe-work/: shared code and packages
os.environ["CURRENT_ENV"] = "CQT"  # hardware for configuration/

import json
import subprocess
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".quarc" / "build"))
from cqt.impl.aod_slm_transfer_experiment import (COLS, OFFSETS_X_KHZ, OFFSETS_Y_KHZ, ROUND_TRIP,  # noqa: E402
                                                  cached_optimised_phases_2pi, multitone_peak,
                                                  optimised_phases_2pi)
from configuration import DataConfig, newman_phases_2pi  # noqa: E402

N_CANDIDATES = 6     # extra low-peak phase sets tried in stage 1
REFINE_STEPS = 8     # stage 2 tries
STEP = 0.08          # size of a stage 2 change, per tone (units of 2 pi; 0.08 ~ 30 degrees)
SECONDS_PER_SHOT = 1.7


def canonical(phases):
    """Same physics, one representative: drop the overall phase and a linear ramp (= a time shift of the RF),
    and pick between the set and its mirror (-phases, the time-reversed waveform)."""
    k = np.arange(len(phases))
    forms = []
    for p in (np.asarray(phases, float), -np.asarray(phases, float)):
        q = p - p[0]
        if len(q) > 1:
            q = q - k * q[1]
        forms.append(np.mod(q, 1.0))
    return min(forms, key=lambda q: tuple(np.round(q, 3)))


def distinct(a, b, tol=0.03) -> bool:
    """True if two canonical phase sets differ by more than tol (2 pi units) on some tone."""
    d = np.abs(np.mod(np.asarray(a) - np.asarray(b) + 0.5, 1.0) - 0.5)
    return bool(d.max() > tol)


def low_peak_sets(freqs, count, max_ratio=1.10, tries=200):
    """Up to `count` different phase sets whose peak is within max_ratio of the lowest found."""
    from scipy.optimize import minimize

    rng = np.random.default_rng(1)
    found = []
    for _ in range(tries):
        res = minimize(lambda p: multitone_peak(freqs, np.r_[0, p]), rng.uniform(0, 1, len(freqs) - 1),
                       method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-5, "maxiter": 3000})
        found.append((res.fun, canonical(np.r_[0, res.x])))
    found.sort(key=lambda f: f[0])
    best_peak, sets = found[0][0], []
    for peak, ph in found:
        if peak <= best_peak * max_ratio and all(distinct(ph, s) for s in sets):
            sets.append(ph)
        if len(sets) == count:
            break
    return sets


def lower_bound(k, n, z=1.0) -> float:
    """1-sigma Wilson lower bound of k / n (0 if n == 0)."""
    if n == 0:
        return 0.0
    p = k / n
    centre = p + z * z / (2 * n)
    spread = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return float((centre - spread) / (1 + z * z / n))


def run_with_phases(phases):
    """One round-trip run with these phases (fresh process). Returns (loaded, returned) per column and the run dir."""
    started = time.time()
    env = {**os.environ, "SLM_PHASES": ",".join(f"{p:.6f}" for p in phases)}
    subprocess.run([sys.executable, "cqt/aod_slm_transfer_test.py"], cwd=ROOT, env=env, check=True)
    runs = [p for p in (ROOT / "data").glob("*/*_aod_slm_transfer_test") if p.stat().st_mtime > started]
    if not runs:
        raise RuntimeError("the run finished but wrote no run folder")
    run_dir = max(runs, key=lambda p: p.stat().st_mtime)
    d = np.load(run_dir / "pickup.npz")
    return d["loaded"].sum(0), d["returned"].sum(0), run_dir


def main() -> None:
    if not ROUND_TRIP:
        sys.exit("Set ROUND_TRIP = True in cqt/impl/aod_slm_transfer_experiment.py: the score is the round trip.")
    if len(OFFSETS_X_KHZ) * len(OFFSETS_Y_KHZ) > 1:
        print("Note: more than one offset per run; every phase set is scored over all of them together.")
    import yaml
    params = yaml.safe_load(Path("/home/opxinterfacepc/Desktop/cqt-naa/experiments/tof_tweezer/"
                                 "tof_tweezer_sequence.yaml").read_text())
    num_shots = params["scan"]["num_shots"]

    freqs = [int(DataConfig["tweezer_column_location"][c]) for c in COLS]
    n = len(freqs)
    candidates = [("off", np.zeros(n)), ("newman", np.asarray(newman_phases_2pi(n), float)),
                  ("optimised", np.asarray(cached_optimised_phases_2pi(freqs), float))]
    # ("optimised", np.asarray(optimised_phases_2pi(freqs), float))]
    for i, ph in enumerate(low_peak_sets(freqs, N_CANDIDATES + 1)):
        if all(distinct(canonical(ph), canonical(c)) for _, c in candidates):
            candidates.append((f"low-peak {i}", ph))
    candidates = candidates[:3 + N_CANDIDATES]
    runs_total = len(candidates) + REFINE_STEPS
    print(f"{runs_total} runs x {num_shots} shots ~ {runs_total * (num_shots * SECONDS_PER_SHOT + 60) / 60:.0f} min")

    log_path = ROOT / "data" / time.strftime("%Y%m%d") / f"{time.strftime('%H%M%S')}_phase_search.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log = []

    def trial(name, phases):
        loaded, returned, run_dir = run_with_phases(phases)
        score = min(lower_bound(int(r), int(l)) for r, l in zip(returned, loaded))
        cols = "  ".join(f"c{c} {int(r)}/{int(l)}" for c, r, l in zip(COLS, returned, loaded))
        print(f"  {name:12s} peak {multitone_peak(freqs, phases):.2f}x  worst-column score {score:.2f}  |  {cols}")
        log.append({"name": name, "phases": [float(p) for p in phases], "score": score, "run": str(run_dir),
                    "loaded": loaded.tolist(), "returned": returned.tolist()})
        log_path.write_text(json.dumps(log, indent=1))
        return score

    print("\n=== Stage 1: candidate phase sets ===")
    scores = [trial(name, ph) for name, ph in candidates]
    best_i = int(np.argmax(scores))
    best_name, best_ph, best_score = candidates[best_i][0], candidates[best_i][1], scores[best_i]

    print(f"\n=== Stage 2: small changes around '{best_name}' ===")
    rng = np.random.default_rng(2)
    for step in range(REFINE_STEPS):
        ph = best_ph + rng.normal(0, STEP, n)
        ph[0] = 0.0
        ph = np.mod(ph, 1.0)
        score = trial(f"refine {step + 1}", ph)
        if score > best_score:
            best_name, best_ph, best_score = f"refine {step + 1}", ph, score

    print(f"\nBest: '{best_name}', worst-column score {best_score:.2f}. Log: {log_path}")
    print("Put it into cqt/impl/aod_slm_transfer_experiment.py:")
    print(f"PHASES = {[round(float(p), 4) for p in best_ph]}")
    print("Then confirm with a longer run (num_shots ~100): the search used few shots per set.")


if __name__ == "__main__":
    main()
