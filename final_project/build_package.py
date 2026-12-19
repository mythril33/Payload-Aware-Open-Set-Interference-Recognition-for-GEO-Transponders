#!/usr/bin/env python3
"""Build, refresh and check the byte-copy layer of the EE581 ``final_project/`` package.

The package is an additive layer next to the repository: hash-bound repository
files (``src/**``, ``configs/**``, ``research/geo_pub/**``, ``docs/results/**``,
``docs/figures/**``, the paper sources) cannot move, so ``final_project/`` holds
BYTE COPIES of them (``shutil.copyfile``, never re-encoded) plus generated and
new files written by other builders.

Modes (``--check`` is the default)::

    python final_project/build_package.py --check
        Recompute every byte copy against its repository source (sha256) and
        compare MANIFEST.sha256 with the tree.  Exit 1 listing differences.
    python final_project/build_package.py --refresh
        Re-copy every byte copy from the repository, run the generators that
        exist (splits exporter, checkpoint manifest builder, demo recorder),
        then rewrite BUILD_INFO.json, PACKAGE_MAP.md and MANIFEST.sha256.
    python final_project/build_package.py --manifest-only
        Rewrite BUILD_INFO.json, PACKAGE_MAP.md and MANIFEST.sha256 only.

The copy list is one explicit table (destination -> repository source) plus
glob roots resolved through ``git ls-files`` so untracked files (for example
``__pycache__``) are never copied.  Paper figures are the PNGs linked from the
two paper sources.  ``paper/paper.pdf`` comes from an external build output
that is not stored in the repository; its expected sha256 is recorded here.

Standard library only.  No torch, no numpy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent          # final_project/
REPO = PACKAGE.parent                              # repository root
PACKAGE_NAME = PACKAGE.name

MANIFEST_NAME = "MANIFEST.sha256"
PACKAGE_MAP_NAME = "PACKAGE_MAP.md"
BUILD_INFO_NAME = "BUILD_INFO.json"

# ---------------------------------------------------------------------------
# Copy table: package path -> repository source path (relative to the repo root)
# ---------------------------------------------------------------------------
PAPER_SOURCE_FILES = (
    "geo_cnn_ieee.src.md", "geo_cnn_ieee.md", "geo_cnn_paper.src.md", "geo_cnn_paper.md",
    "geo_cnn_references.bib", "ieee.csl", "geo_cnn_ieee_docx.lua", "geo_cnn_ieee_reference.py",
    "geo_cnn_ieee_tables.py", "keep_captions.lua", "geo_cnn_preamble.tex", "preamble.tex",
    "assemble_geo_cnn.py", "check_geo_cnn_short.py", "build_geo_cnn.sh", "build_geo_cnn_ieee.sh",
)

EXPLICIT_COPIES: dict[str, str] = {
    "paper/paper.docx": "paper/geo_cnn_ieee.docx",
    "paper/full_manuscript.pdf": "paper/geo_cnn_paper.pdf",
    "paper/full_manuscript.docx": "paper/geo_cnn_paper.docx",
    **{f"paper/source/{name}": f"paper/{name}" for name in PAPER_SOURCE_FILES},
    "paper/source/tables/geo_pub_1_tables.md": "docs/results/geo_pub_1/tables.md",
    "paper/source/tables/geo_pub_2_tables.md": "docs/results/geo_pub_2/tables.md",
    "data/data_manifest_geo_pub_1.json": "docs/results/geo_pub_1/data_manifest.json",
    "data/data_manifest_geo_pub_2.json": "docs/results/geo_pub_2/data_manifest.json",
    "research/__init__.py": "research/__init__.py",
    "configs/geo_pub.json": "configs/geo_pub.json",
    "configs/geo_pub2.json": "configs/geo_pub2.json",
    "configs/cpu_delivery.json": "configs/cpu_delivery.json",
    "results/raw_seed_outputs/cpu_delivery_2026-11-04.json": "docs/results/cpu_delivery_2026-11-04.json",
    "results/raw_seed_outputs/fiot_cnn2_2026-12-08.json": "docs/results/fiot_cnn2_2026-12-08.json",
    "results/raw_seed_outputs/fiot_cnn2_2026-12-08.freeze.json": "docs/results/fiot_cnn2_2026-12-08.freeze.json",
    "results/raw_seed_outputs/fiot_cnn_2026-11-24.json": "docs/results/fiot_cnn_2026-11-24.json",
    "results/raw_seed_outputs/reproduction_2026-12-08.json": "docs/results/reproduction_2026-12-08.json",
}

# Glob roots: (package destination prefix, repository source prefix); every
# git-tracked file below the source prefix is copied to the same relative path.
GLOB_ROOTS: tuple[tuple[str, str], ...] = (
    ("src", "src"),
    ("research/geo_pub", "research/geo_pub"),
    ("research/geo_pub_repro", "research/geo_pub_repro"),
    ("results/raw_seed_outputs/geo_pub_1", "docs/results/geo_pub_1"),
    ("results/raw_seed_outputs/geo_pub_2", "docs/results/geo_pub_2"),
    ("results/raw_seed_outputs/cpu_delivery_2026-11-04", "docs/results/cpu_delivery_2026-11-04"),
    ("figures/geo_pub_1", "docs/figures/geo_pub_1"),
    ("figures/geo_pub_2", "docs/figures/geo_pub_2"),
    ("figures/cpu_delivery", "docs/figures/cpu_delivery"),
    ("figures/fiot_cnn", "docs/figures/fiot_cnn"),
)

# Paper figures: every PNG linked from these sources goes to paper/source/figures/<file name>.
FIGURE_LINK_SOURCES = ("paper/geo_cnn_paper.src.md", "paper/geo_cnn_ieee.src.md")
FIGURE_DEST_DIR = "paper/source/figures"
IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

# External copies: package path -> (absolute source path, expected sha256).
# The IEEE two-column PDF is a build output of paper/build_geo_cnn_ieee.sh and
# is not stored in the repository, so its hash is pinned here for --check.
# The source path is relative to the repository root: rebuild it with
#   KEEP_PDF_DIR=dist sh paper/build_geo_cnn_ieee.sh
# (pandoc + LibreOffice).  When the source file is absent, --refresh keeps the
# package copy as long as it still has the pinned sha256.
EXTERNAL_COPIES: dict[str, tuple[str, str]] = {
    "paper/paper.pdf": (
        "dist/geo_cnn_ieee.pdf",
        "58043a6acbe709f311c46029b0e6c42da9d8db37855b54b8e2eb768986ccc9b8",
    ),
}

# Generators run by --refresh (cwd = package). Skipped with a note when absent.
GENERATORS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("splits/export_splits.py", ("--write",)),
    ("checkpoints/build_manifest.py", ()),
    ("demo/run_demo.py", ("--record", "--force")),
)

# Classification rules for PACKAGE_MAP.md rows that are not byte copies:
# (match kind, pattern, rule text). "dir" = everything below the directory,
# "prefix" = package path starts with the pattern, "exact" = the path itself.
# First match wins; any other non-copied file is "new content".
GENERATED_RULES: tuple[tuple[str, str, str], ...] = (
    ("dir", "splits/frozen_split_files/", "generated from splits/export_splits.py --write"),
    ("exact", "checkpoints/MANIFEST.json", "generated from checkpoints/build_manifest.py"),
    ("exact", "demo/input_manifest.json", "generated from demo/run_demo.py --record"),
    ("prefix", "demo/expected_", "generated from demo/run_demo.py --record"),
    ("exact", MANIFEST_NAME, "generated from build_package.py"),
    ("exact", PACKAGE_MAP_NAME, "generated from build_package.py"),
    ("exact", BUILD_INFO_NAME, "generated from build_package.py"),
)

# Never listed in MANIFEST.sha256 / PACKAGE_MAP.md: byte-code caches are not package content.
IGNORED_DIR_NAMES = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True)
    return result.stdout


def git_tracked(prefix: str) -> list[str]:
    """Git-tracked files below ``prefix`` (repository-relative, sorted)."""
    out = git("ls-files", "-z", "--", prefix)
    files = sorted(p for p in out.split("\0") if p)
    if not files:
        raise SystemExit(f"error: no git-tracked file below {prefix!r}")
    return files


def git_ignored(paths: list[str]) -> set[str]:
    """Subset of repository-relative paths that .gitignore would ignore (tracked or not)."""
    if not paths:
        return set()
    proc = subprocess.run(["git", "check-ignore", "-z", "--stdin", "--no-index"], cwd=REPO,
                          input="\0".join(paths), capture_output=True, text=True)
    if proc.returncode not in (0, 1):      # 1 = nothing ignored
        raise SystemExit(f"error: git check-ignore failed: {proc.stderr.strip()}")
    return {p for p in proc.stdout.split("\0") if p}


def figure_links() -> dict[str, str]:
    """Package figure path -> repository PNG path, from the markdown image links of the paper sources."""
    mapping: dict[str, str] = {}
    tracked = set(git_tracked("docs/figures"))
    for source in FIGURE_LINK_SOURCES:
        text = (REPO / source).read_text(encoding="utf-8")
        for link in IMAGE_LINK.findall(text):
            if not link.lower().endswith(".png"):
                continue
            repo_rel = os.path.normpath(os.path.join(os.path.dirname(source), link)).replace(os.sep, "/")
            if repo_rel not in tracked:
                raise SystemExit(f"error: figure {repo_rel} linked from {source} is not git-tracked")
            dest = f"{FIGURE_DEST_DIR}/{os.path.basename(link)}"
            previous = mapping.get(dest)
            if previous is not None and previous != repo_rel:
                if sha256_of(REPO / previous) != sha256_of(REPO / repo_rel):
                    raise SystemExit(f"error: figure name clash with different bytes: {previous} vs {repo_rel}")
            mapping[dest] = repo_rel
    return mapping


def copy_table() -> dict[str, str]:
    """Complete byte-copy table: package path -> repository-relative source path."""
    table: dict[str, str] = dict(EXPLICIT_COPIES)
    for dest_prefix, src_prefix in GLOB_ROOTS:
        for repo_rel in git_tracked(src_prefix):
            rel = repo_rel[len(src_prefix):].lstrip("/")
            table[f"{dest_prefix}/{rel}"] = repo_rel
    table.update(figure_links())
    for dest in EXTERNAL_COPIES:
        if dest in table:
            raise SystemExit(f"error: {dest} is both an external and a repository copy")
    for dest in table:
        if not SAFE_PATH.match(dest):
            raise SystemExit(f"error: package path has characters outside the allowed set: {dest}")
    return dict(sorted(table.items()))


SAFE_PATH = re.compile(r"[A-Za-z0-9._@+=,-]+(/[A-Za-z0-9._@+=,-]+)*\Z")


def package_files() -> list[str]:
    """Every file under the package (package-relative, forward slashes, sorted), minus caches/ignored."""
    files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(PACKAGE):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIR_NAMES)
        for name in filenames:
            if Path(name).suffix in IGNORED_SUFFIXES:
                continue
            rel = (Path(dirpath) / name).relative_to(PACKAGE).as_posix()
            files.append(rel)
    ignored = git_ignored([f"{PACKAGE_NAME}/{rel}" for rel in files])
    files = [rel for rel in files if f"{PACKAGE_NAME}/{rel}" not in ignored]
    return sorted(files)


def manifest_lines(files: list[str]) -> list[str]:
    lines = []
    for rel in files:
        if rel == MANIFEST_NAME:
            continue
        path = PACKAGE / rel
        lines.append(f"{sha256_of(path)}  {path.stat().st_size}  {rel}")
    return lines


def parse_manifest(text: str) -> dict[str, tuple[str, int]]:
    entries: dict[str, tuple[str, int]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        digest, size, rel = line.split("  ", 2)
        entries[rel] = (digest, int(size))
    return entries


def classify(rel: str, copies: dict[str, str]) -> str:
    if rel in copies:
        return copies[rel]
    if rel in EXTERNAL_COPIES:
        source, digest = EXTERNAL_COPIES[rel]
        return f"external build output {source} (sha256 {digest}; not stored in the repository)"
    for kind, pattern, rule in GENERATED_RULES:
        if (kind == "exact" and rel == pattern) or (kind in ("dir", "prefix") and rel.startswith(pattern)):
            return rule
    return "new content"


def build_info() -> dict:
    return {
        "git_head": git("rev-parse", "HEAD").strip(),
        "built_at": git("log", "-1", "--format=%cI").strip(),
        "python": sys.version.split()[0],
    }


def modified_tracked_sources(copies: dict[str, str]) -> list[str]:
    """Repository sources of byte copies whose working-tree content differs from HEAD."""
    status = git("status", "--porcelain", "-z", "--untracked-files=no")
    modified = {entry[3:] for entry in status.split("\0") if entry}
    return sorted(src for src in set(copies.values()) if src in modified)


# ---------------------------------------------------------------------------
# actions
# ---------------------------------------------------------------------------
def write_generated(copies: dict[str, str], log=print) -> None:
    """Write BUILD_INFO.json and PACKAGE_MAP.md, then MANIFEST.sha256 over the whole tree."""
    info = build_info()
    (PACKAGE / BUILD_INFO_NAME).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")

    files = package_files()
    if PACKAGE_MAP_NAME not in files:
        files.append(PACKAGE_MAP_NAME)
    if MANIFEST_NAME not in files:
        files.append(MANIFEST_NAME)
    files = sorted(set(files))
    modified = modified_tracked_sources(copies)
    lines = [
        "# PACKAGE_MAP",
        "",
        "Generated by `final_project/build_package.py`; do not edit by hand.",
        "",
        f"Repository HEAD `{info['git_head']}` (committed {info['built_at']}). Byte copies are taken from the",
        "working tree at build time. Working-tree sources that differed from HEAD when this map was written:",
        ", ".join(f"`{m}`" for m in modified) if modified else "none.",
        "",
        "Classification: a repository path means a byte copy (sha256-equal to that path); `generated from <rule>`",
        "means the file is produced by the named package script; `new content` means the file was written for",
        "the package and has no repository counterpart. `__pycache__`/`*.pyc` and git-ignored files are not listed.",
        "",
        "| package path | repository source / rule |",
        "|---|---|",
    ]
    for rel in files:
        lines.append(f"| `{rel}` | {classify_cell(rel, copies)} |")
    (PACKAGE / PACKAGE_MAP_NAME).write_text("\n".join(lines) + "\n", encoding="utf-8")

    files = package_files()
    (PACKAGE / MANIFEST_NAME).write_text("\n".join(manifest_lines(files)) + "\n", encoding="utf-8", newline="\n")
    log(f"wrote {BUILD_INFO_NAME}, {PACKAGE_MAP_NAME} ({len(files)} rows), {MANIFEST_NAME} "
        f"({len(files) - (1 if MANIFEST_NAME in files else 0)} entries)")


def classify_cell(rel: str, copies: dict[str, str]) -> str:
    kind = classify(rel, copies)
    if rel in copies:
        return f"`{kind}`"
    return kind


def refresh_copies(copies: dict[str, str], log=print) -> int:
    count = 0
    for dest, src in copies.items():
        target = PACKAGE / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / src, target)
        count += 1
    for dest, (source, expected) in EXTERNAL_COPIES.items():
        source_path = REPO / source
        target = PACKAGE / dest
        if not source_path.is_file():
            if target.is_file() and sha256_of(target) == expected:
                log(f"note: external source {source} absent; kept the existing {dest} (sha256 matches)")
                count += 1
                continue
            raise SystemExit(f"error: external source for {dest} not found: {source} "
                             f"(build it with: KEEP_PDF_DIR=dist sh paper/build_geo_cnn_ieee.sh)")
        actual = sha256_of(source_path)
        if actual != expected:
            raise SystemExit(f"error: external source {source} has sha256 {actual}, expected {expected}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path, target)
        count += 1
    log(f"copied {count} files ({len(copies)} repository byte copies, {len(EXTERNAL_COPIES)} external)")
    return count


def run_generators(log=print) -> list[str]:
    failures = []
    env = dict(os.environ)
    env.setdefault("OMP_NUM_THREADS", "2")
    env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    for script, args in GENERATORS:
        if not (PACKAGE / script).is_file():
            log(f"note: generator {script} not present, skipped")
            continue
        cmd = [sys.executable, script, *args]
        log(f"running: {' '.join(cmd)} (cwd {PACKAGE_NAME})")
        proc = subprocess.run(cmd, cwd=PACKAGE, env=env, capture_output=True, text=True)
        if proc.returncode != 0:
            failures.append(script)
            log(f"error: {script} exited {proc.returncode}")
            if proc.stdout.strip():
                log(proc.stdout.rstrip())
            if proc.stderr.strip():
                log(proc.stderr.rstrip())
        else:
            log(f"ok: {script}")
    return failures


def check(copies: dict[str, str], log=print) -> int:
    problems: list[str] = []
    # 1. byte copies versus their sources
    for dest, src in copies.items():
        target, source = PACKAGE / dest, REPO / src
        if not source.is_file():
            problems.append(f"source missing: {src}")
        elif not target.is_file():
            problems.append(f"copy missing: {dest}")
        elif target.stat().st_size != source.stat().st_size or sha256_of(target) != sha256_of(source):
            problems.append(f"copy differs from source: {dest} != {src}")
    for dest, (source, expected) in EXTERNAL_COPIES.items():
        target = PACKAGE / dest
        if not target.is_file():
            problems.append(f"copy missing: {dest}")
        elif sha256_of(target) != expected:
            problems.append(f"copy differs from recorded sha256: {dest} (expected {expected})")
    # 2. no stray files below the glob-root destinations
    expected_in_roots = set(copies)
    for dest_prefix, _ in GLOB_ROOTS:
        root = PACKAGE / dest_prefix
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or IGNORED_DIR_NAMES & set(path.parts) or path.suffix in IGNORED_SUFFIXES:
                continue
            rel = path.relative_to(PACKAGE).as_posix()
            if rel not in expected_in_roots:
                problems.append(f"unexpected file below copied tree: {rel}")
    # 3. MANIFEST.sha256 versus the tree
    manifest_path = PACKAGE / MANIFEST_NAME
    if not manifest_path.is_file():
        problems.append(f"{MANIFEST_NAME} missing")
    else:
        recorded = parse_manifest(manifest_path.read_text(encoding="utf-8"))
        actual = parse_manifest("\n".join(manifest_lines(package_files())))
        for rel in sorted(set(recorded) - set(actual)):
            problems.append(f"manifest lists a missing file: {rel}")
        for rel in sorted(set(actual) - set(recorded)):
            problems.append(f"file not in manifest: {rel}")
        for rel in sorted(set(actual) & set(recorded)):
            if recorded[rel] != actual[rel]:
                problems.append(f"manifest entry stale: {rel}")
    for problem in problems:
        log(problem)
    log(f"check: {len(copies) + len(EXTERNAL_COPIES)} byte copies, {len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify copies and MANIFEST.sha256 (default)")
    mode.add_argument("--refresh", action="store_true", help="re-copy, run generators, rewrite generated files")
    mode.add_argument("--manifest-only", action="store_true",
                      help="rewrite MANIFEST.sha256, PACKAGE_MAP.md and BUILD_INFO.json only")
    args = parser.parse_args(argv)
    if not (REPO / ".git").exists():
        print("error: build_package.py must run inside the repository checkout (needs git)", file=sys.stderr)
        return 2
    copies = copy_table()
    if args.refresh:
        refresh_copies(copies)
        failures = run_generators()
        write_generated(copies)
        if failures:
            print(f"refresh finished with failing generators: {', '.join(failures)}", file=sys.stderr)
            return 1
        return 0
    if args.manifest_only:
        write_generated(copies)
        return 0
    return check(copies)


if __name__ == "__main__":
    sys.exit(main())
