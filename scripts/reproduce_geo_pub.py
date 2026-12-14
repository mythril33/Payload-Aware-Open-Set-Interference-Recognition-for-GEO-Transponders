#!/usr/bin/env python3
"""Rerun a GEO-PUB training campaign from scratch and compare it bit for bit with the committed record.

    python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out ~/geo_pub_rerun
    python scripts/reproduce_geo_pub.py --protocol geo-pub-2 --out ~/geo_pub2_rerun
    python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out /opt/runs/geo-pub --compare-only

Stages (each one is the documented command of research/geo_pub, run as a subprocess):
[1/6] generate, [2/6] fit, [3/6] freeze, [4/6] test, [5/6] analyze, [6/6] compare.

The output directory must lie outside the repository; nothing is ever written to
docs/results. Rerunning the same command resumes an interrupted run: the
runner's own guards decide what is skipped (see research/geo_pub_repro/stages.py).
``--compare-only`` runs no stage and writes nothing unless ``--report-dir`` is
given; a report directory inside a run directory that this script did not
start is refused, so an original run directory is never modified. Bit-identical checkpoints
are expected only in the environment recorded in the committed FREEZE.json
(paper section 9.7). FIOT-CNN/2 (third-party laboratory data) is not covered.

Exit status: 0 when the requested stages and the comparison ran (even if fits
differ); 1 when a stage failed; 2 when the request was refused; 3 with
``--strict`` when the run is not bit-identical to the committed record.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from research.geo_pub_repro import compare, stages  # noqa: E402

PIPELINE = stages.STAGES[:-1]


def _utf8() -> bool:
    return (getattr(sys.stdout, "encoding", "") or "").lower().replace("-", "") == "utf8"


def _say(message: str = "") -> None:
    print(message, flush=True)


def _refuse(message: str) -> int:
    print(f"REFUSED: {message}", file=sys.stderr, flush=True)
    return 2


def _duration(seconds: float) -> str:
    minutes, seconds = divmod(int(round(seconds)), 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes:02d}m {seconds:02d}s" if hours else f"{minutes}m {seconds:02d}s"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--protocol", choices=sorted(compare.PROTOCOLS), required=True)
    parser.add_argument("--out", type=Path, required=True,
                        help="run directory outside the repository (created if absent; reused to resume)")
    parser.add_argument("--workers", type=int, default=4, help="processes for observation generation (default 4)")
    parser.add_argument("--threads", type=int, default=2,
                        help="torch threads per fit/test process (default 2, the value recorded in the paper runs)")
    parser.add_argument("--fit-jobs", type=int, default=1,
                        help="concurrent fit processes, arms split between them (default 1; each uses --threads)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--compare-only", action="store_true",
                      help="run no stage; compare an existing run directory (writes only to --report-dir)")
    mode.add_argument("--report-only", action="store_true",
                      help="run no stage; rewrite the report files of a run started by this script")
    mode.add_argument("--stages", help=f"comma-separated subset of {','.join(PIPELINE)} (compare always runs)")
    parser.add_argument("--report-dir", type=Path,
                        help="where reproduction_report.{json,md} go (default: --out for pipeline runs; "
                             "nothing is written with --compare-only unless this is given)")
    parser.add_argument("--strict", action="store_true", help="exit 3 unless the run is bit-identical")
    parser.add_argument("--config", type=Path,
                        help="alternative runner configuration (smoke tests only; the comparison is then not meaningful)")
    parser.add_argument("--no-color", action="store_true")
    return parser.parse_args(argv)


def header(protocol, args, color: bool) -> None:
    dot = " · " if _utf8() else " | "
    env = compare.current_environment(args.threads)
    committed = compare.committed_environment(args.protocol, repo_root=compare.REPO_ROOT)
    _say(f"{protocol.name} reproduction{dot}environment: python {env['python']}{dot}numpy {env['numpy']}"
         f"{dot}torch {env['torch']}{dot}threads {env['torch_threads']}")
    record = f"{protocol.results}/FREEZE.json"
    if committed is None:
        _say(f"environment check: no environment is recorded in {record}")
        return
    differences = compare.environment_differences(env, committed)
    unknown = [k for k in compare.RUNTIME_KEYS if env.get(k) is None and committed.get(k) is not None]
    if not differences and not unknown:
        _say(f"environment check: matches the environment recorded in {record}")
        return
    if unknown and not differences:
        warning = (f"WARNING: could not determine {', '.join(unknown)} in this environment (recorded in {record}: "
                   + ", ".join(f"{k} {committed[k]}" for k in unknown) + "); the environment cannot be confirmed "
                   "to match, so bit-identical checkpoints are not guaranteed (paper section 9.7).")
        _say(f"\033[33m{warning}\033[0m" if color else warning)
        return
    detail = ", ".join([f"{k} {env[k]} vs recorded {committed[k]}" for k in differences]
                       + [f"{k} unknown vs recorded {committed[k]}" for k in unknown])
    warning = (f"WARNING: this environment differs from the one recorded in {record} ({detail}). "
               "Training still runs, but bit-identical checkpoints are NOT expected: across software "
               "environments the fits differ numerically (paper section 9.7). Compare the results qualitatively.")
    _say(f"\033[33m{warning}\033[0m" if color else warning)


def stage_title(index: int, name: str, color: bool, detail: str = "") -> None:
    label = f"[{index}/{len(stages.STAGES)}] {name}"
    _say((f"\033[1;34m{label}\033[0m" if color else label) + (f"  {detail}" if detail else ""))


def run_pipeline(args, protocol, out: Path, selected: list, color: bool) -> int:
    config_path = args.config.resolve() if args.config else REPO / protocol.config
    config = json.loads(config_path.read_text())
    env = stages.subprocess_env(args.threads)
    times = " × " if _utf8() else " x "
    for index, name in enumerate(PIPELINE, start=1):
        if name not in selected:
            stage_title(index, name, color, "not requested")
            continue
        reason = stages.skip_reason(name, out)
        if reason:
            stage_title(index, name, color, f"skipped: {reason}")
            continue
        if name == "fit":
            n_arms, n_seeds = len(config["arms"]), len(config["training_seeds"])
            groups = stages.partition_arms(config, args.fit_jobs)
            detail = f"({n_arms * n_seeds} fits: {n_arms} arms{times}{n_seeds} seeds"
            detail += f"; {len(groups)} concurrent processes)" if len(groups) > 1 else ")"
            commands = [stages.stage_command(args.protocol, "fit", out, threads=args.threads, config=args.config,
                                             arms=group if len(groups) > 1 else None) for group in groups]
        else:
            detail = {"analyze": f"(summary.json to {out / stages.ANALYSIS_DIR})"}.get(name, "")
            commands = [stages.stage_command(args.protocol, name, out, workers=args.workers, threads=args.threads,
                                             config=args.config)]
        stage_title(index, name, color, detail)
        started = time.monotonic()
        code = stages.run_commands(commands, env, log=_say)
        if code:
            _say(f"ERROR: stage '{name}' failed with exit code {code}; no later stage was run. Fix the cause "
                 "and rerun the same command: completed work is kept and the runner's own checks decide what "
                 "is redone.")
            return 1
        _say(f"      {name} finished in {_duration(time.monotonic() - started)}")
    return 0


def write_reports(report: dict, report_dir: Path) -> tuple:
    report_dir.mkdir(parents=True, exist_ok=True)
    json_path, md_path = report_dir / "reproduction_report.json", report_dir / "reproduction_report.md"
    json_path.write_text(json.dumps(report, indent=1, allow_nan=False) + "\n")
    md_path.write_text(compare.format_markdown(report))
    return md_path, json_path


def main(argv=None) -> int:
    args = parse_args(argv)
    protocol = compare.PROTOCOLS[args.protocol]
    color = not args.no_color and sys.stdout.isatty()
    out = args.out.expanduser().resolve()
    refusal = stages.output_refusal(out)
    if refusal:
        return _refuse(f"--out {refusal}")
    if args.threads < 1 or args.workers < 1 or args.fit_jobs < 1:
        return _refuse("--threads, --workers and --fit-jobs must be positive")
    if args.config:
        if not args.config.expanduser().is_file():
            return _refuse(f"--config {args.config} does not exist")
        # Every stage runs with cwd = repository root: hand it the absolute path resolved from the caller's cwd.
        args.config = args.config.expanduser().resolve()
    pipeline = not (args.compare_only or args.report_only)
    selected = list(PIPELINE)
    if args.stages:
        selected = [s.strip() for s in args.stages.split(",") if s.strip() and s.strip() != "compare"]
        unknown = [s for s in selected if s not in PIPELINE]
        if unknown:
            return _refuse(f"unknown stage(s) {', '.join(unknown)}; choose from {', '.join(PIPELINE)}")

    report_dir = args.report_dir.expanduser().resolve() if args.report_dir else None
    if args.report_only and report_dir is None:
        if not (out / stages.MARKER).exists():
            return _refuse(f"{out} was not started by this script (no {stages.MARKER}); --report-only writes "
                           "into it only in that case. Pass --report-dir to write the report elsewhere")
        report_dir = out
    if pipeline:
        problem = (stages.marker_problem(out, args.protocol, args.config) or stages.foreign_run_refusal(out)
                   or stages.resume_problem(out))
        if problem:
            return _refuse(problem)
        report_dir = report_dir or out
    if report_dir is not None:
        refusal = stages.output_refusal(report_dir)
        if refusal:
            return _refuse(f"--report-dir {refusal}")
        if (not pipeline and (report_dir == out or out in report_dir.parents)
                and not (out / stages.MARKER).exists()):
            return _refuse(f"--report-dir {report_dir} lies in {out}, which this script did not start (no "
                           f"{stages.MARKER}); --compare-only/--report-only never write into such a directory. "
                           "Choose a report directory outside it")
        refusal = stages.foreign_run_refusal(report_dir)
        if refusal:
            return _refuse(f"--report-dir {refusal}")
    if not pipeline and not out.is_dir():
        return _refuse(f"{out} is not a directory; --compare-only/--report-only need an existing run directory")

    header(protocol, args, color)
    if args.config:
        _say(f"smoke configuration {args.config}: the comparison with {protocol.results} is not meaningful")
    if pipeline:
        stages.write_marker(out, args.protocol, args.config, args.threads, sys.argv if argv is None else list(argv))
        code = run_pipeline(args, protocol, out, selected, color)
        if code:
            return code
    else:
        _say(f"{'compare-only' if args.compare_only else 'report-only'}: no stage is run; "
             f"{out} is only read")

    stage_title(len(stages.STAGES), "compare", color, f"against the committed record {protocol.results}/")
    report = compare.compare_run(out, args.protocol, repo_root=compare.REPO_ROOT, current_threads=args.threads)
    _say()
    _say("\n".join("      " + line if line else "" for line in
                   compare.format_terminal(report, color=color, ellipsis="…" if _utf8() else "...").splitlines()))
    if report_dir is not None:
        md_path, json_path = write_reports(report, report_dir)
        _say(f"report: {md_path}  {json_path}")
    else:
        _say("report: not written (--compare-only without --report-dir leaves every directory untouched)")
    if args.strict and not report["result"]["bit_identical"]:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
