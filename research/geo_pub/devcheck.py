"""Development-only diagnostic added after the GEO-PUB/1 test results (post hoc, not pre-declared).

    python -m research.geo_pub.devcheck fit --run /path/outside/repo/geo-pub --variant E40
    python -m research.geo_pub.devcheck report --run /path/outside/repo/geo-pub \
        --out docs/results/geo_pub_1/development_diagnostic.json

Question: is the clean/CW confusion of the primary arm a sign of too few epochs
or too small a network? Two variants of the primary arm are fitted on the same
320 training groups and selection half: ``E40`` (40 epochs) and ``W16``
(width 16). They are compared with the frozen primary fits on the **calibration
half of the validation groups only**. No test or unknown observation is read,
so the test set stays scored once. These fits are not arms of GEO-PUB/1 and
have no thresholds or open-set results.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path
import sys

import numpy as np

from . import run as R

VARIANTS = {"E40": {"epochs": 40}, "W16": {"width": 16}}


def _report(labels, y, pred) -> dict:
    k = len(labels)
    recall = {labels[c]: float(np.mean(pred[y == c] == c)) for c in range(k)}
    f1 = []
    for c in range(k):
        tp = np.sum((y == c) & (pred == c))
        f1.append(2 * tp / (np.sum(y == c) + np.sum(pred == c)))
    return {"n": int(len(y)), "accuracy": float(np.mean(pred == y)), "macro_f1": float(np.mean(f1)), "recall": recall}


def spike_statistic(cfg, run: Path) -> dict:
    """Hand-written narrowband statistic on the validation groups: is a CW tone visible in the spectrogram at all?

    Statistic: largest excess of the time-averaged spectrum over its 9-bin running median, inner 320 bins.
    AUROC of CW (positive) against clean; no model and no fitted parameter.
    """
    from scipy.ndimage import median_filter
    from . import data as gd, stats
    val = gd.load(run / "data", "known_val")
    family = np.asarray(val["family"])
    average = 10 * np.log10((10 ** (val["spec"].astype(np.float32) / 10)).mean(1))
    statistic = (average - median_filter(average, size=(1, 9), mode="nearest"))[:, 96:416].max(1)
    level = np.array([R._event_level(meta)[0] for meta in val["meta"]])
    clean, cw = statistic[family == "clean"], family == "cw"
    bins = cfg["c_over_i_bins_db"]
    out = {"n_clean": int(len(clean)), "n_cw": int(cw.sum()), "auroc_cw_vs_clean": stats.auroc(clean, statistic[cw]),
           "by_c_over_i": {}}
    for low, high in zip(bins[:-1], bins[1:]):
        rows = cw & (level >= low) & (level < high if high < bins[-1] else level <= high)
        out["by_c_over_i"][f"{low:g}-{high:g}"] = {"n_cw": int(rows.sum()),
                                                  "auroc_cw_vs_clean": stats.auroc(clean, statistic[rows])}
    return out


def fit(run: Path, variant: str, log=print) -> None:
    from geoml.train import fit as train, save
    cfg = R.config()
    arm = cfg["arms"][cfg["primary_arm"]]
    parts = R.development_parts(cfg, run / "data", arm)
    for seed in cfg["training_seeds"]:
        target = run / "devfits" / f"{variant}-s{seed}"
        if (target / "done.json").exists():
            continue
        target.mkdir(parents=True, exist_ok=True)
        tc = replace(R.train_config(cfg, arm, seed), **VARIANTS[variant])
        fitted = train(parts["train"], parts["selection"], tc, device="cpu", log=lambda *_: None)
        save(fitted, target / "model.pt")
        R.write_json(target / "done.json", {"train_config": asdict(tc), "best_epoch": fitted["best_epoch"],
                                            "best_val_macro_f1": fitted["best_val_macro_f1"],
                                            "n_parameters": fitted["n_parameters"]})
        log(f"{variant} seed {seed}: val macro-F1 {fitted['best_val_macro_f1']:.3f} at epoch {fitted['best_epoch']}")


def report(run: Path, out: Path) -> dict:
    from geoml.train import infer, load
    cfg = R.config()
    name = cfg["primary_arm"]
    labels = list(R.known_labels(cfg))
    parts = R.development_parts(cfg, run / "data", cfg["arms"][name])
    cal = parts["calibration"]
    result = {"status": "post hoc development diagnostic; calibration half of validation only; no test data read",
              "protocol": cfg["protocol"], "calibration_groups": int(len(np.unique(cal["seed"]))), "variants": {}}
    result["spike_statistic_validation"] = spike_statistic(cfg, run)
    sources = {name: [(run / "fits" / f"{name}-s{s}", None) for s in cfg["training_seeds"]]}
    for variant in VARIANTS:
        folders = [run / "devfits" / f"{variant}-s{s}" for s in cfg["training_seeds"]]
        if all((f / "done.json").exists() for f in folders):
            sources[variant] = [(f, json.loads((f / "done.json").read_text())) for f in folders]
    for variant, fits in sources.items():
        rows = []
        for folder, done in fits:
            fitted = load(folder / "model.pt", device="cpu")
            pred = infer(fitted, cal)["logits"].argmax(1)
            record = done or json.loads((folder / "freeze.json").read_text())
            rows.append({**_report(labels, cal["label"], pred), "best_epoch": record["best_epoch"],
                         "best_val_macro_f1": record["best_val_macro_f1"], "n_parameters": record["n_parameters"],
                         "epochs": fitted["config"]["epochs"], "width": fitted["config"]["width"]})
        result["variants"][variant] = {
            "by_seed": rows, "selection_macro_f1_mean": float(np.mean([r["best_val_macro_f1"] for r in rows])),
            "accuracy_mean": float(np.mean([r["accuracy"] for r in rows])),
            "macro_f1_mean": float(np.mean([r["macro_f1"] for r in rows])),
            "recall_mean": {c: float(np.mean([r["recall"][c] for r in rows])) for c in labels}}
    out.write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("fit", "report"))
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--variant", choices=tuple(VARIANTS))
    parser.add_argument("--out", type=Path)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(R.ROOT / "src"))
    import torch
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    if args.stage == "fit":
        fit(args.run.resolve(), args.variant, lambda message: print(message, flush=True))
    else:
        result = report(args.run.resolve(), args.out)
        for variant, block in result["variants"].items():
            print(variant, round(block["accuracy_mean"], 3), {k: round(v, 3) for k, v in block["recall_mean"].items()})


if __name__ == "__main__":
    main()
