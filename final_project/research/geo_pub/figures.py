"""Publication figures drawn only from committed summaries (no model or observation access).

    python -m research.geo_pub.figures --geo docs/results/geo_pub_1/summary.json \
        --fiot docs/results/fiot_cnn2_2026-12-08.json --out docs/figures/geo_pub_1

`--layout column` stacks the panels of every figure in a 3.5 in column (the
width of one column of a two-column page) and appends `_column` to the file
names; the data, colours and marks are the same.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

COLORS = {"msp": "#257de0", "energy": "#f47230", "mahalanobis": "#00b894", "knn": "#f2a600", "vim": "#ee7fac"}
MARKERS = {"msp": "o", "energy": "s", "mahalanobis": "^", "knn": "D", "vim": "v"}
NAMES = {"msp": "MSP", "energy": "Energy", "mahalanobis": "Mahalanobis", "knn": "k-NN", "vim": "ViM"}
FAMILY = {"pooled": "All unknowns", "swept_cw": "Swept CW", "pulsed": "Pulsed",
          "intermittent_bursts": "Bursts", "wideband_noise": "Wideband noise"}
CONDITION = {"test_id": "In-distribution", "test_ibo": "Back-off shift", "test_bw72": "72 MHz",
             "test_amp_lin": "Linearized TWTA", "test_amp_saleh": "Saleh TWTA"}
INK, GRID = "#333333", "#d9d9d9"
plt.rcParams.update({"font.size": 8, "axes.edgecolor": "#888888", "axes.labelcolor": INK, "xtick.color": INK,
                     "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.5, "axes.axisbelow": True,
                     "legend.frameon": False, "pdf.fonttype": 42, "savefig.dpi": 300})


LAYOUT = {"column": False}  # set by --layout column


def panels(n: int, height: float, sharex: bool = False, same_x: bool = False):
    """`n` panels side by side across a 7.2 in page or, in the column layout, stacked in a 3.5 in column.

    `same_x` marks panels whose x axes carry the same categories, so that the stacked layout labels
    them once at the bottom; the row layout keeps every panel's labels.
    """
    if LAYOUT["column"]:
        return plt.subplots(n, 1, figsize=(3.5, 2.15 * n + 0.35), sharex=sharex or same_x)
    return plt.subplots(1, n, figsize=(7.2, height), sharex=sharex)


def save(fig, out: Path, name: str) -> None:
    if LAYOUT["column"]:
        name += "_column"
        top = 1 - 0.4 / fig.get_figheight() if fig.legends else 1  # two legend rows above the panels
    else:
        top = 0.93 if fig.legends else 1
    fig.tight_layout(rect=(0, 0, 1, top))
    for suffix in ("png", "pdf"):
        fig.savefig(out / f"{name}.{suffix}", metadata=None if suffix == "png" else {"CreationDate": None})
    plt.close(fig)


def dots(ax, x, entry, m, offset):
    low, high = entry["ci95"]
    ax.errorbar(x + offset, entry["mean"], yerr=[[entry["mean"] - low], [high - entry["mean"]]], fmt=MARKERS[m],
                color=COLORS[m], markersize=4.5, markeredgecolor="white", markeredgewidth=0.5, linewidth=1.0,
                capsize=1.5, label=NAMES[m])


def legend(ax, **kwargs):
    """One entry per series in a figure-level row above the panels, so that it never covers a mark."""
    handles, labels = ax.get_legend_handles_labels()
    unique = dict(zip(labels, handles))
    options = {"loc": "upper center", "bbox_to_anchor": (0.5, 1.0), "fontsize": 7,
               "ncol": min(len(unique), 3) if LAYOUT["column"] else len(unique),
               "columnspacing": 1.2, "handletextpad": 0.3}
    ax.figure.legend(unique.values(), unique.keys(), **{**options, **kwargs})


def geo(summary: dict, out: Path) -> None:
    scorers = list(COLORS)
    primary = summary["contrasts"]["primary_arm"]
    mean = summary["seed_mean"]
    offsets = np.linspace(-0.3, 0.3, len(scorers))

    fig, axes = panels(2, 2.9, sharex=True)
    for ax, quantity, label in ((axes[0], "auroc", "AUROC (unknown positive)"),
                                (axes[1], "unknown_rejection", "Unknowns rejected at frozen threshold")):
        for i, family in enumerate(FAMILY):
            for m, offset in zip(scorers, offsets):
                dots(ax, i, mean[primary]["test_id"][f"{m}|{family}|{quantity}"], m, offset)
        ax.set_xticks(range(len(FAMILY)), FAMILY.values(), rotation=20, ha="right")
        ax.set_ylabel(label)
        ax.set_ylim(0, 1)
    axes[0].axhline(0.5, color="#888888", linewidth=0.8, linestyle="--")
    legend(axes[0])
    save(fig, out, "geo_pub_scores_by_family")

    arms = [a for a in ("A40", "A40x80", "A160", "A320") if a in mean]
    labels = {"A40": "40 / 10", "A40x80": "40 / 80", "A160": "160 / 10", "A320": "320 / 10"}
    fig, axes = panels(3, 2.7, same_x=True)
    for i, arm in enumerate(arms):
        entry = mean[arm]["test_id"]["accuracy"]
        axes[0].errorbar(i, entry["mean"], yerr=[[entry["mean"] - entry["ci95"][0]], [entry["ci95"][1] - entry["mean"]]],
                         fmt="o", color=INK, markersize=4.5, capsize=1.5, linewidth=1.0)
        for m, offset in zip(scorers, offsets):
            dots(axes[1], i, mean[arm]["test_id"][f"{m}|pooled|auroc"], m, offset)
            dots(axes[2], i, mean[arm]["test_id"][f"{m}|pooled|unknown_rejection"], m, offset)
    for ax, label in zip(axes, ("Known-class accuracy", "Pooled AUROC", "Unknowns rejected")):
        ax.set_xticks(range(len(arms)), [labels[a] for a in arms], fontsize=6.5)
        if ax is axes[-1] or not LAYOUT["column"]:  # the stacked layout shares one x axis
            ax.set_xlabel("Training groups / epochs")
        ax.set_ylabel(label)
        ax.set_ylim(0, 1)
    axes[1].axhline(0.5, color="#888888", linewidth=0.8, linestyle="--")
    legend(axes[1])
    save(fig, out, "geo_pub_training_size")

    conds = [c for c in CONDITION if c in mean[primary]]
    fig, axes = panels(3, 2.9, same_x=True)
    for i, cond in enumerate(conds):
        entry = mean[primary][cond]["accuracy"]
        axes[0].errorbar(i, entry["mean"], yerr=[[entry["mean"] - entry["ci95"][0]], [entry["ci95"][1] - entry["mean"]]],
                         fmt="o", color=INK, markersize=4.5, capsize=1.5, linewidth=1.0)
        for m, offset in zip(scorers, offsets):
            dots(axes[1], i, mean[primary][cond][f"{m}|pooled|known_acceptance"], m, offset)
            dots(axes[2], i, mean[primary][cond][f"{m}|pooled|auroc"], m, offset)
    for ax, label in zip(axes, ("Known-class accuracy", "Knowns accepted (target 0.95)", "Pooled AUROC")):
        ax.set_xticks(range(len(conds)), [CONDITION[c] for c in conds], rotation=40, ha="right", fontsize=6.5)
        ax.set_ylabel(label)
        ax.set_ylim(0, 1)
    axes[1].axhline(0.95, color="#888888", linewidth=0.8, linestyle="--")
    axes[2].axhline(0.5, color="#888888", linewidth=0.8, linestyle="--")
    legend(axes[1])
    save(fig, out, "geo_pub_payload_shift")

    views = {"A320": "Plan-referenced + mask", "M320": "Plan-free + mask", "N320": "No plan"}
    view_colors = {"A320": "#257de0", "M320": "#f47230", "N320": "#00b894"}
    classes = summary["known_labels"]
    fig, axes = panels(2, 2.8)
    width = 0.26
    for j, (arm, label) in enumerate(views.items()):
        fits = [summary["fits"][k]["test_id"] for k in summary["fits"] if k.rsplit("-s", 1)[0] == arm]
        recall = [np.mean([f["recall_per_class"][c] for f in fits]) for c in classes]
        axes[0].bar(np.arange(len(classes)) + (j - 1) * width, recall, width * 0.92, color=view_colors[arm], label=label)
        if arm != "N320":
            shifts = sorted(fits[0]["plan_shift"], key=float_shift)
            x = [float_shift(s) for s in shifts]
            y = [np.mean([f["plan_shift"][s]["accuracy"] for f in fits]) for s in shifts]
            x, y = zip(*sorted(list(zip(x, y)) + [(0.0, float(np.mean([f["accuracy"] for f in fits])))]))
            axes[1].plot(x, y, marker="o", markersize=4, linewidth=1.5, color=view_colors[arm], label=label)
    axes[0].set_xticks(range(len(classes)), [{"clean": "Clean", "cw": "CW", "unauthorized": "Unauthorized\ncarrier", "overdrive": "Overdrive"}[c]
                                               for c in classes])
    axes[0].set_ylabel("Recall (mean of 3 fits)")
    axes[0].set_ylim(0, 1)
    legend(axes[0])
    axes[1].set_xlabel("Plan frequency offset at test time (MHz)")
    axes[1].set_ylabel("Known-class accuracy")
    axes[1].set_ylim(0, 1)
    save(fig, out, "geo_pub_plan_input")   # lines reuse the bar colours; one legend serves both panels


def follow_up(summary: dict, out: Path) -> None:
    """GEO-PUB/2: the 10-epoch and 40-epoch recipes on one fresh test set."""
    scorers = list(COLORS)
    mean = summary["seed_mean"]
    arms = {"A320": "10 epochs", "L320": "40 epochs"}
    offsets = np.linspace(-0.3, 0.3, len(scorers))
    fig, axes = panels(3, 2.7)
    classes = summary["known_labels"]
    shades = {"A320": "#9aa0a6", "L320": INK}
    for j, (arm, label) in enumerate(arms.items()):
        fits = [summary["fits"][k]["test_id"] for k in summary["fits"] if k.rsplit("-s", 1)[0] == arm]
        recall = [np.mean([f["recall_per_class"][c] for f in fits]) for c in classes]
        axes[0].bar(np.arange(len(classes)) + (j - 0.5) * 0.38, recall, 0.36, color=shades[arm])
        axes[0].text(0.02, 0.97 - 0.07 * j, f"■ {label}", color=shades[arm], transform=axes[0].transAxes,
                     fontsize=6.5, va="top")
        for m, offset in zip(scorers, offsets):
            dots(axes[1], j, mean[arm]["test_id"][f"{m}|pooled|auroc"], m, offset)
            dots(axes[2], j, mean[arm]["test_id"][f"{m}|pooled|unknown_rejection"], m, offset)
    axes[0].set_xticks(range(len(classes)), [{"clean": "Clean", "cw": "CW", "unauthorized": "Unauth.",
                                              "overdrive": "Overdrive"}[c] for c in classes], fontsize=6.5)
    axes[0].set_ylabel("Recall (mean of 3 fits)")
    axes[0].set_ylim(0, 1.18)
    axes[0].set_yticks(np.arange(0, 1.01, 0.2))
    for ax, label in ((axes[1], "Pooled AUROC"), (axes[2], "Unknowns rejected")):
        ax.set_xticks(range(len(arms)), arms.values())
        ax.set_xlim(-0.6, len(arms) - 0.4)
        ax.set_ylabel(label)
        ax.set_ylim(0, 1)
    axes[1].axhline(0.5, color="#888888", linewidth=0.8, linestyle="--")
    legend(axes[1])
    save(fig, out, "geo_pub2_training_length")


def float_shift(name: str) -> float:
    return float(name.replace("MHz", ""))


def fiot(summary: dict, out: Path) -> None:
    scorers = list(COLORS)
    offsets = np.linspace(-0.3, 0.3, len(scorers))
    blocks = summary["holdouts"]
    fig, axes = panels(2, 3.0, sharex=True)
    for i, (name, block) in enumerate(blocks.items()):
        for m, offset in zip(scorers, offsets):
            dots(axes[0], i, block["seed_mean_auroc"][m], m, offset)
            r = block["scorers"][m]["unknown_rejection"]
            axes[1].errorbar(i + offset, r["mean"], yerr=[[r["mean"] - r["min"]], [r["max"] - r["mean"]]],
                             fmt=MARKERS[m], color=COLORS[m], markersize=4.5, markeredgecolor="white",
                             markeredgewidth=0.5, linewidth=1.0, capsize=1.5, label=NAMES[m])
    ticks = [f"{name} (n={block['n_unknown']})" for name, block in blocks.items()]
    for ax, label in zip(axes, ("AUROC (held-out class positive)", "Held-out recordings rejected")):
        ax.set_xticks(range(len(blocks)), ticks, rotation=40, ha="right", fontsize=6.5)
        ax.set_ylabel(label)
        ax.set_ylim(0, 1.02)
    axes[0].axhline(0.5, color="#888888", linewidth=0.8, linestyle="--")
    legend(axes[0])
    save(fig, out, "fiot_cnn2_leave_one_class_out")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--geo", type=Path)
    parser.add_argument("--geo2", type=Path)
    parser.add_argument("--fiot", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--layout", choices=("row", "column"), default="row",
                        help="row: panels side by side (default); column: panels stacked in a 3.5 in column")
    args = parser.parse_args(argv)
    LAYOUT["column"] = args.layout == "column"
    args.out.mkdir(parents=True, exist_ok=True)
    if args.geo:
        geo(json.loads(args.geo.read_text()), args.out)
    if args.geo2:
        follow_up(json.loads(args.geo2.read_text()), args.out)
    if args.fiot:
        fiot(json.loads(args.fiot.read_text()), args.out)


if __name__ == "__main__":
    main()
