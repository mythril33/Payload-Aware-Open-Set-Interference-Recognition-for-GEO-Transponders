#!/usr/bin/env python3
"""Write ``checkpoints/MANIFEST.json`` from the checkpoint hashes the repository records.

No weight file is in Git or in this package. The manifest collects every
checkpoint identity that the frozen result records contain, copied value for
value from four sources inside ``results/raw_seed_outputs/``:

* ``geo_pub_1/FREEZE.json``  ``fits[*]`` (18 fits): ``checkpoint_sha256``,
  ``train_outputs_sha256``, ``best_epoch``, ``best_val_macro_f1``,
  ``n_parameters``, ``runtime``;
* ``geo_pub_2/FREEZE.json``  ``fits[*]`` (6 fits): the same fields;
* ``fiot_cnn2_2026-12-08.freeze.json``  ``fits[*]`` (31 fits): ``holdout``,
  ``seed``, ``selected_epoch``, ``state_sha256``;
* ``cpu_delivery_2026-11-04/seed-{0,1,2}.json`` (3 records):
  ``checkpoint_sha256``, ``n_parameters``, ``runtime`` and the recorded
  ``training_history`` (the only per-epoch information those records hold;
  they contain no explicit selected-epoch field, so none is written).

``--check`` rebuilds the document in memory and compares it byte for byte with
the file on disk. Standard library only; torch is never imported.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # final_project/
RESULTS = ROOT / "results" / "raw_seed_outputs"
MANIFEST_DEFAULT = ROOT / "checkpoints" / "MANIFEST.json"
SCHEMA = "checkpoint-manifest/1"

SOURCES = {
    "geo_pub_1": "geo_pub_1/FREEZE.json",
    "geo_pub_2": "geo_pub_2/FREEZE.json",
    "fiot_cnn2": "fiot_cnn2_2026-12-08.freeze.json",
    "cpu_delivery": ["cpu_delivery_2026-11-04/seed-0.json", "cpu_delivery_2026-11-04/seed-1.json",
                     "cpu_delivery_2026-11-04/seed-2.json"],
}
EXPECTED_COUNTS = {"geo_pub_1": 18, "geo_pub_2": 6, "fiot_cnn2": 31, "cpu_delivery": 3}
GEO_PUB_FIELDS = ("checkpoint_sha256", "train_outputs_sha256", "best_epoch", "best_val_macro_f1",
                  "n_parameters", "runtime")
FIOT_FIELDS = ("holdout", "seed", "selected_epoch", "state_sha256")
CPU_FIELDS = ("checkpoint_sha256", "n_parameters", "training_source_revision", "runtime", "training_history")

REASON = (
    "Checkpoints, generated data and run directories stay outside Git by binding repository rule "
    "(AGENTS.md / .claude/rules/artifacts-and-reuse.md); only configs, commands, tests and small result "
    "summaries are committed. The frozen records therefore carry the SHA-256 of each checkpoint instead of "
    "the file. Bit-identical regeneration is documented only for the recorded environment "
    "(FREEZE.json runtime: Python 3.13.18, numpy 2.5.5, torch 2.15.0+cu132 executed on CPU with 2 threads); "
    "a checkpoint trained elsewhere is expected to differ in hash and must not be relabelled."
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(rel: str, results: Path) -> dict:
    return json.loads((results / rel).read_text(encoding="utf-8"))


def pick(record: dict, fields: tuple[str, ...], where: str) -> dict:
    missing = [f for f in fields if f not in record]
    if missing:
        raise KeyError(f"{where}: missing field(s) {missing}")
    return {f: record[f] for f in fields}


def geo_pub_entries(freeze: dict, where: str) -> list[dict]:
    entries = []
    for fit_name, rec in freeze["fits"].items():
        arm, seed = fit_name.rsplit("-s", 1)
        entries.append({"fit": fit_name, "arm": arm, "seed": int(seed),
                        "checkpoint_file": f"fits/{fit_name}/model.pt",
                        "train_outputs_file": f"fits/{fit_name}/train_outputs.npz",
                        **pick(rec, GEO_PUB_FIELDS, f"{where} fits[{fit_name}]")})
    return entries


def build(results: Path = RESULTS) -> dict:
    doc = {
        "schema": SCHEMA,
        "generator": "final_project/checkpoints/build_manifest.py",
        "weights_included": False,
        "reason": REASON,
        "hash_definitions": {
            "geo_pub_1": "checkpoint_sha256 = SHA-256 of the file fits/<arm>-s<seed>/model.pt written by "
                         "research/geo_pub/run.py (torch.save of the fitted model); train_outputs_sha256 = SHA-256 of "
                         "fits/<arm>-s<seed>/train_outputs.npz.",
            "geo_pub_2": "same definition as geo_pub_1 (research/geo_pub/run.py, config configs/geo_pub2.json).",
            "fiot_cnn2": "state_sha256 = SHA-256 of the concatenated raw bytes of every tensor in "
                         "model.state_dict().values(), in state-dict order (research/public_data/fiot_cnn2.py develop()); "
                         "it is not the hash of a file.",
            "cpu_delivery": "checkpoint_sha256 as recorded in docs/results/cpu_delivery_2026-11-04/seed-<s>.json "
                            "(B1-dev/2 campaign CPU-delivery-B1/1); the seed records hold no explicit selected-epoch "
                            "field, so the recorded training_history is copied instead and selected_epoch is NOT STATED.",
        },
        "sources": {},
        "counts": {},
        "groups": {},
    }
    gp1 = load(SOURCES["geo_pub_1"], results)
    gp2 = load(SOURCES["geo_pub_2"], results)
    fiot = load(SOURCES["fiot_cnn2"], results)
    doc["groups"]["geo_pub_1"] = {
        "protocol": gp1["protocol"], "config": gp1["config"], "code_revision": gp1["code"]["revision"],
        "data_manifest_sha256": gp1["data_manifest_sha256"],
        "fits": geo_pub_entries(gp1, SOURCES["geo_pub_1"]),
    }
    doc["groups"]["geo_pub_2"] = {
        "protocol": gp2["protocol"], "config": gp2["config"], "code_revision": gp2["code"]["revision"],
        "data_manifest_sha256": gp2["data_manifest_sha256"],
        "fits": geo_pub_entries(gp2, SOURCES["geo_pub_2"]),
    }
    doc["groups"]["fiot_cnn2"] = {
        "protocol": fiot["protocol"], "publisher_revision": fiot["publisher_revision"],
        "source_revision": fiot["source_revision"], "split_sha256": fiot["split_sha256"],
        "runtime": fiot["runtime"], "statement": fiot["statement"],
        "fits": [pick(rec, FIOT_FIELDS, f"{SOURCES['fiot_cnn2']} fits[{i}]") for i, rec in enumerate(fiot["fits"])],
    }
    cpu_fits = []
    for rel in SOURCES["cpu_delivery"]:
        rec = load(rel, results)
        entry = {"record": Path(rel).name, "protocol": rec["protocol"],
                 "training_seed": rec["config"]["training"]["seed"],
                 "configured_epochs": rec["config"]["training"]["epochs"],
                 "selected_epoch": "NOT STATED",
                 **pick(rec, CPU_FIELDS, rel)}
        cpu_fits.append(entry)
    doc["groups"]["cpu_delivery"] = {
        "campaign": load("cpu_delivery_2026-11-04.json", results)["campaign"],
        "fits": cpu_fits,
    }
    for key, rel in SOURCES.items():
        rels = rel if isinstance(rel, list) else [rel]
        doc["sources"][key] = [{"path": f"results/raw_seed_outputs/{r}", "sha256": sha256_of(results / r)} for r in rels]
        n = len(doc["groups"][key]["fits"])
        if n != EXPECTED_COUNTS[key]:
            raise ValueError(f"{key}: {n} entries, expected {EXPECTED_COUNTS[key]}")
        doc["counts"][key] = n
    doc["counts"]["total"] = sum(EXPECTED_COUNTS.values())
    return doc


def render(doc: dict) -> bytes:
    return (json.dumps(doc, indent=2) + "\n").encode("utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare the rebuilt document with the file on disk")
    parser.add_argument("--out", type=Path, default=MANIFEST_DEFAULT)
    parser.add_argument("--results-root", type=Path, default=RESULTS)
    args = parser.parse_args(argv)
    doc = build(args.results_root)
    data = render(doc)
    if args.check:
        if not args.out.is_file():
            print(f"FAIL: {args.out} missing")
            return 1
        if args.out.read_bytes() != data:
            print(f"FAIL: {args.out} differs from the records")
            return 1
        print(f"CHECKPOINT MANIFEST CHECK PASS ({doc['counts']['total']} entries, weights_included=false)")
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(data)
    print(f"wrote {args.out}: " + ", ".join(f"{k} {v}" for k, v in doc["counts"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
