"""Independent audit of the committed GEO-PUB/1 evidence (no model, checkpoint or observation).

    python -m research.geo_pub.audit --results docs/results/geo_pub_1 [--paper paper/geo_cnn_paper.md]
    python -m research.geo_pub.audit --results docs/results/geo_pub_2 --config configs/geo_pub2.json

The analysis (``analyze.py``) computes its numbers with ``research.geo_pub.stats``.
This audit recomputes them from the committed per-observation score tables with
the repository's reference metrics (``geoml.openset_metrics``) and plain NumPy
counting, and checks the identities that make the result traceable:

* the freeze record binds the committed configuration, protocol text, execution
  code and simulator sources;
* scenario groups of training, validation and every test condition are disjoint
  and lie in the declared seed ranges;
* every per-fit ranking metric, count, accuracy and seed mean in ``summary.json``;
* the bootstrap intervals of the primary arm's pooled AUROC;
* (with ``--paper``) every generated table row appears verbatim in the manuscript.

Boundary: it cannot prove that the score tables came from the frozen checkpoints;
that requires regenerating the data and rerunning ``run.py`` (commands in PROTOCOL.md).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXECUTION = ("__init__.py", "run.py", "data.py", "scores.py", "stats.py", "analyze.py")


def read(path):
    def reject(value):
        raise ValueError(f"nonfinite JSON: {value}")
    return json.loads(Path(path).read_text(), parse_constant=reject)


def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def same(a, b, what=""):
    assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12), (what, a, b)


def identities(results: Path, freeze: dict, config: Path) -> list:
    notes = []
    code = freeze["code"]
    assert freeze["config"] == read(config), "configuration differs from the freeze record"
    assert code["config_sha256"] == sha(config)
    assert code["protocol_sha256"] == sha(ROOT / "research/geo_pub/PROTOCOL.md"), "PROTOCOL.md changed after the freeze"
    execution = [name for name in EXECUTION + ("analyze2.py",) if f"research/geo_pub/{name}" in code["geo_pub_sha256"]]
    for name in execution:
        key = f"research/geo_pub/{name}"
        assert code["geo_pub_sha256"][key] == sha(ROOT / key), f"{key} changed after the freeze"
    for key, expected in code["geo_pub_sha256"].items():
        if key.rsplit("/", 1)[1] not in execution and (not (ROOT / key).exists() or sha(ROOT / key) != expected):
            notes.append(f"reporting file changed after the freeze (does not affect scores): {key}")
    for name, expected in code["src_sha256"].items():
        assert sha(ROOT / "src" / name) == expected, f"src/{name} changed after the freeze"
    manifest = results / "data_manifest.json"
    assert sha(manifest) == freeze["data_manifest_sha256"], "data manifest differs from the freeze record"
    for name, expected in read(manifest)["generator_sha256"].items():
        assert sha(ROOT / "src/geosim" / name) == expected, f"generator file {name} changed after generation"
    return notes


def seed_ranges(cfg) -> dict:
    from geosim.dataset import SPLITS
    ranges = {}
    for role, spec in cfg["known"].items():
        first = SPLITS[spec["split"]].first_seed + spec["offset"]
        ranges[f"known_{role}"] = (first, first + spec["n"])
    for role, spec in cfg["unknown"].items():
        ranges[f"unknown_{role}"] = (spec["first_seed"], spec["first_seed"] + spec["n"])
    return ranges


def roles(cfg, tables: dict) -> int:
    """Scenario groups: declared ranges are pairwise disjoint and every scored group lies in its range."""
    ranges = seed_ranges(cfg)
    names = sorted(ranges)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert ranges[a][1] <= ranges[b][0] or ranges[b][1] <= ranges[a][0], (a, b)
    checked = 0
    for npz in tables.values():
        for cond in (k[:-3] for k in npz if k.endswith("__y")):
            group, family = npz[f"{cond}__group"], npz[f"{cond}__family"]
            external = ~np.isin(family, ("clean", "cw", "unauthorized", "overdrive", "swept_cw"))
            low, high = ranges[f"known_{cond}"]
            assert np.all((group[~external] >= low) & (group[~external] < high)), cond
            low, high = ranges[f"unknown_{cond}"]
            assert np.all((group[external] >= low) & (group[external] < high)), cond
            checked += 1
    return checked


def recompute(cfg, labels, freeze, summary, tables) -> int:
    from geoml.openset_metrics import detection_ranking, ranking_metrics
    names = None
    checked = 0
    for key, npz in tables.items():
        names = list(npz["scorers"])
        thresholds = freeze["fits"][key]["thresholds"]
        for cond in summary["conditions"]:
            report = summary["fits"][key][cond]
            y, pred, family = npz[f"{cond}__y"], npz[f"{cond}__pred"], npz[f"{cond}__family"]
            known = y >= 0
            assert np.array_equal(y >= 0, np.isin(family, labels)), (key, cond)
            assert report["n_known"] == int(known.sum()) and report["n_unknown"] == int((~known).sum())
            correct = pred[known] == y[known]
            assert report["correct"] == int(correct.sum())
            same(report["accuracy"], correct.mean(), "accuracy")
            assert int(np.sum(report["confusion"])) == int(known.sum())
            assert [int(np.sum(row)) for row in report["confusion"]] == [int(np.sum(y == c)) for c in range(len(labels))]
            for m in cfg["scorers"]:
                score = npz[f"{cond}__scores"][:, names.index(m)]
                same(report["scorers"][m]["threshold"], thresholds[m], "threshold")
                for population, values in report["scorers"][m].items():
                    if population == "threshold":
                        continue
                    rows = ~known if population == "pooled" else family == population
                    reference = ranking_metrics(score[known], score[rows], correct)
                    same(values["auroc"], reference["unknown_auroc"], "auroc")
                    same(values["aupr"], reference["unknown_aupr"], "aupr")
                    same(values["oscr"], reference["oscr_auc"], "oscr")
                    same(values["fpr_at_95_tpr"], detection_ranking(score[known], score[rows])["fpr_at_95_tpr"], "fpr")
                    assert values["n_known"] == int(known.sum()) and values["n_unknown"] == int(rows.sum())
                    assert values["known_accepted"] == int(np.sum(score[known] <= thresholds[m]))
                    assert values["unknown_rejected"] == int(np.sum(score[rows] > thresholds[m]))
                    same(values["known_acceptance"], values["known_accepted"] / values["n_known"])
                    same(values["unknown_rejection"], values["unknown_rejected"] / values["n_unknown"])
                    checked += 1
    return checked


def seed_means(cfg, summary) -> int:
    checked = 0
    for arm in cfg["arms"]:
        fits = [summary["fits"][f"{arm}-s{seed}"] for seed in cfg["training_seeds"]]
        for cond in summary["conditions"]:
            block = summary["seed_mean"][arm][cond]
            same(block["accuracy"]["mean"], np.mean([f[cond]["accuracy"] for f in fits]), "seed-mean accuracy")
            for name, entry in block.items():
                if name == "accuracy":
                    continue
                m, population, quantity = name.split("|")
                same(entry["mean"], np.mean([f[cond]["scorers"][m][population][quantity] for f in fits]), name)
                low, high = entry["ci95"]
                assert low <= high, name
                checked += 1
    return checked


def intervals(cfg, summary, tables) -> int:
    """Primary arm, in-distribution pooled AUROC: same group resamples, reference AUROC implementation."""
    from geoml.openset_metrics import detection_ranking
    from .stats import group_resamples
    arm, cond = cfg["primary_arm"], "test_id"
    keys = [f"{arm}-s{seed}" for seed in cfg["training_seeds"]]
    first = tables[keys[0]]
    names = list(first["scorers"])
    y, group = first[f"{cond}__y"], first[f"{cond}__group"]
    n = cfg["bootstrap"]["n"]
    values = {m: np.zeros(n + 1) for m in cfg["scorers"]}
    for i, rows in enumerate(group_resamples(group, n, cfg["bootstrap"]["seed"])):
        known = y[rows] >= 0
        for key in keys:
            scores = tables[key][f"{cond}__scores"][rows]
            for m in cfg["scorers"]:
                s = scores[:, names.index(m)]
                values[m][i] += detection_ranking(s[known], s[~known])["auroc"] / len(keys)
    for m, v in values.items():
        entry = summary["seed_mean"][arm][cond][f"{m}|pooled|auroc"]
        same(entry["mean"], v[0], "bootstrap point")
        low, high = np.quantile(v[1:], [0.025, 0.975])
        same(entry["ci95"][0], low, "interval low")
        same(entry["ci95"][1], high, "interval high")
    return len(values)


def paper(results: Path, manuscript: Path) -> int:
    text = manuscript.read_text()
    rows = [line for line in (results / "tables.md").read_text().splitlines()
            if line.startswith("|") and set(line) - set("|-: ")]   # separator rows carry no data
    missing = [line for line in rows if line not in text]
    assert not missing, f"{len(missing)} generated table rows are absent from {manuscript}: {missing[:3]}"
    return len(rows)


def follow_up(results: Path, freeze: dict) -> list:
    """GEO-PUB/2 reuses the GEO-PUB/1 development data and refits its primary recipe: report both identities."""
    first = ROOT / "docs/results/geo_pub_1"
    notes = []
    ours, theirs = read(results / "data_manifest.json")["artifacts"], read(first / "data_manifest.json")["artifacts"]
    for name in ("known_train", "known_val"):
        assert ours[name]["sha256"] == theirs[name]["sha256"], f"{name} differs from the GEO-PUB/1 artifact"
    for name in ours:
        if name not in ("known_train", "known_val"):
            assert ours[name]["request"] != theirs.get(name, {}).get("request"), f"{name} repeats a GEO-PUB/1 test request"
    earlier = read(first / "FREEZE.json")["fits"]
    same = [key for key, fit in freeze["fits"].items()
            if key in earlier and fit["checkpoint_sha256"] == earlier[key]["checkpoint_sha256"]]
    shared = [key for key in freeze["fits"] if key in earlier]
    notes.append(f"development artifacts identical to GEO-PUB/1; {len(same)} of {len(shared)} refitted "
                 f"GEO-PUB/1 checkpoints are bit-identical ({', '.join(same) or 'none'})")
    return notes


def audit(results: Path, manuscript=None, config=ROOT / "configs/geo_pub.json", log=print) -> None:
    sys.path.insert(0, str(ROOT / "src"))
    freeze, summary = read(results / "FREEZE.json"), read(results / "summary.json")
    cfg = freeze["config"]
    labels = summary["known_labels"]
    assert summary["protocol"] == cfg["protocol"] == read(config)["protocol"]
    assert summary["code_revision"] == freeze["code"]["revision"]
    notes = identities(results, freeze, config)
    if cfg["protocol"] != "GEO-PUB/1":
        notes += follow_up(results, freeze)
    tables = {key: dict(np.load(results / "scores" / f"{key}.npz")) for key in freeze["fits"]}
    assert set(tables) == set(summary["fits"]) == {f"{a}-s{s}" for a in cfg["arms"] for s in cfg["training_seeds"]}
    for key, fit in freeze["fits"].items():
        parts = fit["partitions"]
        assert parts["train"]["n_groups"] == cfg["arms"][key.rsplit("-s", 1)[0]]["train_groups"], key
        assert parts["selection"]["n_groups"] + parts["calibration"]["n_groups"] == cfg["known"]["val"]["n"], key
    n_roles = roles(cfg, tables)
    n_metrics = recompute(cfg, labels, freeze, summary, tables)
    n_means = seed_means(cfg, summary)
    n_intervals = intervals(cfg, summary, tables)
    log(f"PASS: freeze identities (configuration, protocol, {len(EXECUTION)} execution files, "
        f"{len(freeze['code']['src_sha256'])} src files, data manifest); {len(tables)} fits; "
        f"{n_roles} fit-by-condition group-range checks; {n_metrics} ranking/count populations recomputed with "
        f"geoml.openset_metrics; {n_means} seed means; {n_intervals} bootstrap intervals reproduced.")
    if manuscript is not None:
        log(f"PASS: {paper(results, manuscript)} generated table rows found verbatim in {manuscript}.")
    for note in notes:
        log(f"NOTE: {note}")
    log("Boundary: score tables are taken as given; regenerating them needs the data and checkpoints outside Git.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--results", type=Path, default=ROOT / "docs/results/geo_pub_1")
    parser.add_argument("--paper", type=Path)
    parser.add_argument("--config", type=Path, default=ROOT / "configs/geo_pub.json")
    args = parser.parse_args(argv)
    audit(args.results, args.paper, args.config.resolve())


if __name__ == "__main__":
    main()
