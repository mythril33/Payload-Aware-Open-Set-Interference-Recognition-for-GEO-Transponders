"""GEO-PUB/1 analysis: reads frozen thresholds and per-observation score tables only.

    python -m research.geo_pub.analyze --run /path/outside/repo/geo-pub --out docs/results/geo_pub_1

No model, checkpoint or observation is loaded here. Unknown is positive, larger
score means more unknown-like, rejection is ``score > threshold``.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil

import numpy as np

from . import stats

EXTRA = ("knn_k1", "knn_k10", "knn_k20", "vim_d32", "vim_d96")


def write_json(path, value) -> None:
    Path(path).write_text(json.dumps(value, indent=1, allow_nan=False) + "\n")


def macro_f1(y, pred, k) -> float:
    scores = []
    for c in range(k):
        tp = np.sum((y == c) & (pred == c))
        denominator = np.sum(y == c) + np.sum(pred == c)
        if np.sum(y == c):
            scores.append(2 * tp / denominator if denominator else 0.0)
    return float(np.mean(scores))


class Table:
    """One fit's per-observation outputs for one condition (optionally one plan variant)."""

    def __init__(self, npz, cond, names, variant=None):
        variant = variant or cond
        self.y, self.family, self.group = npz[f"{cond}__y"], npz[f"{cond}__family"], npz[f"{cond}__group"]
        self.pred = npz[f"{variant}__pred"]
        self.scores = {m: npz[f"{variant}__scores"][:, i] for i, m in enumerate(names)}
        self.c_over_i = npz[f"{cond}__c_over_i_db"]
        self.known = self.y >= 0


def population_metrics(t: Table, m: str, threshold: float, unknown_rows) -> dict:
    known, unknown = t.scores[m][t.known], t.scores[m][unknown_rows]
    correct = t.pred[t.known] == t.y[t.known]
    rejected, n_unknown = stats.rejection_counts(unknown, threshold)
    flagged, n_known = stats.rejection_counts(known, threshold)
    return {"n_known": n_known, "n_unknown": n_unknown, "auroc": stats.auroc(known, unknown),
            "aupr": stats.average_precision(known, unknown), "aupr_chance": n_unknown / (n_known + n_unknown),
            "fpr_at_95_tpr": stats.fpr_at_tpr(known, unknown), "oscr": stats.oscr(known, unknown, correct),
            "known_accepted": n_known - flagged, "known_acceptance": (n_known - flagged) / n_known,
            "unknown_rejected": rejected, "unknown_rejection": rejected / n_unknown}


def fit_report(npz, cond, cfg, labels, thresholds) -> dict:
    names = list(npz["scorers"])
    t = Table(npz, cond, names)
    k = len(labels)
    y, pred = t.y[t.known], t.pred[t.known]
    confusion = np.zeros((k, k), int)
    np.add.at(confusion, (y, pred), 1)
    families = sorted(set(t.family[~t.known]))
    confidence = 1.0 - t.scores["msp"][t.known]
    index = np.clip(np.ceil(confidence * 15).astype(int) - 1, 0, 14)
    ece = sum((index == b).mean() * abs((pred == y)[index == b].mean() - confidence[index == b].mean())
              for b in range(15) if (index == b).any())
    report = {"n_known": int(t.known.sum()), "n_unknown": int((~t.known).sum()),
              "n_groups": int(len(np.unique(t.group))),
              "known_per_class": {labels[c]: int(np.sum(y == c)) for c in range(k)},
              "unknown_per_family": {f: int(np.sum(t.family == f)) for f in families},
              "accuracy": float(np.mean(pred == y)), "correct": int(np.sum(pred == y)),
              "macro_f1": macro_f1(y, pred, k), "confusion": confusion.tolist(), "ece_15_bins": float(ece),
              "recall_per_class": {labels[c]: float(confusion[c, c] / confusion[c].sum()) for c in range(k)},
              "unknown_predicted_as": {f: {labels[c]: int(np.sum(t.pred[t.family == f] == c)) for c in range(k)}
                                       for f in families},
              "scorers": {}, "auroc_vs_known_class": {}, "auroc_by_c_over_i": {}, "any_alarm": {},
              "sensitivity_auroc": {}}
    unknown = ~t.known
    for m in cfg["scorers"]:
        threshold = thresholds[m]
        report["scorers"][m] = {"threshold": threshold, "pooled": population_metrics(t, m, threshold, unknown),
                                **{f: population_metrics(t, m, threshold, t.family == f) for f in families}}
        report["auroc_vs_known_class"][m] = {
            labels[c]: stats.auroc(t.scores[m][t.y == c], t.scores[m][unknown]) for c in range(k)}
        bins = cfg["c_over_i_bins_db"]
        report["auroc_by_c_over_i"][m] = {}
        for low, high in zip(bins[:-1], bins[1:]):
            rows = unknown & (t.c_over_i >= low) & (t.c_over_i < high if high < bins[-1] else t.c_over_i <= high)
            report["auroc_by_c_over_i"][m][f"{low:g}-{high:g}"] = {
                "n_unknown": int(rows.sum()),
                "auroc": stats.auroc(t.scores[m][t.known], t.scores[m][rows]) if rows.any() else None,
                "unknown_rejection": float(np.mean(t.scores[m][rows] > threshold)) if rows.any() else None}
        alarm = (t.scores[m] > threshold) | (t.pred != 0)
        report["any_alarm"][m] = {"clean_false_alarm": float(alarm[t.y == 0].mean()),
                                  "n_clean": int(np.sum(t.y == 0)),
                                  **{f: float(alarm[t.family == f].mean()) for f in families},
                                  "pooled_unknown": float(alarm[unknown].mean())}
    for m in EXTRA:
        report["sensitivity_auroc"][m] = stats.auroc(t.scores[m][t.known], t.scores[m][unknown])
    if cond == "test_id":
        report["plan_shift"] = {}
        for key in sorted(k_ for k_ in npz if k_.startswith("test_id@") and k_.endswith("__pred")):
            variant = key[:-len("__pred")]
            v = Table(npz, cond, names, variant)
            report["plan_shift"][variant.split("@plan")[1]] = {
                "accuracy": float(np.mean(v.pred[v.known] == v.y[v.known])),
                **{m: {"known_acceptance": float(np.mean(v.scores[m][v.known] <= thresholds[m])),
                       "auroc": stats.auroc(v.scores[m][v.known], v.scores[m][unknown])} for m in cfg["scorers"]}}
    return report


def bootstrap(tables: dict, cfg, thresholds: dict, cond: str) -> dict:
    """Seed-mean statistics per arm for the point estimate (index 0) and every group resample."""
    first = next(iter(tables.values()))
    families = sorted(set(first.family[~first.known])) if cond == "test_id" else []
    n = cfg["bootstrap"]["n"]
    result = {}

    def record(arm, name, i, value):
        values = result.setdefault(arm, {}).setdefault(name, np.full(n + 1, np.nan))
        values[i] = value if np.isnan(values[i]) else values[i] + value

    seeds = len(cfg["training_seeds"])
    for i, rows in enumerate(stats.group_resamples(first.group, n, cfg["bootstrap"]["seed"])):
        y, family = first.y[rows], first.family[rows]
        known, unknown = y >= 0, y < 0
        if not known.any() or not unknown.any():
            continue
        for key, t in tables.items():
            arm = key.rsplit("-s", 1)[0]
            pred = t.pred[rows]
            record(arm, "accuracy", i, np.mean(pred[known] == y[known]) / seeds)
            for m in cfg["scorers"]:
                s, threshold = t.scores[m][rows], thresholds[key][m]
                record(arm, f"{m}|pooled|auroc", i, stats.auroc(s[known], s[unknown]) / seeds)
                record(arm, f"{m}|pooled|known_acceptance", i, np.mean(s[known] <= threshold) / seeds)
                record(arm, f"{m}|pooled|unknown_rejection", i, np.mean(s[unknown] > threshold) / seeds)
                for f in families:
                    sel = family == f
                    if sel.any():
                        record(arm, f"{m}|{f}|auroc", i, stats.auroc(s[known], s[sel]) / seeds)
                        record(arm, f"{m}|{f}|unknown_rejection", i, np.mean(s[sel] > threshold) / seeds)
    return result


def interval(values) -> dict:
    return {"mean": float(values[0]), "ci95": stats.percentile_interval(values[1:])}


CONTRASTS = (("A160", "A40"), ("A320", "A40"), ("A40x80", "A40"), ("A320", "A40x80"), ("M320", "N320"), ("A320", "M320"))


def analyze(run: Path, out: Path, log=print) -> dict:
    from geosim.classes import LABELS
    freeze = json.loads((run / "FREEZE.json").read_text())
    cfg = freeze["config"]
    labels = [label for label in LABELS if label != cfg["holdout_label"]]
    scores = {key: dict(np.load(run / "scores" / f"{key}.npz")) for key in freeze["fits"]}
    thresholds = {key: fit["thresholds"] for key, fit in freeze["fits"].items()}
    conds = sorted(k[:-3] for k in next(iter(scores.values())) if k.endswith("__y"))
    summary = {"protocol": cfg["protocol"], "known_labels": labels, "conditions": conds,
               "conventions": {"positive": "unknown", "score_direction": "higher is more unknown-like",
                               "rejection": "score > frozen threshold",
                               "intervals": "percentile 95% over scenario-group resamples of the seed-mean, fixed fits/thresholds"},
               "code_revision": freeze["code"]["revision"], "fits": {}, "seed_mean": {}, "contrasts": {}}
    for key, npz in scores.items():
        summary["fits"][key] = {"development": {k: freeze["fits"][key][k] for k in (
            "partitions", "best_epoch", "best_val_macro_f1", "calibration_acceptance", "n_parameters")},
            **{cond: fit_report(npz, cond, cfg, labels, thresholds[key]) for cond in conds}}
    arms = list(cfg["arms"])
    for cond in conds:
        names = list(next(iter(scores.values()))["scorers"])
        tables = {key: Table(npz, cond, names) for key, npz in scores.items()}
        boot = bootstrap(tables, cfg, thresholds, cond)
        log(f"bootstrapped {cond}")
        for arm in arms:
            summary["seed_mean"].setdefault(arm, {})[cond] = {name: interval(v) for name, v in sorted(boot[arm].items())}
        if cond != "test_id":
            continue
        primary = cfg["primary_arm"]
        block = summary["contrasts"]
        block["scorer_minus_msp_pooled_auroc"] = {
            arm: {m: interval(boot[arm][f"{m}|pooled|auroc"] - boot[arm]["msp|pooled|auroc"])
                  for m in cfg["scorers"] if m != "msp"} for arm in arms}
        block["arm_differences"] = {}
        for a, b in CONTRASTS:
            if a in boot and b in boot:
                block["arm_differences"][f"{a}-{b}"] = {
                    name: interval(boot[a][name] - boot[b][name])
                    for name in ["accuracy"] + [f"{m}|pooled|{q}" for m in cfg["scorers"]
                                                for q in ("auroc", "unknown_rejection", "known_acceptance")]}
        block["primary_arm"] = primary
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "summary.json", summary)
    shutil.copy(run / "FREEZE.json", out / "FREEZE.json")
    shutil.copy(run / "data" / "manifest.json", out / "data_manifest.json")
    (out / "scores").mkdir(exist_ok=True)
    for key in scores:
        shutil.copy(run / "scores" / f"{key}.npz", out / "scores" / f"{key}.npz")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    analyze(args.run.resolve(), args.out, lambda message: print(message, flush=True))


if __name__ == "__main__":
    main()
