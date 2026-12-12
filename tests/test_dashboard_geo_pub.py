"""The read-only "GEO-PUB training" dashboard page: committed-only mode, a synthetic run directory, the real paper
runs when present, and the absence of any control that could start a process or write a file."""
import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"
sys.path[:0] = [str(DASHBOARD), str(ROOT / "src"), str(ROOT)]

from streamlit.testing.v1 import AppTest  # noqa: E402

from geodash import geo_pub_runs as G  # noqa: E402

PREAMBLE = f"import sys; sys.path[:0] = [{str(DASHBOARD)!r}, {str(ROOT / 'src')!r}, {str(ROOT)!r}]\n"
SCRIPT = PREAMBLE + "from ui import geo_pub; geo_pub.render()"
PAPER_RUNS = {"geo-pub-1": Path("/opt/runs/geo-pub"), "geo-pub-2": Path("/opt/runs/geo-pub2")}
COMMITTED = {key: json.loads((ROOT / f"docs/results/geo_pub_{key[-1]}/FREEZE.json").read_text()) for key in PAPER_RUNS}


@pytest.fixture
def no_defaults(monkeypatch):
    """No environment variable and no known paper-run directory: the page starts in committed-only mode."""
    for name in G.ENV_RUN_DIR.values():
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(G, "KNOWN_RUN_DIRS", {})
    return monkeypatch


def _run(**session):
    at = AppTest.from_string(SCRIPT, default_timeout=240)
    for key, value in session.items():
        at.session_state[key] = value
    return at.run()


def _texts(at, *kinds):
    return [str(element.value) for kind in kinds for element in getattr(at, kind)]


def _images(at):
    return at.get("image")


def _fits_table(at):
    return next(frame.value for frame in at.dataframe if "matches committed FREEZE.json" in frame.value.columns)


def _set_run_dir(at, protocol_key, path):
    at.text_input(key=f"geo-pub-run-dir-{protocol_key}").set_value(str(path)).run()
    return at


def _snapshot(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): (p.stat().st_size, p.stat().st_mtime_ns,
                                             hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None)
            for p in sorted(root.rglob("*"))}


def _history(epochs, best):
    return [{"epoch": e, "train_loss": 1.5 / (e + 1), "val_macro_f1": 0.9 if e == best else 0.5 + 0.01 * e}
            for e in range(epochs)]


def _synthetic_run(root: Path) -> Path:
    """GEO-PUB/1-shaped run: A320 records equal to the committed ones (checkpoint files absent), one A40 fit with a
    different checkpoint, one interrupted A40 fit (directory without freeze.json); no FREEZE.json, no scores."""
    committed = COMMITTED["geo-pub-1"]["fits"]
    fits = root / "fits"
    for seed in range(3):
        name = f"A320-s{seed}"
        record = {k: committed[name][k] for k in ("checkpoint_sha256", "train_outputs_sha256", "best_epoch",
                                                  "best_val_macro_f1", "runtime", "thresholds",
                                                  "calibration_acceptance", "partitions", "n_parameters")}
        record.update(arm="A320", seed=seed, train_config={"center_loss_weight": 0.0, "plan_consistency": False},
                      history=_history(10, committed[name]["best_epoch"]))
        (fits / name).mkdir(parents=True)
        (fits / name / "freeze.json").write_text(json.dumps(record))
    (fits / "A40-s0").mkdir()
    (fits / "A40-s0" / "model.pt").write_bytes(b"not the committed checkpoint")
    frozen = {k: committed["A40-s0"][k] for k in ("thresholds", "calibration_acceptance", "partitions", "n_parameters")}
    (fits / "A40-s0" / "freeze.json").write_text(json.dumps({
        "arm": "A40", "seed": 0, "checkpoint_sha256": hashlib.sha256(b"not the committed checkpoint").hexdigest(),
        "train_outputs_sha256": "0" * 64, "best_epoch": 3, "best_val_macro_f1": 0.5, "history": _history(10, 3),
        "train_config": {"center_loss_weight": 0.0, "plan_consistency": False}, **frozen}))
    (fits / "A40-s1").mkdir()
    return root


# ---- pure helpers ----------------------------------------------------------------------------------------

def test_validate_run_dir_accepts_only_directories_with_fits_or_a_freeze(tmp_path):
    assert G.validate_run_dir("") == (None, None)
    assert G.validate_run_dir("   ") == (None, None)
    assert G.validate_run_dir(str(tmp_path / "absent"))[1].endswith("does not exist")
    (tmp_path / "file.txt").write_text("x")
    assert G.validate_run_dir(str(tmp_path / "file.txt"))[1].endswith("is not a directory")
    assert "neither fits/ nor FREEZE.json" in G.validate_run_dir(str(tmp_path))[1]
    (tmp_path / "fits").mkdir()
    assert G.validate_run_dir(str(tmp_path)) == (tmp_path.resolve(), None)
    only_freeze = tmp_path / "frozen"
    only_freeze.mkdir()
    (only_freeze / "FREEZE.json").write_text("{}")
    assert G.validate_run_dir(str(only_freeze)) == (only_freeze.resolve(), None)


def test_default_run_dir_prefers_the_environment_then_an_existing_known_directory(tmp_path):
    known = {"geo-pub-1": str(tmp_path), "geo-pub-2": str(tmp_path / "absent")}
    assert G.default_run_dir("geo-pub-1", environ={}, known=known) == str(tmp_path)
    assert G.default_run_dir("geo-pub-2", environ={}, known=known) == ""
    assert G.default_run_dir("geo-pub-2", environ={"GEO_PUB2_RUN_DIR": "/x"}, known=known) == "/x"
    assert G.default_run_dir("geo-pub-1", environ={"GEO_PUB_RUN_DIR": " /y "}, known=known) == "/y"


def test_the_run_signature_changes_when_a_fit_record_changes(tmp_path):
    run = _synthetic_run(tmp_path / "run")
    before = G.run_dir_signature(run)
    (run / "fits" / "A40-s1" / "freeze.json").write_text("{}")
    assert G.run_dir_signature(run) != before


def test_a320_check_counts_an_absent_geo_pub_1_checkpoint_as_not_comparable(tmp_path):
    committed2 = COMMITTED["geo-pub-2"]["fits"]
    report2 = {"run_dir": "/somewhere", "fits": [
        {"fit": f"A320-s{s}", "arm": "A320", "checkpoint_sha256": committed2[f"A320-s{s}"]["checkpoint_sha256"],
         "checkpoint_source": "file"} for s in range(3)]}
    partial = tmp_path / "g1partial"
    (partial / "fits" / "A40-s0").mkdir(parents=True)
    check = G.a320_check(report2, partial)
    assert (check["same"], check["different"], check["not_comparable"], check["total"]) == (0, 0, 3, 3)
    assert not check["all_match"] and [s["match"] for s in check["seeds"]] == [None] * 3
    (partial / "fits" / "A320-s1").mkdir()
    (partial / "fits" / "A320-s1" / "model.pt").write_bytes(b"another checkpoint")
    check = G.a320_check(report2, partial)
    assert (check["same"], check["different"], check["not_comparable"]) == (0, 1, 2)
    report2["fits"][0]["checkpoint_source"] = "record"                    # GEO-PUB/2 file absent: not comparable
    assert G.a320_check(report2, None)["not_comparable"] == 1 and G.a320_check(report2, None)["same"] == 2


def test_the_page_report_skips_the_runs_analysis_summary(tmp_path):
    run = _synthetic_run(tmp_path / "run")
    (run / "analysis").mkdir()
    (run / "analysis" / "summary.json").write_text((ROOT / "docs/results/geo_pub_1/summary.json").read_text())
    report = G.run_report(run, "geo-pub-1")
    assert report["analysis"] is None
    text = json.dumps(report)
    assert "test_id" not in text and "seed_mean" not in text
    for fit in COMMITTED["geo-pub-1"]["fits"].values():                  # frozen values are compared, never copied
        for value in list(fit["thresholds"].values()) + list(fit["calibration_acceptance"].values()):
            assert json.dumps(value) not in text


def test_committed_rows_follow_the_protocol_arm_order_and_carry_only_selection_summaries():
    rows = G.committed_rows("geo-pub-1")
    assert [r["fit"] for r in rows][:4] == ["A40-s0", "A40-s1", "A40-s2", "A160-s0"]
    assert len(rows) == 18 and len(G.committed_rows("geo-pub-2")) == 6
    assert set(rows[0]) == {"fit", "arm", "seed", "selected epoch", "val macro-F1", "checkpoint sha256", "environment"}
    a320 = next(r for r in rows if r["fit"] == "A320-s1")
    assert a320["selected epoch"] == COMMITTED["geo-pub-1"]["fits"]["A320-s1"]["best_epoch"]
    assert a320["checkpoint sha256"] == COMMITTED["geo-pub-1"]["fits"]["A320-s1"]["checkpoint_sha256"][:12]


# ---- the page ---------------------------------------------------------------------------------------------

def test_committed_only_mode_shows_freeze_summaries_and_says_curves_need_a_run_directory(no_defaults):
    at = _run()
    assert [str(e.value) for e in at.exception] == []
    assert at.title[0].value == "GEO-PUB training"
    assert ("Reads saved records only. Nothing is trained, started or changed from this page. Simulated data."
            in _texts(at, "caption"))
    info = " ".join(_texts(at, "info"))
    assert "Per-epoch histories are not stored in the repository" in info
    assert "scripts/reproduce_geo_pub.py" in info
    assert not _images(at), "no curve can be drawn without a run directory"
    frame = next(f.value for f in at.dataframe)
    assert list(frame["fit"]) == [r["fit"] for r in G.committed_rows("geo-pub-1")]
    assert list(frame.columns) == ["fit", "selected epoch", "val macro-F1", "checkpoint sha256", "environment"]
    assert at.selectbox(key="geo-pub-arm-geo-pub-1").value == "A320"

    at.selectbox(key="geo-pub-protocol").set_value("geo-pub-2").run()
    assert [str(e.value) for e in at.exception] == []
    assert len(next(f.value for f in at.dataframe)) == 6
    assert at.selectbox(key="geo-pub-arm-geo-pub-2").value == "L320"
    assert any("A320 refits are bit-identical to the GEO-PUB/1 A320 checkpoints (3/3)" in t
               for t in _texts(at, "markdown"))
    assert any("committed GEO-PUB/2 FREEZE.json" in t and "committed GEO-PUB/1 FREEZE.json" in t
               for t in _texts(at, "caption"))


def test_an_invalid_run_directory_is_refused_and_the_page_falls_back_to_the_committed_record(no_defaults, tmp_path):
    at = _set_run_dir(_run(), "geo-pub-1", tmp_path)
    assert [str(e.value) for e in at.exception] == []
    assert any("Not a GEO-PUB run directory" in t and "neither fits/ nor FREEZE.json" in t
               for t in _texts(at, "error"))
    info = _texts(at, "info")
    assert any("Per-epoch histories are not stored in the repository" in t for t in info)
    assert any(t.startswith("No usable run directory") for t in info)
    assert not any(t.startswith("No run directory selected") for t in info), "must not contradict the error"


def test_a_synthetic_run_directory_shows_curves_a_fits_table_and_writes_nothing(no_defaults, tmp_path):
    run = _synthetic_run(tmp_path / "run")
    before = _snapshot(run)
    at = _set_run_dir(_run(), "geo-pub-1", run)
    assert [str(e.value) for e in at.exception] == []
    markdown = _texts(at, "markdown")
    assert any("0/18 checkpoints match the committed FREEZE.json" in t for t in markdown), "no file was hashed"
    assert any("4 fits: model.pt or train_outputs.npz absent, not hashed (recorded hash only)" in t for t in markdown)
    assert any("environment: python 3.13.18" in t for t in _texts(at, "markdown"))
    assert len(_images(at)) == 2, "loss and val macro-F1 charts for arm A320"
    captions = _texts(at, "caption")
    assert any("per-sample mean cross-entropy" in t for t in captions)
    assert any("selected checkpoint" in t for t in captions)
    table = _fits_table(at)
    assert list(table.columns) == ["fit", "epochs", "selected epoch", "val macro-F1", "final train loss",
                                   "checkpoint sha256", "matches committed FREEZE.json"]
    rows = {r["fit"]: r for r in table.to_dict("records")}
    assert len(rows) == 18
    assert [rows[f"A320-s{s}"]["matches committed FREEZE.json"] for s in range(3)] == [
        "missing (model.pt and train_outputs.npz absent; checkpoint hash equal)"] * 3
    assert rows["A40-s0"]["matches committed FREEZE.json"] == ("DIFFERENT (train_outputs.npz absent; "
                                                                "checkpoint hash differs)")
    assert rows["A40-s1"]["matches committed FREEZE.json"] == "missing"
    assert rows["A320-s0"]["epochs"] == 10
    assert rows["A320-s0"]["final train loss"] == pytest.approx(1.5 / 10)
    assert any("0/18 fits reproduced" in t for t in _texts(at, "warning"))

    at.selectbox(key="geo-pub-arm-geo-pub-1").set_value("A40").run()
    assert [str(e.value) for e in at.exception] == []
    assert len(_images(at)) == 2
    assert any("No history stored" in t and "A40-s1" in t and "A40-s2" in t for t in _texts(at, "caption"))

    at.selectbox(key="geo-pub-arm-geo-pub-1").set_value("N320").run()
    assert not _images(at)
    assert any("No per-epoch history is stored for arm N320" in t for t in _texts(at, "warning"))
    assert _snapshot(run) == before, "the page must not write into the run directory"


def test_the_page_never_shows_test_results_or_thresholds(no_defaults, tmp_path):
    run = _synthetic_run(tmp_path / "run")
    (run / "analysis").mkdir()
    (run / "analysis" / "summary.json").write_text(json.dumps(
        json.loads((ROOT / "docs/results/geo_pub_1/summary.json").read_text())))
    at = _set_run_dir(_run(), "geo-pub-1", run)
    assert [str(e.value) for e in at.exception] == []
    shown = " ".join(_texts(at, "markdown", "caption", "info", "warning", "error", "subheader"))
    shown += " ".join(" ".join(map(str, f.value.columns)) + f.value.to_string() for f in at.dataframe)
    for forbidden in ("test_id", "unknown_rejection", "auroc", "threshold", "calibration_acceptance"):
        assert forbidden not in shown.lower(), forbidden
    for value in COMMITTED["geo-pub-1"]["fits"]["A320-s0"]["thresholds"].values():
        assert repr(value) not in shown and f"{value:.3f}" not in shown


def test_the_page_offers_no_control_that_starts_a_process_or_writes(no_defaults, tmp_path):
    at = _set_run_dir(_run(), "geo-pub-1", _synthetic_run(tmp_path / "run"))
    assert list(at.button) == []
    assert {w.label for w in at.selectbox} == {"Protocol", "Arm"}
    assert [w.label for w in at.text_input] == ["Run directory"]
    for path in (DASHBOARD / "ui" / "geo_pub.py", DASHBOARD / "geodash" / "geo_pub_runs.py"):
        source = path.read_text(encoding="utf-8")
        for pattern in (r"\bsubprocess\b", r"\bPopen\b", r"os\.system", r"st\.button", r"form_submit_button",
                        r"job_manager", r"\bjobs\b", r"\bstages\b", r"write_text", r"write_bytes", r"\.mkdir\(",
                        r"open\([^)]*[\"'][wax]", r"persist="):
            assert not re.search(pattern, source), (path.name, pattern)


def test_the_page_is_registered_between_model_analysis_and_the_experiment_browser():
    source = (DASHBOARD / "app.py").read_text(encoding="utf-8")
    titles = re.findall(r'title="([^"]+)"', source)
    assert titles.index("GEO-PUB training") == titles.index("Model analysis") + 1
    assert titles.index("Experiment browser") == titles.index("GEO-PUB training") + 1
    assert 'url_path="geo-pub-training"' in source


# ---- the original paper runs, when this machine has them ---------------------------------------------------

@pytest.mark.skipif(not (PAPER_RUNS["geo-pub-1"] / "fits").is_dir(), reason="GEO-PUB/1 paper run not on this machine")
def test_the_geo_pub_1_paper_run_matches_all_committed_checkpoints(no_defaults):
    at = _set_run_dir(_run(), "geo-pub-1", PAPER_RUNS["geo-pub-1"])
    assert [str(e.value) for e in at.exception] == []
    assert any("18/18 checkpoints match the committed FREEZE.json" in t for t in _texts(at, "markdown"))
    assert len(_images(at)) == 2
    table = _fits_table(at)
    assert list(table["matches committed FREEZE.json"]) == ["same"] * 18
    assert dict(zip(table["fit"], table["epochs"]))["A40x80-s0"] == 80


@pytest.mark.skipif(not all((p / "fits").is_dir() for p in PAPER_RUNS.values()),
                    reason="GEO-PUB paper runs not on this machine")
def test_the_geo_pub_2_paper_run_and_its_a320_refits(no_defaults):
    at = _run(**{"geo-pub-run-dir-value-geo-pub-1": str(PAPER_RUNS["geo-pub-1"])})
    at.selectbox(key="geo-pub-protocol").set_value("geo-pub-2").run()
    at = _set_run_dir(at, "geo-pub-2", PAPER_RUNS["geo-pub-2"])
    assert [str(e.value) for e in at.exception] == []
    markdown = _texts(at, "markdown")
    assert any("6/6 checkpoints match the committed FREEZE.json" in t for t in markdown)
    assert any("A320 refits are bit-identical to the GEO-PUB/1 A320 checkpoints (3/3)" in t for t in markdown)
    assert any(f"GEO-PUB/1 side: run directory {PAPER_RUNS['geo-pub-1']}" in t for t in _texts(at, "caption"))
    assert at.selectbox(key="geo-pub-arm-geo-pub-2").value == "L320"
    assert len(_images(at)) == 2
    assert dict(zip(_fits_table(at)["fit"], _fits_table(at)["epochs"]))["L320-s0"] == 40
