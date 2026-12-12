"""GEO-PUB/1 observation generation on fresh A1 scenario groups.

The frozen A1 split definitions (bandwidth, amplifier, back-off intervals, seed
ranges) and the U1-dev/1 unknown-family generators are used unchanged. GEO-PUB/1
only chooses *which* seeds: the tail of every A1 split range, which the bounded
historical pilots (``--limit-seeds`` prefixes) never generated, and new U1 seed
ranges. Shifted-condition unknowns reuse ``sample_unknown`` with the shifted
split's bandwidth/amplifier/back-off as link overrides.
"""
from __future__ import annotations

import hashlib
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from geosim.classes import LABELS
from geosim.dataset import ID_NOMINAL, SPLITS, _generator_provenance, generate_seed, ranges_for
from geosim.unknowns import UNKNOWN_LABELS, sample_unknown

FAMILIES = tuple(UNKNOWN_LABELS)


def known_seeds(spec: dict) -> list[int]:
    split = SPLITS[spec["split"]]
    seeds = [split.first_seed + spec["offset"] + i for i in range(spec["n"])]
    if seeds[-1] not in split.seeds or spec["offset"] < 0:
        raise ValueError(f"{spec} leaves the frozen A1 seed range of {split.name}")
    return seeds


def _known_job(args):
    name, seed = args
    rows = []
    for r in generate_seed(SPLITS[name], seed):
        rows.append((r.spec_db.astype(np.float16), r.mask_db.astype(np.float16),
                     LABELS.index(r.meta["label"]), r.meta["label"], seed, r.meta))
    return rows


def unknown_overrides(split_name: str, seed: int) -> dict:
    split = SPLITS[split_name]
    overrides = {"amplifier": split.amplifier}
    if split.ibo_nominal != ID_NOMINAL:
        low, high = ranges_for(split, seed).ibo_nominal_db
        overrides["ibo_db"] = float(np.random.default_rng([seed, 606]).uniform(low, high))
    return overrides


def _unknown_job(args):
    name, seed = args
    split = SPLITS[name]
    rows = []
    for family in FAMILIES:
        r = sample_unknown(family, split.bandwidth, seed, **unknown_overrides(name, seed))
        rows.append((r.spec_db.astype(np.float16), r.mask_db.astype(np.float16), -1, family, seed, r.meta))
    return rows


def _sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _write(out: Path, stem: str, rows: list, request: dict) -> dict:
    part, meta = out / f"{stem}.npz", out / f"{stem}.meta.jsonl"
    np.savez(part, spec=np.stack([r[0] for r in rows]), mask=np.stack([r[1] for r in rows]),
             label=np.array([r[2] for r in rows], np.int8), family=np.array([r[3] for r in rows]),
             seed=np.array([r[4] for r in rows], np.int64))
    meta.write_text("".join(json.dumps(r[5], default=float, allow_nan=False) + "\n" for r in rows))
    counts = {}
    for r in rows:
        counts[r[3]] = counts.get(r[3], 0) + 1
    return {"request": request, "n_samples": len(rows), "n_groups": len({r[4] for r in rows}),
            "per_family": dict(sorted(counts.items())),
            "sha256": {part.name: _sha(part), meta.name: _sha(meta)}}


def generate(cfg: dict, out: Path, workers: int = 4, log=print) -> dict:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {
        "protocol": cfg["protocol"], "generator_sha256": _generator_provenance(), "artifacts": {}}
    if manifest["generator_sha256"] != _generator_provenance():
        raise ValueError("simulator source changed; use a fresh data directory")
    jobs = [(f"known_{name}", _known_job, spec["split"], known_seeds(spec), {"kind": "known", **spec})
            for name, spec in cfg["known"].items()]
    jobs += [(f"unknown_{name}", _unknown_job, cfg["known"][name]["split"],
              list(range(spec["first_seed"], spec["first_seed"] + spec["n"])),
              {"kind": "unknown", "split": cfg["known"][name]["split"], **spec, "families": list(FAMILIES)})
             for name, spec in cfg["unknown"].items()]
    with Pool(workers) as pool:
        for stem, job, split, seeds, request in jobs:
            if stem in manifest["artifacts"]:
                if manifest["artifacts"][stem]["request"] != request:
                    raise ValueError(f"{stem} was generated for a different request")
                continue
            rows = [row for group in pool.imap(job, [(split, s) for s in seeds], chunksize=2) for row in group]
            manifest["artifacts"][stem] = _write(out, stem, rows, request)
            manifest_path.write_text(json.dumps(manifest, indent=1, allow_nan=False) + "\n")
            log(f"generated {stem}: {len(rows)} observations")
    return manifest


def load(out: Path, stem: str, manifest: dict | None = None) -> dict:
    """Load one verified artifact as the dict layout used by ``geoml.train``."""
    out = Path(out)
    manifest = manifest or json.loads((out / "manifest.json").read_text())
    entry = manifest["artifacts"][stem]
    for name, expected in entry["sha256"].items():
        if _sha(out / name) != expected:
            raise ValueError(f"{name} does not match its manifest checksum")
    with np.load(out / f"{stem}.npz") as arrays:
        data = {key: arrays[key] for key in ("spec", "mask", "label", "family", "seed")}
    data["label"] = data["label"].astype(np.int64)
    data["meta"] = [json.loads(line) for line in (out / f"{stem}.meta.jsonl").read_text().splitlines()]
    if len(data["meta"]) != len(data["label"]):
        raise ValueError(f"{stem} metadata does not match its arrays")
    return data
