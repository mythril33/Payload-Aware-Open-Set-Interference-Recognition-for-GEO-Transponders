# Publication readiness — comparative-methods paper (8 December 2026)

Scope: `paper/geo_cnn_paper.md` ("A Reproducible CNN Baseline and Open-Set
Evaluation for Simulated GEO Transponder Spectrograms and Measured GNSS
Laboratory Data"). This file records what was inspected, what was changed, what
the evidence supports and what still blocks submission. It does not concern the
B2 benchmark, whose gates are unchanged (NO-GO, `benchmark_complete=false`).

**Classification: CONDITIONALLY PUBLICATION READY.** The manuscript is
scientifically defensible as a reproducibility / comparative-methods paper and
is complete enough for a preprint or a soundness-reviewed venue. It cannot be
submitted until the conditions in Section 8 are met; two of them (author
metadata, licence decision) can only be met by the researchers.

## 1. Baseline inventory (state before this work)

| Item | Finding | Evidence |
|---|---|---|
| Manuscript | `paper/geo_cnn_paper.md` at `main` (2,708 words), title "Deep Learning for Satellite Interference Recognition" | Git history of `paper/geo_cnn_paper.md` |
| GEO campaign | CPU-delivery-B1/1, 4 November 2026: 716 simulated observations; 159 train / 80 selection / 79 calibration / 158 known test / 160 unknown test; 36 MHz, one amplifier table, nominal back-off range; three training seeds | `docs/results/CPU_DELIVERY_2026-11-04.md`, `research/cpu_delivery/` |
| GEO result | Accuracy 0.7025; AUROC MSP 0.619, Energy 0.565, Mahalanobis 0.331; unknown rejection 1.3–2.3 % at about 96–98 % known acceptance | same |
| FIOT campaign | FIOT-CNN/1, 24 November 2026: Chirp held out; 227 known and 16 Chirp test recordings; three seeds | `docs/results/FIOT_CNN_2026-11-24.md` |
| FIOT result | 208/227 known correct in each fit; AUROC MSP 0.882, Energy 0.891, Mahalanobis 0.735; Mahalanobis rejects 0 of 16 | same |
| Unsupported or over-broad wording | Title and framing suggested a recognition method; the measured GNSS result was not clearly separated from GEO evidence; one held-out class and three seeds carried a general statement about scores | old manuscript |
| Missing analyses | No explanation of the negative open-set result; no training-size, plan-input or payload-shift evidence; no intervals on the earlier GEO numbers beyond seed ranges; no second held-out class on FIOT | old manuscript |
| Missing metadata | No authors, affiliations, funding, contribution or AI-use statements | old manuscript |
| Licence | Fraunhofer record: licence field CC BY-SA 4.0, description and README CC BY-NC-SA 4.0 | `paper/DATASET_LICENSE_REVIEW.md` |
| Reproducibility of the archive | Both archived campaigns rerun with the archived code, configuration and seeds: partitions and counts identical, fitted networks not bit-identical in a different software environment | `docs/results/reproduction_2026-12-08.json`, manuscript Tables 12 and A17 |

The archived result files were not modified. All new evidence is in new files.

## 2. What was done

| Step | Outcome | Record |
|---|---|---|
| GEO-PUB/1 protocol frozen before generation | Six arms × three seeds, five scores, in-distribution test on 240 fresh scenario groups (474 known, 480 unknown), four payload-shift tests (120 groups each), plan-mask shift; staged `generate → fit → freeze → test` with hash binding | `research/geo_pub/PROTOCOL.md`, `docs/results/GEO_PUB_1_2026-12-08.md` |
| Two additional scores (the permitted maximum) | Deep k-NN (k = 5) and ViM (dimension 64), settings fixed before data generation | `research/geo_pub/scores.py` |
| FIOT-CNN/2 protocol frozen before execution | Leave-one-class-out over all eight interference classes, ten seeds for Chirp, three otherwise (31 fits) | `research/public_data/FIOT_CNN2_PROTOCOL.md`, `docs/results/FIOT_CNN2_2026-12-08.md` |
| Diagnosis of the negative result | Pre-declared diagnostics plus a development-only check on validation data | manuscript Section 9.3, `docs/results/geo_pub_1/development_diagnostic.json` |
| GEO-PUB/2 follow-up, fixed before its test data were generated | Decision rule on development data met (40 epochs: selection macro-F1 0.876 against 0.797); two arms × three seeds on a further fresh test set (240 groups; 474 known, 480 unknown) | `research/geo_pub/PROTOCOL2.md`, `docs/results/GEO_PUB_2_2026-12-08.md` |
| Independent recomputation | `research/geo_pub/audit.py` recomputes every ranking metric and count with `geoml.openset_metrics`, reproduces the primary bootstrap intervals, checks role disjointness and that every manuscript table row equals the generated value | `sh paper/build_geo_cnn.sh` |
| Literature and novelty audit | Bounded search, 73 + 6 verified bibliography entries, verification depth per entry | `paper/geo_cnn_literature_audit.md` |
| Licence review | BLOCKED for redistribution; aggregate reporting only | `paper/DATASET_LICENSE_REVIEW.md` |
| Author metadata | Requirements listed; nothing invented | `paper/AUTHOR_METADATA_REQUIRED.md` |
| Manuscript rewritten | New title, 14 sections, limits per evidence domain, all tables generated | `paper/geo_cnn_paper.{md,docx,pdf}` |

Not done, with reasons: no measured GEO data exist; dual-polarization and
cancellation-residual inputs belong to the gated B2 pipeline and were not
touched; no GPU or full-scale B2 run was started; nobody was contacted about
the licence.

## 3. Scientific assessment

**Supported by the evidence (simulation unless stated).**

1. A compact CNN recognizes gross conditions (unauthorized carrier, overdrive) almost always and separates clean operation from a tone poorly under the frozen ten-epoch recipe (accuracy 0.793, interval 0.774–0.813, on 474 known test observations).
2. No post-hoc score gives a usable operating point under known-only calibration: at about 92–94 % known acceptance, 2–16 % of unknown observations are rejected; best pooled AUROC 0.730 (MSP).
3. The two added scores do not beat MSP (k-NN −0.118, ViM −0.104 in pooled AUROC, intervals excluding zero); Mahalanobis ranks below chance (0.321) for an identified reason.
4. More training scenes help recognition (+0.123 accuracy from 40 to 320 groups) and rejection only slightly.
5. The plan mask is needed to recognize an unauthorized carrier (recall 1.000 with, 0.652 without) and is a failure point: a 0.25 MHz mask shift relabels most clean observations as interference.
6. Thresholds of logit-based scores keep their known acceptance under simulated payload changes; ViM and Mahalanobis thresholds do not survive a 72 MHz transponder.
7. Measured GNSS laboratory data: which score separates a held-out class depends on the class; operating points vary strongly across training seeds (0–9 of 16 Chirps rejected by MSP over ten seeds).
8. Follow-up (GEO-PUB/2): training four times longer raises accuracy from 0.795 to 0.890 (+0.095, interval +0.076 to +0.114) on a further fresh test set; pooled AUROC rises for four scores (k-NN +0.134, MSP +0.031) but the best rejection rate is 16.9 % (k-NN). Under-fitting explains much of the weak recognition and little of the weak rejection.
9. The GEO-PUB/1 primary result replicates on that second test set with bit-identical refitted checkpoints (accuracy 0.795 against 0.793; MSP AUROC 0.736 against 0.730).

**Not supported.** Operational GEO performance; any measured-GEO statement;
transfer between GNSS and GEO; superiority of any score in general; a new
method; field GNSS performance.

## 4. Adequacy of the GEO evidence

The simulator models multicarrier traffic, input/output multiplexer filters, a
memoryless TWTA with intermodulation, independent uplink and downlink noise and
uplink-injected interference. It omits amplifier memory, receiver impairments,
framing, cross-polar leakage, adjacent channels and satellites, propagation,
frequency-conversion errors and downlink interference, and it has never been
compared with a measured transponder (manuscript Table 2). The new campaign
widened the conditions (72 MHz, linearized TWTA, Saleh model, back-off outside
the training range, four unknown families, plan-mask error) and the populations
(4,851 observations in GEO-PUB/1 against 716). This is adequate for controlled
comparisons and inadequate for any operational statement. The paper says so in
its title, abstract, Table 1, Section 4, Section 12 and conclusion.

## 5. Open-set performance

The negative result was validated, not removed. It replicates on fresh scenes
and a three times larger test set, with more data, with three input views and
with five scores. The diagnostics identify the cause: unseen events are scored
like the known observations the classifier is already unsure about (clean and
weak CW), so logit scores mostly separate unknowns from the two classes with
gross signatures. The
follow-up tested the obvious objection, an under-trained classifier, under its
own pre-declared protocol: the better classifier (accuracy 0.890) removes false
alarms on clean observations (0.311 to 0.094) and labels 61–78 % of unseen
events as clean; MSP against clean observations alone stays at chance (AUROC
0.490) and rejection stays at or below 17 %. The outcome of this work is a
validated negative conclusion with an identified mechanism, not a higher AUROC
obtained by tuning. A k-NN distance on the better classifier is the only
direction with a visible gain (pooled AUROC 0.590 to 0.725; 33 % rejection for
events with C/I of 5–15 dB), which is a lead for future work and not a result
to claim.

## 6. Novelty and contribution statement

Defensible statement (from `paper/geo_cnn_literature_audit.md`, Section 4):

> To our knowledge from a bounded search, this is the first openly reproducible
> study that evaluates a multi-class interference classifier with post-hoc
> unknown scores under a strictly known-only, frozen calibration protocol on
> simulated GEO bent-pipe transponder spectra with an explicit payload chain and
> operator-plan input, and that repeats the protocol on measured GNSS laboratory
> spectrograms without pooling the two domains.

The contribution is a controlled evaluation with documented limits and negative
results. It is not a new recognizer, not a new score and not a first open-set
study of interference types (prior work exists and is cited). The search was
bounded; several full texts could not be read (list in the audit, Section 5),
so no priority is claimed.

## 7. Venue strategy

Facts below were retrieved on 8 December 2026 from search extracts of official
pages; the pages themselves could not be opened from the working environment.
**Re-check every deadline, fee and policy on the live page before acting.**

| Venue | Fit | Category and length | Review and cost | Data / code | Main risk |
|---|---|---|---|---|---|
| arXiv (eess.SP, cross-list cs.LG) | High as preprint | Preprint | No peer review; no fee; licence chosen at submission is irrevocable; new submitters may need endorsement | None | Licence choice interacts with the FIOT licence question: use the arXiv non-exclusive licence |
| TMLR | Medium–high | Regular submission; no page limit (over 12 pages: longer review) | Double-blind on OpenReview; no fee; criteria are "claims supported by evidence" and "of interest to some of the audience"; reopens 4 January 2027 | Code encouraged | ML audience, not satcom; anonymized code link needed |
| EUSIPCO 2027 | Medium–high | 5 pages including references | Single-blind; IEEE Xplore; deadline 6 February 2027 per the call (one extract showed 1 March: confirm) | Not required | Only one ablation fits; excludes later journal submission of the same content |
| PeerJ Computer Science | Medium–high | Research article | Soundness-only; APC (figures conflict between sources) | All code and raw data must be available | The FIOT licence question; fee |
| IEEE Access | Medium–high | Research article | Binary review; APC USD 2,160 (2026) | Reproducibility initiative | "Clear advance over the state of the art" criterion |
| IEEE ICMLCN 2027 | Medium–high | Conference paper (2026: 6 pages) | Deadline 30 December 2026 | Not retrieved | Three weeks away; page limit for 2027 unconfirmed |
| IEEE TAES (correspondence) | High by topic | Up to 6 pages without overlength charge | Single-anonymous; hybrid | Not retrieved | Novelty expectation; no negative-result category found |
| Int. J. Satellite Communications and Networking | High by topic | Not retrieved | Hybrid; preprints allowed | Data availability statement | Low acceptance rate; novelty expectation |

**Primary route:** arXiv preprint followed by a regular TMLR submission.
**Alternative:** a five-page EUSIPCO 2027 paper restricted to the simulation
result and one ablation. **Category:** comparative-methods / benchmark
evaluation article. Not defensible on this evidence: a full TAES or TMLCN
research article, a four-page letter, a ReScience C replication (it replicates
other authors' work) or a data descriptor (the measured data are third-party,
the GEO data simulated). The AI-use statement in the manuscript must be adapted
to the chosen venue's policy; the authors remain responsible for all content.

## 8. Conditions before submission

| # | Condition | Who | Status |
|---|---|---|---|
| 1 | Authors, affiliations, corresponding author, ORCID, contributions, funding, competing interests | Researchers | **Open** (`AUTHOR_METADATA_REQUIRED.md`) |
| 2 | Decision on the FIOT licence: obtain written clarification, or submit under the restrictive reading (aggregate results only, no FIOT-derived artefacts) and choose a compatible manuscript licence | Researchers | **Open / BLOCKED for redistribution** (`DATASET_LICENSE_REVIEW.md`) |
| 3 | Authors read and approve the full text and take responsibility for it, including the AI-use statement | Researchers | Open |
| 4 | Re-read the sources marked `SE`, `2nd` or `MD` in the literature audit before making any detailed statement about them | Researchers | Open; the manuscript currently makes only existence/topic statements about them |
| 5 | Confirm venue facts on the live pages | Researchers | Open |
| 6 | Pin the software environment for anyone who needs bit-identical reruns | Researchers | Partly done: environment recorded; results are not bit-identical across environments |
| 7 | Register the six new top-level result files in `dashboard/data/evidence_map.json` (see below) | Researchers | **Open**: the dashboard was out of scope for this work and was not edited, so two inventory tests fail on this branch (`tests/test_dashboard_evidence.py::test_every_scanned_result_and_gate_file_is_classified_and_no_entry_is_stale` and `tests/test_dashboard_diagnostics.py::test_no_provenance_check_fails_on_the_committed_repository`) |

Proposed evidence-map entries for condition 7 (held-out seed-range match counts
are 0 / 0 for every file; counted with a seven-digit-number scan):

| File | Proposed class | Rationale |
|---|---|---|
| `docs/results/GEO_PUB_1_2026-12-08.md` | `DERIVED_DOCUMENTATION` | Write-up of the GEO-PUB/1 single-polarization comparative evaluation (A1 seeds, CPU); not B2 production evidence |
| `docs/results/GEO_PUB_2_2026-12-08.md` | `DERIVED_DOCUMENTATION` | Write-up of the GEO-PUB/2 follow-up; not B2 production evidence |
| `docs/results/FIOT_CNN2_2026-12-08.md` | `DERIVED_DOCUMENTATION` | Write-up of FIOT-CNN/2 on measured GNSS laboratory data; separate from the GEO benchmark |
| `docs/results/fiot_cnn2_2026-12-08.json` | `DEVELOPMENT_PILOT` | Aggregate FIOT-CNN/2 results |
| `docs/results/fiot_cnn2_2026-12-08.freeze.json` | `DEVELOPMENT_PILOT` | Freeze record (hashes, counts, thresholds) of the FIOT-CNN/2 fits; aggregate only |
| `docs/results/reproduction_2026-12-08.json` | `DEVELOPMENT_PILOT` | Aggregate cross-environment reruns of the two archived campaigns |

Structural limits that are disclosed and not removable by editing: no measured
GEO data; synthetic unknown families; one compact architecture; intervals at
fixed fits.

## 9. Acceptance check against the mission

| Criterion | State |
|---|---|
| Paper title and claims match the evidence | Met |
| Simulated GEO and measured GNSS evidence strictly separated | Met (Table 1; separate result sections; no pooled statistic) |
| Open-set limits visible in abstract, results and conclusion | Met |
| At most two additional scores, fixed before test | Met (k-NN, ViM) |
| Train / selection / calibration / test isolation; freeze before test | Met; machine-checked by `research/geo_pub/audit.py` |
| Grouped uncertainty, positive class and denominators stated | Met |
| Negative results kept | Met |
| Historical evidence unchanged | Met (`git diff --diff-filter=MD origin/main -- docs/results research/cpu_delivery` is empty: files were only added) |
| No invented authors, permissions, references or data | Met |
| Licence resolved | **Not met** (blocked; handled by aggregate-only reporting) |
| Author metadata present | **Not met** |
| Measured GEO evidence | **Not available** (disclosed) |
| `.md`, `.docx`, `.pdf` rebuilt from one source | Met (`sh paper/build_geo_cnn.sh`) |
| Tests pass | Package tests pass (83). Full repository run on 8 December 2026 in the working container: 4,986 passed, 19 skipped, **2 failed** (both are the dashboard evidence inventory of condition 7), 407 errors that are all `FileNotFoundError: /usr/bin/ssh-keygen` (the tool is not installed in that container); three test modules were not collected because `streamlit` and `xgboost` are not installed there |
