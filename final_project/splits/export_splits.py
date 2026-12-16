#!/usr/bin/env python3
"""Derive and verify the frozen GEO-PUB/1 and GEO-PUB/2 scenario-group splits.

The GEO-PUB protocols never stored their group lists in a file. Every list is a
deterministic function of three frozen inputs that *are* in this package:

* ``configs/geo_pub.json`` / ``configs/geo_pub2.json``: per-role A1 split name,
  offset and count; unknown-family first seed and count; arm ``train_groups``;
  ``split_seed`` and ``calibration_fraction``;
* ``src/geosim/dataset.py`` ``SPLITS``: first scenario seed of every A1 split
  (a scenario-group id *is* the A1 seed);
* ``research/geo_pub/run.py`` ``development_parts``: the first ``train_groups``
  train groups in ascending order form an arm's training set, and
  ``numpy.random.default_rng(split_seed).permutation(sorted val groups)`` is cut
  at ``ceil(n_val * calibration_fraction)`` into calibration (first part) and
  selection (rest).

``--write`` regenerates ``frozen_split_files/`` from the rule. ``--check``
re-derives everything, compares it byte for byte with the files on disk, and
verifies the derived group sets against the frozen GEO-PUB score tables
(``test_<cond>__group`` arrays of every ``scores/*.npz``) and against the
``FREEZE.json`` partition counts. Nothing under ``data/`` or ``/opt`` is read,
and torch is never imported.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]          # final_project/
OUT_DIR_DEFAULT = ROOT / "splits" / "frozen_split_files"
RESULTS_DEFAULT = ROOT / "results" / "raw_seed_outputs"
DATASET_PY = ROOT / "src" / "geosim" / "dataset.py"
CSV_HEADER = "group_id,role,arms"
SCHEMA = "GEO-PUB-frozen-splits/1"
UNKNOWN_FLOOR = 900_000          # test-only (unknown) families have seeds >= 900000

PROTOCOLS = {
    # key, config file, results directory name, expected number of score tables
    "geo_pub_1": ("configs/geo_pub.json", "geo_pub_1", 18),
    "geo_pub_2": ("configs/geo_pub2.json", "geo_pub_2", 6),
}

EXPECTED_FIRST_CALIBRATION = [200222, 200223, 200224, 200225, 200228]

RULE_TEXT = [
    "A scenario-group id equals the A1 scenario seed (src/geosim/dataset.py SPLITS).",
    "Known role groups: first_seed(split) + offset .. first_seed(split) + offset + n - 1 "
    "(configs/geo_pub*.json 'known').",
    "Unknown (test-only) groups: first_seed .. first_seed + n - 1 (configs/geo_pub*.json 'unknown').",
    "Per-arm training groups: the first train_groups train groups in ascending order "
    "(research/geo_pub/run.py development_parts: np.unique(train seeds)[:train_groups]).",
    "Validation: perm = numpy.random.default_rng(split_seed).permutation(sorted val groups); "
    "count = ceil(n_val * calibration_fraction); calibration = perm[:count]; selection = perm[count:].",
    "All variants of one scenario group share one role; test-only families never enter training, "
    "selection or calibration.",
    "Selection and calibration ids are derived from this rule, not read from a stored record; "
    "--check confirms the counts against FREEZE.json partitions and the test group sets against "
    "the frozen score tables.",
]


def parse_a1_splits(path: Path = DATASET_PY) -> dict[str, tuple[int, int]]:
    """``{split_name: (first_seed, n_seeds)}`` parsed from the ``SPLITS`` literal without importing geosim."""
    text = path.read_text(encoding="utf-8")
    start = text.index("SPLITS = {")
    end = text.index(")}", start)
    block = text[start:end]
    found = {}
    for m in re.finditer(r'Split\("([a-z0-9_]+)",\s*([0-9_]+),\s*([0-9_]+)', block):
        found[m.group(1)] = (int(m.group(2).replace("_", "")), int(m.group(3).replace("_", "")))
    if not found:
        raise RuntimeError(f"no Split(...) entries parsed from {path}")
    return found


def load_config(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def derive(cfg: dict, a1: dict[str, tuple[int, int]]) -> dict:
    """All group lists of one protocol as plain Python ints (ascending)."""
    known = {}
    for role, spec in cfg["known"].items():
        first, n_split = a1[spec["split"]]
        if spec["offset"] + spec["n"] > n_split:
            raise ValueError(f"{role}: offset {spec['offset']} + n {spec['n']} exceeds split size {n_split}")
        start = first + spec["offset"]
        known[role] = list(range(start, start + spec["n"]))
    unknown = {role: list(range(spec["first_seed"], spec["first_seed"] + spec["n"]))
               for role, spec in cfg["unknown"].items()}
    for role, groups in unknown.items():
        if min(groups) < UNKNOWN_FLOOR:
            raise ValueError(f"unknown {role} starts below {UNKNOWN_FLOOR}")
    train = known["train"]
    arms = {}
    for name, arm in cfg["arms"].items():
        arms[name] = {"train_groups": int(arm["train_groups"]),
                      "epochs": int(arm["epochs"]), "view": arm["view"],
                      "groups": train[: int(arm["train_groups"])]}
    val = np.array(known["val"], dtype=np.int64)
    perm = np.random.default_rng(int(cfg["split_seed"])).permutation(val)
    count = int(math.ceil(len(val) * float(cfg["calibration_fraction"])))
    calibration = sorted(int(g) for g in perm[:count])
    selection = sorted(int(g) for g in perm[count:])
    test_conditions = sorted(r[len("test_"):] for r in known if r.startswith("test_"))
    if test_conditions != sorted(r[len("test_"):] for r in cfg["unknown"]):
        raise ValueError("known and unknown test conditions differ")
    return {
        "protocol": cfg["protocol"],
        "config_values": {
            "known": cfg["known"], "unknown": cfg["unknown"],
            "arms": {k: {"train_groups": v["train_groups"], "epochs": v["epochs"], "view": v["view"]}
                     for k, v in cfg["arms"].items()},
            "split_seed": cfg["split_seed"], "calibration_fraction": cfg["calibration_fraction"],
            "training_seeds": cfg["training_seeds"], "holdout_label": cfg["holdout_label"],
            "a1_split_first_seed": {name: a1[name][0] for name in sorted({s["split"] for s in cfg["known"].values()})},
            "a1_split_n_seeds": {name: a1[name][1] for name in sorted({s["split"] for s in cfg["known"].values()})},
        },
        "test_conditions": test_conditions,
        "train": train,
        "arms": arms,
        "validation": known["val"],
        "calibration": calibration,
        "selection": selection,
        "calibration_count_rule": f"ceil({len(val)} * {cfg['calibration_fraction']}) = {count}",
        "test_known": {c: known[f"test_{c}"] for c in test_conditions},
        "test_unknown": {c: unknown[f"test_{c}"] for c in test_conditions},
    }


def arm_order(d: dict) -> list[str]:
    """Arms sorted by train_groups, ties in config order (A40;A40x80;A160;A320;M320;N320)."""
    names = list(d["arms"])
    return sorted(names, key=lambda n: (d["arms"][n]["train_groups"], names.index(n)))


def csv_text(rows: list[tuple[int, str, str]]) -> str:
    rows = sorted(rows, key=lambda r: r[0])
    return "\n".join([CSV_HEADER, *(f"{g},{role},{arms}" for g, role, arms in rows)]) + "\n"


def render_files(d: dict, key: str) -> dict[str, str]:
    """``{file name: text}`` for one protocol."""
    order = arm_order(d)
    all_arms = ";".join(order)
    files = {}
    # membership by position: train groups are ascending and each arm takes a prefix
    position = {g: i for i, g in enumerate(d["train"])}
    train_rows = [(g, "train", ";".join(a for a in order if position[g] < d["arms"][a]["train_groups"]))
                  for g in d["train"]]
    files[f"{key}_train.csv"] = csv_text(train_rows)
    files[f"{key}_selection.csv"] = csv_text([(g, "selection", all_arms) for g in d["selection"]])
    files[f"{key}_calibration.csv"] = csv_text([(g, "calibration", all_arms) for g in d["calibration"]])
    for c in d["test_conditions"]:
        files[f"{key}_test_{c}_known.csv"] = csv_text([(g, f"test_{c}_known", "-") for g in d["test_known"][c]])
        files[f"{key}_test_{c}_unknown.csv"] = csv_text([(g, f"test_{c}_unknown", "-") for g in d["test_unknown"][c]])
    return files


def counts(d: dict) -> dict:
    return {
        "train": len(d["train"]),
        "train_per_arm": {a: len(d["arms"][a]["groups"]) for a in d["arms"]},
        "validation": len(d["validation"]), "selection": len(d["selection"]), "calibration": len(d["calibration"]),
        "test_known": {c: len(v) for c, v in d["test_known"].items()},
        "test_unknown": {c: len(v) for c, v in d["test_unknown"].items()},
    }


def splits_json(derived: dict[str, dict]) -> str:
    doc = {
        "schema": SCHEMA,
        "generator": "final_project/splits/export_splits.py --write",
        "rule": RULE_TEXT,
        "csv_columns": CSV_HEADER.split(","),
        "csv_arms_column": "semicolon-separated arms that use the group (train: per-arm prefix membership; "
                           "selection/calibration: every arm) or '-' when membership is not arm specific (test roles)",
        "unknown_group_floor": UNKNOWN_FLOOR,
        "protocols": {},
    }
    for key, d in derived.items():
        doc["protocols"][key] = {
            "protocol": d["protocol"],
            "config_file": PROTOCOLS[key][0],
            "config_values": d["config_values"],
            "calibration_count_rule": d["calibration_count_rule"],
            "arm_order": arm_order(d),
            "counts": counts(d),
            "train": d["train"],
            "arms": {a: d["arms"][a] for a in d["arms"]},
            "validation": d["validation"],
            "selection": d["selection"],
            "calibration": d["calibration"],
            "test_known": d["test_known"],
            "test_unknown": d["test_unknown"],
        }
    return json.dumps(doc, indent=2) + "\n"


def render_all(a1: dict[str, tuple[int, int]]) -> tuple[dict[str, str], dict[str, dict]]:
    derived = {key: derive(load_config(cfg), a1) for key, (cfg, _, _) in PROTOCOLS.items()}
    files: dict[str, str] = {}
    for key, d in derived.items():
        files.update(render_files(d, key))
    files["SPLITS.json"] = splits_json(derived)
    return files, derived


def write(out_dir: Path, files: dict[str, str], log=print) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    stale = sorted(p.name for p in out_dir.iterdir() if p.is_file() and p.name not in files)
    for name in stale:
        log(f"warning: {out_dir / name} is not produced by the rule and was left in place")
    for name in sorted(files):
        (out_dir / name).write_bytes(files[name].encode("ascii"))
        log(f"wrote {out_dir / name}")


def verify_against_results(derived: dict[str, dict], results_root: Path, log=print) -> list[str]:
    """Group-set equality against every score table and partition counts against FREEZE.json."""
    problems: list[str] = []
    for key, d in derived.items():
        _, results_name, n_tables = PROTOCOLS[key]
        base = results_root / results_name
        tables = sorted((base / "scores").glob("*.npz"))
        if len(tables) != n_tables:
            problems.append(f"{key}: expected {n_tables} score tables under {base / 'scores'}, found {len(tables)}")
        for table in tables:
            with np.load(table, allow_pickle=False) as z:
                for c in d["test_conditions"]:
                    name = f"test_{c}__group"
                    if name not in z.files:
                        problems.append(f"{table.name}: missing array {name}")
                        continue
                    groups = np.unique(z[name])
                    known = sorted(int(g) for g in groups[groups < UNKNOWN_FLOOR])
                    unknown = sorted(int(g) for g in groups[groups >= UNKNOWN_FLOOR])
                    if known != d["test_known"][c]:
                        problems.append(f"{table.name}: known group set of test_{c} differs from the rule")
                    if unknown != d["test_unknown"][c]:
                        problems.append(f"{table.name}: unknown group set of test_{c} differs from the rule")
        log(f"{key}: {len(tables)} score tables checked for {len(d['test_conditions'])} test condition(s)")
        freeze = json.loads((base / "FREEZE.json").read_text(encoding="utf-8"))
        fits = freeze["fits"]
        if len(fits) != n_tables:
            problems.append(f"{key}: FREEZE.json has {len(fits)} fits, expected {n_tables}")
        for fit_name, rec in fits.items():
            arm = fit_name.rsplit("-s", 1)[0]
            if arm not in d["arms"]:
                problems.append(f"{key}: fit {fit_name} names an arm not in the config")
                continue
            parts = rec["partitions"]
            expect = {"train": len(d["arms"][arm]["groups"]), "selection": len(d["selection"]),
                      "calibration": len(d["calibration"])}
            for role, n in expect.items():
                got = parts[role]["n_groups"]
                if got != n:
                    problems.append(f"{key}: {fit_name} {role} n_groups {got} != derived {n}")
        log(f"{key}: FREEZE.json partitions of {len(fits)} fits compared "
            f"(train per arm, selection {len(d['selection'])}, calibration {len(d['calibration'])})")
    return problems


def check(out_dir: Path, results_root: Path, log=print) -> int:
    a1 = parse_a1_splits()
    files, derived = render_all(a1)
    problems: list[str] = []
    for name, text in sorted(files.items()):
        path = out_dir / name
        if not path.is_file():
            problems.append(f"missing {path}")
        elif path.read_bytes() != text.encode("ascii"):
            problems.append(f"differs from the rule: {path}")
    extra = sorted(p.name for p in out_dir.iterdir() if p.is_file() and p.name not in files) if out_dir.is_dir() else []
    for name in extra:
        problems.append(f"not produced by the rule: {out_dir / name}")
    log(f"{len(files)} derived files compared with {out_dir}")
    first = derived["geo_pub_1"]["calibration"][:5]
    log(f"first five sorted GEO-PUB/1 calibration ids: {first}")
    if first != EXPECTED_FIRST_CALIBRATION:
        problems.append(f"first calibration ids {first} != {EXPECTED_FIRST_CALIBRATION}")
    if derived["geo_pub_2"]["calibration"] != derived["geo_pub_1"]["calibration"]:
        problems.append("GEO-PUB/2 calibration ids differ from GEO-PUB/1 (same val range and split seed expected)")
    problems += verify_against_results(derived, results_root, log)
    for p in problems:
        log(f"FAIL: {p}")
    log("SPLITS CHECK PASS" if not problems else f"SPLITS CHECK FAIL ({len(problems)} problem(s))")
    return 0 if not problems else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="derive the split files and write them")
    mode.add_argument("--check", action="store_true",
                      help="re-derive, compare with the files on disk and verify against score tables / FREEZE.json")
    parser.add_argument("--out", type=Path, default=OUT_DIR_DEFAULT, help=f"split directory (default {OUT_DIR_DEFAULT})")
    parser.add_argument("--results-root", type=Path, default=RESULTS_DEFAULT,
                        help="directory holding geo_pub_1/ and geo_pub_2/ (FREEZE.json, scores/); "
                             f"default {RESULTS_DEFAULT}")
    args = parser.parse_args(argv)
    if args.write:
        files, derived = render_all(parse_a1_splits())
        write(args.out, files)
        print(f"first five sorted GEO-PUB/1 calibration ids: {derived['geo_pub_1']['calibration'][:5]}")
        return 0
    return check(args.out, args.results_root)


if __name__ == "__main__":
    sys.exit(main())
