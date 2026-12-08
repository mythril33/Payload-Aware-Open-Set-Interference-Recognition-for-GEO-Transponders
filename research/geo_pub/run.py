"""GEO-PUB/1 staged runner: generate -> fit -> freeze -> test -> (analysis is separate).

    python -m research.geo_pub.run generate --out /path/outside/repo
    python -m research.geo_pub.run fit --out ... [--arms A40 A160]
    python -m research.geo_pub.run freeze --out ...
    python -m research.geo_pub.run test --out ...

``fit`` reads only the training and validation artifacts. ``freeze`` records
every checkpoint, scorer and threshold hash. ``test`` refuses to run without
that record and verifies it before the first test array is loaded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
import platform
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "configs" / "geo_pub.json"
EXTRA = ("knn_k1", "knn_k10", "knn_k20", "vim_d32", "vim_d96")   # post-hoc sensitivity, never selectable


def sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value) -> None:
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=1, allow_nan=False) + "\n")
    temporary.replace(path)


def config() -> dict:
    return json.loads(CONFIG.read_text())


def use_config(path) -> None:
    """Smoke tests may point the runner at a tiny configuration; the campaign uses the default."""
    global CONFIG
    CONFIG = Path(path).resolve()


def code_identity() -> dict:
    from geoml.experiment import _source_identity
    source = _source_identity()
    own = {str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT / "research" / "geo_pub").glob("*.py"))}
    return {"revision": source["revision"], "src_sha256": source["files_sha256"], "geo_pub_sha256": own,
            "config_sha256": sha(CONFIG), "protocol_sha256": sha(ROOT / "research" / "geo_pub" / "PROTOCOL.md")}


def known_labels(cfg) -> tuple:
    from geosim.classes import LABELS
    return tuple(label for label in LABELS if label != cfg["holdout_label"])


def as_view(d: dict, view: str) -> dict:
    """``plan_ref`` is the historical single-pol input; C2 views expect [N,2,...] arrays and read only pol 0."""
    if view == "plan_ref":
        return d
    spec, mask = d["spec"], d["mask"]
    return {**d, "spec": np.broadcast_to(spec[:, None], (len(spec), 2, *spec.shape[1:])),
            "mask": np.broadcast_to(mask[:, None], (len(mask), 2, mask.shape[1]))}


def train_config(cfg, arm: dict, seed: int):
    from geoml.train import TrainConfig
    plan_ref = arm["view"] == "plan_ref"
    return TrainConfig(labels=known_labels(cfg), level="carrier" if plan_ref else "absolute",
                       input_mode="single" if plan_ref else arm["view"], epochs=arm["epochs"], seed=seed,
                       **cfg["training"])


def development_parts(cfg, data_dir: Path, arm: dict) -> dict:
    """Training / selection / calibration roles from train and val artifacts only."""
    from geosim.protocol import _subset
    from . import data as gd
    labels = known_labels(cfg)
    train, val = gd.load(data_dir, "known_train"), gd.load(data_dir, "known_val")
    groups = np.unique(train["seed"])[:arm["train_groups"]]
    val_groups = np.random.default_rng(cfg["split_seed"]).permutation(np.unique(val["seed"]))
    count = int(np.ceil(len(val_groups) * cfg["calibration_fraction"]))
    is_cal = np.isin(val["seed"], val_groups[:count])
    return {"train": _subset(train, np.isin(train["seed"], groups), labels),
            "selection": _subset(val, ~is_cal, labels), "calibration": _subset(val, is_cal, labels)}


def all_scores(cfg, outputs: dict, scorers: dict) -> dict:
    from geoml.openset import unknown_scores
    result = {"msp": unknown_scores(outputs["logits"], "msp"), "energy": unknown_scores(outputs["logits"], "energy"),
              "mahalanobis": scorers["mahalanobis"].score(outputs["embedding"])}
    for name, scorer in scorers.items():
        if name.startswith("knn"):
            result[name] = scorer.score(outputs["embedding"])
        elif name.startswith("vim"):
            result[name] = scorer.score(outputs["embedding"], outputs["logits"])
    return result


def fit_scorers(cfg, fitted, outputs, labels) -> dict:
    from geoml.mahalanobis import fit_mahalanobis
    from .scores import fit_knn, fit_vim
    head = fitted["model"].head
    weight, bias = head.weight.detach().cpu().numpy(), head.bias.detach().cpu().numpy()
    emb, logits = outputs["embedding"], outputs["logits"]
    scorers = {"mahalanobis": fit_mahalanobis(emb, labels, logits.shape[1], cfg["mahalanobis_regularization"]),
               "knn": fit_knn(emb, cfg["knn_k"]),
               "vim": fit_vim(emb, logits, weight, bias, cfg["vim_principal_dim"])}
    for k in (1, 10, 20):
        scorers[f"knn_k{k}"] = fit_knn(emb, k)
    for dim in (32, 96):
        scorers[f"vim_d{dim}"] = fit_vim(emb, logits, weight, bias, dim)
    return scorers


def fit_one(cfg, out: Path, name: str, seed: int, log=print) -> None:
    import torch
    from geoml.train import fit, infer, load, save
    target = out / "fits" / f"{name}-s{seed}"
    if (target / "freeze.json").exists():
        log(f"{name} seed {seed}: already fitted")
        return
    target.mkdir(parents=True, exist_ok=True)
    arm = cfg["arms"][name]
    parts = {role: as_view(d, arm["view"]) for role, d in development_parts(cfg, out / "data", arm).items()}
    tc = train_config(cfg, arm, seed)
    fitted = fit(parts["train"], parts["selection"], tc, device="cpu", log=lambda *_: None)
    save(fitted, target / "model.pt")
    fitted = load(target / "model.pt", device="cpu", expected_config=asdict(tc))
    train_out, cal_out = infer(fitted, parts["train"]), infer(fitted, parts["calibration"])
    scorers = fit_scorers(cfg, fitted, train_out, parts["train"]["label"])
    np.savez(target / "train_outputs.npz", embedding=train_out["embedding"].astype(np.float32),
             logits=train_out["logits"].astype(np.float32), label=parts["train"]["label"])
    cal_scores = all_scores(cfg, cal_out, scorers)
    thresholds = {m: float(np.quantile(cal_scores[m], cfg["target_acceptance"], method="higher"))
                  for m in cfg["scorers"]}
    write_json(target / "freeze.json", {
        "arm": name, "seed": seed, "train_config": asdict(tc), "checkpoint_sha256": sha(target / "model.pt"),
        "train_outputs_sha256": sha(target / "train_outputs.npz"), "thresholds": thresholds,
        "calibration_acceptance": {m: float(np.mean(cal_scores[m] <= thresholds[m])) for m in cfg["scorers"]},
        "partitions": {role: {"n_samples": int(len(d["label"])), "n_groups": int(len(np.unique(d["seed"]))),
                              "per_class": np.bincount(d["label"]).tolist()} for role, d in parts.items()},
        "best_epoch": fitted["best_epoch"], "best_val_macro_f1": fitted["best_val_macro_f1"],
        "history": fitted["history"], "n_parameters": fitted["n_parameters"],
        "runtime": {"python": platform.python_version(), "numpy": np.__version__, "torch": str(torch.__version__),
                    "torch_threads": torch.get_num_threads()}})
    log(f"{name} seed {seed}: val macro-F1 {fitted['best_val_macro_f1']:.3f} at epoch {fitted['best_epoch']}")


def freeze(cfg, out: Path) -> dict:
    fits = {}
    for name in cfg["arms"]:
        for seed in cfg["training_seeds"]:
            path = out / "fits" / f"{name}-s{seed}"
            record = json.loads((path / "freeze.json").read_text())
            if record["checkpoint_sha256"] != sha(path / "model.pt"):
                raise ValueError(f"{path} checkpoint changed after fitting")
            fits[f"{name}-s{seed}"] = {k: record[k] for k in (
                "checkpoint_sha256", "train_outputs_sha256", "thresholds", "calibration_acceptance", "partitions",
                "best_epoch", "best_val_macro_f1", "n_parameters", "runtime")}
    if (out / "test_started").exists() or (out / "scores").exists():
        raise ValueError("test inference already started; the freeze record cannot be rewritten")
    record = {"protocol": cfg["protocol"], "config": cfg, "code": code_identity(),
              "data_manifest_sha256": sha(out / "data" / "manifest.json"), "fits": fits,
              "statement": "All weights, scorer statistics and thresholds below were fixed before any test artifact was loaded."}
    write_json(out / "FREEZE.json", record)
    return record


def _event_level(meta: dict) -> tuple:
    info = meta.get("interferer") or {}
    value = lambda key: float(info[key]) if isinstance(info.get(key), (int, float)) else float("nan")
    return value("c_over_i_db"), value("inr_db")


def test_one(cfg, out: Path, key: str, frozen: dict, datasets: dict) -> None:
    from geoml.train import infer, load, shifted_mask_db
    from geosim.waveform import Carrier
    path = out / "fits" / key
    if sha(path / "model.pt") != frozen["checkpoint_sha256"] or sha(path / "train_outputs.npz") != frozen["train_outputs_sha256"]:
        raise ValueError(f"{key} does not match the freeze record")
    arm = cfg["arms"][key.rsplit("-s", 1)[0]]
    fitted = load(path / "model.pt", device="cpu")
    with np.load(path / "train_outputs.npz") as stored:
        scorers = fit_scorers(cfg, fitted, {"embedding": stored["embedding"], "logits": stored["logits"]}, stored["label"])
    labels = known_labels(cfg)
    names = list(cfg["scorers"]) + list(EXTRA)
    arrays = {"scorers": np.array(names)}
    for cond, d in datasets.items():
        variants = {cond: d["mask"]}
        if cond == "test_id" and arm["view"] != "co_noplan":
            plans = [[Carrier(**c) for c in meta["plan"]] for meta in d["meta"]]
            for shift in cfg["plan_shift_hz"]:
                variants[f"test_id@plan{shift / 1e6:+.2f}MHz"] = np.stack(
                    [shifted_mask_db([plan], shift)[0] for plan in plans])
        for variant, mask in variants.items():
            outputs = infer(fitted, as_view({**d, "mask": mask}, arm["view"]))
            scores = all_scores(cfg, outputs, scorers)
            arrays[f"{variant}__scores"] = np.stack([scores[m] for m in names], axis=1).astype(np.float64)
            arrays[f"{variant}__pred"] = outputs["logits"].argmax(1).astype(np.int8)
            if variant == cond:
                arrays[f"{cond}__y"] = np.array([labels.index(f) if f in labels else -1 for f in d["family"]], np.int8)
                arrays[f"{cond}__family"] = d["family"]
                arrays[f"{cond}__group"] = d["seed"]
                levels = np.array([_event_level(meta) for meta in d["meta"]])
                arrays[f"{cond}__c_over_i_db"], arrays[f"{cond}__inr_db"] = levels[:, 0], levels[:, 1]
    (out / "scores").mkdir(exist_ok=True)
    np.savez_compressed(out / "scores" / f"{key}.npz", **arrays)


def test(cfg, out: Path, log=print) -> None:
    from . import data as gd
    record = json.loads((out / "FREEZE.json").read_text())
    if record["config"] != cfg or record["code"] != code_identity():
        raise ValueError("configuration or code changed after the freeze; refit in a fresh output directory")
    if record["data_manifest_sha256"] != sha(out / "data" / "manifest.json"):
        raise ValueError("data manifest changed after the freeze")
    (out / "test_started").write_text("test inference started after FREEZE.json\n")
    datasets = {}
    for cond in cfg["known"]:
        if not cond.startswith("test_"):
            continue
        known, unknown = gd.load(out / "data", f"known_{cond}"), gd.load(out / "data", f"unknown_{cond}")
        datasets[cond] = {key: (known[key] + unknown[key] if key == "meta" else np.concatenate((known[key], unknown[key])))
                          for key in ("spec", "mask", "family", "seed", "meta")}
        datasets[cond]["label"] = np.zeros(len(datasets[cond]["seed"]), np.int64)
    for key, frozen in record["fits"].items():
        if (out / "scores" / f"{key}.npz").exists():
            continue
        test_one(cfg, out, key, frozen, datasets)
        log(f"scored {key}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("generate", "fit", "freeze", "test"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--arms", nargs="*")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--config", type=Path, help="alternative configuration (smoke tests only)")
    args = parser.parse_args(argv)
    out = args.out.resolve()
    if out == ROOT or ROOT in out.parents:
        raise SystemExit("generated data/models must stay outside the repository")
    sys.path.insert(0, str(ROOT / "src"))
    if args.config:
        use_config(args.config)
    cfg = config()
    log = lambda message: print(message, flush=True)
    if args.stage == "generate":
        from . import data as gd
        gd.generate(cfg, out / "data", args.workers, log)
        return
    import torch
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    if args.stage == "fit":
        if (out / "FREEZE.json").exists():
            raise SystemExit("already frozen")
        for name in args.arms or cfg["arms"]:
            for seed in cfg["training_seeds"]:
                fit_one(cfg, out, name, seed, log)
    elif args.stage == "freeze":
        freeze(cfg, out)
        log(f"wrote {out / 'FREEZE.json'}")
    else:
        test(cfg, out, log)


if __name__ == "__main__":
    main()
