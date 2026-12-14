"""GEO-PUB training: per-epoch training curves and checkpoint hashes of a GEO-PUB/1 or GEO-PUB/2 run.

Read-only. The page reads a run directory (written by scripts/reproduce_geo_pub.py or by the original
paper run) and the committed docs/results/geo_pub_<n>/FREEZE.json through
research.geo_pub_repro.compare. It starts no process, trains nothing and writes no file. It shows the
training role's loss, the validation-select (selection role) macro-F1, the selected epoch, recorded
runtimes and SHA-256 hashes only; test observations, score values, thresholds and analysis results are
never shown. Score tables are only hashed, thresholds only compared for equality inside compare_run, and
the run's held-out analysis summary is not read (see geodash.geo_pub_runs).
"""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import pandas as pd
import streamlit as st

from geodash import geo_pub_runs as G
from geodash.geo_pub_runs import compare

SEED_COLOURS = ("#1f6fd1", "#f26b1d", "#0fa37f")
CAPTION = "Reads saved records only. Nothing is trained, started or changed from this page. Simulated data."
EPOCH_LABEL = "epoch (0-based, as stored)"
TABLE_KEY = "geo-pub-fits-table"


@st.cache_data(show_spinner="Hashing checkpoints and score tables ...", max_entries=16)
def _report(run_dir: str, protocol_key: str, run_signature: tuple, checkout_signature: tuple) -> dict:
    """compare_run (without the run's analysis summary), cached on the sizes/mtimes of every file it reads."""
    return G.run_report(run_dir, protocol_key)


@st.cache_data(show_spinner=False, max_entries=16)
def _histories(run_dir: str, run_signature: tuple) -> tuple:
    return compare.load_fit_histories(run_dir), G.loss_kinds(run_dir)


@st.cache_data(show_spinner=False, max_entries=16)
def _a320(report2, g1_run_dir, g1_signature: tuple, checkout_signature: tuple) -> dict:
    return G.a320_check(report2, g1_run_dir)


def _seed_colour(index: int) -> str:
    return SEED_COLOURS[index % len(SEED_COLOURS)]


def _plot(series: list, field: str, ylabel: str):
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    handles = []
    for index, s in enumerate(series):
        colour = _seed_colour(index)
        points = [(e, v) for e, v in zip(s["epoch"], s[field]) if v is not None]
        if not points:
            continue
        ax.plot([p[0] for p in points], [p[1] for p in points], color=colour, linewidth=2)
        handles.append(Line2D([], [], color=colour, linewidth=2, label=f"seed {s['seed']}"))
        chosen = [v for e, v in points if e == s["best_epoch"]]
        if chosen:
            ax.scatter([s["best_epoch"]], chosen, s=46, color=colour, edgecolor="white", linewidth=1.2, zorder=4)
    handles.append(Line2D([], [], color="#666666", marker="o", linestyle="none", markersize=7,
                          markeredgecolor="white", label="selected checkpoint"))
    ax.set_xlabel(EPOCH_LABEL)
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=len(handles), fontsize=9,
              frameon=False, handlelength=1.6, columnspacing=1.2, borderaxespad=0.2)
    fig.tight_layout()
    return fig


def _badges(items: list) -> None:
    """One line of coloured badges; each item is (colour, text)."""
    st.markdown(" ".join(f":{colour}-badge[{text}]" for colour, text in items))


def _protocol_label(key: str) -> str:
    protocol = compare.PROTOCOLS[key]
    return f"{protocol.name} ({protocol.n_fits} fits)"


def _run_dir_input(protocol_key: str) -> str:
    """Run directory text box; its value is mirrored in session state so it survives a protocol switch."""
    mirror = f"geo-pub-run-dir-value-{protocol_key}"
    if mirror not in st.session_state:
        st.session_state[mirror] = G.default_run_dir(protocol_key)
    value = st.text_input("Run directory", value=st.session_state[mirror], key=f"geo-pub-run-dir-{protocol_key}",
                          placeholder="path to a GEO-PUB run directory (contains fits/ or FREEZE.json)",
                          help=f"Optional. Default: ${G.ENV_RUN_DIR[protocol_key]} when set, else the original "
                               "paper run directory when it exists on this machine. Without a run directory the "
                               "page shows the committed summaries only.")
    st.session_state[mirror] = value
    return value


def _arm_select(arms: list, primary, protocol_key: str):
    key = f"geo-pub-arm-{protocol_key}"
    if not arms:
        st.selectbox("Arm", ["(none recorded)"], disabled=True, key=key + "-empty")
        return None
    if st.session_state.get(key) not in arms:
        st.session_state[key] = primary if primary in arms else arms[0]
    return st.selectbox("Arm", arms, key=key)


def _a320_message(check: dict) -> None:
    source = f"GEO-PUB/2 side: {check['geo_pub_2_source']}; GEO-PUB/1 side: {check['geo_pub_1_source']}."
    if check["all_match"]:
        _badges([("blue", f"A320 refits are bit-identical to the GEO-PUB/1 A320 checkpoints "
                          f"({check['same']}/{check['total']})")])
    elif check["total"] and check["not_comparable"] == check["total"]:
        _badges([("gray", f"A320 refits: not comparable ({check['total']}/{check['total']} checkpoints absent "
                          "on at least one side)")])
    elif check["total"]:
        text = f"A320 refits: {check['same']}/{check['total']} checkpoints equal to GEO-PUB/1"
        if check["not_comparable"]:
            text += f", {check['not_comparable']}/{check['total']} not comparable (checkpoint absent)"
        _badges([("orange" if check["different"] else "gray", text)])
    else:
        _badges([("gray", "A320 refits: no GEO-PUB/2 A320 checkpoint recorded")])
    st.caption(source)


def _render_committed_only(protocol_key: str, arm, refused: bool = False) -> None:
    protocol = compare.PROTOCOLS[protocol_key]
    opening = "No usable run directory" if refused else "No run directory selected"
    st.info(f"{opening}: showing the committed FREEZE.json summaries only. Per-epoch histories are "
            "not stored in the repository (FREEZE.json keeps only the selected epoch and its validation-select "
            "macro-F1), so a run directory from scripts/reproduce_geo_pub.py or from the original run is needed "
            "for the training curves.")
    environment = G.runtime_text(compare.committed_environment(protocol_key))
    _badges([("blue", f"committed environment: {environment}" if environment else "committed environment: not recorded")])
    if protocol_key == "geo-pub-2":
        _a320_message(G.a320_check(None, None))
    rows = G.committed_rows(protocol_key)
    st.subheader("Committed fits")
    if not rows:
        st.error(f"The committed record {protocol.results}/FREEZE.json is missing or unreadable.")
        return
    frame = pd.DataFrame(rows).drop(columns=["arm", "seed"])
    st.dataframe(_highlight(frame, [r["arm"] for r in rows], arm), hide_index=True, width="stretch",
                 height=_table_height(len(frame)), column_config={"val macro-F1": st.column_config.NumberColumn(format="%.3f")})
    st.caption(f"Source: `{protocol.results}/FREEZE.json`. The selected epoch is 0-based, as stored. val macro-F1 is "
               "the known-class macro-F1 on the validation-select role at the selected epoch. Checkpoint hashes "
               f"show the first {G.SHA_PREFIX} hexadecimal characters of SHA-256.")


def _table_height(rows: int) -> int:
    """Pixel height that shows every row without an inner scroll bar (header plus 35 px per row)."""
    return 38 + 35 * rows


def _highlight(frame: pd.DataFrame, arms: list, arm):
    shade = "background-color: rgba(31, 111, 209, 0.08)"
    formats = {column: "{:.3f}" for column in ("val macro-F1", "final train loss") if column in frame.columns}
    return (frame.style.apply(lambda row: [shade if arms[row.name] == arm else "" for _ in row], axis=1)
            .format(formats, na_rep="not stored"))


def _render_curves(report: dict, histories: dict, kinds: dict, arm) -> None:
    series = G.arm_series(report, histories, arm) if arm else []
    with_history = [s for s in series if s["epoch"]]
    missing = [s["fit"] for s in series if not s["epoch"]]
    if not with_history:
        st.warning(f"No per-epoch history is stored for arm {arm} in this run directory (fits missing or "
                   "interrupted). Nothing is plotted.")
        return
    labels = {kinds.get(s["fit"]) for s in with_history}
    loss_label = labels.pop() if len(labels) == 1 else None
    left, right = st.columns(2)
    with left:
        st.markdown("**Training loss per epoch**")
        st.caption((f"per-sample mean {loss_label}" if loss_label else "per-sample mean training objective")
                   + " over the training role during the epoch (augmented batches), as stored · lower is better")
        st.pyplot(_plot(with_history, "train_loss", "training loss (as stored)"))
        plt.close("all")
    with right:
        st.markdown("**Validation-select macro-F1 per epoch**")
        st.caption("known classes, selection role · dot = selected checkpoint (highest value, first epoch on ties)")
        st.pyplot(_plot(with_history, "val_macro_f1", "val-select macro-F1"))
        plt.close("all")
    if missing:
        st.caption("No history stored (fit interrupted or record missing): " + ", ".join(missing) + ".")


def _render_fits_table(report: dict, histories: dict, arm, arm_key: str) -> None:
    rows = G.fit_rows(report, histories)
    st.subheader("All fits")
    if not rows:
        st.info("The committed record lists no fits.")
        return
    arms = [r["arm"] for r in rows]

    def select_arm_from_row():
        selection = st.session_state.get(TABLE_KEY)
        chosen = getattr(getattr(selection, "selection", None), "rows", None) or []
        if chosen and 0 <= chosen[0] < len(arms):
            st.session_state[arm_key] = arms[chosen[0]]

    frame = pd.DataFrame(rows).drop(columns=["arm"])
    st.dataframe(_highlight(frame, arms, arm), hide_index=True, width="stretch", key=TABLE_KEY,
                 height=_table_height(len(frame)),
                 on_select=select_arm_from_row, selection_mode="single-row",
                 column_config={"val macro-F1": st.column_config.NumberColumn(format="%.3f"),
                                "final train loss": st.column_config.NumberColumn(format="%.3f")})
    st.caption("Click a row to show that arm. 'matches committed FREEZE.json' is `same` only when the checkpoint "
               "and training-output files hash to the committed values and the selected epoch, its val macro-F1 "
               "and the other frozen per-fit values (compared, not shown) equal the committed record; `missing` "
               "means the run has no completed record for that fit or its checkpoint files are absent. Epochs are "
               "0-based, as stored. "
               f"Checkpoint hashes show the first {G.SHA_PREFIX} hexadecimal characters of SHA-256.")


def _render_details(report: dict) -> None:
    notes = report["result"]["notes"]
    with st.expander(f"Data, configuration, code and score-table hashes ({len(notes)} notes)"):
        st.write("This run compared with the committed record (hashes only; no score values are read):")
        st.dataframe(pd.DataFrame(compare.component_lines(report), columns=["component", "state", "detail"]),
                     hide_index=True, width="stretch")
        st.write("This checkout compared with the committed code identity (what a new run would record):")
        st.dataframe(pd.DataFrame(compare.current_checkout_lines(report), columns=["component", "state", "detail"]),
                     hide_index=True, width="stretch")
        for note in notes:
            st.caption(f"- {note}")


def render() -> None:
    st.title("GEO-PUB training")
    st.caption(CAPTION)
    protocol_col, dir_col, arm_col = st.columns([1, 1, 1])
    with protocol_col:
        protocol_key = st.selectbox("Protocol", list(G.PROTOCOL_KEYS), format_func=_protocol_label,
                                    key="geo-pub-protocol")
    with dir_col:
        text = _run_dir_input(protocol_key)
    run_dir, refusal = G.validate_run_dir(text)
    arms, primary = G.committed_arms(protocol_key)
    report = histories = None
    kinds = {}
    if run_dir is not None:
        report = _report(str(run_dir), protocol_key, G.run_dir_signature(run_dir), G.checkout_signature(protocol_key))
        histories, kinds = _histories(str(run_dir), G.run_dir_signature(run_dir))
        arms = arms + [f["arm"] for f in report["fits"] if f["arm"] not in arms]
    arm_key = f"geo-pub-arm-{protocol_key}"
    with arm_col:
        arm = _arm_select(arms, primary, protocol_key)
    if refusal:
        st.error(f"Not a GEO-PUB run directory: {refusal}. Showing the committed record only.")
    if report is None:
        _render_committed_only(protocol_key, arm, refused=bool(refusal))
        return

    same, total = G.checkpoint_match_count(report)
    badges = [("green" if total and same == total else "orange",
               f"{same}/{total} checkpoints match the committed FREEZE.json")]
    record_only = G.record_only_count(report)
    if record_only:
        badges.append(("gray", f"{record_only} fits: model.pt or train_outputs.npz absent, not hashed (recorded hash only)"))
    environment = report["environment"]
    recorded = G.runtime_text(environment["run"])
    if recorded is None:
        badges.append(("gray", "environment: not recorded in this run"))
    elif environment["run_matches_committed"] is False:
        differing = compare.environment_differences(environment["run"], environment["committed"])
        badges.append(("orange", f"environment: {recorded} (differs from the committed record: "
                                 f"{', '.join(differing)})"))
    else:
        badges.append(("blue", f"environment: {recorded}"))
    _badges(badges)
    if protocol_key == "geo-pub-2":
        g1_dir, _ = G.validate_run_dir(st.session_state.get("geo-pub-run-dir-value-geo-pub-1")
                                       or G.default_run_dir("geo-pub-1"))
        _a320_message(_a320(report, str(g1_dir) if g1_dir else None,
                            G.run_dir_signature(g1_dir) if g1_dir else (), G.checkout_signature("geo-pub-1")))
    if report["result"]["fits_same"] != report["result"]["fits_total"]:
        st.warning(compare.result_line(report))

    if arm:
        st.subheader(f"Arm {arm}: {sum(f['arm'] == arm for f in report['fits'])} seeds")
        _render_curves(report, histories, kinds, arm)
    _render_fits_table(report, histories, arm, arm_key)
    _render_details(report)
