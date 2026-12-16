# Failure and limitation log

Every entry names what failed or is limited, cites the evidence as
`path:line` with a verbatim quote (paths are repository paths; files that are
byte-copied into this package are also available under the package path given
in `PACKAGE_MAP.md`), states the status at the time of packaging and the
consequence for the claims of the paper and of this package. Negative and
inconclusive results are kept. Nothing here is softened or resolved by the
package: it documents.

Status vocabulary: **open** (nothing done), **documented** (the limitation is
stated in the paper or records and bounds the claim), **blocked** (needs a
decision or resource outside the repository), **pending decision** (researcher
decision outstanding), **NOT STATED** (no record exists).

Quotations are verbatim. Where the only record of a fact is in Turkish
(`docs/guides/geo_pub_yeniden_uretim.md`, `docs/plan/DURUM.md`), this log quotes
the English statement of the same result from the paper or the readiness record
and gives only a `path:line` pointer to the Turkish record; it does not quote or
translate the Turkish text (package files are English).

Abbreviations: GEO = geostationary; CNN = convolutional neural network;
GNSS = global navigation satellite system; CW = continuous wave;
C/I = carrier-to-interference ratio; AUROC = area under the receiver operating
characteristic curve; MSP = maximum softmax probability; k-NN = k-nearest
neighbours; ViM = virtual-logit matching; CPU = central processing unit;
GPU = graphics processing unit; CI = continuous integration; FIOT = the
Fraunhofer laboratory data release used in the paper (listed as "Spectrum & LC
Laboratory Dataset (FIOT)" in `paper/geo_cnn_literature_audit.md:59`); what the
letters FIOT stand for is NOT STATED in the repository.

---

## 1. No measured geostationary (GEO) transponder data; everything GEO is simulation

* **What.** All GEO results come from the project's own payload-level
  simulator. No measured downlink was used or available.
* **Evidence.** `paper/geo_cnn_paper.src.md:323`: "**No measured GEO data.** Every GEO statement is about a simulation that has not been validated against measured transponder downlinks (Table 2 lists what it omits). Operational thresholds cannot be derived from it."
  `paper/geo_cnn_paper.src.md:359`: "It does not support a claim of operational GEO performance, of a new method or of transfer between the two domains. Measured GEO transponder data are the missing element."
* **Status.** Documented; blocked (no measured data exists in the project).
* **Consequence for the claims.** Every accuracy, AUROC (area under the
  receiver operating characteristic curve) and rejection figure
  is a statement about the simulator. No operational threshold, deployment
  claim or field performance follows from the package.

## 2. Weak unknown rejection at known-only thresholds (the main negative result)

* **What.** With thresholds frozen on known calibration data, no post-hoc score
  rejected more than 16 % (GEO-PUB/1) or 17 % (GEO-PUB/2) of the unseen
  interference; the better classifier of GEO-PUB/2 did not fix this.
* **Evidence.** `paper/geo_cnn_paper.src.md:6`: "at thresholds calibrated on known data only, no score rejects more than 16 % of the unseen interference" and "yet rejection stays at or below 17 %: the better classifier labels weak unseen events as clean."
* **Status.** Documented (kept as the central negative result).
* **Consequence for the claims.** The paper claims a baseline and documented
  limits, not an open-set recognition method. Any statement that the scores
  "detect" unseen interference at an operating point is not supported.

## 3. The frozen GEO-PUB/1 recipe was under-trained (found after the test was scored)

* **What.** A development-only diagnostic showed that strong continuous-wave
  (CW) tones are
  plainly visible yet poorly recognised; 40 instead of 10 epochs raised the
  selection macro-F1 from 0.797 to 0.876. Because this was found after the
  GEO-PUB/1 test, the GEO-PUB/1 numbers stand as reported and the longer recipe
  was evaluated only under the separate GEO-PUB/2 protocol.
* **Evidence.** `paper/geo_cnn_paper.src.md:191`: "The frozen recipe was under-trained." and "Because this was found after the GEO-PUB/1 test had been scored, the GEO-PUB/1 results stand as reported, and the longer recipe was evaluated under a separate pre-declared protocol on fresh test scenes (Section 9.8)."
* **Status.** Documented; follow-up executed (GEO-PUB/2).
* **Consequence for the claims.** GEO-PUB/1 absolute accuracies (0.793 for
  A320) describe an under-trained network; comparisons between GEO-PUB/1 arms
  remain valid because all arms share the recipe, but they should not be read
  as the ceiling of the architecture.

## 4. The carrier plan is necessary and is a source of false reports when misregistered

* **What.** Removing the plan mask drops unauthorized-carrier recall from
  1.000 to 0.652; shifting the plan by 0.25 MHz (the smallest shift tested)
  turns most clean observations into interference reports.
* **Evidence.** `paper/geo_cnn_paper.src.md:359`: "The carrier plan was necessary to recognize an unauthorized carrier and became a source of false reports when misregistered by 0.25 MHz (1.3 frequency bins, the smallest shift tested)."
  `paper/geo_cnn_paper.src.md:209`: "a carrier can only be recognized as unauthorized relative to a plan."
* **Status.** Documented; smaller shifts and plan errors other than pure
  frequency shifts were not tested (entry 8).
* **Consequence for the claims.** The plan-conditioned input is both a
  requirement and a vulnerability; robustness to plan error is not established
  below 0.25 MHz.

## 5. Virtual-logit matching (ViM) and Mahalanobis thresholds do not survive a change of transponder bandwidth

* **What.** Under the 72 MHz payload shift, the thresholds of two of the three
  feature-based scores, calibrated on the 36 MHz transponder, no longer hold.
* **Evidence.** `paper/geo_cnn_paper.src.md:359`: "The thresholds of two of the three feature-based scores (ViM and Mahalanobis) did not survive a change of transponder bandwidth."
* **Status.** Documented.
* **Consequence for the claims.** Feature-based score thresholds are specific
  to the calibrated transponder configuration; no transfer across bandwidth is
  claimed.

## 6. Synthetic unknown families only

* **What.** Four synthetic waveform families stand in for "unseen
  interference"; they share the injection point and the carrier-to-interference
  (C/I) range of the known events.
* **Evidence.** `paper/geo_cnn_paper.src.md:324`: "**Synthetic unknown families.** Four waveforms do not span operational interference. They share the uplink injection point and the C/I range of the known events."
* **Status.** Documented.
* **Consequence for the claims.** The rejection rates are rates against these
  four families, not against operational interference.

## 7. One compact classifier, one recipe; no other architecture, no dedicated open-set training

* **What.** A single pre-declared architecture (SmallResNet, width 8; 78,132
  parameters with the plan-referenced input, 77,932 in the no-plan N320 arm,
  `checkpoints/MANIFEST.json`) and recipe; the follow-up changed training length only.
* **Evidence.** `paper/geo_cnn_paper.src.md:325`: "**One compact classifier.** A single architecture and recipe were pre-declared. The follow-up changed only the training length, chosen among three candidates on 40 selection groups; longer schedules, other architectures and wider searches were not explored. Dedicated open-set training methods were out of scope."
  `docs/results/GEO_PUB_2_2026-12-08.md:98`-`99`: "the selection is disclosed and is itself noisy. Longer schedules, other" / "architectures and training-time open-set methods were not explored."
* **Status.** Documented.
* **Consequence for the claims.** Results characterise this classifier family
  under this recipe; they say nothing about what a different architecture or
  a training-time open-set method would achieve.

## 8. One factor at a time; combined shifts, missing carriers and stale plans untested

* **Evidence.** `paper/geo_cnn_paper.src.md:327`: "**One factor at a time.** Payload shifts change one factor each and plan errors are pure frequency shifts; combinations, missing carriers and stale plans were not tested here."
  `docs/results/GEO_PUB_2_2026-12-08.md:103`: "* Only the in-distribution condition was evaluated; payload shift was not" (continued on line 104: "repeated for L320.")
* **Status.** Documented; open.
* **Consequence for the claims.** Payload-shift conclusions hold for single
  shifts of the 10-epoch arms only; the 40-epoch L320 recipe has no shift
  evidence at all.

## 9. Three training seeds only; intervals exclude training and calibration sampling; contrasts unadjusted

* **Evidence.** `paper/geo_cnn_paper.src.md:326`: "They exclude training-set and calibration-set sampling, and three training seeds describe optimization variability only coarsely. Contrasts are descriptive and unadjusted for multiplicity."
  `docs/results/GEO_PUB_2_2026-12-08.md:105`-`106`: "* Intervals resample test scenario groups at fixed fits and thresholds. Three" / "  seeds; contrasts descriptive and unadjusted."
* **Status.** Documented.
* **Consequence for the claims.** Seed ranges are not confidence intervals on
  optimisation variability; the bootstrap intervals cover test-group sampling
  only; no contrast is a significance test.

## 10. No non-neural comparator was evaluated on the frozen GEO-PUB test split

* **What.** The only hand-written detector in the study (largest excess of the
  time-averaged spectrum over its running median) was evaluated on validation
  data only, after the test had been scored; no classical detector appears in
  the GEO-PUB test tables. The convolutional neural network (CNN) itself is the
  baseline the paper contributes.
* **Evidence.** `paper/geo_cnn_paper.src.md:191`: "We examined this after the test results, using validation data only (no test observation was read; values in `docs/results/geo_pub_1/development_diagnostic.json`). A hand-written statistic with no fitted parameter, the largest excess of the time-averaged spectrum over its running median, separates validation CW from validation clean observations with AUROC 0.825".
  `paper/geo_cnn_paper.src.md:6`: "We contribute a baseline, code and documented limits, not a new method."
* **Status.** Open (not done under the frozen protocol).
* **Consequence for the claims.** The paper cannot state that the CNN
  outperforms a classical detector on the test split; the development
  diagnostic shows only that the frozen CNN left information unused.

## 11. Results are not bit-identical across software environments (archived campaigns)

* **What.** Rerunning the archived CPU-delivery campaign with the same code,
  configuration and seeds in another environment reproduced partitions and
  counts but not the weights; seed-mean accuracy moved from 0.703 to 0.658 and
  one seed moved by 0.13.
* **Evidence.** `paper/geo_cnn_paper.src.md:239`: "Data partitions and counts were identical; the fitted networks were not, and seed-mean accuracy moved from 0.703 to 0.658. Per-seed accuracy was 0.703, 0.709 and 0.696 in the archived run and 0.715, 0.576 and 0.684 in the rerun: one seed moved by 0.13, about ten times the seed range of the archived run."
  `docs/results/GEO_PUB_1_2026-12-08.md:79`-`80`: "Partitions and counts are identical; fitted networks" / "are not: seed-mean accuracy 0.703 → 0.658, MSP AUROC 0.619 → 0.622, Energy 0.565 → 0.524, Mahalanobis"
  `docs/results/reproduction_2026-12-08.json:297`: `"rerun": 0.6582278481012658`
  `paper/PUBLICATION_READINESS.md:155`: "| 6 | Pin the software environment for anyone who needs bit-identical reruns | Researchers | Partly done: environment recorded; results are not bit-identical across environments |"
* **Status.** Documented; the archived files were not modified.
* **Consequence for the claims.** Reproducibility is claimed for the procedure
  and the qualitative result; bit-level reproducibility only within one pinned
  environment (entry 12). A reviewer who reruns elsewhere should expect
  different weights and numbers of the same order.

## 12. Bit-identity shown only in the pinned environment, and not for every score table

* **What.** The 2026-12-12 full GEO-PUB/1 rerun in the recorded environment
  reproduced all 18 fits bit for bit; 15 of 18 score tables were
  byte-identical and 14 k-nearest-neighbour (k-NN) entries of the three A160
  tables differed at the 1e-15 level, so `--strict` comparison exits 3.
* **Evidence.** `paper/geo_cnn_paper.src.md:239`: "In that pinned environment, a full GEO-PUB/1 rerun on 12 December 2026 reproduced all 18 fitted networks and every reported number exactly; 14 of the stored k-NN test scores differed at the 10^−15^ level (`docs/guides/geo_pub_yeniden_uretim.md`)."
  The per-table detail (15 of 18 score tables byte-identical; 14 k-NN entries of the three A160 tables differing by at most 3.6e-15; the bit-identity claim verified for the models, not for every score table) is recorded in Turkish at `docs/guides/geo_pub_yeniden_uretim.md:223`-`230` (not quoted here; package files are English). The English statement of the same result is the paper quotation above.
* **Status.** Documented.
* **Consequence for the claims.** `checkpoints/MANIFEST.json` hashes are
  reachable only in the environment of `environment.yml`; a hash mismatch
  elsewhere is expected and is not evidence of a code or data error.

## 13. No model weights in the package or in Git

* **What.** The package carries checkpoint hashes (58 entries) but no weight
  file.
* **Evidence.** `AGENTS.md:21`-`22`: "- Keep raw/generated datasets, checkpoints, virtual environments and credentials" / "  outside Git. Commit configs, commands and small honest experiment summaries."
  `paper/geo_cnn_paper.src.md:345`: "Simulated observations (4,851 in GEO-PUB/1 and 954 new test observations in GEO-PUB/2) and checkpoints are regenerated by the commands above and are not stored in the repository."
* **Status.** Documented; by rule.
* **Consequence for the claims.** The demo cannot run inference; it verifies
  stored evidence. Independent verification of a checkpoint requires the full
  rerun of README Section 7 and a hash comparison (`checkpoints/README.md`).

## 14. FIOT licence unresolved; FIOT images, per-recording scores and weights not redistributed

* **Evidence.** `paper/DATASET_LICENSE_REVIEW.md:8`: "**Status: BLOCKED (unresolved at source).** Every structured Zenodo field"
  `paper/DATASET_LICENSE_REVIEW.md:57`: "| Trained weights (FIOT fits) | This project | Unclear whether Adapted Material | Same conflict would decide NC | Local only | **BLOCKED for release.** Kept outside Git |"
  `docs/results/FIOT_CNN2_2026-12-08.md:124`-`125`: "licence statement of the source is unresolved ([`paper/DATASET_LICENSE_REVIEW.md`](../../paper/DATASET_LICENSE_REVIEW.md))," / "so images, per-recording scores and weights are not redistributed."
* **Status.** Blocked; pending decision (researchers; no contact with the
  dataset owners has been made or claimed).
* **Consequence for the claims.** FIOT-CNN/2 evidence in the package is
  aggregate only (`results/raw_seed_outputs/fiot_cnn2_2026-12-08*.json`); its
  31 fits cannot be re-scored from the package, and `data/download_and_prepare.py`
  only verifies a user-supplied archive.

## 15. FIOT laboratory data: small test classes, rendered spectrograms, best score depends on the held-out class

* **Evidence.** `paper/geo_cnn_paper.src.md:328`: "**Laboratory data.** FIOT images are rendered spectrograms without session identifiers; test classes are small (Tone: two recordings); the test split has been scored by two protocols; the palette may leak acquisition settings."
  `paper/geo_cnn_paper.src.md:6`: "with each of eight classes held out in turn, the best score depends on the held-out class, and operating points vary strongly between training seeds."
  `docs/results/FIOT_CNN2_2026-12-08.md:125`-`126`: "Nothing here transfers to GEO" / "transponder monitoring."
* **Status.** Documented.
* **Consequence for the claims.** No single score is recommended for the
  laboratory data, no transfer to GEO is claimed, and the two scorings of the
  same publisher test split are disclosed rather than hidden.

## 16. Post hoc analyses and the GEO-PUB/2 selection scores were known before its test

* **Evidence.** `paper/geo_cnn_paper.src.md:329`: "**Post hoc analyses.** The breakdowns in Appendix Tables A15 and A16 were made after the test results were seen and are labelled as such."
  `docs/results/GEO_PUB_2_2026-12-08.md:100`-`102`: "* The L320 fits are the 40-epoch diagnostic fits repeated (same recipe, seeds" / "  and data); their selection scores were therefore known when the test was run." / "  No test observation of either protocol entered the choice."
* **Status.** Documented (disclosed in the protocol text).
* **Consequence for the claims.** Appendix breakdowns are exploratory; the
  GEO-PUB/2 recipe choice was informed by development data only, which the
  protocol discloses.

## 17. Reporting files edited after the freeze; protocol text deviation (`analyze --scores` vs `--run`)

* **Evidence.** `docs/results/GEO_PUB_1_2026-12-08.md:86`-`87`: "* The reproduction block of `PROTOCOL.md` writes `analyze --scores <dir>`; the implemented and tested option" / "  is `analyze --run <run dir>`. The protocol file is bound by hash and was left unchanged."
  `docs/results/GEO_PUB_1_2026-12-08.md:88`-`90`: "* Reporting files (`audit.py`, `tables.py`, `figures.py`) were edited after the freeze (table layout, a" / "  follow-up mode, figure legends). They do not take part in scoring; the audit lists them and asserts that the" / "  six execution files are byte-identical to the freeze record."
  `final_project/demo/expected_output.txt:3`: "NOTE: reporting file changed after the freeze (does not affect scores): research/geo_pub/audit.py"
* **Status.** Documented; the audit reports the three `NOTE:` lines on every run.
* **Consequence for the claims.** Scoring code is frozen and verified;
  table/figure layout code is not, and the protocol text contains one command
  typo that must be read with the record.

## 18. The GEO-PUB/2 audit cannot run inside the package

* **What.** `research/geo_pub/audit.py` resolves the GEO-PUB/1 development
  artefacts at a fixed repository path, so its GEO-PUB/2 follow-up mode works
  only from a repository checkout. The package demo therefore runs the
  GEO-PUB/1 audit only and does not imitate a GEO-PUB/2 result.
* **Evidence.** `research/geo_pub/audit.py:33`: `ROOT = Path(__file__).resolve().parents[2]`
  `research/geo_pub/audit.py:199`: `    first = ROOT / "docs/results/geo_pub_1"`
* **Status.** Documented in README Section 6; by design (the file is
  hash-bound and cannot be edited for the package).
* **Consequence for the claims.** GEO-PUB/2 evidence in the package is
  verified only by the byte-copy check and the split check; its audit must be
  run from the repository root (command in README Section 6).

## 19. Selection and calibration group ids are derived, not recorded

* **What.** The runs stored only the counts of the selection and calibration
  partitions; the id lists in `splits/frozen_split_files/` re-execute the frozen
  rule and cannot be checked against a stored list.
* **Evidence.** `research/geo_pub/run.py:87`-`88`: `    val_groups = np.random.default_rng(cfg["split_seed"]).permutation(np.unique(val["seed"]))` / `    count = int(np.ceil(len(val_groups) * cfg["calibration_fraction"]))`
  `research/geo_pub/PROTOCOL.md:56`-`57`: "All variants of a scenario group stay in one role. Validation groups are split" / "with `numpy.random.default_rng(0).permutation` into selection and calibration"
  `final_project/splits/README.md:57`: "## Caveat: selection and calibration ids are derived, not recorded"
* **Status.** Documented; verifiable only through counts and the test-group sets.
* **Consequence for the claims.** The test-group lists are confirmed against
  the score tables; the selection/calibration assignment is confirmed only in
  count (40 + 40) and by the rule's determinism.

## 20. CPU model and RAM of the recorded runs: NOT STATED

* **Evidence.** `docs/results/GEO_PUB_1_2026-12-08.md:32`: "| Execution | 8 December 2026, 4 CPU cores, Python 3.13.18, NumPy 2.5.5, PyTorch 2.15.0+cu132 (CPU execution), revision `90aab88` at freeze and test |"
  `paper/geo_cnn_paper.src.md:347`: "On this machine, with parallel processes, data generation and the 18 fits of GEO-PUB/1 each took well under one hour of wall-clock time, and FIOT-CNN/2 took 14 minutes."
  `final_project/environment.yml:9`: "# CPU model and RAM: NOT STATED in the records."
  `FREEZE.json` `fits[*].runtime` holds only `python`, `numpy`, `torch`, `torch_threads`.
* **Status.** NOT STATED.
* **Consequence for the claims.** Runtime figures ("well under one hour", "14
  minutes") cannot be transferred to another machine; the package reports them
  as the paper's own measurement only.

## 21. Two repository tests fail on this branch (dashboard evidence inventory)

* **What.** Six new top-level result files are not yet classified in the
  dashboard evidence map; two inventory tests fail. Re-run at packaging time
  with `/opt/geovenv/bin/python -m pytest -q tests/test_dashboard_evidence.py tests/test_dashboard_diagnostics.py`: `2 failed, 20 passed`.
* **Evidence.** `paper/PUBLICATION_READINESS.md:156`: "| 7 | Register the six new top-level result files in `dashboard/data/evidence_map.json` (see below) | Researchers | **Open**: the dashboard was out of scope for this work and was not edited, so two inventory tests fail on this branch (`tests/test_dashboard_evidence.py::test_every_scanned_result_and_gate_file_is_classified_and_no_entry_is_stale` and `tests/test_dashboard_diagnostics.py::test_no_provenance_check_fails_on_the_committed_repository`) |"
  `tests/test_dashboard_evidence.py:34`: `    assert not [e.path for e in entries if e.evidence_class == E.UNCLASSIFIED], "unclassified files exist"`
  `tests/test_dashboard_diagnostics.py:121`: `    assert failed == [], [f"{c.name}: {c.detail}" for c in failed]`
  The same two failing inventory tests are recorded in Turkish at `docs/plan/DURUM.md:59`-`60` (not quoted here; package files are English). The English statement of the same result is the `paper/PUBLICATION_READINESS.md:156` quotation above.
* **Status.** Open (dashboard out of scope; not touched by the package, which
  may not edit `dashboard/`).
* **Consequence for the claims.** No scientific number is affected; the
  repository's full test suite is not green on this branch, and this must be
  stated when "all tests pass" would otherwise be implied.

## 22. Author metadata, code licence and AI-use statement are pending

* **Evidence.** `paper/AUTHOR_METADATA_REQUIRED.md:3`-`4`: "**Status: PENDING — submission blocker.** The manuscript carries a visible" / "placeholder instead of an author line."
  `paper/AUTHOR_METADATA_REQUIRED.md:36`: `code_licence:             # the repository has no LICENSE file; choose one before citing it as "available"`
* **Status.** Pending decision (researchers). `CONTRIBUTIONS.md` is a
  template with `<<FILL IN>>` slots; the package licence is
  `PENDING (researcher decision)`.
* **Consequence for the claims.** The "Data card and license" and
  "Contribution statement" items of the course package are not complete; the
  code may not be described as released under an open licence.

## 23. Paper PDF and sources cannot be rebuilt inside the package

* **What.** `paper/source/assemble_geo_cnn.py` reads the generated tables from
  the repository path `docs/results/...`, which does not exist under
  `final_project/`; `paper/paper.pdf` is a byte copy of an external build
  output whose SHA-256 is recorded in `build_package.py`.
* **Evidence.** `paper/assemble_geo_cnn.py:24`-`25`: `ROOT = HERE.parent` / `SOURCES = (ROOT / "docs/results/geo_pub_1/tables.md", ROOT / "docs/results/geo_pub_2/tables.md")`
* **Status.** Documented in `paper/source/README_SOURCE.md`, which gives the
  repository-root commands.
* **Consequence for the claims.** The package shows the manuscript and its
  sources and verifies the table rows against the score tables (demo), but a
  rebuild of the PDF is a repository-root operation.

## 24. No demo video is stored

* **Evidence.** `final_project/demo/fallback/README.md:65`: "repository rule). Whether a recording of the demo exists and where it is kept: NOT STATED."
* **Status.** NOT STATED.
* **Consequence for the claims.** The fallback of the Week 14 demo contract is
  the cached expected output and the committed figures only.
