# GEO-PUB/1 — protocol fixed before generation and test inference (2026-12-08)

GEO-PUB/1 is a **new, separately named** single-polarization simulation campaign
for the comparative-methods paper (`paper/geo_cnn_paper.md`). It does not replace
or modify CPU-delivery-B1/1 (4 November 2026, kept as the historical baseline),
B2/1, or any frozen A1/U1 definition, and it edits no file under `src/`. It is
CPU-only and reads no B2 held-out observation. This file, `configs/geo_pub.json`
and the code under `research/geo_pub/` were committed before the first GEO-PUB/1
test observation was scored; `FREEZE.json` binds their hashes.

## Why a new protocol

The historical campaign answered one question on 716 observations. Its negative
open-set result cannot say *why* rejection failed, and its test groups may
overlap earlier pilots. GEO-PUB/1 asks five bounded questions on scenario groups
that no earlier bounded run generated:

| ID | Question | Independent variable | Hypothesis (direction stated before results) |
|---|---|---|---|
| Q1 | Does the baseline result replicate on fresh, larger test populations? | fresh seeds, 3× test groups | Known accuracy and AUROC stay in the historical neighbourhood; not guaranteed |
| Q2 | Is weak rejection caused by too little training data or too few optimization steps? | 40 / 160 / 320 training groups; 40 groups × 80 epochs | Accuracy rises with data; rejection may not |
| Q3 | Do distance-based scores (deep k-NN, ViM) rank unknowns better than MSP/Energy/Mahalanobis? | scorer | Unknown a priori; all five are reported |
| Q4 | What does the carrier plan contribute? | input view: plan-referenced, plan-free + mask, plan-free without mask | The mask helps unauthorized-carrier recognition; effect on rejection unknown |
| Q5 | Do accuracy and the calibrated known-acceptance rate hold under payload shift and plan misregistration? | A1 shift splits (back-off, 72 MHz, linearized TWTA, Saleh), plan mask shifted ±0.25/0.5/1 MHz | Known acceptance drifts from 95 %; size unknown |

A positive result is not promised. Negative and inconclusive results are kept.

## Data (simulation only)

Physical sampling is the frozen A1 generator (`geosim.dataset.generate_seed`)
and the U1-dev/1 family generators (`geosim.unknowns.sample_unknown`). GEO-PUB/1
selects only seeds:

| Role | A1 split | Seeds | Groups |
|---|---|---|---|
| train | `train_nl` | 101680–101999 (tail) | 320 |
| validation | `val_nl` | 200220–200299 (tail) | 80 → 40 selection + 40 calibration |
| in-distribution test | `test_id_nl` | 300380–300499 (tail) | 120 |
| back-off shift test | `test_ibo` | 310240–310299 | 60 |
| 72 MHz test | `test_bw72` | 320240–320299 | 60 |
| linearized-TWTA test | `test_amp_lin` | 330240–330299 | 60 |
| Saleh-TWTA test | `test_amp_saleh` | 340240–340299 | 60 |

Known classes: clean, CW, unauthorized carrier, overdrive. Swept CW is the
held-out A1 family: its train/validation variants are dropped before any model
call; its test variants are unknowns that share scenario groups with known test
observations. Test-only U1 families (pulsed, wideband noise, intermittent
bursts) use new seed ranges 910000+ (120 groups, in-distribution link) and
920000/930000/940000/950000+ (60 groups each, with the shifted split's
bandwidth, amplifier and nominal back-off interval as link overrides). Infeasible
unauthorized-carrier placements are skipped and counted, as in A1. The historical
bounded runs used `--limit-seeds` prefixes (≤ 40 groups per split) and U1 seeds
900000–900039; the tail ranges above are disjoint from those. No claim is made
about unbounded historical runs outside the repository records.

All variants of a scenario group stay in one role. Validation groups are split
with `numpy.random.default_rng(0).permutation` into selection and calibration
halves, as in B1-dev/2.

## Models (training and selection never see a test or unknown observation)

`geoml.model.SmallResNet`, width 8, batch 16, AdamW, OneCycle peak 0.001, weight
decay 0.0001, time pooling 4, frequency mirroring and circular time shift,
checkpoint = best known validation macro-F1 on the selection half. Seeds 0, 1, 2.

| Arm | Training groups | Epochs | Input |
|---|---:|---:|---|
| A40 | 40 | 10 | spectrogram referred to planned-carrier level + plan mask (historical input) |
| A160 | 160 | 10 | same |
| **A320 (primary)** | 320 | 10 | same |
| A40x80 | 40 | 80 | same (optimizer steps matched to A320) |
| M320 | 320 | 10 | plan-free level reference (`co_planmask`) + plan mask |
| N320 | 320 | 10 | plan-free level reference (`co_noplan`), no plan information |

Smaller training sets are nested prefixes of the 320 groups. No architecture,
hyperparameter or arm is selected from test results; all six arms are reported.

## Scores and thresholds

Five post-hoc scores, larger = more unknown-like: MSP, Energy (T = 1),
Mahalanobis (training means, pooled covariance, shrinkage 0.1), deep k-NN
(k = 5, L2-normalized embeddings, training set as reference) and ViM (principal
dimension 64 = half the 128-dimensional embedding, the rule of the original
implementation for small feature widths). k and the dimension are fixed here and
are **not tuned**; no proxy-unknown or validation-unknown data exist in this
protocol, so nothing could tune them. Scores for k ∈ {1, 10, 20} and dimension
∈ {32, 96} are stored only as a post-hoc sensitivity table and cannot replace the
fixed settings. Scorer statistics use training outputs only. Each threshold is
the `higher` empirical 95th percentile of the known calibration scores of that
fit; a sample is rejected when its score is strictly above it. The second-score
selection rule from the task brief (at most two additional methods) is met by
k-NN and ViM; OpenMax and training-time methods (outlier exposure, prototype
losses) are out of scope because they need tail-size tuning or proxy unknowns.

## Endpoints, populations and statistics

Per fit, condition and scorer: known closed accuracy, macro-F1, confusion
matrix, ECE (15 bins); unknown-positive AUROC, average precision, FPR at 95 %
unknown TPR, OSCR; known acceptance and unknown rejection at the frozen
threshold; all for the pooled unknown mixture and each unknown family.
Denominators: known acceptance/accuracy = all known test observations of the
condition; rejection = all unknown observations of the population.

Uncertainty: 2,000 scenario-group bootstrap resamples (seed 20261208) at fixed
fitted models and thresholds. Known and swept-CW observations of a group move
together. Intervals are percentile 95 % intervals of the **mean over the three
training seeds**; the three seeds share the test set and are not three test
populations. They exclude training-data and calibration-sampling uncertainty.
Pre-declared paired contrasts (same resamples): each scorer minus MSP in pooled
AUROC on the primary arm; A160−A40, A320−A40, A40x80−A40, A320−A40x80,
M320−N320 and A320−M320 in accuracy and in each scorer's pooled AUROC. No
p-values; 95 % intervals are not adjusted for the number of contrasts and are
read descriptively. Shift conditions use different scenario groups and are
reported with their own intervals, not as paired differences.

Descriptive diagnostics (not confirmatory): predicted-class distribution of
unknowns, AUROC of unknowns against each single known class, AUROC by event
C/I bin (5–15, 15–25, 25–35 dB), the "any alarm" rate (rejected or predicted
non-clean), and plan-misregistration sensitivity on the in-distribution test.

## Stages and integrity

`generate` → `fit` (train/val artifacts only) → `freeze` (writes `FREEZE.json`
with checkpoint, training-output and threshold values, configuration, source and
data-manifest hashes) → `test` (refuses to run unless the record matches the
current code, configuration and data) → `analyze` (reads score tables only).
`audit.py` recomputes every table value in the paper from the committed score
tables with a second implementation. Raw observations and checkpoints stay
outside Git; per-observation score tables and summaries are committed.

## Reproduction

```sh
python -m research.geo_pub.run generate --out /path/outside/repo/geo-pub
python -m research.geo_pub.run fit --out /path/outside/repo/geo-pub
python -m research.geo_pub.run freeze --out /path/outside/repo/geo-pub
python -m research.geo_pub.run test --out /path/outside/repo/geo-pub
python -m research.geo_pub.analyze --scores /path/outside/repo/geo-pub/scores --out docs/results/geo_pub_1
```

## Limits fixed in advance

Simulation only; one monitor, one polarization, bent-pipe model with the A1
simplifications. Shifted conditions change one factor each and are not a
factorial design. The unknown families are four synthetic waveforms and do not
span operational interference. Nothing here is measured GEO evidence, a B2
result or a production threshold.
