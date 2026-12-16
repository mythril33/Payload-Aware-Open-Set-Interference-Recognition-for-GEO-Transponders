"""Subprocess orchestration of the existing GEO-PUB stage commands.

The stages are the documented command lines (research/geo_pub/PROTOCOL.md and
PROTOCOL2.md, "Stages"/"Reproduction"); nothing here imports or reimplements
the runner. Re-entry relies on the runner's own behaviour, read from
``research/geo_pub/run.py`` and ``data.py``:

* ``generate``: artifacts already in ``data/manifest.json`` with the same
  request are skipped; a different request or a changed simulator is refused.
* ``fit``: refused once ``FREEZE.json`` exists ("already frozen"); otherwise
  fits whose ``fits/<fit>/freeze.json`` exists are skipped and an interrupted
  fit (no ``freeze.json``) is refitted from scratch.
* ``freeze``: refused once ``test_started`` or ``scores/`` exists; before that
  it re-verifies every checkpoint and rewrites ``FREEZE.json``.
* ``test``: refused unless ``FREEZE.json`` matches the current configuration,
  code identity (including the git revision) and data manifest; score tables
  that already exist are skipped.
* ``analyze``: reads ``FREEZE.json`` and ``scores/`` only and rewrites its
  output directory.

On re-entry this module therefore skips ``fit`` when ``FREEZE.json`` exists and
``freeze`` when test inference has started: exactly the states in which the
runner itself would refuse them, so no guard is bypassed. ``test`` is skipped
when every fit listed in ``FREEZE.json`` already has its ``scores/<fit>.npz``:
the runner would do no test work then, but it would still refuse with "code
changed after the freeze" after any later commit, because the code identity
includes the git revision. Every other stage is re-invoked and decides for
itself. A directory with test output but no ``FREEZE.json`` cannot be resumed
and is refused before any stage runs (``resume_problem``).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

from .compare import PROTOCOLS, REPO_ROOT, current_environment

STAGES = ("generate", "fit", "freeze", "test", "analyze", "compare")
RUNNER = "research.geo_pub.run"
MARKER = "reproduction_run.json"
MARKER_SCHEMA = "GEO-PUB-reproduction-run/1"
ANALYSIS_DIR = "analysis"


def output_refusal(path, repo_root=REPO_ROOT):
    """Reason why ``path`` must not receive any output, or None. Symlinks are resolved first."""
    resolved = Path(path).expanduser().resolve()
    repo = Path(repo_root).resolve()
    results = repo / "docs" / "results"
    if resolved == results or results in resolved.parents:
        return (f"{resolved} is inside docs/results, the committed evidence of the paper; "
                "reproduction output must never be written there")
    if resolved == repo or repo in resolved.parents:
        return (f"{resolved} is inside the repository ({repo}); generated data, checkpoints and reports "
                "must stay outside Git. Choose a directory outside the repository, e.g. ~/geo_pub_rerun")
    return None


def looks_like_run(directory) -> bool:
    """Whether ``directory`` holds GEO-PUB runner output (a freeze record, test output or a fit)."""
    directory = Path(directory)
    if (directory / "FREEZE.json").exists() or (directory / "test_started").exists():
        return True
    fits = directory / "fits"
    try:
        return fits.is_dir() and any((fit / "freeze.json").exists() or (fit / "model.pt").exists()
                                     for fit in fits.iterdir() if fit.is_dir())
    except OSError:
        return False


def foreign_run_refusal(path):
    """Reason why ``path`` is, or lies inside, a run directory that this script did not start, or None.

    A directory counts as a run directory when it holds ``FREEZE.json``, ``test_started`` or a
    ``fits/<fit>/`` directory with ``freeze.json`` or ``model.pt``; it is this script's own only when it
    also holds the ``reproduction_run.json`` marker. Original paper runs (e.g. /opt/runs/geo-pub) are
    therefore never written into.
    """
    resolved = Path(path).expanduser().resolve()
    for directory in (resolved, *resolved.parents):
        if not directory.is_dir():
            continue
        if looks_like_run(directory) and not (directory / MARKER).exists():
            where = "is" if directory == resolved else "lies inside"
            return (f"{resolved} {where} the run directory {directory}, which this script did not start "
                    f"(no {MARKER}); an original run directory is never written into. Choose a separate "
                    "directory outside it")
    return None


def stage_command(protocol_key: str, stage: str, out, *, workers: int = 4, threads: int = 2, config=None,
                  arms=None, python: str = sys.executable) -> list:
    """The command line of one stage. ``config`` replaces the protocol's configuration (smoke tests only)."""
    protocol = PROTOCOLS[protocol_key]
    out = str(Path(out))
    config_args = ["--config", str(config)] if config else list(protocol.stage_args)
    if stage == "generate":
        return [python, "-m", RUNNER, "generate", "--out", out, "--workers", str(workers), *config_args]
    if stage in ("fit", "freeze", "test"):
        command = [python, "-m", RUNNER, stage, "--out", out, "--threads", str(threads), *config_args]
        if stage == "fit" and arms:
            command += ["--arms", *arms]
        return command
    if stage == "analyze":
        return [python, "-m", protocol.analyze_module, "--run", out, "--out", str(Path(out) / ANALYSIS_DIR)]
    raise ValueError(f"{stage} is not a subprocess stage")


def subprocess_env(threads: int, repo_root=REPO_ROOT) -> dict:
    """Environment of every stage: unbuffered output, repository sources importable.

    OMP_NUM_THREADS / OPENBLAS_NUM_THREADS default to ``--threads`` as in the
    repository's documented commands; values already set by the user are kept.
    """
    env = dict(os.environ)
    paths = [str(Path(repo_root) / "src"), str(repo_root)]
    if env.get("PYTHONPATH"):
        paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(paths)
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault("OMP_NUM_THREADS", str(threads))
    env.setdefault("OPENBLAS_NUM_THREADS", str(threads))
    return env


def skip_reason(stage: str, out):
    """Why the runner would refuse ``stage`` in ``out`` because it is already complete, or None to run it."""
    out = Path(out)
    frozen, started = (out / "FREEZE.json").exists(), (out / "test_started").exists() or (out / "scores").exists()
    if stage == "fit" and frozen:
        return "FREEZE.json exists: every fit was recorded and the runner refuses to fit after the freeze"
    if stage == "freeze" and started:
        if not frozen:
            raise RuntimeError(f"{out} has test output but no FREEZE.json; this directory cannot be resumed")
        return "test inference has started: the runner refuses to rewrite the freeze record"
    if stage == "test" and frozen:
        fits = (_read_json(out / "FREEZE.json") or {}).get("fits")
        if isinstance(fits, dict) and fits and all((out / "scores" / f"{key}.npz").is_file() for key in fits):
            return ("every fit in FREEZE.json already has its score table: the runner would do no test work "
                    "(and refuses after any later commit, since the freeze binds the git revision)")
    return None


def resume_problem(out):
    """Why the pipeline cannot run in ``out`` at all (checked before anything is written), or None."""
    out = Path(out)
    started = (out / "test_started").exists() or (out / "scores").exists()
    if started and not (out / "FREEZE.json").exists():
        return (f"{out} has test output (test_started or scores/) but no FREEZE.json; this directory cannot be "
                "resumed. Start again in a fresh directory")
    return None


def _read_json(path: Path):
    try:
        value = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def partition_arms(config: dict, jobs: int) -> list:
    """Split the arms over ``jobs`` concurrent fit processes, balancing training-group x epoch cost."""
    arms = config["arms"]
    jobs = max(1, min(jobs, len(arms)))
    loads, groups = [0] * jobs, [[] for _ in range(jobs)]
    for name in sorted(arms, key=lambda a: -arms[a]["train_groups"] * arms[a]["epochs"]):
        target = loads.index(min(loads))
        groups[target].append(name)
        loads[target] += arms[name]["train_groups"] * arms[name]["epochs"]
    order = list(arms)
    return [sorted(group, key=order.index) for group in groups if group]


def run_commands(commands: list, env: dict, cwd=REPO_ROOT, log=print, indent: str = "      ") -> int:
    """Run commands concurrently, streaming every output line with ``indent``; return the first non-zero code."""
    lock = threading.Lock()
    processes = [subprocess.Popen(command, cwd=str(cwd), env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, bufsize=1) for command in commands]

    def pump(process):
        for line in process.stdout:
            with lock:
                log(indent + line.rstrip("\n"))

    threads = [threading.Thread(target=pump, args=(p,), daemon=True) for p in processes]
    for thread in threads:
        thread.start()
    codes = []
    try:
        for process, thread in zip(processes, threads):
            codes.append(process.wait())
            thread.join()
    except KeyboardInterrupt:
        for process in processes:
            process.terminate()
        raise
    return next((code for code in codes if code), 0)


def marker_problem(out, protocol_key: str, config) -> str | None:
    """Whether ``out`` may be (re)used by a reproduction pipeline run; returns a refusal reason or None."""
    out = Path(out)
    if not out.exists():
        return None
    if not out.is_dir():
        return f"{out} exists and is not a directory"
    marker = out / MARKER
    if not marker.exists():
        if any(out.iterdir()):
            return (f"{out} is not empty and was not started by this script (no {MARKER}); it may be an original "
                    "run. Use --compare-only to compare it, or choose a fresh directory")
        return None
    try:
        record = json.loads(marker.read_text())
    except ValueError:
        return f"{marker} is unreadable; choose a fresh directory"
    expected = str(Path(config).resolve()) if config else PROTOCOLS[protocol_key].config
    if record.get("protocol") != protocol_key or record.get("config") != expected:
        return (f"{out} was started for protocol {record.get('protocol')!r} with configuration "
                f"{record.get('config')!r}; this invocation asks for {protocol_key!r} with {expected!r}")
    return None


def write_marker(out, protocol_key: str, config, threads: int, argv: list) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    marker = out / MARKER
    if marker.exists():
        return
    record = {"schema": MARKER_SCHEMA, "protocol": protocol_key,
              "config": str(Path(config).resolve()) if config else PROTOCOLS[protocol_key].config,
              "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "environment": current_environment(threads), "command": argv,
              "note": "written by scripts/reproduce_geo_pub.py; marks this directory as a reproduction run"}
    marker.write_text(json.dumps(record, indent=1) + "\n")
