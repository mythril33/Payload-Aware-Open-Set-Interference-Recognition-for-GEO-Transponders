# GEO-PUB/2 — confirmatory follow-up, fixed before generation of its test data (2026-12-08)

GEO-PUB/2 is a **new, separately named** follow-up to [GEO-PUB/1](PROTOCOL.md).
It changes nothing in GEO-PUB/1, whose results stay as recorded in
`docs/results/geo_pub_1/`. It is simulation only, CPU only, edits no file under
`src/` and none of the GEO-PUB/1 execution files (`run.py`, `data.py`,
`scores.py`, `stats.py`, `analyze.py`).

## Why a follow-up, and what was already known when this was written

GEO-PUB/1's diagnostics showed that the primary classifier separates clean from
CW observations only slightly better than chance, and that unknown events are
scored like these uncertain observations. That left one question open: **is the
weak open-set result a property of post-hoc scores in this setting, or of an
under-fitted classifier?**

Disclosure of what had been seen before this protocol was written:

* all GEO-PUB/1 test results;
* a development-only diagnostic (`devcheck.py`, validation data only, no test
  observation read): a hand-written spike statistic separates validation CW
  from clean observations with AUROC 0.83 (1.00 for C/I 5–15 dB), so strong
  tones are visible in the input;
* best selection-half macro-F1 of the primary recipe with three seeds
  (0.781, 0.781, 0.829; mean 0.797), of a width-16 variant with three seeds
  (0.804, 0.797, 0.770; mean 0.790) and of a 40-epoch variant with **two** of its
  three seeds (0.877 and 0.868; the validation curve of the first is flat from
  about epoch 27). The third 40-epoch seed was still running.
* The calibration-half comparison of `devcheck.py report` had not been run.

**Decision rule, fixed before the last diagnostic fit finished:** the
variant with the highest three-seed mean selection-half macro-F1 becomes the
GEO-PUB/2 primary recipe if that mean exceeds the frozen recipe's 0.797 by at
least 0.02. Otherwise GEO-PUB/2 is not run and this is reported. The selection
uses the selection half only; the calibration half stays reserved for
thresholds. No test observation of either protocol enters the choice.

## Data

Training and validation requests are identical to GEO-PUB/1 (same A1 seeds:
101680–101999 and 200220–200299); regenerated artifacts must have the SHA-256
values of the GEO-PUB/1 manifest. The test set is **new**: `test_id_nl` seeds
300140–300259 (120 groups) and test-only U1 families with seeds 960000–960119
(120 groups, in-distribution link). These are disjoint from the historical
bounded runs (first 40 seeds of each split, U1 seeds 900000–900039) and from
GEO-PUB/1 (300380–300499, 910000–950059). Known classes, the swept-CW hold-out
and the validation split rule are those of GEO-PUB/1. Only the in-distribution
condition is evaluated; payload-shift conditions are not repeated.

## Arms

| Arm | Training groups | Epochs | Input | Role |
|---|---:|---:|---|---|
| A320 | 320 | 10 | plan-referenced + mask | GEO-PUB/1 primary recipe, refitted; baseline of the paired contrast |
| **L320 (primary)** | 320 | 40 | plan-referenced + mask | recipe selected on development data by the rule above |

Seeds 0, 1, 2. Everything else (network, optimizer, augmentation, checkpoint
rule, five scores with k = 5 and dimension 64, 95th-percentile `higher`
thresholds on the calibration half) is identical to GEO-PUB/1
(`configs/geo_pub2.json`). In the same software environment the A320 refits are
expected to reproduce the GEO-PUB/1 checkpoints; equality or inequality of the
checkpoint hashes is reported, not assumed.

## Hypotheses (direction stated before results)

* H1: L320 has higher known-class accuracy than A320 on the fresh test set,
  mainly through the clean and CW classes.
* H2 (open): whether a better-fitted classifier ranks or rejects unknown
  events better is **not** predicted. A null or negative result for H2 would
  mean the weak rejection is not explained by under-fitting alone.

## Endpoints and statistics

As in GEO-PUB/1: per fit and score, accuracy, macro-F1, confusion, ECE, AUROC,
average precision, FPR at 95 % TPR, OSCR, known acceptance and unknown rejection
at the frozen threshold, pooled and per unknown family; the descriptive
diagnostics; plan-mask misregistration. Intervals: 2,000 scenario-group
resamples (seed 20261208) of the seed mean at fixed fits and thresholds.
Pre-declared paired contrasts: **L320 − A320** in accuracy and in each score's
pooled AUROC, unknown rejection and known acceptance; each score minus MSP on
both arms. No p-values; intervals are descriptive.

## Stages

```sh
python -m research.geo_pub.run generate --config configs/geo_pub2.json --out /path/outside/repo/geo-pub2
python -m research.geo_pub.run fit      --config configs/geo_pub2.json --out /path/outside/repo/geo-pub2
python -m research.geo_pub.run freeze   --config configs/geo_pub2.json --out /path/outside/repo/geo-pub2
python -m research.geo_pub.run test     --config configs/geo_pub2.json --out /path/outside/repo/geo-pub2
python -m research.geo_pub.analyze2 --run /path/outside/repo/geo-pub2 --out docs/results/geo_pub_2
python -m research.geo_pub.audit --results docs/results/geo_pub_2 --config configs/geo_pub2.json
```

The freeze record binds this file's hash through the revision and the hashes of
`configs/geo_pub2.json` and all `research/geo_pub/*.py` files.

## Limits fixed in advance

One follow-up recipe chosen from three candidates on 40 selection groups; the
selection is itself noisy. Training length beyond 40 epochs, other
architectures and training-time open-set methods are not explored. Simulation
only; nothing here is measured GEO evidence.
