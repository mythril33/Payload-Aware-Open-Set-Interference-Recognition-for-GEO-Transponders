"""GEO-PUB reproduction script: comparison logic on synthetic run directories, CLI guards, real-run integration.

Nothing here trains a model or generates observations. The integration test reads
the original paper run directories (/opt/runs/geo-pub, /opt/runs/geo-pub2) and is
skipped where they do not exist (CI).
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.geo_pub_repro import compare, stages  # noqa: E402

SCRIPT = ROOT / "scripts" / "reproduce_geo_pub.py"
ENV = {"python": "3.13.18", "numpy": "2.5.5", "torch": "2.15.0+cu132", "torch_threads": 2}
CONFIG = {"protocol": "GEO-PUB/1", "arms": {"A40": {"train_groups": 40, "epochs": 10, "view": "plan_ref"},
                                            "A160": {"train_groups": 160, "epochs": 10, "view": "plan_ref"}},
          "training_seeds": [0, 1]}
FITS = ["A40-s0", "A40-s1", "A160-s0", "A160-s1"]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_script():
    spec = importlib.util.spec_from_file_location("reproduce_geo_pub_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, (dict, list)):
        data = json.dumps(data, indent=1)
    path.write_bytes(data if isinstance(data, bytes) else data.encode())
    return path


def fit_record(key: str, best_epoch: int, f1: float, runtime=ENV, model=None, outputs=None) -> dict:
    model, outputs = model or f"model {key}".encode(), outputs or f"outputs {key}".encode()
    return {"arm": key.rsplit("-s", 1)[0], "seed": int(key.rsplit("-s", 1)[1]), "checkpoint_sha256": sha(model),
            "train_outputs_sha256": sha(outputs), "thresholds": {"msp": 0.5}, "best_epoch": best_epoch,
            "calibration_acceptance": {"msp": 0.95},
            "partitions": {"train": {"n_samples": 80, "n_groups": 40, "per_class": [10] * 8}},
            "n_parameters": 1234, "best_val_macro_f1": f1, "runtime": dict(runtime),
            "history": [{"epoch": e, "train_loss": 1.0 / (e + 1), "val_macro_f1": 0.1 * e} for e in range(10)]}


@pytest.fixture
def repo(tmp_path):
    """A miniature repository with a committed GEO-PUB/1 record of four fits."""
    root = tmp_path / "repo"
    write(root / "src" / "geoml" / "train.py", "def fit(): pass\n")
    write(root / "src" / "geosim" / "dual.py", "x = 1\n")
    write(root / "src" / "geosim" / "data" / "curve.csv", "0,0\n")
    for name in ("__init__", "run", "data", "scores", "audit", "tables", "figures", "analyze", "stats"):
        write(root / "research" / "geo_pub" / f"{name}.py", f"# {name}\n")
    write(root / "research" / "geo_pub" / "PROTOCOL.md", "# protocol\n")
    write(root / "configs" / "geo_pub.json", CONFIG)
    manifest = b'{"artifacts": {}}\n'
    records = {key: fit_record(key, 7 + i, 0.7 + 0.01 * i) for i, key in enumerate(FITS)}
    freeze = {"protocol": "GEO-PUB/1", "config": CONFIG,
              "code": {"revision": "a" * 40, "src_sha256": compare.source_identity(root),
                       "geo_pub_sha256": compare.geo_pub_identity(root),
                       "config_sha256": compare.sha256_file(root / "configs" / "geo_pub.json"),
                       "protocol_sha256": compare.sha256_file(root / "research" / "geo_pub" / "PROTOCOL.md")},
              "data_manifest_sha256": sha(manifest),
              "fits": {k: {f: r[f] for f in ("checkpoint_sha256", "train_outputs_sha256", "thresholds",
                                             "calibration_acceptance", "partitions", "best_epoch",
                                             "best_val_macro_f1", "n_parameters", "runtime")}
                       for k, r in records.items()}}
    committed = root / "docs" / "results" / "geo_pub_1"
    write(committed / "FREEZE.json", freeze)
    write(committed / "data_manifest.json", manifest)
    for key in FITS:
        write(committed / "scores" / f"{key}.npz", f"scores {key}".encode())
    return root


def make_run(repo: Path, run: Path) -> Path:
    """A run directory that reproduces the committed record of ``repo`` exactly."""
    committed = repo / "docs" / "results" / "geo_pub_1"
    freeze = json.loads((committed / "FREEZE.json").read_text())
    for i, key in enumerate(FITS):
        write(run / "fits" / key / "model.pt", f"model {key}".encode())
        write(run / "fits" / key / "train_outputs.npz", f"outputs {key}".encode())
        write(run / "fits" / key / "freeze.json", fit_record(key, 7 + i, 0.7 + 0.01 * i))
        write(run / "scores" / f"{key}.npz", (committed / "scores" / f"{key}.npz").read_bytes())
    write(run / "data" / "manifest.json", (committed / "data_manifest.json").read_bytes())
    write(run / "FREEZE.json", freeze)
    write(run / "test_started", "test inference started after FREEZE.json\n")
    return run


def edit_freeze(run: Path, change) -> None:
    freeze = json.loads((run / "FREEZE.json").read_text())
    change(freeze)
    write(run / "FREEZE.json", freeze)


def snapshot(directory: Path) -> dict:
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns) for p in sorted(directory.rglob("*"))}


# ---- compare logic -----------------------------------------------------------------------------------------

def test_identical_run_is_same_bit_for_bit(repo, tmp_path):
    report = compare.compare_run(make_run(repo, tmp_path / "run"), "geo-pub-1", repo_root=repo, current_threads=2)
    assert [f["fit"] for f in report["fits"]] == FITS                      # arm order of the config, then seed
    assert {f["verdict"] for f in report["fits"]} == {"SAME"}
    assert report["fits"][0]["epochs"] == 10 and report["fits"][0]["best_epoch"] == 7
    assert report["result"] == {"fits_same": 4, "fits_total": 4, "bit_identical": True, "notes": []}
    assert report["data_manifest"]["match"] and report["configuration"]["match"]
    assert report["code"]["training_sources"] == {"total": 3, "changed": [], "missing": [], "added": [], "match": True}
    assert report["code"]["geo_pub_package"]["match"] and report["code"]["protocol_text"]["match"]
    assert report["code"]["current_checkout"]["geo_pub_package"]["match"]
    assert report["scores"] == {"total": 4, "identical": 4, "differing": [], "missing": [], "value_differences": {}}
    assert report["environment"]["run_matches_committed"] is True
    json.dumps(report, allow_nan=False)                                     # strict-JSON serialisable
    assert "RESULT: 4/4 fits reproduced bit for bit." in compare.format_terminal(report)
    assert "RESULT: 4/4 fits reproduced bit for bit." in compare.format_markdown(report)


def test_different_checkpoint_is_reported_per_fit(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    new = b"model A160-s0 retrained elsewhere"
    write(run / "fits" / "A160-s0" / "model.pt", new)
    write(run / "fits" / "A160-s0" / "freeze.json", fit_record("A160-s0", 9, 0.75, model=new))
    edit_freeze(run, lambda f: f["fits"]["A160-s0"].update(checkpoint_sha256=sha(new), best_epoch=9,
                                                            best_val_macro_f1=0.75))
    write(run / "scores" / "A160-s0.npz", b"other scores")
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    fit = next(f for f in report["fits"] if f["fit"] == "A160-s0")
    assert fit["verdict"] == "DIFFERENT" and fit["checkpoint_match"] is False and fit["train_outputs_match"] is True
    assert (fit["best_epoch"], fit["committed_best_epoch"]) == (9, 9) and fit["best_val_macro_f1"] == 0.75
    assert [f["verdict"] for f in report["fits"]].count("SAME") == 3
    assert report["scores"]["differing"] == ["A160-s0.npz"]
    assert report["result"]["fits_same"] == 3 and not report["result"]["bit_identical"]
    text = compare.format_terminal(report)
    assert "3/4 fits reproduced bit for bit; 1 DIFFERENT, 0 MISSING" in text and "differs" not in text.split("\n")[3]


def test_checkpoint_edited_after_its_record_is_different(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    write(run / "fits" / "A40-s1" / "model.pt", b"tampered")
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    assert next(f for f in report["fits"] if f["fit"] == "A40-s1")["verdict"] == "DIFFERENT"
    assert any("A40-s1: model.pt no longer matches" in n for n in report["result"]["notes"])
    trusted = compare.compare_run(run, "geo-pub-1", repo_root=repo, hash_checkpoints=False)
    assert next(f for f in trusted["fits"] if f["fit"] == "A40-s1")["verdict"] == "SAME"   # records only


def test_frozen_threshold_or_calibration_difference_is_different(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    edit_freeze(run, lambda f: f["fits"]["A40-s0"].update(thresholds={"msp": 0.99}))
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    fit = report["fits"][0]
    assert fit["fit"] == "A40-s0" and fit["verdict"] == "DIFFERENT" and fit["checkpoint_match"] is True
    assert fit["thresholds_match"] is False and fit["frozen_fields_differing"] == ["thresholds"]
    assert [f["verdict"] for f in report["fits"][1:]] == ["SAME"] * 3 and not report["result"]["bit_identical"]
    assert "0.99" not in json.dumps(report), "threshold values are compared, never copied into the report"
    assert any("A40-s0: frozen thresholds differ" in n for n in report["result"]["notes"])

    edit_freeze(run, lambda f: (f["fits"]["A40-s0"].update(thresholds={"msp": 0.5}),
                                f["fits"]["A160-s1"].update(n_parameters=999),
                                f["fits"]["A40-s1"]["calibration_acceptance"].update(msp=0.9)))
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    fits = {f["fit"]: f for f in report["fits"]}
    assert fits["A40-s0"]["verdict"] == "SAME" and fits["A40-s0"]["thresholds_match"] is True
    assert fits["A160-s1"]["frozen_fields_differing"] == ["n_parameters"] and fits["A160-s1"]["verdict"] == "DIFFERENT"
    assert fits["A40-s1"]["frozen_fields_differing"] == ["calibration_acceptance"]
    assert fits["A40-s1"]["thresholds_match"] is True


def test_threshold_difference_before_the_freeze_comes_from_the_per_fit_record(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    for name in ("FREEZE.json", "test_started"):
        (run / name).unlink()
    record = json.loads((run / "fits" / "A160-s0" / "freeze.json").read_text())
    record["partitions"]["train"]["n_groups"] = 41
    write(run / "fits" / "A160-s0" / "freeze.json", record)
    fits = {f["fit"]: f for f in compare.compare_run(run, "geo-pub-1", repo_root=repo)["fits"]}
    assert fits["A160-s0"]["verdict"] == "DIFFERENT" and fits["A160-s0"]["frozen_fields_differing"] == ["partitions"]
    assert fits["A40-s0"]["verdict"] == "SAME"


def test_absent_checkpoint_files_are_missing_not_same(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    for key in FITS:
        (run / "fits" / key / "model.pt").unlink()
    (run / "fits" / "A40-s0" / "train_outputs.npz").unlink()
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    assert {f["verdict"] for f in report["fits"]} == {"MISSING"} and not report["result"]["bit_identical"]
    first = report["fits"][0]
    assert first["files_absent"] == ["model.pt", "train_outputs.npz"] and first["checkpoint_source"] == "record"
    assert first["checkpoint_match"] is True                                # the recorded hash is still shown
    assert "0 DIFFERENT, 4 MISSING" in compare.result_line(report)
    trusted = compare.compare_run(run, "geo-pub-1", repo_root=repo, hash_checkpoints=False)
    assert {f["verdict"] for f in trusted["fits"]} == {"SAME"}            # records only, explicitly requested
    assert {f["checkpoint_source"] for f in trusted["fits"]} == {"record"}
    assert all(f["checkpoint_source"] == "file" for f in
               compare.compare_run(make_run(repo, tmp_path / "full"), "geo-pub-1", repo_root=repo)["fits"])


def test_missing_and_interrupted_fits_are_missing(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    for key in ("A160-s1", "A40-s1"):
        edit_freeze(run, lambda f, key=key: f["fits"].pop(key))
    for path in (run / "fits" / "A160-s1").iterdir():
        path.unlink()
    (run / "fits" / "A160-s1").rmdir()
    (run / "fits" / "A40-s1" / "freeze.json").unlink()                     # interrupted: model.pt without a record
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    verdicts = {f["fit"]: f["verdict"] for f in report["fits"]}
    assert verdicts == {"A40-s0": "SAME", "A40-s1": "MISSING", "A160-s0": "SAME", "A160-s1": "MISSING"}
    assert next(f for f in report["fits"] if f["fit"] == "A40-s1")["checkpoint_sha256"] is None
    assert "0 DIFFERENT, 2 MISSING" in compare.result_line(report)


def test_run_without_freeze_record_still_reports(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    for name in ("FREEZE.json", "test_started"):
        (run / name).unlink()
    for path in (run / "scores").iterdir():
        path.unlink()
    (run / "fits" / "A160-s1" / "freeze.json").unlink()
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    verdicts = [f["verdict"] for f in report["fits"]]
    assert verdicts == ["SAME", "SAME", "SAME", "MISSING"]                  # per-fit records are enough before freeze
    assert report["configuration"]["match"] is None and report["code"]["training_sources"]["match"] is None
    assert report["code"]["current_checkout"]["training_sources"]["match"] is True
    assert report["scores"]["missing"] == [f"{k}.npz" for k in sorted(FITS)] and not report["result"]["bit_identical"]
    assert any("no FREEZE.json" in n for n in report["result"]["notes"])
    assert report["environment"]["run"] == ENV                               # from the per-fit records
    compare.format_markdown(report), compare.format_terminal(report)

    empty = compare.compare_run(tmp_path / "does-not-exist", "geo-pub-1", repo_root=repo)
    assert {f["verdict"] for f in empty["fits"]} == {"MISSING"} and empty["environment"]["run"] is None
    assert empty["data_manifest"]["match"] is None and empty["result"]["fits_same"] == 0


def test_environment_mismatch_is_flagged(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    other = {**ENV, "torch": "2.15.0+cpu", "torch_threads": 4}
    edit_freeze(run, lambda f: [fit.update(runtime=other) for fit in f["fits"].values()])
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    assert report["environment"]["run_matches_committed"] is False
    assert report["environment"]["run"]["torch"] == "2.15.0+cpu"
    assert any("torch, torch_threads" in n and "9.7" in n for n in report["result"]["notes"])
    assert compare.environment_differences(ENV, {**ENV, "numpy": "2.3.0"}) == ["numpy"]
    assert compare.environment_differences(ENV, None) == []


def test_header_warns_on_environment_mismatch(repo, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(compare, "REPO_ROOT", repo)
    monkeypatch.setattr(compare, "current_environment", lambda threads=None: {**ENV, "numpy": "2.3.0",
                                                                              "torch_threads": threads})
    script.header(compare.PROTOCOLS["geo-pub-1"], script.parse_args(["--protocol", "geo-pub-1", "--out", "/x"]), False)
    out = capsys.readouterr().out
    assert "WARNING" in out and "numpy 2.3.0 vs recorded 2.5.5" in out and "section 9.7" in out
    monkeypatch.setattr(compare, "current_environment", lambda threads=None: {**ENV, "torch_threads": threads})
    script.header(compare.PROTOCOLS["geo-pub-1"], script.parse_args(["--protocol", "geo-pub-1", "--out", "/x"]), False)
    assert "matches the environment recorded" in capsys.readouterr().out


def test_geo_pub_package_analysis_only_and_training_relevant_changes(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    edit_freeze(run, lambda f: f["code"]["geo_pub_sha256"].update({"research/geo_pub/audit.py": "0" * 64,
                                                                    "research/geo_pub/posthoc.py": "1" * 64}))
    package = compare.compare_run(run, "geo-pub-1", repo_root=repo)["code"]["geo_pub_package"]
    assert package["match"] is False and package["analysis_only"] is True
    assert package["changed"] == ["research/geo_pub/audit.py"] and package["added"] == ["research/geo_pub/posthoc.py"]
    assert "analysis only" in compare.format_terminal(compare.compare_run(run, "geo-pub-1", repo_root=repo))

    edit_freeze(run, lambda f: f["code"]["geo_pub_sha256"].update({"research/geo_pub/run.py": "2" * 64}))
    package = compare.compare_run(run, "geo-pub-1", repo_root=repo)["code"]["geo_pub_package"]
    assert package["analysis_only"] is False and package["training_relevant_changed"] == ["research/geo_pub/run.py"]

    write(repo / "research" / "geo_pub" / "tables.py", "# edited after the freeze\n")
    current = compare.compare_run(run, "geo-pub-1", repo_root=repo)["code"]["current_checkout"]
    assert current["geo_pub_package"]["changed"] == ["research/geo_pub/tables.py"]
    assert current["geo_pub_package"]["analysis_only"] is True and current["training_sources"]["match"] is True


def test_training_source_change_and_revision_are_separate(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    edit_freeze(run, lambda f: (f["code"]["src_sha256"].update({"geoml/train.py": "3" * 64}),
                                f["code"].update(revision="b" * 40)))
    code = compare.compare_run(run, "geo-pub-1", repo_root=repo)["code"]
    assert code["training_sources"]["changed"] == ["geoml/train.py"] and code["training_sources"]["match"] is False
    assert code["revision"] == {"run": "b" * 40, "committed": "a" * 40, "match": False}


def test_header_does_not_claim_a_match_when_a_version_is_unknown(repo, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(compare, "REPO_ROOT", repo)
    monkeypatch.setattr(compare, "current_environment", lambda threads=None: {**ENV, "torch": None,
                                                                              "torch_threads": threads})
    script.header(compare.PROTOCOLS["geo-pub-1"], script.parse_args(["--protocol", "geo-pub-1", "--out", "/x"]), False)
    out = capsys.readouterr().out
    assert "matches the environment recorded" not in out
    assert "WARNING: could not determine torch" in out and "torch 2.15.0+cu132" in out
    monkeypatch.setattr(compare, "current_environment", lambda threads=None: {**ENV, "torch": None, "numpy": "2.3.0",
                                                                              "torch_threads": threads})
    script.header(compare.PROTOCOLS["geo-pub-1"], script.parse_args(["--protocol", "geo-pub-1", "--out", "/x"]), False)
    out = capsys.readouterr().out
    assert "numpy 2.3.0 vs recorded 2.5.5" in out and "torch unknown vs recorded 2.15.0+cu132" in out


def test_identity_helpers_reproduce_the_runner_code_identity():
    """compare.source_identity / geo_pub_identity must equal what geoml.experiment and research.geo_pub.run record."""
    import shutil
    if shutil.which("git") is None:
        pytest.skip("git is not available (geoml.experiment._source_identity needs it)")
    sys.path.insert(0, str(ROOT / "src"))
    from geoml.experiment import _source_identity
    from research.geo_pub import run as runner
    assert compare.source_identity(ROOT) == _source_identity()["files_sha256"]
    own = {str(p.relative_to(runner.ROOT)): runner.sha(p) for p in sorted((runner.ROOT / "research" / "geo_pub").glob("*.py"))}
    assert compare.geo_pub_identity(ROOT) == own
    identity = runner.code_identity()
    assert identity["src_sha256"] == compare.source_identity(ROOT)
    assert identity["geo_pub_sha256"] == compare.geo_pub_identity(ROOT)
    assert identity["protocol_sha256"] == compare.sha256_file(ROOT / compare.PROTOCOLS["geo-pub-1"].protocol_text)
    assert identity["config_sha256"] == compare.sha256_file(ROOT / compare.PROTOCOLS["geo-pub-1"].config)


def test_load_fit_histories(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    (run / "fits" / "A40-s1" / "freeze.json").unlink()
    histories = compare.load_fit_histories(run)
    assert sorted(histories) == sorted(FITS)
    assert len(histories["A40-s0"]["history"]) == 10 and histories["A40-s0"]["history"][0]["epoch"] == 0
    assert histories["A40-s0"]["best_epoch"] == 7 and histories["A40-s0"]["runtime"] == ENV
    assert histories["A40-s1"] == {"history": None, "best_epoch": None, "best_val_macro_f1": None, "runtime": None}
    assert compare.load_fit_histories(tmp_path / "nothing") == {}


def test_analysis_headline_is_compared_when_present(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    summary = {"seed_mean": {"A40": {"test_id": {"accuracy": {"mean": 0.67}, "msp|pooled|auroc": {"mean": 0.68}}}}}
    write(repo / "docs" / "results" / "geo_pub_1" / "summary.json", summary)
    changed = copy.deepcopy(summary)
    changed["seed_mean"]["A40"]["test_id"]["accuracy"]["mean"] = 0.61
    write(run / "analysis" / "summary.json", changed)
    rows = compare.compare_run(run, "geo-pub-1", repo_root=repo)["analysis"]["headline"]
    assert [(r["quantity"], r["match"]) for r in rows] == [("accuracy", False), ("msp|pooled|auroc", True)]


# ---- stage orchestration ------------------------------------------------------------------------------------

def test_stage_commands_follow_the_documented_cli(tmp_path):
    out = tmp_path / "run"
    one = {s: stages.stage_command("geo-pub-1", s, out, workers=3, threads=2, python="py") for s in stages.STAGES[:-1]}
    assert one["generate"] == ["py", "-m", "research.geo_pub.run", "generate", "--out", str(out), "--workers", "3"]
    assert one["fit"] == ["py", "-m", "research.geo_pub.run", "fit", "--out", str(out), "--threads", "2"]
    assert one["analyze"] == ["py", "-m", "research.geo_pub.analyze", "--run", str(out), "--out", str(out / "analysis")]
    two = stages.stage_command("geo-pub-2", "test", out, python="py")
    assert two[-2:] == ["--config", "configs/geo_pub2.json"]
    assert stages.stage_command("geo-pub-2", "analyze", out, python="py")[2] == "research.geo_pub.analyze2"
    assert stages.stage_command("geo-pub-1", "fit", out, arms=["A40"], config="/c.json", python="py")[-4:] == [
        "--config", "/c.json", "--arms", "A40"]
    env = stages.subprocess_env(2)
    assert env["PYTHONPATH"].split(":")[:2] == [str(ROOT / "src"), str(ROOT)] and env["PYTHONUNBUFFERED"] == "1"


def test_resume_skips_only_what_the_runner_would_refuse(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    assert all(stages.skip_reason(s, out) is None for s in stages.STAGES[:-1])
    (out / "FREEZE.json").write_text("{}")
    assert "refuses to fit" in stages.skip_reason("fit", out) and stages.skip_reason("freeze", out) is None
    (out / "test_started").write_text("x")
    assert "refuses to rewrite" in stages.skip_reason("freeze", out)
    assert stages.skip_reason("test", out) is None and stages.skip_reason("generate", out) is None
    (out / "FREEZE.json").unlink()
    with pytest.raises(RuntimeError):
        stages.skip_reason("freeze", out)
    assert "cannot be resumed" in stages.resume_problem(out)


def test_test_stage_is_skipped_only_when_every_frozen_fit_has_its_score_table(tmp_path):
    out = tmp_path / "run"
    write(out / "FREEZE.json", {"fits": {"A40-s0": {}, "A40-s1": {}}})
    assert stages.skip_reason("test", out) is None
    write(out / "scores" / "A40-s0.npz", b"x")
    assert stages.skip_reason("test", out) is None                         # one table still to compute
    write(out / "scores" / "A40-s1.npz", b"x")
    assert "no test work" in stages.skip_reason("test", out)
    write(out / "FREEZE.json", {"fits": {}})
    assert stages.skip_reason("test", out) is None


def test_fit_partition_is_disjoint_and_complete():
    config = json.loads((ROOT / "configs" / "geo_pub.json").read_text())
    for jobs in (1, 2, 3, 10):
        groups = stages.partition_arms(config, jobs)
        flat = [arm for group in groups for arm in group]
        assert sorted(flat) == sorted(config["arms"]) and len(flat) == len(set(flat)) and len(groups) <= jobs


def test_pipeline_streams_stages_and_stops_at_first_failure(tmp_path, monkeypatch, capsys):
    script = load_script()

    def fake(protocol_key, stage, out, **kwargs):
        code = 5 if stage == "fit" else 0
        return [sys.executable, "-c", f"import sys; print('{stage} output line'); sys.exit({code})"]
    monkeypatch.setattr(stages, "stage_command", fake)
    out = tmp_path / "rerun"
    assert script.main(["--protocol", "geo-pub-1", "--out", str(out), "--no-color"]) == 1
    text = capsys.readouterr().out
    assert "[1/6] generate" in text and "      generate output line" in text and "[2/6] fit" in text
    assert "ERROR: stage 'fit' failed with exit code 5" in text and "[3/6]" not in text
    assert json.loads((out / stages.MARKER).read_text())["protocol"] == "geo-pub-1"
    assert stages.marker_problem(out, "geo-pub-2", None) and stages.marker_problem(out, "geo-pub-1", None) is None


def test_relative_config_is_resolved_against_the_callers_cwd(tmp_path, monkeypatch):
    script = load_script()
    seen = []
    monkeypatch.setattr(stages, "run_commands", lambda commands, env, **kw: seen.extend(commands) or 0)
    monkeypatch.setattr(compare, "compare_run", lambda *a, **k: (_ for _ in ()).throw(SystemExit(0)))
    work = tmp_path / "work"
    write(work / "smoke.json", CONFIG)
    monkeypatch.chdir(work)
    with pytest.raises(SystemExit):
        script.main(["--protocol", "geo-pub-1", "--out", str(tmp_path / "rerun"), "--config", "smoke.json",
                     "--stages", "generate,fit", "--no-color"])
    configs = {command[command.index("--config") + 1] for command in seen}
    assert configs == {str((work / "smoke.json").resolve())} and len(seen) == 2
    assert json.loads((tmp_path / "rerun" / stages.MARKER).read_text())["config"] == str((work / "smoke.json").resolve())


def test_unresumable_directory_is_refused_before_any_stage(tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(stages, "run_commands", lambda *a, **k: pytest.fail("no stage may run"))
    out = tmp_path / "rerun"
    write(out / stages.MARKER, {"protocol": "geo-pub-1", "config": "configs/geo_pub.json"})
    write(out / "scores" / "A40-s0.npz", b"x")
    assert script.main(["--protocol", "geo-pub-1", "--out", str(out), "--no-color"]) == 2
    captured = capsys.readouterr()
    assert "cannot be resumed" in captured.err and "[1/6]" not in captured.out


def test_completed_run_reenters_without_rerunning_test(tmp_path, monkeypatch, capsys):
    script = load_script()
    ran = []

    def fake(protocol_key, stage, out, **kwargs):
        ran.append(stage)
        return [sys.executable, "-c", "pass"]
    monkeypatch.setattr(stages, "stage_command", fake)
    monkeypatch.setattr(compare, "compare_run", lambda *a, **k: (_ for _ in ()).throw(SystemExit(0)))
    out = tmp_path / "rerun"
    write(out / stages.MARKER, {"protocol": "geo-pub-1", "config": "configs/geo_pub.json"})
    write(out / "FREEZE.json", {"fits": {"A40-s0": {}}})
    write(out / "test_started", "x")
    write(out / "scores" / "A40-s0.npz", b"x")
    with pytest.raises(SystemExit):
        script.main(["--protocol", "geo-pub-1", "--out", str(out), "--no-color"])
    assert ran == ["generate", "analyze"]
    assert "[4/6] test  skipped: every fit in FREEZE.json already has its score table" in capsys.readouterr().out


# ---- CLI guards and --compare-only ---------------------------------------------------------------------------

@pytest.mark.parametrize("target", ["runs/geo-pub-rerun", "docs/results/geo_pub_1", "docs/results/new", "."])
def test_cli_refuses_outputs_inside_the_repository(target, capsys):
    script = load_script()
    out = ROOT / target
    existed = out.exists()
    assert script.main(["--protocol", "geo-pub-1", "--out", str(out)]) == 2
    err = capsys.readouterr().err
    assert "REFUSED" in err and ("docs/results" in err if target.startswith("docs/results") else "repository" in err)
    assert out.exists() == existed


def test_cli_refuses_symlink_into_docs_results_and_report_dir_in_repo(tmp_path, capsys):
    script = load_script()
    link = tmp_path / "innocent"
    link.symlink_to(ROOT / "docs" / "results")
    assert script.main(["--protocol", "geo-pub-1", "--out", str(link / "rerun")]) == 2
    assert "docs/results" in capsys.readouterr().err
    assert script.main(["--protocol", "geo-pub-1", "--out", str(tmp_path / "run"), "--compare-only",
                        "--report-dir", str(ROOT / "docs" / "results" / "geo_pub_1")]) == 2
    assert script.main(["--protocol", "geo-pub-1", "--out", str(tmp_path / "x"), "--report-dir", str(ROOT)]) == 2
    assert not (tmp_path / "x").exists()


def test_cli_refuses_to_resume_into_an_unmarked_run(repo, tmp_path, capsys):
    script = load_script()
    run = make_run(repo, tmp_path / "original")
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run)]) == 2
    assert "not started by this script" in capsys.readouterr().err
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--report-only"]) == 2
    assert not (run / stages.MARKER).exists() and not (run / "reproduction_report.json").exists()


@pytest.mark.parametrize("mode", ["--compare-only", "--report-only"])
def test_report_dir_inside_an_unmarked_run_is_refused(repo, tmp_path, mode, capsys):
    script = load_script()
    run = make_run(repo, tmp_path / "original")
    before = snapshot(run)
    for target in (run, run / "scores", run / "fits" / "A40-s0", run / "new" / "reports"):
        assert script.main(["--protocol", "geo-pub-1", "--out", str(run), mode, "--report-dir", str(target)]) == 2
        assert "REFUSED" in capsys.readouterr().err
    other = make_run(repo, tmp_path / "other-original")                   # report dir in a different original run
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), mode, "--report-dir",
                        str(other / "reports")]) == 2
    assert "did not start" in capsys.readouterr().err
    assert snapshot(run) == before and not (other / "reports").exists()
    assert script.main(["--protocol", "geo-pub-1", "--out", str(tmp_path / "fresh"),
                        "--report-dir", str(run / "reports")]) == 2      # pipeline runs too
    assert not (tmp_path / "fresh").exists() and snapshot(run) == before


def test_report_dir_inside_a_marked_run_is_allowed(repo, tmp_path, monkeypatch):
    script = load_script()
    monkeypatch.setattr(compare, "REPO_ROOT", repo)
    run = make_run(repo, tmp_path / "rerun")
    write(run / stages.MARKER, {"protocol": "geo-pub-1", "config": "configs/geo_pub.json"})
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--compare-only", "--report-dir",
                        str(run / "reports"), "--no-color"]) == 0
    assert (run / "reports" / "reproduction_report.json").is_file()
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--report-only", "--no-color"]) == 0
    assert (run / "reproduction_report.md").is_file()


def test_compare_only_end_to_end_writes_nothing_into_the_run(repo, tmp_path, monkeypatch, capsys):
    script = load_script()
    monkeypatch.setattr(compare, "REPO_ROOT", repo)
    run = make_run(repo, tmp_path / "run")
    before = snapshot(run)
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--compare-only", "--no-color"]) == 0
    text = capsys.readouterr().out
    assert "[6/6] compare" in text and "RESULT: 4/4 fits reproduced bit for bit." in text and "[1/6]" not in text
    assert snapshot(run) == before

    reports = tmp_path / "reports"
    write(run / "fits" / "A40-s0" / "model.pt", b"changed")
    before = snapshot(run)
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--compare-only", "--report-dir",
                        str(reports), "--strict"]) == 3
    assert snapshot(run) == before
    report = json.loads((reports / "reproduction_report.json").read_text())
    assert report["result"]["fits_same"] == 3 and report["fits"][0]["verdict"] == "DIFFERENT"
    assert "3/4 fits reproduced bit for bit" in (reports / "reproduction_report.md").read_text()
    assert script.main(["--protocol", "geo-pub-1", "--out", str(run), "--compare-only", "--report-dir",
                        str(reports)]) == 0                                 # differences alone are not a failure


# ---- integration with the original paper runs ----------------------------------------------------------------

REAL_RUNS = {"geo-pub-1": (Path("/opt/runs/geo-pub"), 18), "geo-pub-2": (Path("/opt/runs/geo-pub2"), 6)}


@pytest.mark.parametrize("key", sorted(REAL_RUNS))
def test_original_paper_runs_reproduce_the_committed_record(key, capsys):
    run, n = REAL_RUNS[key]
    if not (run / "FREEZE.json").exists():
        pytest.skip(f"{run} (original paper run directory) is not available on this machine")
    before = snapshot(run)
    script = load_script()
    assert script.main(["--protocol", key, "--out", str(run), "--compare-only", "--strict", "--no-color"]) == 0
    assert f"RESULT: {n}/{n} fits reproduced bit for bit." in capsys.readouterr().out
    report = compare.compare_run(run, key)
    assert [f["verdict"] for f in report["fits"]] == ["SAME"] * n and report["result"]["bit_identical"]
    assert report["scores"]["identical"] == n and report["data_manifest"]["match"]
    assert report["code"]["training_sources"]["match"] and report["code"]["current_checkout"]["training_sources"]["match"]
    assert snapshot(run) == before


def _score_table(path, values):
    import numpy as np
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, scorers=np.array(["msp", "knn_k1"]), test_id__scores=np.asarray(values, dtype=float),
             test_id__family=np.array(["clean", "cw"]))


def test_rounding_level_score_difference_is_reported_without_values(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    committed = repo / "docs" / "results" / "geo_pub_1" / "scores" / "A160-s0.npz"
    _score_table(committed, [[0.5, 0.25], [0.75, 0.125]])
    _score_table(run / "scores" / "A160-s0.npz", [[0.5, 0.25 + 2.0 ** -54], [0.75, 0.125]])
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    diff = report["scores"]["value_differences"]["A160-s0.npz"]
    assert diff["float_entries_differing"] == 1 and diff["scorer_columns"] == ["knn_k1"]
    assert diff["arrays_with_other_differences"] == [] and 0 < diff["max_abs_difference"] < 1e-15
    assert compare.rounding_only(report["scores"]) and not report["result"]["bit_identical"]
    text = compare.format_terminal(report)
    assert "differ only by floating-point rounding" in text and "not bit-identical" in text
    assert "0.25" not in json.dumps(report["scores"])                     # no score value is copied


def test_real_score_difference_is_not_called_rounding(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    committed = repo / "docs" / "results" / "geo_pub_1" / "scores" / "A160-s0.npz"
    _score_table(committed, [[0.5, 0.25], [0.75, 0.125]])
    _score_table(run / "scores" / "A160-s0.npz", [[0.5, 0.3], [0.75, 0.125]])
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    assert not compare.rounding_only(report["scores"])
    text = compare.format_terminal(report)
    assert "floating-point rounding" not in text and "not all identical" in text


def test_unreadable_score_table_is_not_comparable(repo, tmp_path):
    run = make_run(repo, tmp_path / "run")
    write(run / "scores" / "A160-s0.npz", b"other scores")
    report = compare.compare_run(run, "geo-pub-1", repo_root=repo)
    assert report["scores"]["value_differences"] == {"A160-s0.npz": None}
    assert not compare.rounding_only(report["scores"])
