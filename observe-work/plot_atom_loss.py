"""Atom loss statistics for every rearrangement run in data_local/.

For each */*_final_tof_sequence folder holding atom_location_all_images.npy (shots, images, rows, cols)
it writes atom_loss.png into that folder:
  1. atoms per image (mean, with the 10-90 % spread over shots)
  2. % of atoms lost between consecutive images (= per sorting round)
  3. per-site loss probability in round 1: occupied in image 1, empty in image 2
     (moved atoms count as lost from their start site if they did not end up there, so this map
     shows WHERE atoms disappear only for the sites nothing moved out of; read it as a hint)
and data_local/atom_loss_summary.png comparing every run.

Only counts, no replay of the moves: valid whatever sort settings the run used.

    python plot_atom_loss.py            # all runs
    python plot_atom_loss.py 20261127   # one day
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DATA = Path(__file__).resolve().parent / "data_local"
try:   # target of the CURRENT config, camera frame (AOD (r, c) -> classifier (c, n-1-r)); older runs may differ
    import json
    TARGET_CAM = np.rot90(np.array(json.load(open(DATA.parent / "configuration/DATA_CONFIG_CQT.json"))
                                   ["atom_target_location"]), -1).astype(bool)
except Exception:
    TARGET_CAM = None
INK, MUTED, GRID = "#1f1f1e", "#6b6a65", "#e4e3de"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]   # categorical, fixed order: round 1, 2, 3, ...
plt.rcParams.update({"axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "font.size": 9})


def stats(occ_all):
    n = occ_all.sum((2, 3)).astype(float)                       # atoms per shot per image
    loss = 1 - n[:, 1:].mean(0) / n[:, :-1].mean(0)            # fraction lost per round
    o1, o2 = occ_all[:, 0].astype(bool), occ_all[:, 1].astype(bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        site_loss = (o1 & ~o2).sum(0) / o1.sum(0)               # P(empty in image 2 | occupied in image 1)
    return n, loss, site_loss


def plot_run(d):
    occ_all = np.load(d / "atom_location_all_images.npy")
    n, loss, site_loss = stats(occ_all)
    shots, images = n.shape
    kept = d / "kept_shots.npy"
    note = f", {int(np.load(kept).sum())}/{len(np.load(kept))} shots kept" if kept.exists() else ""

    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8), constrained_layout=True)
    x = np.arange(1, images + 1)
    lo, hi = np.percentile(n, [10, 90], axis=0)
    ax[0].fill_between(x, lo, hi, color=SERIES[0], alpha=0.15, lw=0)
    ax[0].plot(x, n.mean(0), color=SERIES[0], lw=2, marker="o", ms=8, mec="white", mew=2)
    for xi, m in zip(x, n.mean(0)):
        ax[0].annotate(f"{m:.0f}", (xi, m), textcoords="offset points", xytext=(0, 9), ha="center", color=INK)
    ax[0].set(xticks=x, xlabel="image", ylabel="atoms per shot", title="Atoms per image (band: 10-90 % of shots)")

    r = np.arange(1, images)
    bars = ax[1].bar(r, 100 * loss, width=0.6, color=[SERIES[i % len(SERIES)] for i in range(len(r))])
    ax[1].bar_label(bars, [f"{100 * v:.1f} %" for v in loss], padding=3, color=INK)
    ax[1].set(xticks=r, xticklabels=[f"{k}->{k + 1}" for k in r], xlabel="round (image -> image)",
              ylabel="atoms lost (%)", title=f"Lost per round (total {100 * (1 - n[:, -1].mean() / n[:, 0].mean()):.1f} %)")
    ax[1].set_ylim(0, max(5, 100 * loss.max() * 1.25))

    im = ax[2].imshow(site_loss, cmap="Blues", vmin=0, vmax=1)
    ax[2].grid(False)
    if TARGET_CAM is not None and TARGET_CAM.shape == site_loss.shape:   # outline: inside, atoms on targets never move
        ax[2].contour(np.arange(-1, TARGET_CAM.shape[1] + 1), np.arange(-1, TARGET_CAM.shape[0] + 1),
                      np.pad(TARGET_CAM, 1).astype(float), levels=[0.5], colors=SERIES[1], linewidths=2)
        ax[2].set_xlim(-0.5, TARGET_CAM.shape[1] - 0.5); ax[2].set_ylim(TARGET_CAM.shape[0] - 0.5, -0.5)
    ax[2].set(title="Round 1: P(empty in image 2 | atom in image 1)", xlabel="classifier column", ylabel="classifier row")
    ax[2].text(0.5, -0.2, "orange = current target; outside it, atoms are moved away (not only lost)",
               transform=ax[2].transAxes, ha="center", va="top", color=MUTED, fontsize=8)
    fig.colorbar(im, ax=ax[2], label="loss probability", shrink=0.85)
    fig.suptitle(f"{d.parent.name}/{d.name}: {shots} shots, {images} images{note}", color=INK)
    fig.savefig(d / "atom_loss.png", dpi=120)
    plt.close(fig)
    return {"run": f"{d.parent.name}/{d.name[:6]}", "shots": shots, "loss": loss,
            "total": 1 - n[:, -1].mean() / n[:, 0].mean(), "loaded": n[:, 0].mean()}


def plot_summary(rows, path):
    fig, ax = plt.subplots(2, 1, figsize=(max(8, 0.22 * len(rows) + 2), 6.5), sharex=True, constrained_layout=True)
    x = np.arange(len(rows))
    for k in range(max(len(r["loss"]) for r in rows)):
        xs = [i for i, r in enumerate(rows) if len(r["loss"]) > k]
        ax[0].scatter(xs, [100 * rows[i]["loss"][k] for i in xs], s=[12 + rows[i]["shots"] / 5 for i in xs],
                      color=SERIES[k % len(SERIES)], edgecolor="white", lw=1, label=f"round {k + 1}", zorder=3)
    ax[0].scatter(x, [100 * r["total"] for r in rows], marker="_", s=120, color=INK, lw=2, label="total, image 1 -> last", zorder=2)
    ax[0].set(ylabel="atoms lost (%)", title="Atom loss per run (dot size = number of shots)")
    ax[0].legend(frameon=False, ncol=4, loc="upper left")
    ax[1].plot(x, [r["loaded"] for r in rows], color=SERIES[0], lw=2, marker="o", ms=4)
    ax[1].set(ylabel="atoms in image 1", title="Loading (mean atoms per shot, image 1)")
    ax[1].set_xticks(x, [r["run"] for r in rows], rotation=90, fontsize=7)
    fig.savefig(path, dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    day = sys.argv[1] if len(sys.argv) > 1 else "*"
    runs = sorted(p.parent for p in DATA.glob(f"{day}/*_final_tof_sequence/atom_location_all_images.npy"))
    rows = []
    for d in runs:
        try:
            rows.append(plot_run(d))
            r = rows[-1]
            print(f"{r['run']}  {r['shots']:4d} shots  loaded {r['loaded']:6.1f}  lost per round "
                  + "  ".join(f"{100 * v:5.1f}%" for v in r["loss"]) + f"   total {100 * r['total']:5.1f}%")
        except Exception as e:
            print(f"{d}: skipped ({type(e).__name__}: {e})")
    if rows:
        plot_summary(rows, DATA / "atom_loss_summary.png")
        print("Saved atom_loss.png in each folder and", DATA / "atom_loss_summary.png")
