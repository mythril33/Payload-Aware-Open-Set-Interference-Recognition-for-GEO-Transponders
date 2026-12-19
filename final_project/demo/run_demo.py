#!/usr/bin/env python3
"""One-command, deterministic demo of the EE581 ``final_project/`` package.

    python demo/run_demo.py              verify inputs, run the action, compare with the stored output
    python demo/run_demo.py --figures    ... and regenerate the GEO-PUB figures, compare their sha256
    python demo/run_demo.py --self-test  print manifest counts and environment versions, no action
    python demo/run_demo.py --record     (builder only) write the expected-output artefacts; refuses to
                                         overwrite existing artefacts unless --force is given

The script resolves ROOT as the parent directory of ``demo/`` (``final_project/``), changes into it
and therefore works from any current directory and from an extracted archive without ``.git``.
It needs only numpy, scipy and matplotlib (checked before anything else; torch is never imported;
no network, no git).

Steps of the plain demo:

1. Every entry of ``demo/input_manifest.json`` is verified: sha256 and size of each file; for the
   24 per-fit score tables (``results/raw_seed_outputs/geo_pub_{1,2}/scores/*.npz``) also the array
   names, shapes and dtypes read with ``numpy.load(..., allow_pickle=False)``.
2. Action: the repository's own evidence audit is run in a subprocess, inside the package::

       python -m research.geo_pub.audit --results results/raw_seed_outputs/geo_pub_1 \\
           --paper paper/source/geo_cnn_paper.md

   (cwd = ROOT, OMP_NUM_THREADS=2, PYTHONHASHSEED=0).  The audit recomputes every metric of
   ``summary.json`` from the committed score tables, checks the freeze identities of the copied
   configuration, protocol text, execution code and simulator sources, and checks that every
   generated table row appears verbatim in the manuscript copy.  The GEO-PUB/2 audit cannot run
   inside the package because ``audit.py`` resolves the GEO-PUB/1 development artefacts at the
   fixed repository path ``docs/results/geo_pub_1``; it is run from the repository root only.
3. The captured stdout of the action is compared with ``demo/expected_output.txt`` after a
   platform normalisation: CRLF -> LF, trailing whitespace removed, and backslashes replaced by
   forward slashes (the frozen audit prints its ``--paper`` argument as a ``Path``, which Windows
   renders as ``paper\\source\\geo_cnn_paper.md``; the content is otherwise identical).  On a
   mismatch the demo prints a unified diff and writes ``demo/last_run_stdout.txt`` and
   ``demo/last_run_stderr.txt`` for diagnosis.

Exit codes: 0 ok, 2 input mismatch, 3 output (or figure) mismatch, 4 missing dependency.

stdout layout of a passing run (deterministic; the machine-specific root path goes to stderr)::

    inputs: <n> entries verified (<k> score tables, <m> arrays)
    <stdout of the action, verbatim>
    DEMO PASS sha256=<sha256 of the action stdout>
    [--figures: one line per figure, then "FIGURES PASS ..."]
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = "demo"
INPUT_MANIFEST = f"{DEMO_DIR}/input_manifest.json"
EXPECTED_OUTPUT = f"{DEMO_DIR}/expected_output.txt"
EXPECTED_OUTPUT_SHA = f"{DEMO_DIR}/expected_output.sha256"
EXPECTED_FIGURES_SHA = f"{DEMO_DIR}/expected_figures.sha256"
OUT_FIGURES = f"{DEMO_DIR}/out_figures"
LAST_STDOUT = f"{DEMO_DIR}/last_run_stdout.txt"
LAST_STDERR = f"{DEMO_DIR}/last_run_stderr.txt"
GENERATED = (INPUT_MANIFEST, EXPECTED_OUTPUT, EXPECTED_OUTPUT_SHA, EXPECTED_FIGURES_SHA)
MANIFEST_FORMAT = "final_project-demo-input-manifest/1"

EXIT_OK, EXIT_INPUT, EXIT_OUTPUT, EXIT_DEPENDENCY = 0, 2, 3, 4
DEPENDENCIES = ("numpy", "scipy", "matplotlib")
PIP_HINT = "python -m pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2"

# The demo action (argument list after the interpreter), run with cwd = ROOT.
ACTION = ["-m", "research.geo_pub.audit",
          "--results", "results/raw_seed_outputs/geo_pub_1",
          "--paper", "paper/source/geo_cnn_paper.md"]

# Figure regeneration: the committed PNGs of docs/figures/geo_pub_1 (including the FIOT-CNN/2
# figure) and docs/figures/geo_pub_2 were drawn by research/geo_pub/figures.py from the stored
# summaries; the row layout is the module's default, the `_column` variants come from
# `--layout column` (paper/README.md).  Each job: (figures.py arguments, layout, package directory
# that holds the committed counterpart of its PNGs).
FIGURE_JOBS = (
    (("--geo", "results/raw_seed_outputs/geo_pub_1/summary.json",
      "--fiot", "results/raw_seed_outputs/fiot_cnn2_2026-12-08.json"), "row", "figures/geo_pub_1"),
    (("--geo", "results/raw_seed_outputs/geo_pub_1/summary.json",
      "--fiot", "results/raw_seed_outputs/fiot_cnn2_2026-12-08.json"), "column", "figures/geo_pub_1"),
    (("--geo2", "results/raw_seed_outputs/geo_pub_2/summary.json"), "row", "figures/geo_pub_2"),
    (("--geo2", "results/raw_seed_outputs/geo_pub_2/summary.json"), "column", "figures/geo_pub_2"),
)
FIGURE_NAMES = {
    ("--geo", "row"): ("geo_pub_scores_by_family", "geo_pub_training_size", "geo_pub_payload_shift",
                       "geo_pub_plan_input", "fiot_cnn2_leave_one_class_out"),
    ("--geo2", "row"): ("geo_pub2_training_length",),
}

# Inputs of the demo.  Protocol files are listed per results directory; the code files the audit
# hashes (research/geo_pub/*.py, src/**) and the simulator files bound by the data manifest are
# taken from the copied FREEZE.json / data_manifest.json when the manifest is recorded.
RESULT_DIRS = ("results/raw_seed_outputs/geo_pub_1", "results/raw_seed_outputs/geo_pub_2")
RESULT_FILES = ("FREEZE.json", "summary.json", "tables.md", "data_manifest.json", "posthoc.json")
FIXED_INPUTS = (
    "configs/geo_pub.json",
    "configs/geo_pub2.json",
    "research/__init__.py",
    "research/geo_pub/PROTOCOL.md",
    "paper/source/geo_cnn_paper.md",
    "results/raw_seed_outputs/fiot_cnn2_2026-12-08.json",
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def say(text: str = "") -> None:
    sys.stdout.write(text + "\n")
    sys.stdout.flush()


def warn(text: str) -> None:
    sys.stderr.write(text + "\n")
    sys.stderr.flush()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def is_score_table(rel: str) -> bool:
    return rel.endswith(".npz") and "/scores/" in rel


def subprocess_env() -> dict:
    env = dict(os.environ)
    env.update({"OMP_NUM_THREADS": "2", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "MPLBACKEND": "Agg"})
    # PYTHONUTF8=1: the frozen audit reads tables.md and the manuscript with the locale default
    # encoding; on a Windows console that is cp1252 and both files contain UTF-8 characters.
    return env


def check_dependencies() -> None:
    missing = [name for name in DEPENDENCIES if importlib.util.find_spec(name) is None]
    if missing:
        warn("missing dependency: " + ", ".join(missing))
        warn(f"The demo needs numpy, scipy and matplotlib (no torch). Install them into the active "
             f"interpreter ({sys.executable}) with:\n    {PIP_HINT}")
        sys.exit(EXIT_DEPENDENCY)


def versions() -> dict:
    out = {"python": platform.python_version(), "platform": platform.platform()}
    for name in DEPENDENCIES:
        try:
            out[name] = importlib.import_module(name).__version__
        except Exception as exc:  # pragma: no cover - reported, not hidden
            out[name] = f"import failed: {exc}"
    return out


def load_json(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def read_manifest() -> dict:
    path = ROOT / INPUT_MANIFEST
    if not path.is_file():
        warn(f"input manifest missing: {INPUT_MANIFEST} (produced by `python demo/run_demo.py --record`)")
        sys.exit(EXIT_INPUT)
    manifest = load_json(INPUT_MANIFEST)
    if manifest.get("format") != MANIFEST_FORMAT:
        warn(f"input manifest has unexpected format {manifest.get('format')!r}; expected {MANIFEST_FORMAT!r}")
        sys.exit(EXIT_INPUT)
    return manifest


# ---------------------------------------------------------------------------
# input manifest
# ---------------------------------------------------------------------------
def array_summary(path: Path) -> dict:
    import numpy as np
    with np.load(path, allow_pickle=False) as npz:
        return {name: {"shape": [int(n) for n in npz[name].shape], "dtype": npz[name].dtype.str}
                for name in sorted(npz.files)}


def describe(rel: str) -> dict:
    path = ROOT / rel
    entry = {"path": rel, "sha256": sha256_file(path), "size": path.stat().st_size}
    if is_score_table(rel):
        entry["arrays"] = array_summary(path)
    return entry


def input_paths() -> list[str]:
    """Every file the demo reads, relative to ROOT with '/' separators, sorted."""
    paths = set(FIXED_INPUTS)
    for results in RESULT_DIRS:
        paths.update(f"{results}/{name}" for name in RESULT_FILES)
        paths.update(f"{results}/scores/{p.name}" for p in sorted((ROOT / results / "scores").glob("*.npz")))
        freeze = load_json(f"{results}/FREEZE.json")
        paths.update(freeze["code"]["geo_pub_sha256"])                     # research/geo_pub/<file>
        paths.update(f"src/{name}" for name in freeze["code"]["src_sha256"])
        paths.update(f"src/geosim/{name}" for name in load_json(f"{results}/data_manifest.json")["generator_sha256"])
    missing = sorted(p for p in paths if not (ROOT / p).is_file())
    if missing:
        raise SystemExit("cannot record: input files missing from the package: " + ", ".join(missing))
    return sorted(paths)


def build_manifest() -> dict:
    entries = [describe(rel) for rel in input_paths()]
    tables = [e for e in entries if "arrays" in e]
    return {
        "format": MANIFEST_FORMAT,
        "root": ROOT.name,
        "description": "sha256 and size of every file read by demo/run_demo.py; array names, shapes and "
                       "dtypes of the per-fit score tables (numpy.load, allow_pickle=False)",
        "action": [Path(sys.executable).name] + ACTION,
        "recorded_with": versions(),
        "counts": {"entries": len(entries), "score_tables": len(tables),
                   "arrays": sum(len(e["arrays"]) for e in tables),
                   "bytes": sum(e["size"] for e in entries)},
        "entries": entries,
    }


def verify_manifest(manifest: dict) -> tuple[list[str], dict]:
    import numpy as np
    problems: list[str] = []
    counts = {"entries": 0, "score_tables": 0, "arrays": 0}
    for entry in manifest["entries"]:
        rel = entry["path"]
        path = ROOT / rel
        counts["entries"] += 1
        if not path.is_file():
            problems.append(f"{rel}: missing")
            continue
        size = path.stat().st_size
        if size != entry["size"]:
            problems.append(f"{rel}: size {size} != recorded {entry['size']}")
        digest = sha256_file(path)
        if digest != entry["sha256"]:
            problems.append(f"{rel}: sha256 {digest} != recorded {entry['sha256']}")
        if "arrays" in entry:
            counts["score_tables"] += 1
            try:
                with np.load(path, allow_pickle=False) as npz:
                    names = sorted(npz.files)
                    if names != sorted(entry["arrays"]):
                        problems.append(f"{rel}: array names {names} != recorded {sorted(entry['arrays'])}")
                    for name in names:
                        if name not in entry["arrays"]:
                            continue
                        counts["arrays"] += 1
                        arr = npz[name]
                        want = entry["arrays"][name]
                        if list(arr.shape) != list(want["shape"]) or arr.dtype.str != want["dtype"]:
                            problems.append(f"{rel}: array {name} shape {list(arr.shape)} dtype {arr.dtype.str} "
                                            f"!= recorded shape {want['shape']} dtype {want['dtype']}")
            except Exception as exc:
                problems.append(f"{rel}: cannot read as a score table: {exc}")
    return problems, counts


def verify_inputs_or_exit(manifest: dict) -> None:
    problems, counts = verify_manifest(manifest)
    if problems:
        say("INPUT MISMATCH")
        for problem in problems:
            say("  " + problem)
        sys.exit(EXIT_INPUT)
    say(f"inputs: {counts['entries']} entries verified ({counts['score_tables']} score tables, "
        f"{counts['arrays']} arrays)")


# ---------------------------------------------------------------------------
# action and comparison
# ---------------------------------------------------------------------------
def run_action() -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable] + ACTION, cwd=ROOT, capture_output=True, text=True,
                          env=subprocess_env())


def normalise_output(text: str) -> str:
    """Platform-independent form of the action's stdout: LF line endings, no trailing whitespace,
    forward slashes.  Windows renders the audit's ``Path`` argument with backslashes."""
    lines = [line.rstrip().replace("\\", "/") for line in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def write_last_run(proc: subprocess.CompletedProcess) -> None:
    for rel, text in ((LAST_STDOUT, proc.stdout), (LAST_STDERR, proc.stderr)):
        try:
            (ROOT / rel).write_bytes(text.encode("utf-8", "replace"))
        except OSError as exc:  # read-only media: diagnosis file is optional
            warn(f"could not write {rel}: {exc}")


def unified_diff(actual: str, expected: str, limit: int = 40) -> str:
    diff = difflib.unified_diff(expected.splitlines(), actual.splitlines(), "expected_output.txt",
                                "actual stdout", lineterm="", n=1)
    lines = list(diff)
    if len(lines) > limit:
        lines = lines[:limit] + [f"... ({len(lines) - limit} more diff lines; full stdout in {LAST_STDOUT})"]
    return "\n".join(lines)


def first_difference(actual: str, expected: str) -> str:
    got, want = actual.splitlines(), expected.splitlines()
    for i, (a, b) in enumerate(zip(got, want), start=1):
        if a != b:
            return f"line {i}:\n  expected: {b}\n  actual:   {a}"
    if len(got) != len(want):
        i = min(len(got), len(want)) + 1
        extra = got[i - 1] if len(got) > len(want) else want[i - 1]
        side = "actual has extra" if len(got) > len(want) else "expected has extra"
        return f"line {i}: {side} line: {extra}"
    return "contents differ only in line endings or trailing bytes"


def run_demo_action_or_exit() -> None:
    expected_path = ROOT / EXPECTED_OUTPUT
    if not expected_path.is_file():
        warn(f"expected output missing: {EXPECTED_OUTPUT} (produced by `python demo/run_demo.py --record`)")
        sys.exit(EXIT_OUTPUT)
    expected = normalise_output(expected_path.read_bytes().decode("utf-8"))
    proc = run_action()
    sys.stdout.write(proc.stdout)
    sys.stdout.flush()
    if proc.returncode != 0:
        write_last_run(proc)
        say(f"DEMO FAIL: action exited {proc.returncode} (stderr saved to {LAST_STDERR})")
        warn(proc.stderr[-4000:])
        sys.exit(EXIT_OUTPUT)
    actual = normalise_output(proc.stdout)
    if actual != expected:
        write_last_run(proc)
        say("OUTPUT MISMATCH: " + first_difference(actual, expected))
        say(unified_diff(actual, expected))
        say(f"(actual stdout saved to {LAST_STDOUT}, stderr to {LAST_STDERR})")
        sys.exit(EXIT_OUTPUT)
    say(f"DEMO PASS sha256={sha256_bytes(actual.encode('utf-8'))}")


# ---------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------
def figure_commands() -> list[tuple[list[str], list[tuple[str, str]]]]:
    """(figures.py argument list, [(regenerated PNG, committed PNG), ...]) for every job."""
    jobs = []
    for args, layout, committed_dir in FIGURE_JOBS:
        argv = ["-m", "research.geo_pub.figures", *args, "--out", OUT_FIGURES]
        if layout == "column":
            argv += ["--layout", "column"]
        suffix = "_column" if layout == "column" else ""
        pairs = [(f"{OUT_FIGURES}/{name}{suffix}.png", f"{committed_dir}/{name}{suffix}.png")
                 for name in FIGURE_NAMES[(args[0], "row")]]
        jobs.append((argv, pairs))
    return jobs


def regenerate_figures() -> list[tuple[str, str, str]]:
    """Run every figure job; return [(regenerated PNG, committed PNG, sha256 of the regenerated PNG)]."""
    out_dir = ROOT / OUT_FIGURES
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("*.png"):
        stale.unlink()
    rows = []
    for argv, pairs in figure_commands():
        proc = subprocess.run([sys.executable] + argv, cwd=ROOT, capture_output=True, text=True,
                              env=subprocess_env())
        if proc.returncode != 0:
            say(f"FIGURES FAIL: `python {' '.join(argv)}` exited {proc.returncode}")
            warn(proc.stderr[-4000:])
            sys.exit(EXIT_OUTPUT)
        for regenerated, committed in pairs:
            path = ROOT / regenerated
            if not path.is_file():
                say(f"FIGURES FAIL: {regenerated} was not produced")
                sys.exit(EXIT_OUTPUT)
            rows.append((regenerated, committed, sha256_file(path)))
    return rows


def committed_status(committed: str, digest: str) -> str:
    path = ROOT / committed
    if not path.is_file():
        return "committed-missing"
    return "identical" if sha256_file(path) == digest else "differs"


def parse_figures_sha(text: str) -> dict[str, tuple[str, str, str]]:
    """regenerated path -> (sha256, committed path, recorded committed match)."""
    table = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, regenerated, committed, match = line.split()
        table[regenerated] = (digest, committed, match)
    return table


def image_shape(path: Path) -> tuple:
    import matplotlib.image
    return tuple(int(n) for n in matplotlib.image.imread(str(path)).shape)


def check_figures_or_exit() -> None:
    expected_path = ROOT / EXPECTED_FIGURES_SHA
    if not expected_path.is_file():
        warn(f"expected figure hashes missing: {EXPECTED_FIGURES_SHA} (produced by `--record`)")
        sys.exit(EXIT_OUTPUT)
    recorded = parse_figures_sha(expected_path.read_text(encoding="utf-8"))
    rows = regenerate_figures()
    say(f"figures: regenerated {len(rows)} PNG files in {OUT_FIGURES} "
        f"({len(FIGURE_JOBS)} runs of research.geo_pub.figures; PDFs are written alongside and not compared)")
    identical, toolchain, failed = 0, 0, 0
    for regenerated, committed, digest in rows:
        record = recorded.get(regenerated)
        if record is None:
            say(f"figure {regenerated}: not in {EXPECTED_FIGURES_SHA}")
            failed += 1
            continue
        want_digest, want_committed, want_match = record
        status = committed_status(committed, digest)
        if digest == want_digest:
            identical += 1
            say(f"figure {regenerated}: identical to recorded sha256; committed {committed}: {status}")
            continue
        # The hash differs from the record: matplotlib output is not stable across toolchain versions.
        got_shape = image_shape(ROOT / regenerated)
        if (ROOT / committed).is_file():
            ref_shape = image_shape(ROOT / committed)
            same_shape = got_shape == ref_shape
            say(f"figure {regenerated}: regenerated, hash differs (toolchain); image shape {got_shape} "
                f"{'matches' if same_shape else 'DIFFERS FROM'} committed {committed} {ref_shape}")
        else:
            same_shape = False
            say(f"figure {regenerated}: regenerated, hash differs (toolchain); committed {committed} missing, "
                f"image shape {got_shape} cannot be compared")
        if same_shape:
            toolchain += 1
        else:
            failed += 1
    if failed:
        say(f"FIGURES FAIL {failed} of {len(rows)} figures (identical {identical}, toolchain-only differences {toolchain})")
        sys.exit(EXIT_OUTPUT)
    if toolchain:
        say(f"FIGURES PASS WITH TOOLCHAIN DIFFERENCES: {identical} identical, {toolchain} regenerated with a "
            f"different hash but the committed image shape (recorded with matplotlib "
            f"{read_recorded_version(expected_path.read_text(encoding='utf-8'))}; "
            f"this run: matplotlib {versions()['matplotlib']})")
    else:
        say(f"FIGURES PASS {identical}/{len(rows)} identical to the recorded sha256")


def read_recorded_version(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# recorded with"):
            return line.split("matplotlib", 1)[-1].strip() or "NOT STATED"
    return "NOT STATED"


def write_figures_sha(rows: list[tuple[str, str, str]]) -> None:
    env = versions()
    lines = [
        "# final_project demo: sha256 of the PNG files regenerated by `python demo/run_demo.py --figures`",
        f"# recorded with python {env['python']} numpy {env['numpy']} matplotlib {env['matplotlib']}",
        "# fields: sha256  regenerated-path  committed-path  committed-match (identical | differs | committed-missing)",
        "# committed-match says whether the regenerated PNG was byte-identical to the committed copy under figures/",
    ]
    for i, (argv, _) in enumerate(figure_commands(), start=1):
        lines.append(f"# job {i}: python {' '.join(argv)}")
    for regenerated, committed, digest in rows:
        lines.append(f"{digest}  {regenerated}  {committed}  {committed_status(committed, digest)}")
    (ROOT / EXPECTED_FIGURES_SHA).write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


# ---------------------------------------------------------------------------
# modes
# ---------------------------------------------------------------------------
def record(force: bool) -> None:
    existing = [rel for rel in GENERATED if (ROOT / rel).exists()]
    if existing and not force:
        warn("refusing to overwrite recorded artefacts (use --force): " + ", ".join(existing))
        sys.exit(EXIT_OUTPUT)
    manifest = build_manifest()
    (ROOT / INPUT_MANIFEST).write_bytes((json.dumps(manifest, indent=2, sort_keys=False) + "\n").encode("utf-8"))
    problems, counts = verify_manifest(manifest)
    if problems:
        raise SystemExit("manifest written but does not verify: " + "; ".join(problems))
    say(f"recorded {INPUT_MANIFEST}: {counts['entries']} entries ({counts['score_tables']} score tables, "
        f"{counts['arrays']} arrays)")
    proc = run_action()
    if proc.returncode != 0:
        warn(proc.stderr[-4000:])
        raise SystemExit(f"action exited {proc.returncode}; nothing recorded for the output")
    output = normalise_output(proc.stdout).encode("utf-8")
    (ROOT / EXPECTED_OUTPUT).write_bytes(output)
    digest = sha256_bytes(output)
    (ROOT / EXPECTED_OUTPUT_SHA).write_bytes(f"{digest}  expected_output.txt\n".encode("utf-8"))
    say(f"recorded {EXPECTED_OUTPUT} ({len(output)} bytes, sha256={digest}) and {EXPECTED_OUTPUT_SHA}")
    rows = regenerate_figures()
    write_figures_sha(rows)
    matches = sum(committed_status(committed, digest) == "identical" for _, committed, digest in rows)
    say(f"recorded {EXPECTED_FIGURES_SHA}: {len(rows)} PNG files regenerated in {OUT_FIGURES}, "
        f"{matches} byte-identical to the committed copies under figures/")


def self_test() -> None:
    manifest = read_manifest()
    tables = [e for e in manifest["entries"] if "arrays" in e]
    say(f"root: {ROOT.name}")
    say(f"manifest: {len(manifest['entries'])} entries, {len(tables)} score tables, "
        f"{sum(len(e['arrays']) for e in tables)} arrays, {sum(e['size'] for e in manifest['entries'])} bytes")
    for rel in (EXPECTED_OUTPUT, EXPECTED_OUTPUT_SHA, EXPECTED_FIGURES_SHA):
        path = ROOT / rel
        say(f"{rel}: {'present, ' + str(path.stat().st_size) + ' bytes' if path.is_file() else 'MISSING'}")
    if (ROOT / EXPECTED_FIGURES_SHA).is_file():
        say(f"recorded figures: {len(parse_figures_sha((ROOT / EXPECTED_FIGURES_SHA).read_text(encoding='utf-8')))}")
    say("action: python " + " ".join(ACTION))
    env = versions()
    say("recorded with: " + ", ".join(f"{k} {v}" for k, v in manifest.get("recorded_with", {}).items()))
    say("this environment: " + ", ".join(f"{k} {v}" for k, v in env.items()))
    say("self-test OK (no action run)")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--figures", action="store_true", help="also regenerate the GEO-PUB figures and compare")
    parser.add_argument("--self-test", action="store_true", help="print manifest counts and versions, run nothing")
    parser.add_argument("--record", action="store_true", help="builder only: write the expected artefacts")
    parser.add_argument("--force", action="store_true", help="with --record: overwrite existing artefacts")
    args = parser.parse_args(argv)
    check_dependencies()
    os.chdir(ROOT)
    warn(f"final_project demo root: {ROOT}")
    if args.self_test:
        self_test()
        return EXIT_OK
    if args.record:
        record(args.force)
        return EXIT_OK
    verify_inputs_or_exit(read_manifest())
    run_demo_action_or_exit()
    if args.figures:
        check_figures_or_exit()
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
