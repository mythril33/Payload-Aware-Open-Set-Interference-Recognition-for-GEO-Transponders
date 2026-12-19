# EE581 final project package: reproducible convolutional neural network (CNN) baseline and open-set evaluation for simulated geostationary (GEO) transponder spectrograms

This directory is the course submission package (EE581, Week 14 "final package")
for the study reported in `paper/paper.pdf` ("A Reproducible CNN Baseline and
Open-Set Evaluation for Simulated GEO Transponder Spectrograms and Measured
GNSS Laboratory Data"). It is an **additive layer** of the research repository
`Payload-Aware-Open-Set-Interference-Recognition-for-GEO-Transponders`: every
code, configuration, result and figure file in it is a byte copy of a
repository file (listed in `PACKAGE_MAP.md`, hashed in `MANIFEST.sha256`), plus
a small number of files generated or written for the package. Nothing in the
repository was moved, because its frozen records bind the original paths by
SHA-256 (`research/geo_pub/audit.py`, checkpoint provenance, continuous-integration
(CI) guards).

Abbreviations used in this file: GEO = geostationary; CNN = convolutional neural
network; GNSS = global navigation satellite system; MSP = maximum softmax
probability; k-NN = k-nearest neighbours; ViM = virtual-logit matching;
C/I = carrier-to-interference ratio; CI = continuous integration;
CPU = central processing unit; GPU = graphics processing unit; FIOT = the
Fraunhofer laboratory data release used in the paper (what the letters stand
for is NOT STATED in the repository).

Everything here is simulation or published laboratory data; there is no
measured GEO transponder data. Passing the demo proves that the stored evidence
is internally consistent, not that the method performs well: the paper reports a
baseline with documented limits, not a new method.

## 1. Purpose and scope

* **Research question.** Under a frozen, known-only calibration protocol, how
  well does a compact spectrogram classifier with five post-hoc unknown scores
  (maximum softmax probability (MSP), energy, Mahalanobis distance, k-nearest
  neighbours (k-NN), virtual-logit matching (ViM)) recognise known transponder conditions
  and reject unseen interference, and how does this change with training size,
  plan input, payload shift and training length?
* **Protocols in the package.** GEO-PUB/1 (six arms x three seeds, 18 fits;
  `research/geo_pub/PROTOCOL.md`, `configs/geo_pub.json`), GEO-PUB/2
  (pre-declared follow-up, two arms x three seeds, 6 fits;
  `research/geo_pub/PROTOCOL2.md`, `configs/geo_pub2.json`), FIOT-CNN/2
  (leave-one-class-out on the Fraunhofer FIOT release, 31 fits; aggregate
  records only) and the historical CPU-delivery-B1/1 campaign (3 seeds).
* **What the package is not.** It contains no model weights, no generated
  observations and no FIOT images (Section 9). The B2 production benchmark of
  the repository is a separate, blocked line of work and is not part of this
  package.

## 2. Course-tree mapping

### 2.1 Week 14 package tree -> this package

| W14 tree entry | Package path | Note |
|---|---|---|
| `paper/paper.pdf` | `paper/paper.pdf` | IEEE two-column PDF, byte copy of an external build output of `paper/build_geo_cnn_ieee.sh` (its SHA-256 is recorded in `build_package.py` and `PACKAGE_MAP.md`). `paper/paper.docx`, `paper/full_manuscript.pdf`, `paper/full_manuscript.docx` are byte copies of `paper/geo_cnn_ieee.docx`, `paper/geo_cnn_paper.pdf`, `paper/geo_cnn_paper.docx` |
| `paper/source/` | `paper/source/` | Markdown sources, bibliography, CSL (Citation Style Language) file, Lua filters, build scripts, `tables/`, `figures/`; see `paper/source/README_SOURCE.md` |
| `data/DATA_CARD.md` | `data/DATA_CARD.md` | data card for GEO-PUB/1, GEO-PUB/2 and the FIOT release |
| `data/download_and_prepare.py` | `data/download_and_prepare.py` | regenerates the simulated data outside the tree through the repository stage; verifies a user-supplied FIOT archive by SHA-256 without downloading it |
| `splits/frozen_split_files/` | `splits/frozen_split_files/` | derived group lists per role and condition; `splits/README.md`, `splits/export_splits.py --check` |
| `src/` | `src/` | byte copy of the git-tracked repository `src/` tree (73 files) |
| `configs/` | `configs/` | `geo_pub.json`, `geo_pub2.json`, `cpu_delivery.json` |
| `checkpoints/` | `checkpoints/` | `MANIFEST.json` with 58 recorded checkpoint hashes; no weight file (Section 9) |
| `results/raw_seed_outputs/` | `results/raw_seed_outputs/` | `geo_pub_1/`, `geo_pub_2/` (FREEZE.json, summary.json, tables.md, data_manifest.json, `scores/*.npz`), `cpu_delivery_2026-11-04/`, FIOT and reproduction aggregate records |
| `figures/` | `figures/` | `geo_pub_1/` (20 files), `geo_pub_2/` (4), `cpu_delivery/` (4), `fiot_cnn/` (2); PNG and PDF |
| `demo/run_demo.py` | `demo/run_demo.py` | one deterministic command (Section 4) |
| `environment.yml` | `environment.yml` | recorded run environment and seeds (`seeds.json` is the machine-readable twin) |
| `CONTRIBUTIONS.md` | `CONTRIBUTIONS.md` | **template only**, every slot is `<<FILL IN>>` |
| `README.md` | `README.md` | this file |

### 2.2 Syllabus package tree -> this package

| Syllabus tree entry | Package counterpart | Note |
|---|---|---|
| `paper/` | `paper/` | as above |
| `data_card.md` | `data/DATA_CARD.md` | W14 name and location used |
| `environment.yml` | `environment.yml` | |
| `configs/` | `configs/` | |
| `split_files/` | `splits/frozen_split_files/` | W14 name used |
| `src/` | `src/` | |
| `notebooks/` | none | **No notebooks were used** in this study; every analysis is a script under `src/` or `research/` and every number is traced through `results/raw_seed_outputs/` (Section 10) |
| `results/raw_runs/` | `results/raw_seed_outputs/` | W14 name used |
| `figures/` | `figures/` | |
| `model_or_checksum/` | `checkpoints/MANIFEST.json` | checksums only (Section 9) |
| `README.md` | `README.md` | |

### 2.3 Package contents by course item (Week 14 "Final Submission-Package Audit")

| # | Course item | Where it is satisfied | Status |
|---|---|---|---|
| 1 | Final paper and source | `paper/paper.pdf`, `paper/paper.docx`, `paper/full_manuscript.*`, `paper/source/` | present |
| 2 | Data card and license | `data/DATA_CARD.md`; licence of the code: `PENDING (researcher decision)` (the repository has no LICENSE file, `paper/AUTHOR_METADATA_REQUIRED.md`); FIOT data licence: unresolved at source (`paper/DATASET_LICENSE_REVIEW.md`) | data card present; **licence: pending decision** |
| 3 | Frozen split files | `splits/frozen_split_files/` (CSV lists and `SPLITS.json`), checked by `splits/export_splits.py --check` | present (derived from the frozen rule; selection/calibration ids are derived, not recorded, see `splits/README.md`) |
| 4 | Executable source code | `src/`, `research/` | present |
| 5 | Environment file | `environment.yml`, `seeds.json` | present |
| 6 | Configuration files | `configs/` | present |
| 7 | Raw seed results | `results/raw_seed_outputs/` (per-observation score tables of all 18 + 6 fits, freeze records, summaries) | present |
| 8 | Figures and tables | `figures/`, `paper/source/tables/`, `results/raw_seed_outputs/geo_pub_{1,2}/tables.md` | present |
| 9 | Model checkpoints or hashes | `checkpoints/MANIFEST.json` (hashes), `checkpoints/README.md` | present as hashes; weights not included |
| 10 | One-command demo | `python demo/run_demo.py` | present |
| 11 | Expected demo output | `demo/expected_output.txt`, `demo/expected_output.sha256`, `demo/expected_figures.sha256`, `demo/input_manifest.json`, `demo/fallback/README.md` | present |
| 12 | Contribution statement | `CONTRIBUTIONS.md` | **template only** |
| 13 | Failure and limitation log | `FAILURES_AND_LIMITATIONS.md` | present |
| 14 | Reproduction README | this file | present |

## 3. Environment

The recorded run environment of every GEO-PUB fit is in
`results/raw_seed_outputs/geo_pub_{1,2}/FREEZE.json` (`fits[*].runtime`):
Python 3.13.18, numpy 2.5.5, torch 2.15.0+cu132 executed on CPU with 2
threads. `environment.yml` pins these together with scipy 1.18.1 and
matplotlib 3.11.2 (the paper environment); `seeds.json` lists the training
seeds 0, 1, 2, `split_seed` 0 and the bootstrap seed 20261208.

Alternatives that appear elsewhere in the repository and are **not** the
recorded environment:

* repository `README.md` (CPU experiment): Python 3.12 and `torch==2.15.0+cpu`
  from the PyTorch CPU index;
* repository CI workflows (`.github/workflows/*.yml`): Python 3.12 and
  `torch==2.14.1+cpu`;
* `cpu_delivery_2026-11-04` records: Python 3.12.14, numpy 2.3.5, torch 2.15.0+cpu.

Bit-identical results are only claimed for the recorded environment
(Section 8). The demo, the figure regeneration, the split check and the
checkpoint-manifest check need **only numpy, scipy and matplotlib**; torch is
never imported by them. CPU model and RAM (random-access memory) of the GEO-PUB and
FIOT-CNN/2 runs: NOT STATED; the CPU-delivery record names two CPUs and 8 GiB RAM
(`data/DATA_CARD.md`).

```bash
# full environment (conda)
conda env create -f environment.yml && conda activate geo-final-project
# demo-only environment (pip, no torch)
python -m venv .venv_demo && . .venv_demo/bin/activate
pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2
export OMP_NUM_THREADS=2
```

## 4. One-command demo

Run from `final_project/` (the script also works from any current directory
and from an extracted archive without `.git`):

```bash
cd final_project
OMP_NUM_THREADS=2 python demo/run_demo.py
```

What it does: (1) verifies every entry of `demo/input_manifest.json` (SHA-256
and size of each input; for the 24 score tables also array names, shapes and
dtypes read with `numpy.load(..., allow_pickle=False)`); (2) runs the
repository's own evidence audit inside the package,
`python -m research.geo_pub.audit --results results/raw_seed_outputs/geo_pub_1 --paper paper/source/geo_cnn_paper.md`
(subprocess, `OMP_NUM_THREADS=2`, `PYTHONHASHSEED=0`); (3) compares the
captured stdout byte for byte with `demo/expected_output.txt`.

Expected output (the first line goes to stderr, the second and the last line to
stdout, all three printed by the demo;
the middle lines are the audit's stdout, identical to `demo/expected_output.txt`;
the first line shows the absolute path of `final_project/` on the machine running
the demo, the counts on the second line are those recorded in
`demo/input_manifest.json`):

```text
final_project demo root: <absolute path of final_project>
inputs: 125 entries verified (24 score tables, 948 arrays)
PASS: freeze identities (configuration, protocol, 6 execution files, 73 src files, data manifest); 18 fits; 90 fit-by-condition group-range checks; 2250 ranking/count populations recomputed with geoml.openset_metrics; 690 seed means; 5 bootstrap intervals reproduced.
PASS: 231 generated table rows found verbatim in paper/source/geo_cnn_paper.md.
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/audit.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/figures.py
NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/tables.py
Boundary: score tables are taken as given; regenerating them needs the data and checkpoints outside Git.
DEMO PASS sha256=b4a12a071c0e31b22868c2c325813c5225785b5b4df5b4bdd6e3a3444c1a8f9c
```

The sha256 after `DEMO PASS` is the value in `demo/expected_output.sha256`.
Runtime is a few seconds on CPU. Exit codes: 0 pass, 2 input mismatch (the
differing path is printed), 3 output mismatch (the first differing line and a
unified diff are printed, and the actual output is saved to
`demo/last_run_stdout.txt` / `demo/last_run_stderr.txt`), 4 missing dependency.
The comparison is platform independent: CRLF line endings, trailing whitespace
and backslashes are normalised before comparing, because the frozen audit prints
its `--paper` argument as a `Path` and Windows renders that with backslashes.
There is no graphical interface: the demo is a console check whose evidence is
the printed text above. `python demo/run_demo.py --self-test` prints
the manifest counts and the environment versions and runs no action. If the
live run fails, follow `demo/fallback/README.md` (cached output, committed
figures; no video is stored in the package).

What the demo proves: the committed score tables, freeze identities, summary
metrics, bootstrap intervals and manuscript table rows are mutually consistent.
What it does not prove: that the checkpoints can be regenerated (that needs the
full reproduction of Section 7) or that the method performs well.

## 5. Figures

```bash
cd final_project
OMP_NUM_THREADS=2 python demo/run_demo.py --figures
```

After the plain demo this regenerates the twelve GEO-PUB figure PNGs from the
stored summaries into `demo/out_figures/` with the four
`python -m research.geo_pub.figures ...` commands listed as `# job` lines in
`demo/expected_figures.sha256` (`--geo results/raw_seed_outputs/geo_pub_1/summary.json --fiot results/raw_seed_outputs/fiot_cnn2_2026-12-08.json`, `--geo2 results/raw_seed_outputs/geo_pub_2/summary.json`, each in `row` and `column` layout).
Each PNG's SHA-256 is compared with that file; expected last line
`FIGURES PASS ...`. If matplotlib output differs across toolchains, the line
for that figure reads `regenerated, hash differs (toolchain)` and the image
shape is compared instead, and the last line is
`FIGURES PASS WITH TOOLCHAIN DIFFERENCES`; a difference is never hidden. The
committed reference PNGs are `figures/geo_pub_1/*.png` and
`figures/geo_pub_2/*.png` (byte copies of `docs/figures/...`). PDFs are
written next to the PNGs but are not compared.

## 6. Audits

| Audit | Where it runs | Command | Expected |
|---|---|---|---|
| GEO-PUB/1 evidence audit | inside the package (this is the demo action) | `python -m research.geo_pub.audit --results results/raw_seed_outputs/geo_pub_1 --paper paper/source/geo_cnn_paper.md` | the six lines of `demo/expected_output.txt`, exit 0 |
| GEO-PUB/2 evidence audit | **repository root only** | `python -m research.geo_pub.audit --results docs/results/geo_pub_2 --config configs/geo_pub2.json --paper paper/geo_cnn_paper.md` | `PASS: ...` lines, exit 0 |
| Archive (CPU delivery) audit | repository root | `python research/cpu_delivery/audit.py` | exit 0 |
| Paper evidence audit | repository root | `python paper/audit_evidence.py` | exit 0 |
| B2 / paper validation | repository root | `python paper/validate_geo_b2.py` | exit 0 |
| Split derivation check | package | `python splits/export_splits.py --check` | exit 0 |
| Checkpoint manifest check | package | `python checkpoints/build_manifest.py --check` | exit 0 |
| Byte-copy check | repository checkout | `python final_project/build_package.py --check` | exit 0, no differences |

The GEO-PUB/2 audit cannot run inside the package: its follow-up mode resolves
the GEO-PUB/1 development artefacts at the fixed repository path
`ROOT / "docs/results/geo_pub_1"` (`research/geo_pub/audit.py`, function
`follow_up`), which does not exist in the package layout. The package does not
imitate that output; run it from a repository checkout.

## 7. Full reproduction (from the repository root, not from the package)

The simulated observations and the checkpoints are not stored. Regenerating
them runs the repository's staged pipeline (`generate -> fit -> freeze ->
test -> analyze -> compare`) through one script, writing **outside** the
repository:

```bash
# from the repository root, with the environment of Section 3 (torch required)
export OMP_NUM_THREADS=2
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out <dir-outside-repo>
python scripts/reproduce_geo_pub.py --protocol geo-pub-2 --out <dir-outside-repo-2>
# compare an existing run directory with the committed records, run nothing, write nothing:
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out <dir-outside-repo> --compare-only
python scripts/reproduce_geo_pub.py --protocol geo-pub-1 --out <dir-outside-repo> --compare-only --strict   # exit 3 unless bit-identical
```

Options: `--workers` (generation processes, default 4), `--threads` (default
2), `--fit-jobs` (default 1), `--stages`, `--report-only`, `--report-dir`,
`--config`. Expected final line of the comparison:
`RESULT: 18/18 fits reproduced bit for bit.` (GEO-PUB/2: `/6`). In the pinned
environment the 2026-12-12 rerun reproduced 18/18 fits bit for bit; 15 of 18
score tables were byte-identical and 14 k-NN entries of the three A160 tables
differed by at most 3.6e-15 (`docs/guides/geo_pub_yeniden_uretim.md`); in that
case `--strict` exits 3 and the tables are reported as differing by
floating-point rounding. Duration: the paper states that data generation and
the 18 fits "each took well under one hour" on four CPU cores with parallel
processes. The duration of the 12 December 2026 rerun is NOT STATED in the
repository records.

The package's own helper `data/download_and_prepare.py` (standard library
only, no torch, no download) has two subcommands:
`python data/download_and_prepare.py geo-pub --protocol geo-pub-1 --out <dir-outside-repo>`
runs only the `generate` stage (`python -m research.geo_pub.run generate`) and
verifies every produced artefact against `data/data_manifest_geo_pub_1.json`
(`--protocol geo-pub-2`, `--verify-only`, `--dry-run` likewise);
`python data/download_and_prepare.py fiot --archive <local data.7z>` verifies a
user-supplied FIOT archive by SHA-256 and size without downloading or
redistributing it. Exit codes: 0 verified, 1 hash/size mismatch, 2 usage error.

## 8. Package maintenance

```bash
# from the repository root
python final_project/build_package.py --check     # default: every byte copy against its source, MANIFEST.sha256 against the tree; exit 1 listing differences
python final_project/build_package.py --refresh   # re-copy from the repository, rerun the split exporter, the checkpoint manifest builder and demo --record --force, rewrite MANIFEST.sha256, PACKAGE_MAP.md, BUILD_INFO.json
python final_project/build_package.py --manifest-only
```

`BUILD_INFO.json` records the git HEAD, its commit time (not the wall clock)
and the Python version of the build. The copy list is a single table in
`build_package.py`; glob roots are resolved through `git ls-files`, so
untracked files are never copied. The repository test
`tests/test_final_project_package.py` runs these checks, the split assertions,
the manifest equality, the demo and the launcher checks.

### Desktop launchers (`Masaustu/`, repository root)

The sibling folder `Masaustu/` holds launchers for a machine without the
repository tooling. They find `final_project` either next to themselves
(extracted bundle) or one level up (repository checkout), create a local venv
`.venv_demo` with the three demo packages (no torch), and exit non-zero with a
message if Python 3.12 or newer (required by the numpy/scipy pins) or
`final_project` is missing.

| Launcher | Does |
|---|---|
| `Masaustu/KUR.bat`, `Masaustu/kur.sh` | create `.venv_demo` next to the launcher and `pip install numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2` |
| `Masaustu/DEMO_CALISTIR.bat`, `Masaustu/demo_calistir.sh` | run `python final_project/demo/run_demo.py` (Section 4) |
| `Masaustu/SEKILLER.bat`, `Masaustu/sekiller.sh` | run `python final_project/demo/run_demo.py --figures` (Section 5) |
| `Masaustu/make_desktop_bundle.py` | build `dist/GEO_Final_Project_Masaustu.zip` (deterministic zip; prints size and sha256; `--dry-run` lists members) |
| `Masaustu/README.md` (English), `Masaustu/KULLANIM.md` (Turkish) | step-by-step instructions |

## 9. What is not in the package, and why

* **Model weights.** Binding repository rule (`AGENTS.md`: checkpoints,
  generated data and virtual environments stay outside Git). The frozen
  records carry the SHA-256 of every checkpoint instead;
  `checkpoints/MANIFEST.json` lists all 58 (18 GEO-PUB/1, 6 GEO-PUB/2, 31
  FIOT-CNN/2, 3 CPU delivery) and `checkpoints/README.md` explains how to
  verify a locally regenerated checkpoint against them.
* **Simulated observations.** 4,851 GEO-PUB/1 and 954 new GEO-PUB/2 test
  observations are regenerated by Section 7; their identities are in
  `data/data_manifest_geo_pub_{1,2}.json`.
* **FIOT images, per-recording scores and FIOT weights.** The licence
  statements of the source conflict (CC BY-SA 4.0 field versus CC BY-NC-SA 4.0
  description) and redistribution is BLOCKED (`paper/DATASET_LICENSE_REVIEW.md`);
  only aggregate records are included.
* **A demo video.** Binary media stay outside Git; whether a recording exists
  is NOT STATED (`demo/fallback/README.md`).
* **A repository LICENSE.** `PENDING (researcher decision)`.
* **Author names and affiliations.** NOT STATED (`paper/AUTHOR_METADATA_REQUIRED.md`);
  `CONTRIBUTIONS.md` is a template.

## 10. Limits of this package

* Bit-identity of regenerated checkpoints and score tables is shown only in
  the pinned environment of Section 3. A rerun of the same code, configuration
  and seeds in another environment reproduced partitions and counts but not the
  weights (seed-mean accuracy 0.703 -> 0.658 for the archived CPU-delivery
  campaign, paper Section 9.7).
* Selection and calibration group ids are derived by re-executing the frozen
  rule; the runs stored only their counts (`splits/README.md`).
* The GEO-PUB/2 audit runs only from the repository root (Section 6).
* The demo verifies stored evidence; it trains nothing and infers nothing.
* The complete failure and limitation log, each item with `path:line`
  evidence, is `FAILURES_AND_LIMITATIONS.md`.

## 11. Where each paper number comes from

| Paper element | Source in the package |
|---|---|
| Every table row (GEO-PUB/1 keys G*, F*, P*, D*, R*; GEO-PUB/2 keys H*) | `results/raw_seed_outputs/geo_pub_1/tables.md`, `results/raw_seed_outputs/geo_pub_2/tables.md` (byte copies also under `paper/source/tables/`); rows are copied verbatim into the manuscript by `paper/source/assemble_geo_cnn.py` and verified by the audit (`PASS: 231 generated table rows found verbatim ...`) |
| Seed means, bootstrap intervals, paired contrasts | `results/raw_seed_outputs/geo_pub_{1,2}/summary.json` (recomputed from `scores/*.npz` by the audit) |
| Per-observation scores, predictions, labels, groups, C/I | `results/raw_seed_outputs/geo_pub_{1,2}/scores/<arm>-s<seed>.npz` |
| Checkpoint hashes, thresholds, selected epochs, partitions | `results/raw_seed_outputs/geo_pub_{1,2}/FREEZE.json`, `checkpoints/MANIFEST.json` |
| Development-only diagnostic and post hoc breakdowns | `results/raw_seed_outputs/geo_pub_1/development_diagnostic.json`, `posthoc.json` |
| FIOT-CNN/2 and CPU-delivery rows, rerun tables | `results/raw_seed_outputs/fiot_cnn2_2026-12-08.json`, `fiot_cnn2_2026-12-08.freeze.json`, `cpu_delivery_2026-11-04.json`, `cpu_delivery_2026-11-04/`, `reproduction_2026-12-08.json` (copied aggregates; not recomputed by the GEO-PUB audit) |
| Figures | `figures/`; regenerated from the summaries by Section 5 |
