# Masaustu: desktop launchers for the EE581 `final_project/` package

This folder lets someone run the one-command demo of `final_project/` on a plain
Windows, Linux or macOS machine without the repository tooling (no git, no torch,
no conda). The Turkish step-by-step guide for a non-programmer is `KULLANIM.md`;
this file is the English reference.

Folder name: `Masaustu` is ASCII on purpose (Turkish "Masaustu" = Desktop); the
repository path guard allows only `[A-Za-z0-9._@+=,-]` and `/`.

## What the launchers do

| Launcher (Windows / Linux-macOS) | Does | Network |
|---|---|---|
| `KUR.bat` / `kur.sh` | create the virtual environment `.venv_demo` next to the launcher, `pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2` (no torch), then a second `pip install streamlit==1.65.0 numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2` for the dashboard (the demo pins are restated so this step cannot move them; the streamlit pin equals `final_project/demo/requirements_pano.txt`) | PyPI only (the only network access of this folder) |
| `DEMO_CALISTIR.bat` / `demo_calistir.sh` | run `python final_project/demo/run_demo.py` with `.venv_demo`, `OMP_NUM_THREADS=2`, `PYTHONHASHSEED=0` | none |
| `SEKILLER.bat` / `sekiller.sh` | run `python final_project/demo/run_demo.py --figures` (regenerates the GEO-PUB figures into `final_project/demo/out_figures/` and compares their hashes) | none |
| `PANO.bat` / `pano.sh` | run `python -m streamlit run final_project/demo/pano_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false --server.showEmailPrompt false --browser.gatherUsageStats false` with `.venv_demo` (`MPLBACKEND=Agg`); prints http://127.0.0.1:8501 first, the browser opens it; Ctrl+C or closing the window stops the server | none (listens on 127.0.0.1 only; usage statistics off) |
| `SIMULATOR.bat` / `simulator.sh` | open `final_project/demo/simulator/geo_openset_simulator.html` with `start "" "<path>"` (Windows), `xdg-open` (Linux) or `open` (macOS); if neither exists on Linux/macOS the `file://` path is printed; no Python needed | none (single offline HTML file) |
| `make_desktop_bundle.py` | build the deterministic zip `dist/GEO_Final_Project_Masaustu.zip` (see below); stdlib only | none |

Every launcher locates `final_project` in both layouts, relative to its own
directory: `./final_project` (extracted bundle) first, then `../final_project`
(repository checkout). It exits non-zero with a plain message if neither exists
(exit 2; `SIMULATOR` also exit 2 when the HTML file itself is missing), if no suitable
Python is found (`KUR`, exit 3), if `.venv_demo` is missing (`DEMO_CALISTIR`/`SEKILLER`/
`PANO`, exit 3), if the venv or the demo pip step fails (`KUR`, exit 4/5), if the demo
packages installed but the second pip step (streamlit) failed or was skipped (`KUR`, exit 6,
with a WARNING that `PANO` will not work while the demo and the figures do), or if streamlit is
not importable from `.venv_demo` (`PANO`, exit 4, pointing to `KUR`). Otherwise the run
launchers exit with the demo's own code: 0 pass, 2 input mismatch, 3 output or figure
mismatch, 4 missing dependency (`final_project/demo/run_demo.py`); `PANO` exits with
streamlit's own code after the server stopped; `SIMULATOR.bat` is written to exit 1 when
`start` reports an error (not verified on Windows, see below; for a file type without an
associated program Windows shows its "How do you want to open this file?" dialog and `start`
returns 0), `simulator.sh` with the opener's code.

The launchers write nothing outside `.venv_demo` (created next to the launcher and
git-ignored by `Masaustu/.gitignore`) and `final_project/demo/out_figures/`
(written by the demo's `--figures` step; git-ignored by `final_project/.gitignore`).

### Python requirement

Python **3.12 or newer** is required. The three pinned wheels are the versions of the
recorded paper environment (`final_project/environment.yml`); on PyPI `numpy 2.5.5`
and `scipy 1.18.1` declare `Requires-Python >=3.12` (`matplotlib 3.11.2` `>=3.11`),
so a Python 3.11 interpreter cannot install them and the launchers refuse it with a
message instead of letting `pip` fail later. The recorded environment used Python
3.13.18.

The dashboard step is narrower: `pyarrow`, a streamlit dependency, publishes prebuilt
wheels only for 64-bit Python 3.10 to 3.14 (PyPI, checked 2026-12-20; Windows: AMD64
only), while `numpy 2.5.5` also ships 3.15, 32-bit and ARM64 wheels. On a Python
without a pyarrow wheel, pip tries to compile pyarrow from source and fails (observed on
a Windows machine on 2026-12-20: `Failed building wheel for pyarrow`,
`CMAKE_C_COMPILER not set`). `KUR` therefore prefers an interpreter that can run the
dashboard (`py -3.13`, `py -3.12`, `py -3.14` on Windows; `python3.13`, `python3.12`,
`python3.14` on Linux/macOS), falls back to any Python 3.12+ (`py -3`/`python`, or
`python3`/`python`) for the demo alone, installs the dashboard packages with
`--only-binary=:all:` so that no source build is ever attempted, skips that step with a
WARNING and exit 6 when the environment's Python cannot have prebuilt wheels, and
recreates its own `.venv_demo` when an earlier run created it with such a Python while a
suitable interpreter is now available. Windows: install the 64-bit Python 3.13 from
python.org and tick "Add python.exe to PATH". Debian/Ubuntu may additionally need
`python3-venv`.

### Windows batch files

`KUR.bat`, `DEMO_CALISTIR.bat`, `SEKILLER.bat`, `PANO.bat`, `SIMULATOR.bat`: CRLF line
endings, plain `cmd` (no PowerShell), every path derived from `%~dp0` and quoted, so
folders with spaces or parentheses work; they end with `pause` so a double-clicked window
stays open and shows the exit code. The `.sh` files: LF, `#!/usr/bin/env bash`,
`set -euo pipefail`, executable bit set.

### Training dashboard (`PANO`) and concept simulator (`SIMULATOR`)

`PANO` serves the read-only "GEO-PUB training" page (`final_project/demo/pano_app.py`, a
small wrapper around the byte-copied `dashboard/ui/geo_pub.py`). It shows, per arm and
seed, the per-epoch training loss and validation-select macro-F1 curves with the selected
epoch marked, an "All fits" table (epochs, selected epoch, val macro-F1, final train loss, recorded
checkpoint hash, verdict), an `environment:` badge with the recorded run environment and an expander with data/configuration/code/score-table hash
comparisons. The bundled run directories `final_project/demo/pano_runs/geo-pub-1` and
`geo-pub-2` hold training **records only** (`FREEZE.json` and `fits/*/freeze.json`);
`model.pt`, `train_outputs.npz` and the score tables are deliberately not shipped. The page
therefore shows the badges `0/18 checkpoints match the committed FREEZE.json` and
`18 fits: model.pt or train_outputs.npz absent, not hashed (recorded hash only)` (`0/6`,
`6 fits` for GEO-PUB/2), the warning `RESULT: 0/18 fits reproduced bit for bit; 0 DIFFERENT,
18 MISSING ...` and the per-fit verdict `missing (model.pt and train_outputs.npz absent;
checkpoint hash equal)`: nothing was re-hashed because the files are absent, and the
recorded hashes equal the committed record. That wording is the frozen page's own; it is
explained, not hidden, in the wrapper's information block and in `KULLANIM.md`. A full run
directory can be used instead by typing its path into "Run directory" or by setting
`GEO_PUB_RUN_DIR` / `GEO_PUB2_RUN_DIR` before starting the launcher. The page never shows
test observations, score values or thresholds, and it produces none of the paper's numbers.
Observed on 2026-12-19 while installing `streamlit==1.65.0` into an existing `.venv_demo`
with `kur.sh`: pip replaced `pillow 13.0.0` by `pillow 12.3.0` as a streamlit dependency;
`demo_calistir.sh` and `sekiller.sh` then still passed (`DEMO PASS`, `FIGURES PASS 12/12
identical to the recorded sha256`). Since then the second pip step restates the three demo pins
in the same command, so it cannot change numpy, scipy or matplotlib (pillow is not pinned by
the demo and may still be replaced).

`SIMULATOR` opens `final_project/demo/simulator/geo_openset_simulator.html`: one offline
HTML file with six tabs, a teaching aid built in this project with toy data and simplified
physics (64 MHz sample rate, no IMUX/OMUX, simplified carrier placement). A self-test
comparison of its JavaScript functions against the repository's Python functions
(geosim/geoml) was performed before the file was handed over; its record is NOT STATED in
this package. It produces none of the paper's numbers and is not evidence. See
`final_project/demo/simulator/README.md`.

## Expected screen

A passing `DEMO_CALISTIR` / `demo_calistir.sh` run prints the lines below. The first
four lines, the second separator line and the `RESULT` line come from the launcher
(paths as printed by the `.sh` file; the `.bat` prints Windows paths in quotes); the
`final_project demo root:` line shows the absolute path of `final_project` on your
machine; the counts on the `inputs:` line are those recorded in
`final_project/demo/input_manifest.json`; the hash is the value in
`final_project/demo/expected_output.sha256`.

```text
final_project: <path>/final_project
python:        <path>/Masaustu/.venv_demo/bin/python
command:       python demo/run_demo.py   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)
----------------------------------------------------------------------
final_project demo root: <path>/final_project
inputs: 125 entries verified (24 score tables, 948 arrays)
PASS: freeze identities (configuration, protocol, 6 execution files, 73 src files, data manifest); 18 fits; 90 fit-by-condition group-range checks; 2250 ranking/count populations recomputed with geoml.openset_metrics; 690 seed means; 5 bootstrap intervals reproduced.
PASS: 231 generated table rows found verbatim in paper/source/geo_cnn_paper.md.
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/audit.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/figures.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/tables.py
Boundary: score tables are taken as given; regenerating them needs the data and checkpoints outside Git.
DEMO PASS sha256=b4a12a071c0e31b22868c2c325813c5225785b5b4df5b4bdd6e3a3444c1a8f9c
----------------------------------------------------------------------
RESULT: demo passed (exit code 0).
```

`SEKILLER` / `sekiller.sh` additionally prints one line per regenerated PNG and
ends with `FIGURES PASS 12/12 identical to the recorded sha256` or, with a
different matplotlib/freetype build, `FIGURES PASS WITH TOOLCHAIN DIFFERENCES ...`
(per figure: `regenerated, hash differs (toolchain)`; image shape compared instead).
That is reported, never hidden; the committed PNGs in `final_project/figures/` remain
the reference. If a run fails, `final_project/demo/fallback/README.md` says what to
show instead (cached expected output, committed figures; no video is stored).

## Where the paper and the results are

| Item | Path |
|---|---|
| IEEE two-column paper | `final_project/paper/paper.pdf` (`paper.docx`) |
| Full manuscript | `final_project/paper/full_manuscript.pdf` (`.docx`) |
| Paper sources, tables, figures | `final_project/paper/source/` (`README_SOURCE.md` explains them) |
| Per-seed results, score tables, freeze records | `final_project/results/raw_seed_outputs/geo_pub_1/`, `geo_pub_2/`, `cpu_delivery_2026-11-04/`, `fiot_cnn2_2026-12-08.*` |
| Generated paper tables | `final_project/results/raw_seed_outputs/geo_pub_1/tables.md`, `geo_pub_2/tables.md` |
| Figures (committed) | `final_project/figures/` |
| Dashboard wrapper, bundled training records | `final_project/demo/pano_app.py`, `final_project/demo/pano_runs/` (`README.md` there), `final_project/demo/requirements_pano.txt` |
| Concept simulator | `final_project/demo/simulator/geo_openset_simulator.html` (`README.md` there) |
| Package README, environment, limitations | `final_project/README.md`, `environment.yml`, `FAILURES_AND_LIMITATIONS.md` |

## The desktop bundle

```bash
python Masaustu/make_desktop_bundle.py            # writes dist/GEO_Final_Project_Masaustu.zip, prints members, size, sha256
python Masaustu/make_desktop_bundle.py --dry-run  # lists the members and the count, writes nothing
```

The zip has one top folder `GEO_Final_Project_Masaustu/` containing `final_project/**`
(every file as it is on disk, skipping `__pycache__/`, `.venv_demo/` and
`demo/out_figures/`), the ten launchers, `README.md`, `KULLANIM.md` and a generated
`BASLA.txt` (Turkish seven-line quick start). It is deterministic: members sorted by
name, fixed timestamp 2026-12-16 00:00:00, `ZIP_DEFLATED` at a fixed level, Unix
external attributes `0755` for files executable on disk (the `.sh` launchers) and
`0644` otherwise. `dist/` is git-ignored; the archive is not committed and no
checksum of it is recorded in the repository (it changes whenever `final_project/`
changes). On the receiving machine: extract, open `GEO_Final_Project_Masaustu/`,
run `KUR` once, then `DEMO_CALISTIR`.

What the bundle does not contain: model weights, the FIOT data, the simulated
GEO-PUB data (regenerated outside the tree by `final_project/data/download_and_prepare.py`
with the repository), torch. See `final_project/README.md`, Section 9.

## Checking this folder yourself

No run of these launchers is recorded in the repository; this section makes no
claim about any past run or machine. The commands below can be run by anyone with
the repository checkout (first column) or an extracted bundle (run the same file
names from inside `GEO_Final_Project_Masaustu/`). Expected last line of a passing
run and exit code:

| Command (repository root) | Expected last line | Exit code |
|---|---|---|
| `bash Masaustu/kur.sh` (needs PyPI access) | `INSTALL DONE. Next: run demo_calistir.sh (demo), sekiller.sh (figures) or pano.sh (dashboard).`; a run whose only failure is the streamlit install prints a WARNING block (stderr) starting `WARNING: pip install of streamlit==1.65.0 failed ...` or, when the step was skipped for a Python without prebuilt pyarrow wheels, `WARNING: the dashboard packages were NOT installed. ...` instead of INSTALL DONE | 0 (6 when only the streamlit install failed or was skipped) |
| `bash Masaustu/demo_calistir.sh` | `RESULT: demo passed (exit code 0).`, preceded by `DEMO PASS sha256=b4a12a07...` | 0 |
| `bash Masaustu/sekiller.sh` | `RESULT: figures step passed (exit code 0). PNG files: <path>/final_project/demo/out_figures/` followed by two explanatory lines; before it `FIGURES PASS 12/12 identical to the recorded sha256` or `FIGURES PASS WITH TOOLCHAIN DIFFERENCES ...` | 0 |
| `bash Masaustu/pano.sh` (interactive; stop with Ctrl+C) | before the server starts: `The dashboard opens in the browser at http://127.0.0.1:8501`; after Ctrl+C: `RESULT: dashboard server stopped (exit code N).` plus two explanatory lines | streamlit's own code |
| `bash Masaustu/simulator.sh` | `The simulator runs entirely inside the browser tab (offline, no Python). Close the tab to finish.`, or without `xdg-open`/`open`: `  file://<path>/final_project/demo/simulator/geo_openset_simulator.html`; or, when `xdg-open`/`open` exists but cannot open a browser (headless host): `ERROR: xdg-open exited with code N. Open this file in any modern browser yourself:` followed by the `file://` path (stderr), exit N (observed 3 here: `xdg-open: no method available`) | 0 (N, the opener's code, on a headless host) |
| `python Masaustu/make_desktop_bundle.py --dry-run` | `output (not written): <repository root>/dist/GEO_Final_Project_Masaustu.zip`, preceded by the member list and `members: <count>` | 0 |

Any other last line, or a non-zero exit code, is a failure; the exit-code table at the
top of this file and `final_project/demo/fallback/README.md` say what it means. The
`.bat` files are the Windows counterparts of the `.sh` files; whether they have been
run on a Windows host is NOT STATED in the repository.
