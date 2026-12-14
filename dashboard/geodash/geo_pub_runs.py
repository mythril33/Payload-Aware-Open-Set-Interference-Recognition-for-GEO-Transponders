"""Read-only helpers for the "GEO-PUB training" page.

Pure Python: no Streamlit import, nothing is written and nothing is started. The comparison itself
is ``research.geo_pub_repro.compare``; this module only finds and validates a run directory, builds a
cheap cache signature from file sizes and modification times, reads the committed ``FREEZE.json``
summaries and prepares table and chart rows.

What this page may show: per-epoch training loss and validation-select macro-F1 (selection role),
the selected epoch, recorded runtimes and SHA-256 hashes. It never shows test observations, score
values, thresholds, calibration acceptance or analysis results. What is read, and why: the score
tables are hashed byte for byte (their values are never parsed); the frozen thresholds and calibration
values are compared for equality inside ``compare_run`` and only a boolean enters the report; the run's
held-out analysis summary is not read at all (``compare_run(..., analysis_dir=False)``).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from .paths import REPO_ROOT, ensure_import_paths

ensure_import_paths()

from research.geo_pub_repro import compare  # noqa: E402

PROTOCOL_KEYS = tuple(compare.PROTOCOLS)
# Run directories of the original paper runs on the machine that produced them. They are offered as
# defaults only when they exist; any other directory can be typed in.
KNOWN_RUN_DIRS = {"geo-pub-1": "/opt/runs/geo-pub", "geo-pub-2": "/opt/runs/geo-pub2"}
ENV_RUN_DIR = {"geo-pub-1": "GEO_PUB_RUN_DIR", "geo-pub-2": "GEO_PUB2_RUN_DIR"}
SHA_PREFIX = 12
VERDICT_TEXT = {"SAME": "same", "DIFFERENT": "DIFFERENT", "MISSING": "missing"}


def run_report(run_dir, protocol_key: str, repo_root=None) -> dict:
    """``compare_run`` for the page: checkpoint files hashed, the run's held-out analysis summary not read."""
    kwargs = {} if repo_root is None else {"repo_root": repo_root}
    return compare.compare_run(run_dir, protocol_key, hash_checkpoints=True, analysis_dir=False, **kwargs)


def verdict_text(fit: dict) -> str:
    """Table text of one fit's verdict; a fit whose files are absent says so next to the verdict."""
    text = VERDICT_TEXT[fit["verdict"]]
    absent = fit.get("files_absent") or []
    if absent and fit.get("checkpoint_source") == "record" and fit["verdict"] != "SAME":
        recorded = {True: "checkpoint hash equal", False: "checkpoint hash differs"}.get(
            fit.get("checkpoint_match"), "no committed hash")
        text = f"{text} ({' and '.join(absent)} absent; {recorded})"
    return text


def default_run_dir(protocol_key: str, environ=None, known=None) -> str:
    """The environment variable when set, else the known paper-run directory when it exists, else ''."""
    environ = os.environ if environ is None else environ
    known = KNOWN_RUN_DIRS if known is None else known
    configured = environ.get(ENV_RUN_DIR[protocol_key], "").strip()
    if configured:
        return configured
    candidate = known.get(protocol_key)
    return candidate if candidate and Path(candidate).is_dir() else ""


def validate_run_dir(text: str):
    """(path, None) for a usable run directory, (None, reason) for a refused one, (None, None) for empty input.

    A run directory is a directory that contains ``fits/`` or ``FREEZE.json``; an interrupted run
    (fits only, no FREEZE.json) is accepted and reported with MISSING entries.
    """
    text = (text or "").strip()
    if not text:
        return None, None
    path = Path(text).expanduser()
    try:
        path = path.resolve()
    except (OSError, RuntimeError) as error:
        return None, f"the path cannot be resolved ({error})"
    if not path.exists():
        return None, f"{path} does not exist"
    if not path.is_dir():
        return None, f"{path} is not a directory"
    if not ((path / "fits").is_dir() or (path / "FREEZE.json").is_file()):
        return None, f"{path} contains neither fits/ nor FREEZE.json"
    return path, None


def _stat_rows(paths, root: Path) -> tuple:
    rows = []
    for path in paths:
        try:
            stat = path.stat()
        except OSError:
            continue
        rows.append((path.relative_to(root).as_posix(), stat.st_size, stat.st_mtime_ns))
    return tuple(rows)


def run_dir_signature(run_dir) -> tuple:
    """Size and mtime of every file the comparison reads; a cache key that changes when the run changes."""
    root = Path(run_dir)
    paths = [root / "FREEZE.json", root / "test_started", root / "data" / "manifest.json"]
    fits = root / "fits"
    if fits.is_dir():
        for fit in sorted(p for p in fits.iterdir() if p.is_dir()):
            paths.append(fit)                         # a new, still empty fit directory changes the key too
            paths += [fit / "freeze.json", fit / "model.pt", fit / "train_outputs.npz"]
    scores = root / "scores"
    if scores.is_dir():
        paths += sorted(scores.glob("*.npz"))
    return _stat_rows(paths, root)


def checkout_signature(protocol_key: str, repo_root=REPO_ROOT) -> tuple:
    """Size and mtime of the committed record and of the code the comparison hashes in this checkout."""
    root = Path(repo_root)
    protocol = compare.PROTOCOLS[protocol_key]
    paths = [root / protocol.results / "FREEZE.json", root / protocol.results / "data_manifest.json",
             root / protocol.config, root / protocol.protocol_text]
    paths += sorted((root / protocol.results / "scores").glob("*.npz"))
    paths += sorted((root / "src").glob("**/*.py")) + sorted((root / "src" / "geosim" / "data").glob("*"))
    paths += sorted((root / "research" / "geo_pub").glob("*.py"))
    return _stat_rows([p for p in paths if p.is_file()], root)


def committed_freeze(protocol_key: str, repo_root=REPO_ROOT):
    """The committed ``FREEZE.json`` of a protocol, or None when it is missing or unreadable."""
    path = Path(repo_root) / compare.PROTOCOLS[protocol_key].results / "FREEZE.json"
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def committed_arms(protocol_key: str, repo_root=REPO_ROOT) -> tuple:
    """(arms in protocol order, primary arm) from the committed freeze, falling back to the configuration file."""
    config = (committed_freeze(protocol_key, repo_root) or {}).get("config")
    if not isinstance(config, dict):
        try:
            config = json.loads((Path(repo_root) / compare.PROTOCOLS[protocol_key].config).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            config = {}
    arms = list((config or {}).get("arms", {}))
    primary = config.get("primary_arm") if isinstance(config, dict) else None
    return arms, (primary if primary in arms else (arms[0] if arms else None))


def short_sha(value) -> str | None:
    return value[:SHA_PREFIX] if isinstance(value, str) and value else None


def runtime_text(runtime) -> str | None:
    """'python 3.13.18 · numpy 2.5.5 · torch 2.15.0+cu132 · 2 threads', or None when nothing is recorded."""
    if not isinstance(runtime, dict):
        return None
    parts = [f"{key} {runtime[key]}" for key in ("python", "numpy", "torch") if runtime.get(key) is not None]
    if runtime.get("torch_threads") is not None:
        parts.append(f"{runtime['torch_threads']} threads")
    return " · ".join(parts) or None


def fit_order(names, arms) -> list:
    """Fit names ordered by the protocol's arm order, then seed (unknown arms last)."""
    arms = list(arms)

    def key(name):
        arm, _, seed = name.rpartition("-s")
        return (arms.index(arm) if arm in arms else len(arms), arm, int(seed) if seed.isdigit() else 0, name)
    return sorted(names, key=key)


def committed_rows(protocol_key: str, repo_root=REPO_ROOT) -> list:
    """Committed per-fit summaries: selected epoch, selection-role macro-F1, checkpoint hash and runtime."""
    freeze = committed_freeze(protocol_key, repo_root) or {}
    arms, _ = committed_arms(protocol_key, repo_root)
    fits = freeze.get("fits") if isinstance(freeze.get("fits"), dict) else {}
    rows = []
    for name in fit_order(fits, arms):
        fit = fits[name] if isinstance(fits[name], dict) else {}
        arm, _, seed = name.rpartition("-s")
        rows.append({"fit": name, "arm": arm, "seed": int(seed) if seed.isdigit() else None,
                     "selected epoch": fit.get("best_epoch"), "val macro-F1": fit.get("best_val_macro_f1"),
                     "checkpoint sha256": short_sha(fit.get("checkpoint_sha256")),
                     "environment": runtime_text(fit.get("runtime"))})
    return rows


def loss_kinds(run_dir) -> dict:
    """Per fit: 'cross-entropy' when the recorded train_config has no auxiliary loss term, else a longer label.

    ``geoml.train.fit`` stores the per-sample mean of the full training objective; it equals the
    cross-entropy only when ``center_loss_weight`` is 0 and ``plan_consistency`` is off.
    """
    result = {}
    fits = Path(run_dir) / "fits"
    if not fits.is_dir():
        return result
    for fit in sorted(p for p in fits.iterdir() if p.is_dir()):
        try:
            config = json.loads((fit / "freeze.json").read_text(encoding="utf-8")).get("train_config")
        except (OSError, ValueError, AttributeError):
            config = None
        if not isinstance(config, dict):
            result[fit.name] = None
        elif not config.get("center_loss_weight") and not config.get("plan_consistency"):
            result[fit.name] = "cross-entropy"
        else:
            result[fit.name] = "cross-entropy plus auxiliary terms"
    return result


def fit_rows(report: dict, histories: dict) -> list:
    """The "All fits" table rows, in the protocol's arm then seed order."""
    rows = []
    for fit in report["fits"]:
        history = (histories.get(fit["fit"]) or {}).get("history")
        final_loss = history[-1].get("train_loss") if history else None
        rows.append({"fit": fit["fit"], "arm": fit["arm"], "epochs": fit["epochs"],
                     "selected epoch": fit["best_epoch"], "val macro-F1": fit["best_val_macro_f1"],
                     "final train loss": final_loss, "checkpoint sha256": short_sha(fit["checkpoint_sha256"]),
                     "matches committed FREEZE.json": verdict_text(fit)})
    return rows


def arm_series(report: dict, histories: dict, arm: str) -> list:
    """Per seed of ``arm``: epochs, losses, val macro-F1 and the selected epoch, exactly as stored."""
    series = []
    for fit in report["fits"]:
        if fit["arm"] != arm:
            continue
        stored = histories.get(fit["fit"]) or {}
        history = stored.get("history") or []
        rows = [r for r in history if isinstance(r, dict) and isinstance(r.get("epoch"), int)]
        series.append({"fit": fit["fit"], "seed": fit["seed"], "epoch": [r["epoch"] for r in rows],
                       "train_loss": [r.get("train_loss") for r in rows],
                       "val_macro_f1": [r.get("val_macro_f1") for r in rows],
                       "best_epoch": fit["best_epoch"]})
    return series


def checkpoint_match_count(report: dict) -> tuple:
    """(fits whose checkpoint file was hashed and equals the committed hash, all fits)."""
    fits = report["fits"]
    return sum(f["checkpoint_match"] is True and f.get("checkpoint_source") == "file" for f in fits), len(fits)


def record_only_count(report: dict) -> int:
    """Fits with a completed record whose checkpoint or training-output file is absent (nothing was hashed)."""
    return sum(bool(f.get("files_absent")) for f in report["fits"])


def a320_check(report2, g1_run_dir=None, repo_root=REPO_ROOT) -> dict:
    """Are the GEO-PUB/2 A320 checkpoints the GEO-PUB/1 A320 checkpoints, byte for byte?

    GEO-PUB/2 side: the hashed checkpoint files of the given GEO-PUB/2 run report, or the committed
    GEO-PUB/2 FREEZE.json when ``report2`` is None. GEO-PUB/1 side: the ``model.pt`` files of
    ``g1_run_dir`` when it is given, else the committed GEO-PUB/1 FREEZE.json. A seed whose checkpoint is
    absent on either side is counted as ``not_comparable``, never as unequal. Each side's source is
    returned so the page can name it.
    """
    g1_fits = (committed_freeze("geo-pub-1", repo_root) or {}).get("fits") or {}
    g2_committed = (committed_freeze("geo-pub-2", repo_root) or {}).get("fits") or {}
    if report2 is not None:
        g2 = {f["fit"]: (f["checkpoint_sha256"] if f.get("checkpoint_source") == "file" else None)
              for f in report2["fits"] if f["arm"] == "A320"}
        g2_source = "run directory " + str(report2["run_dir"])
    else:
        g2 = {name: (fit or {}).get("checkpoint_sha256") for name, fit in g2_committed.items()
              if name.startswith("A320-s")}
        g2_source = "committed GEO-PUB/2 FREEZE.json"
    seeds = []
    for name in sorted(g2):
        if g1_run_dir is not None:
            model = Path(g1_run_dir) / "fits" / name / "model.pt"
            g1 = compare.sha256_file(model) if model.is_file() else None
        else:
            g1 = (g1_fits.get(name) or {}).get("checkpoint_sha256")
        seeds.append({"fit": name, "geo_pub_2": g2[name], "geo_pub_1": g1,
                      "match": None if g1 is None or g2[name] is None else g1 == g2[name]})
    g1_source = ("run directory " + str(g1_run_dir)) if g1_run_dir is not None else "committed GEO-PUB/1 FREEZE.json"
    matches = [s["match"] for s in seeds]
    return {"seeds": seeds, "same": sum(m is True for m in matches), "different": sum(m is False for m in matches),
            "not_comparable": sum(m is None for m in matches), "total": len(seeds),
            "all_match": bool(seeds) and all(m is True for m in matches), "geo_pub_2_source": g2_source,
            "geo_pub_1_source": g1_source}
