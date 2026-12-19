"""Read-only comparison of a GEO-PUB run directory with the committed record.

Nothing here writes a file, imports torch or loads a model: checkpoints and
score tables are compared by SHA-256 of their bytes, training curves are read
from the per-fit ``freeze.json`` files that ``research.geo_pub.run fit`` writes.
A run directory may be incomplete (interrupted before ``freeze`` or ``test``);
absent pieces are reported as ``MISSING`` / ``null``, never invented.

The committed record of a protocol is ``docs/results/geo_pub_<n>/``:
``FREEZE.json`` (checkpoint and training-output hashes, frozen threshold
values, calibration acceptance, partitions, parameter counts, code identity and
runtime per fit), ``data_manifest.json`` and ``scores/*.npz``. Frozen threshold
and calibration values are compared for equality only; they are never copied
into the report.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import platform
import re

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_KEYS = ("python", "numpy", "torch", "torch_threads")


@dataclass(frozen=True)
class Protocol:
    name: str
    config: str               # repository-relative configuration file
    results: str              # repository-relative committed record directory
    analyze_module: str       # analysis stage module (``--run DIR --out DIR``)
    n_fits: int
    # Extra arguments for every ``research.geo_pub.run`` stage. GEO-PUB/1 uses the
    # runner's default configuration; GEO-PUB/2 passes its own (PROTOCOL2.md, "Stages").
    stage_args: tuple = ()
    # ``run.code_identity()`` always hashes research/geo_pub/PROTOCOL.md, for both
    # protocols; PROTOCOL2.md is bound only through the recorded git revision.
    protocol_text: str = "research/geo_pub/PROTOCOL.md"


PROTOCOLS = {
    "geo-pub-1": Protocol(name="GEO-PUB/1", config="configs/geo_pub.json", results="docs/results/geo_pub_1",
                          analyze_module="research.geo_pub.analyze", n_fits=18),
    "geo-pub-2": Protocol(name="GEO-PUB/2", config="configs/geo_pub2.json", results="docs/results/geo_pub_2",
                          analyze_module="research.geo_pub.analyze2", n_fits=6,
                          stage_args=("--config", "configs/geo_pub2.json")),
}

# Files of research/geo_pub that can change data, checkpoints, scorer statistics,
# thresholds or the per-observation score tables:
#   run.py    - fit / freeze / test stages (training call, scorer fitting, thresholds, test inference)
#   data.py   - observation generation and the data manifest
#   scores.py - k-NN and ViM scorers fitted inside fit/test
#   __init__.py - package import
# Every other file only reads committed score tables or summaries: analyze.py and
# analyze2.py (summary.json), stats.py (metrics/bootstrap used by analyze/audit),
# audit.py, tables.py, figures.py, posthoc.py and devcheck.py (development-only
# diagnostic in a separate directory). A difference confined to those files is
# reported as "analysis only".
TRAINING_RELEVANT_GEO_PUB = frozenset({
    "research/geo_pub/__init__.py", "research/geo_pub/run.py", "research/geo_pub/data.py",
    "research/geo_pub/scores.py"})

HEADLINE = ("accuracy", "msp|pooled|auroc", "msp|pooled|unknown_rejection")
# Per-fit values fixed by ``run.py fit`` and copied into FREEZE.json besides the hashes; analyze.py takes every
# rejection and acceptance rate from the thresholds, which the score tables do not contain.
FROZEN_FIELDS = ("thresholds", "calibration_acceptance", "partitions", "n_parameters")


# ---- small readers ---------------------------------------------------------------------------------------

def sha256_file(path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _sha_or_none(path: Path):
    return sha256_file(path) if path.is_file() else None


def _read_json(path: Path):
    """Parsed JSON object, or None when the file is absent or not valid JSON."""
    try:
        value = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def _torch_version():
    """``torch.__version__`` (with its local build tag, e.g. ``+cu132``) without importing torch."""
    spec = importlib.util.find_spec("torch")
    if spec is None or not spec.origin:
        return None
    version_file = Path(spec.origin).parent / "version.py"
    try:
        match = re.search(r"""^__version__\s*=\s*['"]([^'"]+)['"]""", version_file.read_text(), re.M)
    except OSError:
        match = None
    if match:
        return match.group(1)
    try:
        return importlib.metadata.version("torch")
    except importlib.metadata.PackageNotFoundError:
        return None


def current_environment(threads=None) -> dict:
    """The environment a new run would record (``torch_threads`` is the ``--threads`` the runner is given)."""
    import numpy
    return {"python": platform.python_version(), "numpy": numpy.__version__, "torch": _torch_version(),
            "torch_threads": threads}


def environment_differences(a, b) -> list:
    """Names of runtime fields that differ; fields that are None on either side are not compared."""
    if not a or not b:
        return []
    return [k for k in RUNTIME_KEYS if a.get(k) is not None and b.get(k) is not None and a.get(k) != b.get(k)]


def _common_runtime(runtimes: list, notes: list, label: str):
    runtimes = [r for r in runtimes if isinstance(r, dict)]
    if not runtimes:
        return None
    first = {k: runtimes[0].get(k) for k in RUNTIME_KEYS}
    if any({k: r.get(k) for k in RUNTIME_KEYS} != first for r in runtimes[1:]):
        notes.append(f"{label}: fits were recorded in more than one environment; the first fit's environment is shown")
    return first


def committed_environment(protocol_key: str, repo_root=REPO_ROOT):
    freeze = _read_json(Path(repo_root) / PROTOCOLS[protocol_key].results / "FREEZE.json")
    if not freeze:
        return None
    return _common_runtime([f.get("runtime") for f in freeze.get("fits", {}).values()], [], "committed")


def _fit_records(run_dir: Path) -> dict:
    """Raw per-fit records: fit name -> parsed ``fits/<fit>/freeze.json`` or None when absent/unreadable."""
    fits = Path(run_dir) / "fits"
    if not fits.is_dir():
        return {}
    return {path.name: _read_json(path / "freeze.json") for path in sorted(fits.iterdir()) if path.is_dir()}


def load_fit_histories(run_dir) -> dict:
    """Per-fit training curve and selection result from ``run_dir/fits/*/freeze.json``.

    ``history`` is the list of ``{"epoch", "train_loss", "val_macro_f1"}`` rows the
    runner stores (epochs are 0-based, as recorded). A fit directory without a
    readable ``freeze.json`` (fit interrupted) gets ``None`` in every field.
    """
    result = {}
    for name, record in _fit_records(Path(run_dir)).items():
        record = record or {}
        history = record.get("history")
        result[name] = {"history": history if isinstance(history, list) else None,
                        "best_epoch": record.get("best_epoch"), "best_val_macro_f1": record.get("best_val_macro_f1"),
                        "runtime": record.get("runtime") if isinstance(record.get("runtime"), dict) else None}
    return result


# ---- code identity ---------------------------------------------------------------------------------------

def source_identity(repo_root=REPO_ROOT) -> dict:
    """Current ``src`` hashes exactly as ``geoml.experiment._source_identity`` computes them (without importing it)."""
    root = Path(repo_root) / "src"
    files = sorted(root.glob("**/*.py")) + sorted((root / "geosim" / "data").glob("*"))
    return {str(path.relative_to(root)): sha256_file(path) for path in files if path.is_file()}


def geo_pub_identity(repo_root=REPO_ROOT) -> dict:
    """Current ``research/geo_pub/*.py`` hashes exactly as ``research.geo_pub.run.code_identity`` computes them."""
    root = Path(repo_root)
    return {str(path.relative_to(root)): sha256_file(path)
            for path in sorted((root / "research" / "geo_pub").glob("*.py"))}


def _diff(reference: dict, other: dict) -> tuple:
    changed = sorted(k for k in reference.keys() & other.keys() if reference[k] != other[k])
    return changed, sorted(other.keys() - reference.keys()), sorted(reference.keys() - other.keys())


def _sources_block(committed, other) -> dict:
    total = len(committed) if isinstance(committed, dict) else None
    if not isinstance(committed, dict) or not isinstance(other, dict):
        return {"total": total, "changed": [], "missing": [], "added": [], "match": None}
    changed, added, missing = _diff(committed, other)
    return {"total": total, "changed": changed, "missing": missing, "added": added,
            "match": not (changed or added or missing)}


def _package_block(committed, other) -> dict:
    if not isinstance(committed, dict) or not isinstance(other, dict):
        return {"changed": [], "added": [], "removed": [], "match": None, "training_relevant_changed": [],
                "analysis_only": None}
    changed, added, removed = _diff(committed, other)
    relevant = sorted(set(changed + added + removed) & TRAINING_RELEVANT_GEO_PUB)
    match = not (changed or added or removed)
    return {"changed": changed, "added": added, "removed": removed, "match": match,
            "training_relevant_changed": relevant, "analysis_only": None if match else not relevant}


def _equal_or_none(a, b):
    return None if a is None or b is None else a == b


def _code_block(run_code, committed_code, current: dict) -> dict:
    run_code = run_code if isinstance(run_code, dict) else {}
    committed_code = committed_code if isinstance(committed_code, dict) else {}
    have_run = bool(run_code)
    return {
        "revision": {"run": run_code.get("revision"), "committed": committed_code.get("revision"),
                     "match": _equal_or_none(run_code.get("revision"), committed_code.get("revision"))},
        "training_sources": _sources_block(committed_code.get("src_sha256"),
                                           run_code.get("src_sha256") if have_run else None),
        "geo_pub_package": _package_block(committed_code.get("geo_pub_sha256"),
                                          run_code.get("geo_pub_sha256") if have_run else None),
        "protocol_text": {"match": _equal_or_none(run_code.get("protocol_sha256"), committed_code.get("protocol_sha256"))},
        "configuration_file": {"match": _equal_or_none(run_code.get("config_sha256"), committed_code.get("config_sha256"))},
        "current_checkout": {
            "training_sources": _sources_block(committed_code.get("src_sha256"), current["src_sha256"]),
            "geo_pub_package": _package_block(committed_code.get("geo_pub_sha256"), current["geo_pub_sha256"]),
            "protocol_text": {"match": _equal_or_none(current["protocol_sha256"], committed_code.get("protocol_sha256"))},
            "configuration_file": {"match": _equal_or_none(current["config_sha256"], committed_code.get("config_sha256"))}},
    }


# ---- the comparison --------------------------------------------------------------------------------------

def _fit_order(names, config: dict) -> list:
    arms = list((config or {}).get("arms", {}))

    def key(name):
        arm, _, seed = name.rpartition("-s")
        return (arms.index(arm) if arm in arms else len(arms), arm, int(seed) if seed.isdigit() else 0, name)
    return sorted(names, key=key)


def _fit_entry(name, run_fit, record, committed_fit, run_dir: Path, hash_checkpoints: bool, notes: list) -> dict:
    record = record or {}
    source = run_fit if isinstance(run_fit, dict) else record
    committed_fit = committed_fit if isinstance(committed_fit, dict) else {}
    arm, _, seed = name.rpartition("-s")
    history = record.get("history")
    entry = {"fit": name, "arm": arm, "seed": int(seed) if seed.isdigit() else None,
             "epochs": len(history) if isinstance(history, list) else None,
             "best_epoch": source.get("best_epoch"), "committed_best_epoch": committed_fit.get("best_epoch"),
             "best_val_macro_f1": source.get("best_val_macro_f1"),
             "committed_best_val_macro_f1": committed_fit.get("best_val_macro_f1"),
             "checkpoint_sha256": None, "committed_checkpoint_sha256": committed_fit.get("checkpoint_sha256"),
             "checkpoint_match": None, "train_outputs_match": None,
             "checkpoint_source": None, "files_absent": [],
             "thresholds_match": None, "frozen_fields_match": None, "frozen_fields_differing": [],
             "verdict": "MISSING"}
    completed = isinstance(run_fit, dict) or bool(record)
    consistent = True
    hashes, absent = {}, []
    for field, filename in (("checkpoint_sha256", "model.pt"), ("train_outputs_sha256", "train_outputs.npz")):
        recorded = source.get(field) if completed else None
        actual = _sha_or_none(run_dir / "fits" / name / filename) if hash_checkpoints and completed else None
        if recorded and actual and recorded != actual:
            consistent = False
            notes.append(f"{name}: {filename} no longer matches the hash recorded by the run")
        if completed and hash_checkpoints and actual is None:
            absent.append(filename)
            notes.append(f"{name}: {filename} is absent; only the hash recorded by the run can be shown, "
                         "so the fit cannot count as SAME")
        hashes[field] = actual or recorded
    entry["files_absent"] = absent
    if completed and hashes["checkpoint_sha256"] is not None:
        # "file": every file was hashed; "record": the hashes come from the run's own record only
        entry["checkpoint_source"] = "file" if hash_checkpoints and not absent else "record"
    entry["checkpoint_sha256"] = hashes["checkpoint_sha256"]
    entry["checkpoint_match"] = _equal_or_none(hashes["checkpoint_sha256"], committed_fit.get("checkpoint_sha256"))
    entry["train_outputs_match"] = _equal_or_none(hashes["train_outputs_sha256"], committed_fit.get("train_outputs_sha256"))
    if completed and committed_fit:
        # Values are compared for equality only and never copied into the report (thresholds are held-out-relevant).
        differing = [field for field in FROZEN_FIELDS if field in committed_fit
                     and source.get(field) != committed_fit[field]]
        entry["frozen_fields_differing"] = differing
        entry["frozen_fields_match"] = not differing
        if differing:
            notes.append(f"{name}: frozen {', '.join(differing)} differ from the committed record "
                         "(values not shown)")
        if "thresholds" in committed_fit:
            entry["thresholds_match"] = source.get("thresholds") == committed_fit["thresholds"]
        missing_fields = [field for field in FROZEN_FIELDS if field not in committed_fit]
        if missing_fields:
            notes.append(f"{name}: the committed record has no {', '.join(missing_fields)}; not compared")
    if not completed or not committed_fit or hashes["checkpoint_sha256"] is None:
        entry["verdict"] = "MISSING"
    elif not (consistent and entry["checkpoint_match"] is not False and entry["train_outputs_match"] is not False
              and entry["frozen_fields_match"] is not False
              and entry["best_epoch"] == entry["committed_best_epoch"]
              and entry["best_val_macro_f1"] == entry["committed_best_val_macro_f1"]):
        entry["verdict"] = "DIFFERENT"            # a difference is a finding even when a file is absent
    elif absent or not (entry["checkpoint_match"] and entry["train_outputs_match"]):
        entry["verdict"] = "MISSING"              # nothing differs, but sameness could not be verified
    else:
        entry["verdict"] = "SAME"
    return entry


def _scores_block(run_dir: Path, committed_dir: Path, notes: list) -> dict:
    committed = sorted(p.name for p in (committed_dir / "scores").glob("*.npz"))
    run_scores = run_dir / "scores"
    identical, differing, missing = 0, [], []
    value_differences = {}
    for name in committed:
        actual = _sha_or_none(run_scores / name)
        if actual is None:
            missing.append(name)
        elif actual == sha256_file(committed_dir / "scores" / name):
            identical += 1
        else:
            differing.append(name)
            value_differences[name] = score_value_difference(run_scores / name, committed_dir / "scores" / name)
    extra = sorted(p.name for p in run_scores.glob("*.npz") if p.name not in committed) if run_scores.is_dir() else []
    if extra:
        notes.append(f"score tables without a committed counterpart: {', '.join(extra)}")
    return {"total": len(committed), "identical": identical, "differing": differing, "missing": missing,
            "value_differences": value_differences}


def score_value_difference(run_file: Path, committed_file: Path):
    """Describe how two score tables whose bytes differ differ in value, without copying any value.

    Returns ``None`` when either file cannot be read as an ``.npz`` archive. Otherwise returns the
    names of arrays whose structure (presence, dtype, shape) or non-float content differs, the
    number of differing floating-point entries (NaN equal to NaN), the largest absolute and
    relative difference among them and, for ``*__scores`` arrays, the scorer columns involved
    (names from the table's ``scorers`` array). Only difference magnitudes enter the report: a
    rounding-level difference (for example in the last bit of a BLAS product) is distinguishable
    from a real change without exposing held-out scores.
    """
    import numpy as np  # local import: the rest of this module needs no numpy

    try:
        with np.load(run_file, allow_pickle=False) as a, np.load(committed_file, allow_pickle=False) as b:
            run_arrays = {key: a[key] for key in a.files}
            committed_arrays = {key: b[key] for key in b.files}
    except Exception:  # noqa: BLE001 - any unreadable archive is reported as not comparable
        return None
    scorers = [str(x) for x in committed_arrays.get("scorers", [])]
    structural, entries, max_abs, max_rel, columns = [], 0, 0.0, 0.0, set()
    for key in sorted(set(run_arrays) | set(committed_arrays)):
        x, y = run_arrays.get(key), committed_arrays.get(key)
        if x is None or y is None or x.dtype != y.dtype or x.shape != y.shape:
            structural.append(key)
            continue
        if x.dtype.kind != "f":
            if not np.array_equal(x, y):
                structural.append(key)
            continue
        unequal = ~((x == y) | (np.isnan(x) & np.isnan(y)))
        if not unequal.any():
            continue
        if (np.isnan(x) != np.isnan(y)).any():
            structural.append(key)
            continue
        entries += int(unequal.sum())
        delta = np.abs(x[unequal] - y[unequal])
        max_abs = max(max_abs, float(delta.max()))
        max_rel = max(max_rel, float((delta / np.maximum(np.abs(y[unequal]), np.finfo(float).tiny)).max()))
        if key.endswith("__scores") and x.ndim == 2 and len(scorers) == x.shape[1]:
            columns.update(scorers[i] for i in np.nonzero(unequal.any(axis=0))[0])
    return {"arrays_with_other_differences": structural, "float_entries_differing": entries,
            "max_abs_difference": max_abs, "max_rel_difference": max_rel,
            "scorer_columns": [s for s in scorers if s in columns]}


def rounding_only(scores: dict, tolerance: float = 1e-12) -> bool:
    """True when every differing score table differs only by float entries within ``tolerance`` (relative)."""
    diffs = [scores.get("value_differences", {}).get(name) for name in scores["differing"]]
    return bool(diffs) and not scores["missing"] and all(
        d is not None and not d["arrays_with_other_differences"] and d["max_rel_difference"] <= tolerance
        for d in diffs)


def _analysis_block(analysis_dir, committed_dir: Path, arms: list):
    """Seed-mean headline values of the run's own analysis next to the committed summary (null when absent)."""
    if analysis_dir is None or analysis_dir is False:
        return None
    run_summary = _read_json(Path(analysis_dir) / "summary.json")
    committed_summary = _read_json(committed_dir / "summary.json")
    if not run_summary or not committed_summary:
        return None
    def value(summary, arm, name):
        try:
            return summary["seed_mean"][arm]["test_id"][name]["mean"]
        except (KeyError, TypeError):
            return None

    rows = []
    for arm in arms:
        for name in HEADLINE:
            run_value, committed_value = value(run_summary, arm, name), value(committed_summary, arm, name)
            if run_value is None:                  # arm absent from this run (e.g. a smoke configuration)
                continue
            rows.append({"arm": arm, "condition": "test_id", "quantity": name, "run": run_value,
                         "committed": committed_value, "match": _equal_or_none(run_value, committed_value)})
    return {"summary": str(Path(analysis_dir) / "summary.json"), "headline": rows}


def compare_run(run_dir, protocol_key: str, repo_root=REPO_ROOT, hash_checkpoints: bool = True, *,
                current_threads=None, analysis_dir=None) -> dict:
    """Compare ``run_dir`` with the committed record of ``protocol_key`` (``geo-pub-1`` / ``geo-pub-2``).

    The run's own records (its ``FREEZE.json`` or, before the freeze, the per-fit
    ``freeze.json`` files) are compared with the committed ``FREEZE.json``; with
    ``hash_checkpoints`` the checkpoint and training-output files themselves are
    hashed as well; a completed fit whose ``model.pt`` or ``train_outputs.npz``
    is absent is then ``MISSING``. ``analysis_dir`` defaults to
    ``run_dir/analysis`` when that directory exists; ``analysis_dir=False``
    skips the run's analysis summary entirely (``analysis`` is then null), so no
    held-out headline value is read. Returns a JSON-serialisable dict; nothing
    is written.
    """
    protocol = PROTOCOLS[protocol_key]
    repo_root, run_dir = Path(repo_root), Path(run_dir)
    committed_dir = repo_root / protocol.results
    notes = []
    committed = _read_json(committed_dir / "FREEZE.json")
    if committed is None:
        notes.append(f"committed record {committed_dir / 'FREEZE.json'} is missing or unreadable")
    committed = committed or {}
    run_freeze = _read_json(run_dir / "FREEZE.json")
    if not run_dir.is_dir():
        notes.append("run directory does not exist")
    elif run_freeze is None:
        notes.append("run directory has no FREEZE.json (the freeze stage has not completed)")
    if run_freeze is not None and (run_freeze.get("config") or {}).get("protocol") != protocol.name:
        notes.append(f"the run's FREEZE.json names protocol {(run_freeze.get('config') or {}).get('protocol')!r}, "
                     f"not {protocol.name}")
    records = _fit_records(run_dir)
    config = committed.get("config") or _read_json(repo_root / protocol.config) or {}

    run_env = (_common_runtime([f.get("runtime") for f in run_freeze.get("fits", {}).values()], notes, "run")
               if run_freeze else _common_runtime([(r or {}).get("runtime") for r in records.values()], notes, "run"))
    committed_env = _common_runtime([f.get("runtime") for f in committed.get("fits", {}).values()], notes, "committed")
    differences = environment_differences(run_env, committed_env)
    environment = {"run": run_env, "committed": committed_env, "current": current_environment(current_threads),
                   "run_matches_committed": None if run_env is None or committed_env is None else not differences}
    if differences:
        notes.append("the run was trained in a different environment (" + ", ".join(differences)
                     + "); bit-identical checkpoints are not expected (paper section 9.7)")

    committed_fits = committed.get("fits") or {}
    run_fits = (run_freeze or {}).get("fits") or {}
    names = _fit_order(committed_fits or [f"{arm}-s{seed}" for arm in config.get("arms", {})
                                          for seed in config.get("training_seeds", [])], config)
    fits = [_fit_entry(name, run_fits.get(name), records.get(name), committed_fits.get(name), run_dir,
                       hash_checkpoints, notes) for name in names]
    extra = sorted((set(records) | set(run_fits)) - set(names))
    if extra:
        notes.append(f"fits without a committed counterpart: {', '.join(extra)}")

    manifest = _sha_or_none(run_dir / "data" / "manifest.json")
    committed_manifest = committed.get("data_manifest_sha256") or _sha_or_none(committed_dir / "data_manifest.json")
    if run_freeze and manifest and run_freeze.get("data_manifest_sha256") not in (None, manifest):
        notes.append("data/manifest.json changed after the run's freeze")

    current = {"src_sha256": source_identity(repo_root), "geo_pub_sha256": geo_pub_identity(repo_root),
               "protocol_sha256": _sha_or_none(repo_root / protocol.protocol_text),
               "config_sha256": _sha_or_none(repo_root / protocol.config)}
    code = _code_block((run_freeze or {}).get("code"), committed.get("code"), current)
    if code["revision"]["match"] is False:
        notes.append("the run records a different git revision than the committed freeze; this is expected for a "
                     "rerun and is not itself a difference in training code (see training sources)")

    scores = _scores_block(run_dir, committed_dir, notes)
    if not (run_dir / "test_started").exists():
        notes.append("the test stage has not started in this run directory")
    fits_same = sum(f["verdict"] == "SAME" for f in fits)
    bit_identical = (bool(fits) and fits_same == len(fits) and scores["total"] > 0
                     and scores["identical"] == scores["total"] and manifest == committed_manifest)
    arms = list(config.get("arms", {}))
    if analysis_dir is None and (run_dir / "analysis").is_dir():   # False: skip the analysis block
        analysis_dir = run_dir / "analysis"
    return {
        "protocol": protocol.name, "run_dir": str(run_dir), "committed_dir": str(committed_dir),
        "environment": environment, "fits": fits,
        "data_manifest": {"match": _equal_or_none(manifest, committed_manifest), "run_sha256": manifest,
                          "committed_sha256": committed_manifest},
        "configuration": {"match": _equal_or_none(run_freeze.get("config") if run_freeze else None,
                                                  committed.get("config")),
                          "file": protocol.config},
        "code": code, "scores": scores, "analysis": _analysis_block(analysis_dir, committed_dir, arms),
        "result": {"fits_same": fits_same, "fits_total": len(fits), "bit_identical": bit_identical, "notes": notes},
    }


# ---- rendering (pure text) -------------------------------------------------------------------------------

GREEN, YELLOW, RED, BOLD, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[1m", "\033[0m"


def _short(value, ellipsis="..."):
    return f"{value[:8]}{ellipsis}" if value else "-"


def _pair(a, b, fmt="{}"):
    show = lambda v: "-" if v is None else fmt.format(v)
    if a is not None and b is not None and a != b and show(a) == show(b):
        show = lambda v: repr(v)                     # equal when rounded, different in the bits: show the bits
    return f"{show(a)} {'=' if a == b and a is not None else '!='} {show(b)}"


def _state(match) -> str:
    return {True: "SAME", False: "DIFFERENT", None: "MISSING"}[match]


def _package_detail(block: dict) -> str:
    parts = []
    if block["changed"]:
        parts.append("edited after the freeze: " + ", ".join(Path(p).name for p in block["changed"]))
    if block["added"]:
        parts.append("added later: " + ", ".join(Path(p).name for p in block["added"]))
    if block["removed"]:
        parts.append("removed: " + ", ".join(Path(p).name for p in block["removed"]))
    kind = "analysis only" if block["analysis_only"] else "TRAINING-RELEVANT: " + ", ".join(
        Path(p).name for p in block["training_relevant_changed"])
    return f"({kind}; " + "; ".join(parts) + ")"


def component_lines(report: dict) -> list:
    """(label, state, detail) rows for the data / configuration / code / score comparison."""
    code, scores = report["code"], report["scores"]
    package = code["geo_pub_package"]
    sources = code["training_sources"]
    rows = [("data manifest", _state(report["data_manifest"]["match"]), ""),
            (f"configuration ({report['configuration']['file']})", _state(report["configuration"]["match"]), ""),
            (f"training sources (src/, {sources['total']} files)", _state(sources["match"]),
             "" if sources["match"] in (True, None) else f"(changed {len(sources['changed'])}, missing "
             f"{len(sources['missing'])}, added {len(sources['added'])})"),
            ("research/geo_pub package", _state(package["match"]),
             "" if package["match"] in (True, None) else _package_detail(package)),
            ("protocol text (PROTOCOL.md)", _state(code["protocol_text"]["match"]), "")]
    if scores["total"]:
        state = "SAME" if scores["identical"] == scores["total"] else (
            "MISSING" if len(scores["missing"]) == scores["total"] else "DIFFERENT")
        detail = "" if state == "SAME" else (f"({scores['identical']} identical, {len(scores['differing'])} differ, "
                                             f"{len(scores['missing'])} missing)")
        if state == "DIFFERENT" and rounding_only(scores):
            diffs = [scores["value_differences"][name] for name in scores["differing"]]
            cols = sorted({c for d in diffs for c in d["scorer_columns"]})
            detail += (f"; the differing tables differ only by floating-point rounding: "
                       f"{sum(d['float_entries_differing'] for d in diffs)} entries, "
                       f"max |diff| {max(d['max_abs_difference'] for d in diffs):.1e}"
                       + (f", scorer columns {', '.join(cols)}" if cols else ""))
        rows.append((f"test score tables ({scores['total']})", state, detail))
    return rows


def current_checkout_lines(report: dict) -> list:
    current = report["code"]["current_checkout"]
    package = current["geo_pub_package"]
    return [("training sources (src/)", _state(current["training_sources"]["match"]), ""),
            ("configuration file", _state(current["configuration_file"]["match"]), ""),
            ("research/geo_pub package", _state(package["match"]),
             "" if package["match"] in (True, None) else _package_detail(package)),
            ("protocol text (PROTOCOL.md)", _state(current["protocol_text"]["match"]), "")]


def result_line(report: dict) -> str:
    result = report["result"]
    same, total = result["fits_same"], result["fits_total"]
    if total and same == total:
        line = f"RESULT: {same}/{total} fits reproduced bit for bit."
        if not result["bit_identical"]:
            if report["data_manifest"]["match"] is not False and rounding_only(report["scores"]):
                line += (" Some test score tables differ only by floating-point rounding (see above); "
                         "they are not bit-identical.")
            else:
                line += " Data manifest or test score tables are not all identical (see above)."
        return line
    missing = sum(f["verdict"] == "MISSING" for f in report["fits"])
    different = sum(f["verdict"] == "DIFFERENT" for f in report["fits"])
    return (f"RESULT: {same}/{total} fits reproduced bit for bit; {different} DIFFERENT, {missing} MISSING. "
            "The run does not reproduce the committed record bit for bit.")


def format_terminal(report: dict, color: bool = False, ellipsis: str = "...") -> str:
    paint = (lambda text, code: f"{code}{text}{RESET}") if color else (lambda text, code: text)
    tone = {"SAME": GREEN, "DIFFERENT": YELLOW, "MISSING": RED}
    lines = [f"{'fit':<11}{'best epoch':<13}{'val macro-F1':<17}{'checkpoint sha256':<26}{'train outputs':<15}verdict"]
    for f in report["fits"]:
        outputs = {True: "same", False: "differs", None: "-"}[f["train_outputs_match"]]
        lines.append(f"{f['fit']:<11}{_pair(f['best_epoch'], f['committed_best_epoch']):<13}"
                     f"{_pair(f['best_val_macro_f1'], f['committed_best_val_macro_f1'], '{:.3f}'):<17}"
                     f"{_short(f['checkpoint_sha256'], ellipsis) + ' ' + ('=' if f['checkpoint_match'] else '!=') + ' ' + _short(f['committed_checkpoint_sha256'], ellipsis):<26}"
                     f"{outputs:<15}{paint(f['verdict'], tone[f['verdict']])}")
    lines.append("")
    width = 40
    for label, state, detail in component_lines(report):
        lines.append(f"{(label + ' ').ljust(width, '.')} {paint(state, tone[state])} {detail}".rstrip())
    lines.append("")
    lines.append("current checkout vs committed record (what a new run would record):")
    for label, state, detail in current_checkout_lines(report):
        lines.append(f"  {(label + ' ').ljust(width - 2, '.')} {paint(state, tone[state])} {detail}".rstrip())
    analysis = report.get("analysis")
    if analysis and analysis["headline"]:
        lines += ["", "seed-mean test results, in-distribution (this run = committed):"]
        for row in analysis["headline"]:
            lines.append(f"  {row['arm']:<8}{row['quantity']:<30}{_pair(row['run'], row['committed'], '{:.4f}')}")
    lines.append("")
    final = result_line(report)
    lines.append(paint(final, BOLD + (GREEN if report["result"]["bit_identical"] else YELLOW)))
    return "\n".join(lines)


def format_markdown(report: dict) -> str:
    env = report["environment"]
    out = [f"# {report['protocol']} reproduction report", "",
           f"Run directory: `{report['run_dir']}`  ", f"Committed record: `{report['committed_dir']}`", "",
           f"**{result_line(report)}**", "", "## Environment", "",
           "| | python | numpy | torch | torch threads |", "|---|---|---|---|---|"]
    for label in ("run", "committed", "current"):
        value = env[label] or {}
        out.append(f"| {label} | " + " | ".join(str(value.get(k, "-")) for k in RUNTIME_KEYS) + " |")
    out += ["", f"Run environment matches the committed one: {env['run_matches_committed']}. Checkpoints are expected to "
            "be bit-identical only in the same software environment and thread count (paper section 9.7).", "",
            "## Fits (this run vs committed)", "",
            "| fit | epochs | best epoch | val macro-F1 | checkpoint sha256 | train outputs | verdict |",
            "|---|---|---|---|---|---|---|"]
    for f in report["fits"]:
        outputs = {True: "same", False: "differs", None: "-"}[f["train_outputs_match"]]
        out.append(f"| {f['fit']} | {f['epochs'] if f['epochs'] is not None else '-'} | "
                   f"{_pair(f['best_epoch'], f['committed_best_epoch'])} | "
                   f"{_pair(f['best_val_macro_f1'], f['committed_best_val_macro_f1'], '{:.3f}')} | "
                   f"`{_short(f['checkpoint_sha256'])}` {'=' if f['checkpoint_match'] else '!='} "
                   f"`{_short(f['committed_checkpoint_sha256'])}` | {outputs} | **{f['verdict']}** |")
    out += ["", "Epoch numbers are 0-based, as recorded by the runner.", "", "## Data, configuration, code and scores", "",
            "| component | state | detail |", "|---|---|---|"]
    out += [f"| {label} | {state} | {detail} |" for label, state, detail in component_lines(report)]
    out += ["", "Current checkout compared with the committed code identity:", "", "| component | state | detail |",
            "|---|---|---|"]
    out += [f"| {label} | {state} | {detail} |" for label, state, detail in current_checkout_lines(report)]
    revision = report["code"]["revision"]
    out += ["", f"Recorded git revision: run `{revision['run']}`, committed `{revision['committed']}`.",
            "'analysis only' means that none of the research/geo_pub files that generate data, fit models or "
            "write score tables (run.py, data.py, scores.py, __init__.py) differs."]
    analysis = report.get("analysis")
    if analysis and analysis["headline"]:
        out += ["", "## Seed-mean test results, in-distribution (this run vs committed)", "",
                "| arm | quantity | this run | committed |", "|---|---|---|---|"]
        out += [f"| {r['arm']} | {r['quantity']} | {r['run']} | {r['committed']} |" for r in analysis["headline"]]
    if report["scores"]["differing"] or report["scores"]["missing"]:
        out += ["", "Score tables that differ: " + (", ".join(report["scores"]["differing"]) or "none") + ".  ",
                "Score tables missing: " + (", ".join(report["scores"]["missing"]) or "none") + "."]
        for name in report["scores"]["differing"]:
            d = report["scores"].get("value_differences", {}).get(name)
            if d is None:
                out.append(f"- {name}: not readable as a score table; values not compared.")
            else:
                out.append(f"- {name}: {d['float_entries_differing']} float entries differ, max |diff| "
                           f"{d['max_abs_difference']:.2e} (relative {d['max_rel_difference']:.2e})"
                           + (f", scorer columns {', '.join(d['scorer_columns'])}" if d["scorer_columns"] else "")
                           + (f"; other differences in {', '.join(d['arrays_with_other_differences'])}"
                              if d["arrays_with_other_differences"] else "") + ".")
    if report["result"]["notes"]:
        out += ["", "## Notes", ""] + [f"- {note}" for note in report["result"]["notes"]]
    out += ["", "Simulation only; a reproduced checkpoint is evidence of computational reproducibility, not of "
            "recognition quality.", ""]
    return "\n".join(out)
