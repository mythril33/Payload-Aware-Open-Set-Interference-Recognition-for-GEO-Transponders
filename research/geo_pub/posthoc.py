"""Post-hoc descriptive breakdowns of the committed GEO-PUB/1 score tables.

    python -m research.geo_pub.posthoc --results docs/results/geo_pub_1

Written after the test results were seen and therefore **not** part of the
pre-declared analysis: it only splits already reported quantities (recall of
the CW class by event strength; per-class recall under plan-mask shift) to
check an explanation. No model, checkpoint or observation is loaded.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def posthoc(results: Path) -> dict:
    freeze = json.loads((results / "FREEZE.json").read_text())
    cfg = freeze["config"]
    summary = json.loads((results / "summary.json").read_text())
    labels = summary["known_labels"]
    bins = cfg["c_over_i_bins_db"]
    out = {"status": "post hoc, descriptive, not pre-declared", "protocol": cfg["protocol"],
           "cw_recall_by_c_over_i": {}, "recall_under_plan_shift": {}, "clean_assigned_under_plan_shift": {}}
    cw = labels.index("cw")
    for arm in cfg["arms"]:
        rows = {}
        shifts = {}
        clean = {}
        for seed in cfg["training_seeds"]:
            t = np.load(results / "scores" / f"{arm}-s{seed}.npz")
            y, pred, level = t["test_id__y"], t["test_id__pred"], t["test_id__c_over_i_db"]
            for low, high in zip(bins[:-1], bins[1:]):
                sel = (y == cw) & (level >= low) & (level < high if high < bins[-1] else level <= high)
                entry = rows.setdefault(f"{low:g}-{high:g}", {"n": int(sel.sum()), "correct_by_seed": []})
                entry["correct_by_seed"].append(int(np.sum(pred[sel] == cw)))
            for key in sorted(k for k in t.files if k.startswith("test_id@") and k.endswith("__pred")):
                name = key[len("test_id@plan"):-len("__pred")]
                shifted = t[key]
                for c, label in enumerate(labels):
                    shifts.setdefault(name, {}).setdefault(label, []).append(float(np.mean(shifted[y == c] == c)))
                clean[name] = clean.get(name, 0) + np.bincount(shifted[y == labels.index("clean")], minlength=len(labels))
        for entry in rows.values():
            entry["recall_seed_mean"] = float(np.mean(entry["correct_by_seed"]) / entry["n"]) if entry["n"] else None
        out["cw_recall_by_c_over_i"][arm] = rows
        if clean:
            out["clean_assigned_under_plan_shift"][arm] = {
                name: {label: float(v[c] / v.sum()) for c, label in enumerate(labels)} for name, v in clean.items()}
        if shifts:
            out["recall_under_plan_shift"][arm] = {name: {label: float(np.mean(v)) for label, v in per.items()}
                                                   for name, per in shifts.items()}
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args(argv)
    out = posthoc(args.results)
    (args.results / "posthoc.json").write_text(json.dumps(out, indent=1, allow_nan=False) + "\n")
    for arm in out["cw_recall_by_c_over_i"]:
        print(arm, {k: (v["n"], round(v["recall_seed_mean"], 3)) for k, v in out["cw_recall_by_c_over_i"][arm].items()})
    for arm, block in out["recall_under_plan_shift"].items():
        if arm in ("A320", "M320"):
            for name, per in sorted(block.items(), key=lambda kv: float(kv[0].replace("MHz", ""))):
                print(arm, name, {k: round(v, 3) for k, v in per.items()})


if __name__ == "__main__":
    main()
