# Demo fallback

What to show if the live demo (`python demo/run_demo.py`, run from `final_project/`) cannot be run
or does not pass during the presentation. Nothing in this folder is new evidence: every item below
points at files that already exist in the package and says exactly how they were produced.

## 1. Cached expected output (`demo/expected_output.txt`)

`demo/expected_output.txt` is the exact stdout (750 bytes, LF line endings) of the demo action

```
python -m research.geo_pub.audit --results results/raw_seed_outputs/geo_pub_1 --paper paper/source/geo_cnn_paper.md
```

run once by the package builder inside `final_project/` with Python 3.13.18, numpy 2.5.5,
scipy 1.18.1, matplotlib 3.11.2 (`OMP_NUM_THREADS=2`, `PYTHONHASHSEED=0`; recorded in
`demo/input_manifest.json`, key `recorded_with`). Its SHA-256 is in `demo/expected_output.sha256`
and is the value printed after `DEMO PASS sha256=` by a passing run.

Show the file and read it line by line. It states what the audit checked:

* freeze identities (configuration, protocol text, 6 execution files, 73 `src/` files, data manifest);
* 18 fits, 90 fit-by-condition scenario-group range checks;
* 2250 ranking/count populations recomputed from the committed score tables with `geoml.openset_metrics`;
* 690 seed means and 5 bootstrap intervals reproduced;
* 231 generated table rows found verbatim in the manuscript copy `paper/source/geo_cnn_paper.md`;
* three `NOTE:` lines (reporting files `audit.py`, `figures.py`, `tables.py` edited after the freeze;
  they do not take part in scoring) and the `Boundary:` line (the score tables are taken as given;
  regenerating them needs the data and checkpoints that are outside Git).

The GEO-PUB/2 audit is not part of the in-package demo: `research/geo_pub/audit.py` resolves the
GEO-PUB/1 development artefacts at the fixed repository path `docs/results/geo_pub_1`, so it runs
only from the repository root (`python -m research.geo_pub.audit --results docs/results/geo_pub_2
--config configs/geo_pub2.json --paper paper/geo_cnn_paper.md`). Do not present a GEO-PUB/2 demo
result that was not produced that way.

To show that the cached file is untouched without running the demo:

```
cd final_project/demo && sha256sum -c expected_output.sha256   # prints: expected_output.txt: OK
```

## 2. Committed figures (`figures/geo_pub_1/`, `figures/geo_pub_2/`)

The twelve PNG files that `python demo/run_demo.py --figures` regenerates into `demo/out_figures/`
are byte copies of the repository figures and can be opened directly:

| Figure (row layout) | Column-width variant | Source summary |
|---|---|---|
| `figures/geo_pub_1/geo_pub_scores_by_family.png` | `..._column.png` | `results/raw_seed_outputs/geo_pub_1/summary.json` |
| `figures/geo_pub_1/geo_pub_training_size.png` | `..._column.png` | same |
| `figures/geo_pub_1/geo_pub_payload_shift.png` | `..._column.png` | same |
| `figures/geo_pub_1/geo_pub_plan_input.png` | `..._column.png` | same |
| `figures/geo_pub_1/fiot_cnn2_leave_one_class_out.png` | `..._column.png` | `results/raw_seed_outputs/fiot_cnn2_2026-12-08.json` |
| `figures/geo_pub_2/geo_pub2_training_length.png` | `..._column.png` | `results/raw_seed_outputs/geo_pub_2/summary.json` |

`demo/expected_figures.sha256` records, for each regenerated PNG, its SHA-256, the committed
counterpart and whether the two were byte-identical when the builder recorded them (all twelve were,
in the environment named in the file's header). The exact `research.geo_pub.figures` commands are
listed in that file's `# job` lines. PDFs are written next to the PNGs but are not compared.

## 3. Video

No screen recording is stored in the package or in the repository (binary media stay outside Git by
repository rule). Whether a recording of the demo exists and where it is kept: NOT STATED.

## Reading a failed live run

| Exit code | Printed | Meaning / what to do |
|---|---|---|
| 4 | `missing dependency: ...` | numpy, scipy or matplotlib not importable in the interpreter used. Install `numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2` (no torch) or use the launcher's `.venv_demo`; then fall back to section 1. |
| 2 | `INPUT MISMATCH` + paths | A package file differs from `demo/input_manifest.json` (sha256, size, or array names/shapes/dtypes of a score table). Typical cause: a file re-saved by an editor or line endings converted on checkout. Show the listed path; do not edit the manifest. From a repository checkout, `python final_project/build_package.py --check` names the differing copies. |
| 3 | `OUTPUT MISMATCH: line N` | The audit ran but its stdout differs from the cached output (or the audit itself exited non-zero; its stderr is printed). Show the printed expected/actual pair and the cached file from section 1. The cached output is only claimed for the recorded environment. |
| 0 with `FIGURES PASS WITH TOOLCHAIN DIFFERENCES` | per-figure `regenerated, hash differs (toolchain)` | The PNG bytes differ from the recorded hash but the image has the committed shape. This is reported, never hidden; the committed PNGs (section 2) remain the reference. |

`python demo/run_demo.py --self-test` runs no action and prints the manifest counts, the recorded
environment and the current one; use it first when a run fails, to see which versions differ.
