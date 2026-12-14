"""FIOT-CNN/2: seed-variability, added scores and leave-one-class-out on published FIOT spectrograms.

A disclosed second use of the publisher test split that FIOT-CNN/1 scored once.
The CNN recipe is FIOT-CNN/1's; the two added scores use the settings fixed in
``configs/geo_pub.json``. Every fit and threshold is frozen (``FREEZE.json``)
before the first test image is read. See ``FIOT_CNN2_PROTOCOL.md``.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import platform
import time

import numpy as np
import torch

from geoml.experiment import _source_identity, _write_json
from geoml.mahalanobis import fit_mahalanobis
from geoml.openset import unknown_scores
from geoml.train import _forward
from research.geo_pub import stats
from research.geo_pub.scores import fit_knn, fit_vim
from . import fiot_cnn as v1
from . import fraunhofer as data
from .baseline import file_sha

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = "FIOT-CNN/2"
METHODS = ("msp", "energy", "mahalanobis", "knn", "vim")
CHIRP_SEEDS = tuple(range(10))
LOCO_SEEDS = (0, 1, 2)
KNN_K, VIM_DIM = 5, 64
BOOTSTRAP, BOOTSTRAP_SEED = 2000, 20261208


def partition(train_zero, holdout: int):
    """FIOT-CNN/1's deterministic per-class hash split, for any held-out publisher label."""
    labels = tuple(sorted({r.label for r in train_zero} - {holdout}))
    roles = {name: [] for name in ("fit", "selection", "calibration")}
    for label in labels:
        rows = sorted((r for r in train_zero if r.label == label), key=lambda r: (
            hashlib.sha256(("fiot-cnn-split-v1:" + r.recording_id).encode()).digest(), r.recording_id))
        if len(rows) < 3:
            raise data.DataError("each known label needs a fit, selection and calibration parent")
        count = max(1, len(rows) // 5)
        roles["selection"].extend(rows[:count])
        roles["calibration"].extend(rows[count:2 * count])
        roles["fit"].extend(rows[2 * count:])
    return roles, labels


def all_scores(outputs, scorers):
    logits, emb = outputs["logits"], outputs["embedding"]
    return {"msp": unknown_scores(logits, "msp"), "energy": unknown_scores(logits, "energy"),
            "mahalanobis": scorers["mahalanobis"].score(emb), "knn": scorers["knn"].score(emb),
            "vim": scorers["vim"].score(emb, logits)}


def develop(tensor, index, train_zero, holdout, seed):
    """Fit one network and freeze its scorers and thresholds from publisher-training records only."""
    roles, labels = partition(train_zero, holdout)
    position = {label: i for i, label in enumerate(labels)}
    x = {role: tensor[[index[r.recording_id] for r in rows]] for role, rows in roles.items()}
    y = {role: np.array([position[r.label] for r in rows], np.int64) for role, rows in roles.items()}
    model, epoch, _ = v1.fit_model(x["fit"], y["fit"], x["selection"], y["selection"], len(labels), seed)
    fitted = _forward(model, x["fit"], "cpu", v1.BATCH)
    scorers = {"mahalanobis": fit_mahalanobis(fitted["embedding"], y["fit"], len(labels), .1),
               "knn": fit_knn(fitted["embedding"], KNN_K),
               "vim": fit_vim(fitted["embedding"], fitted["logits"], model.head.weight.detach().numpy(),
                              model.head.bias.detach().numpy(), VIM_DIM)}
    calibration = all_scores(_forward(model, x["calibration"], "cpu", v1.BATCH), scorers)
    thresholds = {m: float(np.quantile(v, .95, method="higher")) for m, v in calibration.items()}
    state = hashlib.sha256(b"".join(v.numpy().tobytes() for v in model.state_dict().values())).hexdigest()
    return {"model": model, "scorers": scorers, "labels": labels, "thresholds": thresholds,
            "record": {"holdout": holdout, "seed": seed, "selected_epoch": epoch, "state_sha256": state,
                       "thresholds": thresholds, "n": {role: len(rows) for role, rows in roles.items()}}}


def evaluate(frozen, tensor, rows, holdout):
    position = {label: i for i, label in enumerate(frozen["labels"])}
    is_known = np.array([r.label != holdout for r in rows])
    outputs = _forward(frozen["model"], tensor, "cpu", v1.BATCH)
    scores = all_scores(outputs, frozen["scorers"])
    pred = outputs["logits"].argmax(1)
    y = np.array([position.get(r.label, -1) for r in rows])
    correct = (pred == y)[is_known]
    result = {"n_known": int(is_known.sum()), "n_unknown": int((~is_known).sum()),
              "known_correct": int(correct.sum()), "known_accuracy": float(correct.mean()), "scorers": {}}
    for m in METHODS:
        known, unknown, threshold = scores[m][is_known], scores[m][~is_known], frozen["thresholds"][m]
        rejected, n_unknown = stats.rejection_counts(unknown, threshold)
        flagged, n_known = stats.rejection_counts(known, threshold)
        result["scorers"][m] = {
            "auroc": stats.auroc(known, unknown), "aupr": stats.average_precision(known, unknown),
            "aupr_chance": n_unknown / (n_known + n_unknown), "fpr_at_95_tpr": stats.fpr_at_tpr(known, unknown),
            "oscr": stats.oscr(known, unknown, correct), "known_accepted": n_known - flagged,
            "known_acceptance": (n_known - flagged) / n_known, "unknown_rejected": rejected,
            "unknown_rejection": rejected / n_unknown,
            "unknown_rejection_exact_ci95": list(stats.exact_interval(rejected, n_unknown))}
    return result, scores, is_known


def seed_mean_intervals(per_seed_scores, is_known, groups):
    """Record-bootstrap interval of the seed-mean AUROC at fixed fits (records resampled as units)."""
    values = {m: [] for m in METHODS}
    for rows in stats.group_resamples(groups, BOOTSTRAP, BOOTSTRAP_SEED):
        known, unknown = is_known[rows], ~is_known[rows]
        for m in METHODS:
            values[m].append(np.mean([stats.auroc(s[m][rows][known], s[m][rows][unknown]) for s in per_seed_scores])
                             if known.any() and unknown.any() else np.nan)
    return {m: {"mean": float(v[0]), "ci95": stats.percentile_interval(v[1:])} for m, v in values.items()}


def run(root, train_path, test_path, out):
    start = time.perf_counter()
    out = Path(out).resolve()
    if out == ROOT or ROOT in out.parents:
        raise ValueError("choose a fresh output outside the repository")
    if {"train": file_sha(train_path), "test": file_sha(test_path)} != v1.SPLIT_SHA:
        raise data.DataError("publisher split hashes differ from the pinned FIOT release")
    train, test = (data.parse_split(p, kind="fiot") for p in (train_path, test_path))
    data.audit_partitions(train, test)
    train_zero, test_zero = ([r for r in rows if r.crop == 0] for rows in (train, test))
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    out.mkdir(parents=True, exist_ok=False)
    seen = {}
    tensor, _ = v1.load_images(root, train_zero, seen, "publisher_train")
    index = {r.recording_id: i for i, r in enumerate(train_zero)}
    holdouts = sorted({r.label for r in train_zero} - {0})
    jobs = [(v1.HOLDOUT, seed) for seed in CHIRP_SEEDS]
    jobs += [(h, seed) for h in holdouts if h != v1.HOLDOUT for seed in LOCO_SEEDS]
    frozen = {job: develop(tensor, index, train_zero, *job) for job in jobs}
    sources = _source_identity()
    freeze = {"protocol": PROTOCOL, "publisher_revision": v1.PUBLISHER_REVISION, "split_sha256": v1.SPLIT_SHA,
              "recipe": {"width": v1.WIDTH, "epochs": v1.EPOCHS, "batch": v1.BATCH, "max_lr": v1.LR,
                         "weight_decay": v1.WEIGHT_DECAY, "methods": list(METHODS), "knn_k": KNN_K,
                         "vim_principal_dim": VIM_DIM, "target_known_acceptance": .95},
              "source_revision": sources["revision"],
              "source_sha256": {p: file_sha(ROOT / p) for p in (
                  "research/public_data/fiot_cnn2.py", "research/public_data/fiot_cnn.py",
                  "research/public_data/FIOT_CNN2_PROTOCOL.md", "research/geo_pub/scores.py",
                  "research/geo_pub/stats.py", "src/geoml/model.py", "src/geoml/mahalanobis.py", "src/geoml/openset.py")},
              "runtime": {"python": platform.python_version(), "torch": str(torch.__version__),
                          "numpy": np.__version__, "torch_threads": torch.get_num_threads()},
              "fits": [f["record"] for f in frozen.values()],
              "statement": "No publisher-test image had been read when this record was written."}
    _write_json(out / "FREEZE.json", freeze)

    test_tensor, _ = v1.load_images(root, test_zero, seen, "publisher_test")
    groups = np.array([r.recording_id for r in test_zero])
    summary = {**{k: freeze[k] for k in ("protocol", "publisher_revision", "split_sha256", "recipe",
                                           "source_revision", "runtime")},
               "publisher_test_class_counts": {data.CLASSES[k]: v for k, v in sorted(Counter(r.label for r in test_zero).items())},
               "holdouts": {}}
    table = {"recording_id": groups, "label": np.array([r.label for r in test_zero])}
    for holdout in [v1.HOLDOUT] + [h for h in holdouts if h != v1.HOLDOUT]:
        seeds = CHIRP_SEEDS if holdout == v1.HOLDOUT else LOCO_SEEDS
        per_seed, score_list, is_known = [], [], None
        for seed in seeds:
            result, scores, is_known = evaluate(frozen[(holdout, seed)], test_tensor, test_zero, holdout)
            per_seed.append({"seed": seed, **frozen[(holdout, seed)]["record"], **result})
            score_list.append(scores)
            for m in METHODS:
                table[f"h{holdout}_s{seed}_{m}"] = scores[m]
        block = {"name": data.CLASSES[holdout], "n_known": per_seed[0]["n_known"], "n_unknown": per_seed[0]["n_unknown"],
                 "seeds": list(seeds), "known_accuracy_mean": float(np.mean([r["known_accuracy"] for r in per_seed])),
                 "known_correct_by_seed": [r["known_correct"] for r in per_seed],
                 "seed_mean_auroc": seed_mean_intervals(score_list, is_known, groups), "scorers": {}, "by_seed": per_seed}
        for m in METHODS:
            block["scorers"][m] = {
                key: {"mean": float(np.mean([r["scorers"][m][key] for r in per_seed])),
                      "min": float(np.min([r["scorers"][m][key] for r in per_seed])),
                      "max": float(np.max([r["scorers"][m][key] for r in per_seed]))}
                for key in ("auroc", "aupr", "fpr_at_95_tpr", "oscr", "known_acceptance", "unknown_rejection")}
            block["scorers"][m]["unknown_rejected_by_seed"] = [r["scorers"][m]["unknown_rejected"] for r in per_seed]
        summary["holdouts"][data.CLASSES[holdout]] = block
    loco = [b for b in summary["holdouts"].values()]
    summary["leave_one_class_out_macro"] = {m: {
        "auroc_mean_over_classes": float(np.mean([b["scorers"][m]["auroc"]["mean"] for b in loco])),
        "unknown_rejection_mean_over_classes": float(np.mean([b["scorers"][m]["unknown_rejection"]["mean"] for b in loco])),
        "known_acceptance_mean_over_classes": float(np.mean([b["scorers"][m]["known_acceptance"]["mean"] for b in loco])),
        "classes": len(loco), "note": "Chirp block uses seeds 0-9, other classes seeds 0-2; classes weighted equally"}
        for m in METHODS}
    summary["elapsed_seconds"] = time.perf_counter() - start
    _write_json(out / "summary.json", summary)
    np.savez_compressed(out / "scores.npz", **table)
    print(f"Wrote {out / 'summary.json'}", flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "train", "test", "out"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    run(args.data, args.train, args.test, args.out)


if __name__ == "__main__":
    main()
