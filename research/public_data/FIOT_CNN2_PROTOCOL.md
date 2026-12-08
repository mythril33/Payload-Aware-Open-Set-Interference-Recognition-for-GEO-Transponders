# FIOT-CNN/2 — protocol fixed before execution (2026-12-08)

FIOT-CNN/2 extends, and does not replace, [FIOT-CNN/1](FIOT_CNN_PROTOCOL.md)
(24 November 2026, results kept unchanged). Data: the same pinned Fraunhofer
FIOT release, the same publisher train/test lists (SHA-256 checked), crop 0 of
each of the 878/243 parent recordings, the same `3 × 128 × 64` area-averaged RGB
input. These are **measured GNSS laboratory spectrogram images**; nothing here
is GEO evidence.

**Disclosed prior exposure.** The publisher test recordings were scored once by
FIOT-CNN/1. FIOT-CNN/2 is a second use of that split. No element below was
chosen from FIOT-CNN/1 test outcomes: the CNN recipe is unchanged, and the two
added scores use the settings fixed for the simulation campaign in
`configs/geo_pub.json` (k = 5, principal dimension 64). Nothing is tuned.

## Questions

1. **Seed and environment variability (Chirp held out).** FIOT-CNN/1 reported
   three seeds from one software environment. FIOT-CNN/2 refits seeds 0–9 with
   the FIOT-CNN/1 partition and reports every seed. Bit-identity with the
   24 November run is *not* expected when the Python/NumPy/PyTorch build differs;
   the runtime is recorded and differences are reported, not hidden.
2. **Added scores.** Deep k-NN and ViM next to MSP, Energy and Mahalanobis, all
   with known-only thresholds (empirical 95th percentile, `higher`, reject when
   strictly above).
3. **Leave-one-class-out.** Sixteen test Chirps cannot support a general
   statement. Each non-clean publisher class (Noise, Chirp, FreqHopper,
   Modulated, Multitone, Pulsed, CW, Tone) is held out in turn: its publisher
   training recordings are dropped from fitting, selection and calibration, the
   remaining eight classes are split by the FIOT-CNN/1 hash rule, and its
   publisher test recordings form the unknown population against all other test
   recordings. Seeds 0–2 for the seven new hold-outs. Clean is never held out.

## Integrity and statistics

All fits, scorer statistics and thresholds are computed from publisher-training
recordings and written to `FREEZE.json` before the first publisher-test image is
read. Identical image bytes across publisher train and test are refused.
Reported per hold-out, seed and score: AUROC (held-out class positive), average
precision with its prevalence reference, FPR at 95 % TPR, OSCR, known
acceptance and unknown rejection as counts, with an exact (Clopper–Pearson)
95 % interval for each rejection count. The interval for the seed-mean AUROC
resamples test recordings (2,000 resamples, seed 20261208) at fixed fits; it
excludes training and calibration uncertainty, and the source gives no
acquisition-session grouping, so session-level dependence is not covered. The
leave-one-class-out macro average weights classes equally and is descriptive.
Held-out classes with very few test recordings (Tone: 2) are reported with
their counts and carry almost no information.

## Reproduction

```bash
python -m research.public_data.fiot_cnn2 --data /path/to/crop0/data \
  --train /path/to/train_FIOT.txt --test /path/to/test_FIOT.txt --out /path/to/new-run
```

Images, per-recording score tables and weights stay outside the repository
(licence statement unresolved, see `paper/DATASET_LICENSE_REVIEW.md`); only
aggregate statistics are committed.
