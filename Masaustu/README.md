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
| `KUR.bat` / `kur.sh` | create the virtual environment `.venv_demo` next to the launcher and `pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2` (no torch) | PyPI only (the only network access of this folder) |
| `DEMO_CALISTIR.bat` / `demo_calistir.sh` | run `python final_project/demo/run_demo.py` with `.venv_demo`, `OMP_NUM_THREADS=2`, `PYTHONHASHSEED=0` | none |
| `SEKILLER.bat` / `sekiller.sh` | run `python final_project/demo/run_demo.py --figures` (regenerates the GEO-PUB figures into `final_project/demo/out_figures/` and compares their hashes) | none |
| `make_desktop_bundle.py` | build the deterministic zip `dist/GEO_Final_Project_Masaustu.zip` (see below); stdlib only | none |

Every launcher locates `final_project` in both layouts, relative to its own
directory: `./final_project` (extracted bundle) first, then `../final_project`
(repository checkout). It exits non-zero with a plain message if neither exists
(exit 2), if no suitable Python is found (`KUR`, exit 3), if `.venv_demo` is missing
(`DEMO_CALISTIR`/`SEKILLER`, exit 3), or if the venv or pip step fails (`KUR`, exit 4/5).
Otherwise the run launchers exit with the demo's own code: 0 pass, 2 input mismatch,
3 output or figure mismatch, 4 missing dependency (`final_project/demo/run_demo.py`).

The launchers write nothing outside `.venv_demo` (created next to the launcher and
git-ignored by `Masaustu/.gitignore`) and `final_project/demo/out_figures/`
(written by the demo's `--figures` step; git-ignored by `final_project/.gitignore`).

### Python requirement

Python **3.12 or newer** is required. The three pinned wheels are the versions of the
recorded paper environment (`final_project/environment.yml`); on PyPI `numpy 2.5.5`
and `scipy 1.18.1` declare `Requires-Python >=3.12` (`matplotlib 3.11.2` `>=3.11`),
so a Python 3.11 interpreter cannot install them and the launchers refuse it with a
message instead of letting `pip` fail later. The recorded environment used Python
3.13.18. Windows: install from python.org and tick "Add python.exe to PATH"; the
batch files try the python.org launcher `py -3` first, then `python`. Linux/macOS:
`python3` is tried first, then `python3.13`, `python3.12`, `python`; Debian/Ubuntu
may additionally need `python3-venv`.

### Windows batch files

`KUR.bat`, `DEMO_CALISTIR.bat`, `SEKILLER.bat`: CRLF line endings, plain `cmd` (no
PowerShell), every path derived from `%~dp0` and quoted, so folders with spaces or
parentheses work; they end with `pause` so a double-clicked window stays open and
shows the exit code. The `.sh` files: LF, `#!/usr/bin/env bash`, `set -euo pipefail`,
executable bit set.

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
| Package README, environment, limitations | `final_project/README.md`, `environment.yml`, `FAILURES_AND_LIMITATIONS.md` |

## The desktop bundle

```bash
python Masaustu/make_desktop_bundle.py            # writes dist/GEO_Final_Project_Masaustu.zip, prints members, size, sha256
python Masaustu/make_desktop_bundle.py --dry-run  # lists the members and the count, writes nothing
```

The zip has one top folder `GEO_Final_Project_Masaustu/` containing `final_project/**`
(every file as it is on disk, skipping `__pycache__/`, `.venv_demo/` and
`demo/out_figures/`), the six launchers, `README.md`, `KULLANIM.md` and a generated
`BASLA.txt` (Turkish five-line quick start). It is deterministic: members sorted by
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
| `bash Masaustu/kur.sh` (needs PyPI access) | `INSTALL DONE. Next: run demo_calistir.sh (demo) or sekiller.sh (figures).` | 0 |
| `bash Masaustu/demo_calistir.sh` | `RESULT: demo passed (exit code 0).`, preceded by `DEMO PASS sha256=b4a12a07...` | 0 |
| `bash Masaustu/sekiller.sh` | `RESULT: figures step passed (exit code 0). PNG files: <path>/final_project/demo/out_figures/` followed by two explanatory lines; before it `FIGURES PASS 12/12 identical to the recorded sha256` or `FIGURES PASS WITH TOOLCHAIN DIFFERENCES ...` | 0 |
| `python Masaustu/make_desktop_bundle.py --dry-run` | `output (not written): <repository root>/dist/GEO_Final_Project_Masaustu.zip`, preceded by the member list and `members: <count>` | 0 |

Any other last line, or a non-zero exit code, is a failure; the exit-code table at the
top of this file and `final_project/demo/fallback/README.md` say what it means. The
`.bat` files are the Windows counterparts of the `.sh` files; whether they have been
run on a Windows host is NOT STATED in the repository.
