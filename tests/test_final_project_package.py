"""Tests for the EE581 course package ``final_project/`` and the ``Masaustu/`` launcher folder.

Rule 1: every file taken from the repository is a byte copy (sha256-equal) listed in PACKAGE_MAP.md and hashed in MANIFEST.sha256; the package adds nothing to the hash-bound trees src/ and research/geo_pub/.
Rule 2: generated files (frozen split lists, checkpoints/MANIFEST.json, demo expectations) must be re-derivable from the frozen records and configs; this module re-derives them independently instead of trusting the package scripts.
Rule 3: paths stay ASCII-safe, implicit-code file names appear only inside the byte-copied source trees (src/, research/, dashboard/), package scripts never import torch, CONTRIBUTIONS.md stays a template and the Masaustu launchers keep their line endings and executable bits.
Rule 4 (dashboard page and concept simulator, extras): the records-only run directories under demo/pano_runs/ equal the committed FREEZE.json records and hold no weights, training outputs, scores or data; every external copy pinned in build_package.py has its sha256 on disk; the simulator HTML is offline; demo/pano_app.py renders headless with the bundled defaults and falls back to the committed record; the launchers name existing files and agree on the streamlit pin.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
import importlib.util
import stat
import subprocess
import sys
from pathlib import Path

import pytest

try:
    import numpy as np
except ImportError:  # the only tolerated absence; see test_demo_full_run_matches_expected_output
    np = None

REPO = Path(__file__).resolve().parents[1]
PACKAGE = REPO / "final_project"
MASAUSTU = REPO / "Masaustu"
SPLIT_DIR = PACKAGE / "splits" / "frozen_split_files"
RESULTS = REPO / "docs" / "results"

SAFE_PATH = re.compile(r"[A-Za-z0-9._@+=,-]+(/[A-Za-z0-9._@+=,-]+)*\Z")
FORBIDDEN_NAMES = {"__init__.py", "conftest.py", "setup.py", "pytest.ini", "tox.ini", "setup.cfg",
                   "pyproject.toml", "sitecustomize.py", "usercustomize.py"}
IMPLICIT_CODE_ALLOWED_PREFIXES = ("src/", "research/", "dashboard/")
IGNORED_DIR_NAMES = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
UNKNOWN_GROUP_FLOOR = 900_000
NO_TORCH_SCRIPTS = ("final_project/demo/run_demo.py", "final_project/build_package.py",
                    "final_project/splits/export_splits.py", "final_project/data/download_and_prepare.py",
                    "final_project/demo/pano_app.py", "Masaustu/make_desktop_bundle.py")

PACKAGE_FIXED_FILES = [
    "README.md", "CONTRIBUTIONS.md", "FAILURES_AND_LIMITATIONS.md", "environment.yml", "MANIFEST.sha256",
    "PACKAGE_MAP.md", "build_package.py", "BUILD_INFO.json",
    "paper/paper.pdf", "paper/paper.docx", "paper/full_manuscript.pdf", "paper/full_manuscript.docx",
    "paper/source/README_SOURCE.md", "paper/source/tables/geo_pub_1_tables.md",
    "paper/source/tables/geo_pub_2_tables.md",
    "data/DATA_CARD.md", "data/download_and_prepare.py", "data/data_manifest_geo_pub_1.json",
    "data/data_manifest_geo_pub_2.json",
    "splits/export_splits.py", "splits/README.md", "splits/frozen_split_files/SPLITS.json",
    "configs/geo_pub.json", "configs/geo_pub2.json", "configs/cpu_delivery.json",
    "checkpoints/MANIFEST.json", "checkpoints/README.md",
    "demo/run_demo.py", "demo/input_manifest.json", "demo/expected_output.txt", "demo/expected_output.sha256",
    "demo/expected_figures.sha256", "demo/fallback/README.md",
    # dashboard page and concept simulator (extras, not W14 items)
    "demo/pano_app.py", "demo/requirements_pano.txt", "demo/pano_runs/README.md",
    "demo/pano_runs/geo-pub-1/FREEZE.json", "demo/pano_runs/geo-pub-2/FREEZE.json",
    "demo/simulator/README.md", "demo/simulator/geo_openset_simulator.html",
    "docs/results/README.md", "docs/results/geo_pub_1/FREEZE.json", "docs/results/geo_pub_2/FREEZE.json",
    "dashboard/geodash/__init__.py", "dashboard/geodash/paths.py", "dashboard/geodash/geo_pub_runs.py",
    "dashboard/ui/__init__.py", "dashboard/ui/geo_pub.py",
]
PAPER_SOURCE_COPIES = [
    "geo_cnn_ieee.src.md", "geo_cnn_ieee.md", "geo_cnn_paper.src.md", "geo_cnn_paper.md",
    "geo_cnn_references.bib", "ieee.csl", "geo_cnn_ieee_docx.lua", "geo_cnn_ieee_reference.py",
    "geo_cnn_ieee_tables.py", "keep_captions.lua", "geo_cnn_preamble.tex", "preamble.tex",
    "assemble_geo_cnn.py", "check_geo_cnn_short.py", "build_geo_cnn.sh", "build_geo_cnn_ieee.sh",
]
MASAUSTU_BAT = ["KUR.bat", "DEMO_CALISTIR.bat", "SEKILLER.bat", "PANO.bat", "SIMULATOR.bat"]
MASAUSTU_SH = ["kur.sh", "demo_calistir.sh", "sekiller.sh", "pano.sh", "simulator.sh"]
MASAUSTU_OTHER = ["README.md", "KULLANIM.md", "make_desktop_bundle.py"]

# repository tree -> package tree (git-tracked files only); each file must be a byte copy.
TREE_COPIES = {
    "src": "src",
    "research/geo_pub": "research/geo_pub",
    "research/geo_pub_repro": "research/geo_pub_repro",
    "docs/results/geo_pub_1": "results/raw_seed_outputs/geo_pub_1",
    "docs/results/geo_pub_2": "results/raw_seed_outputs/geo_pub_2",
    "docs/results/cpu_delivery_2026-11-04": "results/raw_seed_outputs/cpu_delivery_2026-11-04",
    "docs/figures/geo_pub_1": "figures/geo_pub_1",
    "docs/figures/geo_pub_2": "figures/geo_pub_2",
    "docs/figures/cpu_delivery": "figures/cpu_delivery",
    "docs/figures/fiot_cnn": "figures/fiot_cnn",
}
# trees in which the package may hold nothing beyond the git-tracked repository files
TREE_COPIES_NO_EXTRAS = ("src", "research/geo_pub", "research/geo_pub_repro")
FILE_COPIES = {
    "research/__init__.py": "research/__init__.py",
    "configs/geo_pub.json": "configs/geo_pub.json",
    "configs/geo_pub2.json": "configs/geo_pub2.json",
    "configs/cpu_delivery.json": "configs/cpu_delivery.json",
    "docs/results/geo_pub_1/data_manifest.json": "data/data_manifest_geo_pub_1.json",
    "docs/results/geo_pub_2/data_manifest.json": "data/data_manifest_geo_pub_2.json",
    "docs/results/geo_pub_1/tables.md": "paper/source/tables/geo_pub_1_tables.md",
    "docs/results/geo_pub_2/tables.md": "paper/source/tables/geo_pub_2_tables.md",
    "docs/results/cpu_delivery_2026-11-04.json": "results/raw_seed_outputs/cpu_delivery_2026-11-04.json",
    "docs/results/fiot_cnn2_2026-12-08.json": "results/raw_seed_outputs/fiot_cnn2_2026-12-08.json",
    "docs/results/fiot_cnn2_2026-12-08.freeze.json": "results/raw_seed_outputs/fiot_cnn2_2026-12-08.freeze.json",
    "docs/results/fiot_cnn_2026-11-24.json": "results/raw_seed_outputs/fiot_cnn_2026-11-24.json",
    "docs/results/reproduction_2026-12-08.json": "results/raw_seed_outputs/reproduction_2026-12-08.json",
    "paper/geo_cnn_ieee.docx": "paper/paper.docx",
    "paper/geo_cnn_paper.pdf": "paper/full_manuscript.pdf",
    "paper/geo_cnn_paper.docx": "paper/full_manuscript.docx",
    **{f"paper/{name}": f"paper/source/{name}" for name in PAPER_SOURCE_COPIES},
    # exactly these five dashboard files carry the "GEO-PUB training" page; nothing else from dashboard/
    "dashboard/geodash/__init__.py": "dashboard/geodash/__init__.py",
    "dashboard/geodash/paths.py": "dashboard/geodash/paths.py",
    "dashboard/geodash/geo_pub_runs.py": "dashboard/geodash/geo_pub_runs.py",
    "dashboard/ui/__init__.py": "dashboard/ui/__init__.py",
    "dashboard/ui/geo_pub.py": "dashboard/ui/geo_pub.py",
    # research/geo_pub_repro/compare.py resolves the committed record at <root>/docs/results/geo_pub_<n>/FREEZE.json
    "docs/results/geo_pub_1/FREEZE.json": "docs/results/geo_pub_1/FREEZE.json",
    "docs/results/geo_pub_2/FREEZE.json": "docs/results/geo_pub_2/FREEZE.json",
}

# Records-only training run directories shown by demo/pano_app.py: protocol key -> (package run dir, fit count).
PANO_RUNS = {"geo_pub_1": ("demo/pano_runs/geo-pub-1", 18), "geo_pub_2": ("demo/pano_runs/geo-pub-2", 6)}
# Nothing but JSON records may live under demo/pano_runs (no weights, training outputs, scores or data).
PANO_RUNS_FORBIDDEN_NAMES = {"model.pt", "train_outputs.npz", "scores", "data"}
SIMULATOR_HTML = "demo/simulator/geo_openset_simulator.html"
SIMULATOR_SHA256 = "38bfa509653d4cc8eb2c58980cefcee5ff08cec7103135194d002e11eae41bac"
SIMULATOR_TAB_COUNT = 6
STREAMLIT_PIN = re.compile(r"^streamlit==\d+(\.\d+)+$")

# Split rule inputs that are not in configs/geo_pub*.json (src/geosim/dataset.py SPLITS first seeds).
A1_FIRST_SEED = {"train_nl": 100_000, "val_nl": 200_000, "test_id_nl": 300_000, "test_ibo": 310_000,
                 "test_bw72": 320_000, "test_amp_lin": 330_000, "test_amp_saleh": 340_000}
PROTOCOLS = {"geo_pub_1": "configs/geo_pub.json", "geo_pub_2": "configs/geo_pub2.json"}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    with open(path, "rb") as handle:
        return json.loads(handle.read().decode("utf-8"))


def git(*args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    assert proc.returncode == 0, f"git {' '.join(args)} failed: {proc.stderr.strip()}"
    return proc.stdout


def git_tracked(prefix: str) -> list[str]:
    files = sorted(p for p in git("ls-files", "-z", "--", prefix).split("\0") if p)
    assert files, f"no git-tracked file below {prefix!r}"
    return files


def git_ignored(repo_relative: list[str]) -> set[str]:
    """Subset of repository-relative paths ignored by any .gitignore (tracked or not)."""
    if not repo_relative:
        return set()
    proc = subprocess.run(["git", "check-ignore", "-z", "--stdin", "--no-index"], cwd=REPO,
                          input="\0".join(repo_relative), capture_output=True, text=True)
    assert proc.returncode in (0, 1), f"git check-ignore failed: {proc.stderr.strip()}"
    return {p for p in proc.stdout.split("\0") if p}


def walk_files(root: Path) -> list[str]:
    """Files below ``root`` (root-relative, forward slashes, sorted) minus byte-code caches and ignored paths."""
    assert root.is_dir(), f"missing directory {root}"
    rels: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIR_NAMES)
        for name in filenames:
            if Path(name).suffix in IGNORED_SUFFIXES:
                continue
            rels.append((Path(dirpath) / name).relative_to(root).as_posix())
    prefix = root.relative_to(REPO).as_posix()
    ignored = git_ignored([f"{prefix}/{rel}" for rel in rels])
    return sorted(rel for rel in rels if f"{prefix}/{rel}" not in ignored)


def run(args: list[str], cwd: Path, timeout: int = 300) -> subprocess.CompletedProcess:
    env = dict(os.environ, OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)


def parse_package_map(text: str) -> list[tuple[str, str]]:
    """(package path, raw second column) for every table row of PACKAGE_MAP.md."""
    rows = []
    for line in text.splitlines():
        match = re.match(r"^\| `([^`]+)` \| (.+?) \|$", line)
        if match:
            rows.append((match.group(1), match.group(2)))
    return rows


def known_groups(cfg: dict, role: str) -> list[int]:
    spec = cfg["known"][role]
    first = A1_FIRST_SEED[spec["split"]] + spec["offset"]
    return list(range(first, first + spec["n"]))


def unknown_groups(cfg: dict, cond: str) -> list[int]:
    spec = cfg["unknown"][cond]
    return list(range(spec["first_seed"], spec["first_seed"] + spec["n"]))


def derive_splits(cfg: dict) -> dict:
    """Independent implementation of the frozen split rule (research/geo_pub/run.py development_parts)."""
    train = known_groups(cfg, "train")
    val = known_groups(cfg, "val")
    perm = np.random.default_rng(cfg["split_seed"]).permutation(np.array(sorted(val), dtype=np.int64))
    count = int(math.ceil(len(val) * cfg["calibration_fraction"]))
    arms = {arm: train[:spec["train_groups"]] for arm, spec in cfg["arms"].items()}
    conds = [role[len("test_"):] for role in cfg["known"] if role.startswith("test_")]
    return {
        "train": train,
        "arms": arms,
        "calibration": sorted(int(g) for g in perm[:count]),
        "selection": sorted(int(g) for g in perm[count:]),
        "test_known": {cond: known_groups(cfg, f"test_{cond}") for cond in conds},
        "test_unknown": {cond: unknown_groups(cfg, f"test_{cond}") for cond in conds},
    }


def read_split_csv(name: str) -> list[dict]:
    path = SPLIT_DIR / name
    assert path.is_file(), f"missing split file {path}"
    with open(path, newline="", encoding="ascii") as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == ["group_id", "role", "arms"], f"{name}: columns {reader.fieldnames}"
        rows = list(reader)
    ids = [int(r["group_id"]) for r in rows]
    assert ids == sorted(ids) and len(set(ids)) == len(ids), f"{name}: group ids not strictly ascending"
    return rows


# ---------------------------------------------------------------------------
# layout, hygiene
# ---------------------------------------------------------------------------
def test_fixed_package_files_exist():
    missing = [rel for rel in PACKAGE_FIXED_FILES if not (PACKAGE / rel).is_file()]
    missing += [f"paper/source/{n}" for n in PAPER_SOURCE_COPIES if not (PACKAGE / "paper/source" / n).is_file()]
    missing += [f"Masaustu/{n}" for n in MASAUSTU_BAT + MASAUSTU_SH + MASAUSTU_OTHER
                if not (MASAUSTU / n).is_file()]
    assert not missing, "missing fixed-name files: " + ", ".join(missing)


def test_hash_bound_trees_contain_no_untracked_files():
    out = git("ls-files", "--others", "--exclude-standard", "src", "research/geo_pub")
    assert out.strip() == "", f"untracked files in hash-bound trees:\n{out}"


def test_paths_are_safe_and_implicit_code_names_stay_in_source_copies():
    bad_chars, forbidden = [], []
    for root in (PACKAGE, MASAUSTU):
        for rel in walk_files(root):
            shown = f"{root.name}/{rel}"
            if not SAFE_PATH.match(rel):
                bad_chars.append(shown)
            if Path(rel).name in FORBIDDEN_NAMES and not (
                    root == PACKAGE and rel.startswith(IMPLICIT_CODE_ALLOWED_PREFIXES)):
                forbidden.append(shown)
    assert not bad_chars, "paths outside [A-Za-z0-9._@+=,-]: " + ", ".join(bad_chars)
    assert not forbidden, ("implicit-code file names outside final_project/{src,research,dashboard}: "
                           + ", ".join(forbidden))


def test_package_scripts_do_not_import_torch():
    pattern = re.compile(r"^\s*(import|from)\s+torch\b", re.MULTILINE)
    offenders = []
    for rel in NO_TORCH_SCRIPTS:
        path = REPO / rel
        assert path.is_file(), f"missing script {rel}"
        if pattern.search(path.read_text(encoding="utf-8")):
            offenders.append(rel)
    assert not offenders, "scripts importing torch: " + ", ".join(offenders)


def test_build_info_records_commit_and_python():
    info = load_json(PACKAGE / "BUILD_INFO.json")
    assert set(info) >= {"git_head", "built_at", "python"}, sorted(info)
    assert re.fullmatch(r"[0-9a-f]{40}", info["git_head"]), info["git_head"]
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}([+-]\d{2}:\d{2}|Z)", info["built_at"]), info["built_at"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", info["python"]), info["python"]


# ---------------------------------------------------------------------------
# byte copies and manifests
# ---------------------------------------------------------------------------
def test_tree_and_file_copies_are_byte_equal():
    problems = []
    for src_root, dst_root in TREE_COPIES.items():
        tracked = git_tracked(src_root)
        for src in tracked:
            dst = PACKAGE / dst_root / Path(src).relative_to(src_root).as_posix()
            if not dst.is_file():
                problems.append(f"missing copy {dst.relative_to(PACKAGE)} of {src}")
            elif sha256_of(dst) != sha256_of(REPO / src):
                problems.append(f"differs: {dst.relative_to(PACKAGE)} vs {src}")
        if src_root in TREE_COPIES_NO_EXTRAS:
            expected = {Path(s).relative_to(src_root).as_posix() for s in tracked}
            extras = set(walk_files(PACKAGE / dst_root)) - expected
            problems += [f"not in git: {dst_root}/{e}" for e in sorted(extras)]
    for src, dst_rel in FILE_COPIES.items():
        dst = PACKAGE / dst_rel
        if not (REPO / src).is_file():
            problems.append(f"missing repository source {src}")
        elif not dst.is_file():
            problems.append(f"missing copy {dst_rel} of {src}")
        elif sha256_of(dst) != sha256_of(REPO / src):
            problems.append(f"differs: {dst_rel} vs {src}")
    assert not problems, "\n".join(problems)


def test_package_map_byte_copy_rows_equal_their_sources():
    rows = parse_package_map((PACKAGE / "PACKAGE_MAP.md").read_text(encoding="utf-8"))
    assert len(rows) > 100, f"PACKAGE_MAP.md lists only {len(rows)} rows"
    problems, copies = [], 0
    for pkg_rel, column in rows:
        pkg_path = PACKAGE / pkg_rel
        if not pkg_path.is_file():
            problems.append(f"listed but missing: {pkg_rel}")
            continue
        source = re.fullmatch(r"`([^`]+)`", column)
        external = re.search(r"\(sha256 ([0-9a-f]{64});", column)
        if source:
            copies += 1
            src_path = REPO / source.group(1)
            if not src_path.is_file():
                problems.append(f"source missing: {pkg_rel} <- {source.group(1)}")
            elif sha256_of(src_path) != sha256_of(pkg_path):
                problems.append(f"not a byte copy: {pkg_rel} <- {source.group(1)}")
        elif external:
            if sha256_of(pkg_path) != external.group(1):
                problems.append(f"external copy hash differs: {pkg_rel}")
        else:
            assert column.startswith("generated from ") or column == "new content", f"{pkg_rel}: {column}"
    assert copies > 100, f"only {copies} byte-copy rows"
    assert not problems, "\n".join(problems)
    listed = {pkg_rel for pkg_rel, _ in rows}
    tree = set(walk_files(PACKAGE))
    assert listed == tree, (f"PACKAGE_MAP.md vs tree: unlisted {sorted(tree - listed)[:20]}, "
                            f"stale {sorted(listed - tree)[:20]}")


def test_manifest_sha256_equals_fresh_walk():
    manifest = PACKAGE / "MANIFEST.sha256"
    raw = manifest.read_bytes()
    assert b"\r" not in raw and raw.endswith(b"\n"), "MANIFEST.sha256 must use LF line endings"
    entries, order = {}, []
    for line in raw.decode("utf-8").splitlines():
        digest, size, rel = line.split("  ", 2)
        entries[rel] = (digest, int(size))
        order.append(rel)
    assert order == sorted(order), "MANIFEST.sha256 is not sorted by path"
    fresh = [rel for rel in walk_files(PACKAGE) if rel != "MANIFEST.sha256"]
    assert set(entries) == set(fresh), (f"missing from manifest: {sorted(set(fresh) - set(entries))[:20]}; "
                                        f"extra in manifest: {sorted(set(entries) - set(fresh))[:20]}")
    mismatched = [rel for rel in fresh
                  if entries[rel] != (sha256_of(PACKAGE / rel), (PACKAGE / rel).stat().st_size)]
    assert not mismatched, f"manifest entries differ from tree: {mismatched[:20]}"


def test_build_package_check_exits_zero():
    proc = run([sys.executable, "final_project/build_package.py", "--check"], cwd=REPO)
    assert proc.returncode == 0, f"build_package.py --check exited {proc.returncode}\n{proc.stdout}\n{proc.stderr}"


# ---------------------------------------------------------------------------
# frozen splits
# ---------------------------------------------------------------------------
def test_split_rule_constants_match_simulator_splits():
    from geosim.dataset import SPLITS
    for name, first in A1_FIRST_SEED.items():
        assert SPLITS[name].first_seed == first, name


@pytest.mark.parametrize("protocol", sorted(PROTOCOLS))
def test_split_files_follow_frozen_rule(protocol):
    cfg = load_json(REPO / PROTOCOLS[protocol])
    derived = derive_splits(cfg)
    assert len(derived["calibration"]) == 40 and len(derived["selection"]) == 40
    assert derived["calibration"][:5] == [200222, 200223, 200224, 200225, 200228]
    all_arms = set(cfg["arms"])

    train_rows = read_split_csv(f"{protocol}_train.csv")
    assert [int(r["group_id"]) for r in train_rows] == derived["train"]
    assert {r["role"] for r in train_rows} == {"train"}
    for row in train_rows:
        gid = int(row["group_id"])
        expected = {arm for arm, groups in derived["arms"].items() if gid in groups}
        assert set(row["arms"].split(";")) == expected, f"{protocol} train arms of {gid}"
    for role in ("selection", "calibration"):
        rows = read_split_csv(f"{protocol}_{role}.csv")
        assert [int(r["group_id"]) for r in rows] == derived[role], f"{protocol} {role}"
        assert {r["role"] for r in rows} == {role}
        assert all(set(r["arms"].split(";")) == all_arms for r in rows), f"{protocol} {role} arms"
    for cond in derived["test_known"]:
        for kind in ("known", "unknown"):
            rows = read_split_csv(f"{protocol}_test_{cond}_{kind}.csv")
            assert [int(r["group_id"]) for r in rows] == derived[f"test_{kind}"][cond], f"{protocol} {cond} {kind}"
            assert {r["role"] for r in rows} == {f"test_{cond}_{kind}"}
            assert {r["arms"] for r in rows} == {"-"}

    frozen = load_json(SPLIT_DIR / "SPLITS.json")["protocols"][protocol]
    assert frozen["train"] == derived["train"]
    assert frozen["selection"] == derived["selection"]
    assert frozen["calibration"] == derived["calibration"]
    assert {a: v["groups"] for a, v in frozen["arms"].items()} == derived["arms"]
    assert frozen["test_known"] == derived["test_known"]
    assert frozen["test_unknown"] == derived["test_unknown"]
    assert frozen["counts"]["selection"] == 40 and frozen["counts"]["calibration"] == 40
    assert frozen["counts"]["train_per_arm"] == {a: len(g) for a, g in derived["arms"].items()}


@pytest.mark.parametrize("protocol", sorted(PROTOCOLS))
def test_score_tables_and_freeze_partitions_agree_with_derived_splits(protocol):
    cfg = load_json(REPO / PROTOCOLS[protocol])
    derived = derive_splits(cfg)
    freeze = load_json(RESULTS / protocol / "FREEZE.json")
    expected_fits = {f"{arm}-s{seed}" for arm in cfg["arms"] for seed in cfg["training_seeds"]}
    assert set(freeze["fits"]) == expected_fits
    for fit, record in freeze["fits"].items():
        arm = fit.rsplit("-s", 1)[0]
        parts = record["partitions"]
        assert parts["train"]["n_groups"] == cfg["arms"][arm]["train_groups"] == len(derived["arms"][arm]), fit
        assert parts["selection"]["n_groups"] == len(derived["selection"]) == 40, fit
        assert parts["calibration"]["n_groups"] == len(derived["calibration"]) == 40, fit

    tables = sorted((RESULTS / protocol / "scores").glob("*.npz"))
    assert {t.stem for t in tables} == expected_fits, f"score tables {sorted(t.stem for t in tables)}"
    for table in tables:
        with np.load(table, allow_pickle=False) as data:
            for cond, known in derived["test_known"].items():
                groups = np.unique(data[f"test_{cond}__group"])
                assert groups[groups < UNKNOWN_GROUP_FLOOR].tolist() == known, f"{table.name} {cond} known"
                assert groups[groups >= UNKNOWN_GROUP_FLOOR].tolist() == derived["test_unknown"][cond], \
                    f"{table.name} {cond} unknown"


def test_export_splits_check_exits_zero():
    proc = run([sys.executable, "splits/export_splits.py", "--check"], cwd=PACKAGE)
    assert proc.returncode == 0, f"export_splits.py --check exited {proc.returncode}\n{proc.stdout}\n{proc.stderr}"


# ---------------------------------------------------------------------------
# checkpoint manifest
# ---------------------------------------------------------------------------
def test_checkpoint_manifest_entries_equal_their_records():
    manifest = load_json(PACKAGE / "checkpoints" / "MANIFEST.json")
    assert manifest["weights_included"] is False
    assert isinstance(manifest["reason"], str) and manifest["reason"].strip()
    groups = manifest["groups"]
    assert {k: len(groups[k]["fits"]) for k in groups} == {"geo_pub_1": 18, "geo_pub_2": 6,
                                                          "fiot_cnn2": 31, "cpu_delivery": 3}
    assert manifest["counts"] == {"geo_pub_1": 18, "geo_pub_2": 6, "fiot_cnn2": 31, "cpu_delivery": 3, "total": 58}
    for source in (s for entries in manifest["sources"].values() for s in entries):
        assert sha256_of(PACKAGE / source["path"]) == source["sha256"], source["path"]

    for protocol in ("geo_pub_1", "geo_pub_2"):
        freeze = load_json(RESULTS / protocol / "FREEZE.json")
        records = {rec["fit"]: rec for rec in groups[protocol]["fits"]}
        assert set(records) == set(freeze["fits"]), protocol
        for fit, rec in records.items():
            src = freeze["fits"][fit]
            assert rec["checkpoint_sha256"] == src["checkpoint_sha256"], fit
            assert rec["train_outputs_sha256"] == src["train_outputs_sha256"], fit
            assert rec["best_epoch"] == src["best_epoch"], fit
            assert rec["n_parameters"] == src["n_parameters"], fit
            assert rec["runtime"] == src["runtime"], fit
            arm, seed = fit.rsplit("-s", 1)
            assert (rec["arm"], rec["seed"]) == (arm, int(seed)), fit

    fiot = load_json(RESULTS / "fiot_cnn2_2026-12-08.freeze.json")
    assert groups["fiot_cnn2"]["protocol"] == fiot["protocol"] == "FIOT-CNN/2"
    fiot_records = {(r["holdout"], r["seed"]): r for r in groups["fiot_cnn2"]["fits"]}
    assert len(fiot_records) == 31 == len(fiot["fits"])
    for src in fiot["fits"]:
        rec = fiot_records[(src["holdout"], src["seed"])]
        assert rec["state_sha256"] == src["state_sha256"], (src["holdout"], src["seed"])
        assert rec["selected_epoch"] == src["selected_epoch"], (src["holdout"], src["seed"])

    cpu_records = {r["record"]: r for r in groups["cpu_delivery"]["fits"]}
    assert set(cpu_records) == {"seed-0.json", "seed-1.json", "seed-2.json"}
    for name, rec in cpu_records.items():
        src = load_json(RESULTS / "cpu_delivery_2026-11-04" / name)
        assert rec["checkpoint_sha256"] == src["checkpoint_sha256"], name
        assert rec["n_parameters"] == src["n_parameters"], name
        assert rec["training_source_revision"] == src["training_source_revision"], name


# ---------------------------------------------------------------------------
# demo
# ---------------------------------------------------------------------------
def test_demo_input_manifest_entries_verify():
    manifest = load_json(PACKAGE / "demo" / "input_manifest.json")
    entries = manifest["entries"]
    assert len(entries) > 0
    problems, tables = [], 0
    for entry in entries:
        path = PACKAGE / entry["path"]
        if not path.is_file():
            problems.append(f"missing {entry['path']}")
            continue
        if path.stat().st_size != entry["size"] or sha256_of(path) != entry["sha256"]:
            problems.append(f"hash/size differ {entry['path']}")
        if "arrays" in entry:
            tables += 1
            with np.load(path, allow_pickle=False) as data:
                actual = {name: {"shape": list(data[name].shape), "dtype": data[name].dtype.str} for name in data}
            if actual != entry["arrays"]:
                problems.append(f"array names/shapes/dtypes differ {entry['path']}")
    assert tables == 24, f"{tables} score tables described, expected 18 + 6"
    assert not problems, "\n".join(problems)
    expected = PACKAGE / "demo" / "expected_output.txt"
    recorded = (PACKAGE / "demo" / "expected_output.sha256").read_text(encoding="utf-8").split()[0]
    assert recorded == sha256_of(expected), "expected_output.sha256 does not match expected_output.txt"


def test_demo_self_test_exits_zero():
    proc = run([sys.executable, "demo/run_demo.py", "--self-test"], cwd=PACKAGE)
    assert proc.returncode == 0, f"--self-test exited {proc.returncode}\n{proc.stdout}\n{proc.stderr}"
    assert "manifest" in proc.stdout


def test_demo_action_stdout_equals_expected_output():
    """Run the recorded audit command directly (not through run_demo.py) and compare byte for byte."""
    env = dict(os.environ, OMP_NUM_THREADS="2", PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-m", "research.geo_pub.audit", "--results",
                           "results/raw_seed_outputs/geo_pub_1", "--paper", "paper/source/geo_cnn_paper.md"],
                          cwd=PACKAGE, env=env, capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, f"audit exited {proc.returncode}\n{proc.stderr[-2000:]}"
    expected = (PACKAGE / "demo" / "expected_output.txt").read_bytes()
    assert proc.stdout.encode("utf-8") == expected, "audit stdout differs from demo/expected_output.txt"


def test_demo_comparison_is_platform_independent():
    """Windows renders the audit's --paper Path with backslashes and CRLF line endings; the demo
    must normalise both before comparing (regression: exit code 3 on a Windows desktop run)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_demo_under_test", PACKAGE / "demo" / "run_demo.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    expected = (PACKAGE / "demo" / "expected_output.txt").read_text(encoding="utf-8")
    windows = expected.replace("paper/source/geo_cnn_paper.md", "paper\\source\\geo_cnn_paper.md")
    windows = windows.replace("\n", "\r\n") + "\r\n"
    assert module.normalise_output(windows) == module.normalise_output(expected) == expected
    assert module.normalise_output(expected.replace("231", "999")) != expected
    assert "PYTHONUTF8" in module.subprocess_env()


def test_demo_full_run_matches_expected_output():
    if np is None:
        pytest.skip("numpy is unavailable; the demo requires numpy")
    expected = (PACKAGE / "demo" / "expected_output.txt").read_bytes()
    proc = run([sys.executable, "demo/run_demo.py"], cwd=PACKAGE, timeout=600)
    assert proc.returncode == 0, f"demo exited {proc.returncode}\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}"
    out = proc.stdout.encode("utf-8")
    pass_line = f"DEMO PASS sha256={hashlib.sha256(expected).hexdigest()}\n".encode("utf-8")
    assert out.endswith(expected + pass_line), f"demo stdout tail:\n{proc.stdout[-1500:]}"
    preamble = out[: len(out) - len(expected) - len(pass_line)].decode("utf-8")
    assert preamble.startswith("inputs: ") and "verified" in preamble, preamble


# ---------------------------------------------------------------------------
# documents
# ---------------------------------------------------------------------------
def test_contributions_is_still_a_template():
    text = (PACKAGE / "CONTRIBUTIONS.md").read_text(encoding="utf-8")
    assert "<<FILL IN>>" in text, "CONTRIBUTIONS.md lost its <<FILL IN>> placeholder"


def test_environment_yml_records_pinned_versions():
    text = (PACKAGE / "environment.yml").read_text(encoding="utf-8")
    for token in ("python=3.13.18", "numpy==2.5.5", "scipy==1.18.1", "matplotlib==3.11.2", "torch==2.15.0"):
        assert token in text, f"environment.yml lacks {token}"
    assert "NOT STATED" in text or "PENDING (researcher decision)" in text


def test_readme_and_failure_log_point_at_reproduction_entry_points():
    readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
    for token in ("environment.yml", "demo/run_demo.py", "scripts/reproduce_geo_pub.py", "--compare-only",
                  "MANIFEST.sha256", "tables.md", "summary.json"):
        assert token in readme, f"README.md lacks {token}"
    failures = (PACKAGE / "FAILURES_AND_LIMITATIONS.md").read_text(encoding="utf-8")
    assert re.search(r"[A-Za-z0-9_./-]+\.(md|json|py|txt|yml):\d+", failures), \
        "no file:line citation in FAILURES_AND_LIMITATIONS.md"


# ---------------------------------------------------------------------------
# Masaustu launchers
# ---------------------------------------------------------------------------
def test_masaustu_launchers_line_endings_and_executable_bits():
    problems = []
    for name in MASAUSTU_BAT:
        raw = (MASAUSTU / name).read_bytes()
        lines = raw.split(b"\n")
        if not raw.strip():
            problems.append(f"{name}: empty")
        if any(line and not line.endswith(b"\r") for line in lines[:-1]) or b"\n" not in raw:
            problems.append(f"{name}: not CRLF")
        text = raw.decode("ascii", errors="replace")
        if name == "KUR.bat" and ("py -3" not in text or "python" not in text):
            problems.append(f"{name}: must try `py -3` and fall back to `python`")
        if "final_project" not in text:
            problems.append(f"{name}: does not reference final_project")
    for name in MASAUSTU_SH:
        path = MASAUSTU / name
        raw = path.read_bytes()
        if b"\r" in raw:
            problems.append(f"{name}: contains CR")
        if not raw.startswith(b"#!/usr/bin/env bash\n"):
            problems.append(f"{name}: shebang is not #!/usr/bin/env bash")
        if b"set -euo pipefail" not in raw:
            problems.append(f"{name}: missing set -euo pipefail")
        if not path.stat().st_mode & stat.S_IXUSR:
            problems.append(f"{name}: executable bit not set")
    for name in MASAUSTU_SH + ["make_desktop_bundle.py"]:
        text = (MASAUSTU / name).read_text(encoding="utf-8")
        if "final_project" not in text:
            problems.append(f"{name}: does not reference final_project")
    assert not problems, "\n".join(problems)


def test_make_desktop_bundle_dry_run_lists_members():
    zip_path = REPO / "dist" / "GEO_Final_Project_Masaustu.zip"
    before = zip_path.stat().st_mtime_ns if zip_path.exists() else None
    proc = run([sys.executable, "make_desktop_bundle.py", "--dry-run"], cwd=MASAUSTU)
    assert proc.returncode == 0, f"--dry-run exited {proc.returncode}\n{proc.stdout}\n{proc.stderr}"
    for member in ("final_project/README.md", "final_project/demo/run_demo.py", "final_project/demo/pano_app.py",
                   f"final_project/{SIMULATOR_HTML}", "final_project/demo/pano_runs/geo-pub-1/FREEZE.json",
                   "final_project/dashboard/ui/geo_pub.py", "final_project/docs/results/geo_pub_1/FREEZE.json",
                   *MASAUSTU_BAT, *MASAUSTU_SH, "README.md", "KULLANIM.md", "BASLA.txt"):
        assert member in proc.stdout, f"dry-run output lacks bundle member {member}"
    after = zip_path.stat().st_mtime_ns if zip_path.exists() else None
    assert before == after, "--dry-run must not write the bundle"


# ---------------------------------------------------------------------------
# dashboard page (demo/pano_app.py), records-only run directories, external copies
# ---------------------------------------------------------------------------
def load_module(rel: str):
    """Import a package/launcher script by path (never from the repository's installed packages)."""
    path = REPO / rel
    spec = importlib.util.spec_from_file_location(Path(rel).stem + "_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("protocol", sorted(PANO_RUNS))
def test_pano_runs_freeze_equals_committed_record(protocol):
    run_rel, _ = PANO_RUNS[protocol]
    bundled = PACKAGE / run_rel / "FREEZE.json"
    assert bundled.is_file(), f"missing {run_rel}/FREEZE.json"
    digest = sha256_of(bundled)
    assert digest == sha256_of(PACKAGE / "results" / "raw_seed_outputs" / protocol / "FREEZE.json"), \
        f"{run_rel}/FREEZE.json differs from results/raw_seed_outputs/{protocol}/FREEZE.json"
    assert digest == sha256_of(PACKAGE / "docs" / "results" / protocol / "FREEZE.json"), \
        f"{run_rel}/FREEZE.json differs from the package copy docs/results/{protocol}/FREEZE.json"
    assert digest == sha256_of(RESULTS / protocol / "FREEZE.json"), \
        f"{run_rel}/FREEZE.json differs from the repository record docs/results/{protocol}/FREEZE.json"


@pytest.mark.parametrize("protocol", sorted(PANO_RUNS))
def test_pano_runs_fit_records_match_committed_fits_and_hold_records_only(protocol):
    run_rel, n_fits = PANO_RUNS[protocol]
    run_dir = PACKAGE / run_rel
    committed = load_json(RESULTS / protocol / "FREEZE.json")["fits"]
    assert len(committed) == n_fits, protocol
    fit_dirs = sorted(p for p in (run_dir / "fits").iterdir() if p.is_dir())
    assert [p.name for p in fit_dirs] == sorted(committed), f"{run_rel}: fit directories vs FREEZE.json fits keys"
    for fit_dir in fit_dirs:
        record_path = fit_dir / "freeze.json"
        assert record_path.is_file(), f"missing {record_path.relative_to(PACKAGE)}"
        record = load_json(record_path)
        src = committed[fit_dir.name]
        for key in ("checkpoint_sha256", "train_outputs_sha256", "best_epoch"):
            assert record[key] == src[key], f"{run_rel} {fit_dir.name}: {key}"
        arm, seed = fit_dir.name.rsplit("-s", 1)
        assert (record["arm"], record["seed"]) == (arm, int(seed)), fit_dir.name
        assert isinstance(record["history"], list) and record["history"], f"{fit_dir.name}: empty history"
        assert all({"epoch", "train_loss", "val_macro_f1"} <= set(step) for step in record["history"]), fit_dir.name
    files = walk_files(run_dir)
    assert len([f for f in files if f.startswith("fits/")]) == n_fits, f"{run_rel}: files below fits/: {files}"
    offending = [f for f in files if PANO_RUNS_FORBIDDEN_NAMES & set(Path(f).parts)
                 or Path(f).suffix in {".pt", ".npz", ".pth", ".ckpt"}]
    assert not offending, f"{run_rel} holds more than JSON records: {offending}"
    assert all(f == "FREEZE.json" or re.fullmatch(r"fits/[A-Za-z0-9]+-s\d+/freeze\.json", f) for f in files), files


def test_external_copies_have_their_pinned_sha256_on_disk():
    build_package = load_module("final_project/build_package.py")
    external = build_package.EXTERNAL_COPIES
    assert set(external) >= {"paper/paper.pdf", SIMULATOR_HTML} | {
        f"{run_rel}/FREEZE.json" for run_rel, _ in PANO_RUNS.values()}, sorted(external)
    pano_entries = [rel for rel in external if rel.startswith("demo/pano_runs/")]
    assert len(pano_entries) == 2 + 18 + 6, pano_entries
    problems = []
    for rel, (source, digest) in external.items():
        assert re.fullmatch(r"[0-9a-f]{64}", digest), f"{rel}: pinned value is not a sha256"
        assert isinstance(source, str) and source, f"{rel}: empty source"
        if rel.startswith("demo/pano_runs/"):
            assert source.startswith("/opt/runs/geo-pub"), f"{rel}: source {source} is not the paper run directory"
        path = PACKAGE / rel
        if not path.is_file():
            problems.append(f"missing {rel}")
        elif sha256_of(path) != digest:
            problems.append(f"sha256 differs from the pinned value: {rel}")
    assert not problems, "\n".join(problems)
    assert external[SIMULATOR_HTML][1] == SIMULATOR_SHA256
    assert "dashboard/" in build_package.IMPLICIT_CODE_ALLOWED_PREFIXES
    assert tuple(build_package.IMPLICIT_CODE_ALLOWED_PREFIXES) == IMPLICIT_CODE_ALLOWED_PREFIXES


def test_simulator_html_is_pinned_and_offline():
    path = PACKAGE / SIMULATOR_HTML
    assert path.is_file()
    assert sha256_of(path) == SIMULATOR_SHA256, "simulator HTML differs from the pinned sha256"
    text = path.read_text(encoding="utf-8")
    online = [m.group(0) for m in re.finditer(r"""(src|href)\s*=\s*["']https?:|url\(\s*["']?https?:""", text)]
    assert not online, f"simulator HTML references the network: {online[:10]}"
    tabs = re.findall(r'data-tab="([^"]+)"', text)
    assert len(tabs) == len(set(tabs)) == SIMULATOR_TAB_COUNT, f"simulator tabs: {tabs}"
    assert '<html lang="tr">' in text


PANO_PROBE = r'''
"""Render final_project/demo/pano_app.py headless with streamlit AppTest and print what the page shows."""
import json
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

app_path, mode = sys.argv[1], sys.argv[2]


def texts(at, kind):
    return [str(element.value) for element in getattr(at, kind)]


def snapshot(at):
    return {
        "exception": [str(e.value) for e in at.exception],
        "title": texts(at, "title"),
        "text_input": texts(at, "text_input"),
        "selectbox": texts(at, "selectbox"),
        "warning": texts(at, "warning"),
        "error": texts(at, "error"),
        "info": texts(at, "info"),
        "subheader": texts(at, "subheader"),
        "expander_labels": [e.label for e in at.expander],
        "dataframe_count": len(at.dataframe),
        "dataframe_shapes": [list(frame.value.shape) for frame in at.dataframe],
        "fits_table_columns": next((list(frame.value.columns) for frame in at.dataframe
                                    if "matches committed FREEZE.json" in frame.value.columns), None),
    }


at = AppTest.from_file(app_path, default_timeout=300).run()
result = {"cwd": str(Path.cwd()), "default": snapshot(at)}
if mode == "bundled":
    at.selectbox(key="geo-pub-protocol").set_value("geo-pub-2").run()
    result["geo-pub-2"] = snapshot(at)
print(json.dumps(result))
'''


def run_pano_probe(tmp_path: Path, mode: str, env_overrides: dict) -> dict:
    """Execute the wrapper from a cwd outside the repository in a fresh interpreter (sys.modules isolation)."""
    pytest.importorskip("streamlit")
    probe = tmp_path / "pano_probe.py"
    probe.write_text(PANO_PROBE, encoding="utf-8")
    env = dict(os.environ, OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1", MPLBACKEND="Agg")
    for name in ("GEO_PUB_RUN_DIR", "GEO_PUB2_RUN_DIR"):
        env.pop(name, None)
    env.update(env_overrides)
    proc = subprocess.run([sys.executable, str(probe), str(PACKAGE / "demo" / "pano_app.py"), mode],
                          cwd=tmp_path, env=env, capture_output=True, text=True, timeout=900)
    assert proc.returncode == 0, f"pano probe exited {proc.returncode}\n{proc.stdout[-2000:]}\n{proc.stderr[-4000:]}"
    result = json.loads(proc.stdout.strip().splitlines()[-1])
    assert Path(result["cwd"]).resolve() == tmp_path.resolve()
    return result


def test_pano_app_renders_bundled_records_only_run_directories(tmp_path):
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    result = run_pano_probe(cwd, "bundled", {})
    page = result["default"]
    assert page["exception"] == [], page["exception"]
    assert page["title"] == ["GEO-PUB training"], page["title"]
    bundled_1 = str((PACKAGE / "demo" / "pano_runs" / "geo-pub-1").resolve())
    assert page["text_input"] == [bundled_1], page["text_input"]
    assert page["selectbox"][:1] == ["geo-pub-1"], page["selectbox"]
    assert any("18 MISSING" in w for w in page["warning"]), page["warning"]
    assert any("0/18 fits reproduced bit for bit" in w for w in page["warning"]), page["warning"]
    assert page["dataframe_count"] > 0 and page["fits_table_columns"] is not None, page
    assert any("records only" in text for text in page["info"]), page["info"]
    assert any("checkpoint hash equal" in text for text in page["info"]), page["info"]
    assert any(label.startswith("About this page") for label in page["expander_labels"]), page["expander_labels"]
    assert "Arm A320: 3 seeds" in page["subheader"], page["subheader"]
    assert page["error"] == [], page["error"]

    second = result["geo-pub-2"]
    assert second["exception"] == [], second["exception"]
    bundled_2 = str((PACKAGE / "demo" / "pano_runs" / "geo-pub-2").resolve())
    assert second["text_input"] == [bundled_2], second["text_input"]
    assert any("6 MISSING" in w for w in second["warning"]), second["warning"]
    assert "Arm L320: 3 seeds" in second["subheader"], second["subheader"]
    assert second["dataframe_count"] > 0


def test_pano_app_falls_back_to_committed_record_for_an_unusable_run_directory(tmp_path):
    empty = tmp_path / "empty-run-dir"
    empty.mkdir()
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    page = run_pano_probe(cwd, "fallback", {"GEO_PUB_RUN_DIR": str(empty)})["default"]
    assert page["exception"] == [], page["exception"]
    assert page["title"] == ["GEO-PUB training"]
    assert page["text_input"] == [str(empty)], page["text_input"]
    assert any("Not a GEO-PUB run directory" in e and "committed record only" in e for e in page["error"]), \
        page["error"]
    assert "Committed fits" in page["subheader"], page["subheader"]
    assert page["dataframe_count"] > 0
    assert any("records only" in text for text in page["info"]), page["info"]
    assert not any(
        "MISSING" in w and "fits reproduced" in w for w in page["warning"]), page["warning"]


# ---------------------------------------------------------------------------
# launchers: referenced files exist, pins agree, bundle launcher set
# ---------------------------------------------------------------------------
def requirements_pano_pin() -> str:
    lines = [line.strip() for line in (PACKAGE / "demo" / "requirements_pano.txt").read_text(encoding="utf-8")
             .splitlines() if line.strip() and not line.strip().startswith("#")]
    assert len(lines) == 1 and STREAMLIT_PIN.match(lines[0]), f"requirements_pano.txt requirements: {lines}"
    return lines[0]


def test_launchers_reference_existing_package_files():
    expectations = {
        "PANO.bat": ["demo\\pano_app.py"],
        "pano.sh": ["demo/pano_app.py"],
        "SIMULATOR.bat": ["demo\\simulator\\geo_openset_simulator.html"],
        "simulator.sh": ["demo/simulator/geo_openset_simulator.html"],
        "DEMO_CALISTIR.bat": ["demo\\run_demo.py"],
        "demo_calistir.sh": ["demo/run_demo.py"],
        "SEKILLER.bat": ["demo\\run_demo.py"],
        "sekiller.sh": ["demo/run_demo.py"],
        "KUR.bat": ["demo\\run_demo.py"],
        "kur.sh": ["demo/run_demo.py"],
    }
    assert set(expectations) == set(MASAUSTU_BAT + MASAUSTU_SH)
    problems = []
    for name, references in expectations.items():
        text = (MASAUSTU / name).read_bytes().decode("utf-8", errors="replace")
        for ref in references:
            if ref not in text:
                problems.append(f"{name} does not mention {ref}")
            elif not (PACKAGE / ref.replace("\\", "/")).is_file():
                problems.append(f"{name} mentions {ref}, which does not exist in final_project/")
    for name in ("PANO.bat", "pano.sh"):
        text = (MASAUSTU / name).read_bytes().decode("utf-8", errors="replace")
        for token in ("-m streamlit run", "--server.address 127.0.0.1", "--server.port 8501",
                      "--browser.gatherUsageStats false", "http://127.0.0.1:8501", "import streamlit"):
            if token not in text:
                problems.append(f"{name} lacks {token!r}")
    assert not problems, "\n".join(problems)


def test_install_launchers_and_requirements_agree_on_the_streamlit_pin():
    pin = requirements_pano_pin()
    for name in ("KUR.bat", "kur.sh"):
        text = (MASAUSTU / name).read_bytes().decode("utf-8", errors="replace")
        found = re.findall(r'PANO_PINS="?(streamlit==[0-9.]+)"?', text)
        assert found, f"{name}: no PANO_PINS=streamlit==<version> assignment"
        assert set(found) == {pin}, f"{name} installs {found}, requirements_pano.txt pins {pin}"
        header = " ".join(re.sub(r"^\s*(rem\b|#)\s*", "", line, flags=re.IGNORECASE)
                          for line in text.splitlines() if line.lstrip().lower().startswith(("rem", "#")))
        assert re.search(r"\b6 demo packages installed\s+but the streamlit install failed", header), \
            f"{name}: the header comment does not document exit code 6"
        assert "RC=6" in text, f"{name}: no RC=6 assignment for the failed streamlit install"
        pip_lines = [line for line in text.splitlines() if "-m pip install" in line and "PANO_PINS" in line]
        assert pip_lines and all("PINS" in line.replace("PANO_PINS", "") for line in pip_lines), \
            f"{name}: the streamlit pip step does not restate the demo pins: {pip_lines}"
    readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
    assert pin in readme, f"final_project/README.md does not name the pin {pin}"


def test_install_launchers_only_install_the_dashboard_on_a_python_with_prebuilt_pyarrow_wheels():
    """pyarrow (streamlit dependency) ships wheels for 64-bit Python 3.12-3.14 only (PyPI, 2026-12-20); on any
    other Python pip compiles it from source and fails. The installers must (1) define a 3.12..3.14 / 64-bit
    check, (2) prefer an interpreter that passes it, (3) install the dashboard packages with
    --only-binary=:all: and (4) skip that step with exit code 6 instead of attempting a build."""
    for name, preferred in (("KUR.bat", ("py -3.13", "py -3.12", "py -3.14")),
                            ("kur.sh", ("python3.13", "python3.12", "python3.14"))):
        text = (MASAUSTU / name).read_bytes().decode("utf-8", errors="replace")
        assert re.search(r"\(3, 12\) <= sys\.version_info\[:2\] <= \(3, 14\)", text), f"{name}: no 3.12..3.14 check"
        assert "struct.calcsize(" in text, f"{name}: no 64-bit check"
        for candidate in preferred:
            assert candidate in text, f"{name}: does not try {candidate}"
        pip_lines = [line for line in text.splitlines() if "-m pip install" in line and "PANO_PINS" in line]
        assert pip_lines and all("--only-binary=:all:" in line for line in pip_lines), \
            f"{name}: the dashboard pip step may attempt a source build: {pip_lines}"
        assert "skipping:" in text and "PANO_SKIPPED" in text, f"{name}: no skip path for an unsuitable Python"
        assert "3.12, 3.13 or 3.14" in text, f"{name}: the WARNING does not name the supported versions"
    kullanim = (MASAUSTU / "KULLANIM.md").read_text(encoding="utf-8")
    assert "Failed building wheel for pyarrow" in kullanim and "64-bit Python 3.13" in kullanim


def test_make_desktop_bundle_launchers_equal_the_on_disk_launcher_set():
    module = load_module("Masaustu/make_desktop_bundle.py")
    on_disk = {p.name for p in MASAUSTU.iterdir() if p.is_file() and p.suffix in {".bat", ".sh"}}
    assert set(module.LAUNCHERS) == on_disk == set(MASAUSTU_BAT + MASAUSTU_SH), (sorted(module.LAUNCHERS), sorted(on_disk))
    assert len(module.LAUNCHERS) == len(set(module.LAUNCHERS)), "duplicate launcher entries"
    assert set(module.DOCS) == {"README.md", "KULLANIM.md"}
    for name in ("PANO.bat", "SIMULATOR.bat"):
        assert name in module.BASLA_TXT, f"BASLA.txt quick start does not mention {name}"
