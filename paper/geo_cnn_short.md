---
title: "A Reproducible CNN Baseline and Open-Set Evaluation for Simulated GEO Transponder Spectrograms and Measured GNSS Laboratory Data"
author: "Authors and affiliations to be supplied (see Statements)"
date: "Condensed version of the manuscript draft, 8 December 2026"
abstract: |
  Learning-based interference monitoring for geostationary (GEO) bent-pipe transponders is usually evaluated as anomaly detection or closed-set classification. We evaluate a compact convolutional classifier with five post-hoc unknown scores (maximum softmax probability, energy, Mahalanobis distance, nearest neighbours and virtual-logit matching) under a protocol in which nothing is tuned on unknown data and all weights and thresholds are frozen before test data are read. Two evidence domains are kept apart: a payload-level simulation of GEO downlink spectrograms (no measured GEO data are used) and measured GNSS laboratory spectrograms. In the simulation, on 474 known and 480 unknown test observations from 240 fresh scenario groups, the classifier reaches 79.3 % accuracy and the best score an AUROC of 0.730; at thresholds calibrated on known data only, no score rejects more than 16 % of the unseen interference. A pre-declared follow-up with four times longer training raises accuracy to 89.0 % on a further fresh test set, yet rejection stays at or below 17 %: the better classifier labels weak unseen events as clean. The operator's carrier plan is necessary to recognize an unauthorized carrier and becomes a source of false reports when misregistered by 0.25 MHz. In the laboratory data the best score depends on the held-out class. We contribute a baseline, code and documented limits, not a new method.
---

**Keywords:** satellite interference recognition; bent-pipe transponder; open-set recognition; out-of-distribution detection; spectrogram classification; reproducibility; GNSS interference.

## 1. Introduction

A geostationary (GEO) bent-pipe transponder filters an uplink, amplifies it close to saturation and retransmits it; the operator's monitoring station sees the downlink after this processing. A narrow tone, a carrier that is absent from the frequency plan and an overdriven amplifier leave different traces in the monitored spectrum, and recognizing the trace helps an operator decide what to investigate. Published learning-based work on satellite interference mostly detects deviations from interference-free operation [@henarejos2019deep; @pellaco2019spectrum] or assigns one of a fixed set of labels [@ujan2020hierarchical].

A classifier with a fixed label set always answers with one of its training labels, whereas an operational monitor also meets signals that were absent during training and should flag them. This is the open-set recognition problem [@scheirer2013toward]. A common low-cost approach keeps an ordinary classifier and derives an "unknown" score from its outputs or features after training [@hendrycks2017baseline; @lee2018simple; @liu2020energy; @sun2022out; @wang2022vim]. These post-hoc scores were developed and benchmarked on image data [@yang2022openood]. Whether they separate unseen interference from known transponder conditions, at a threshold fixed without ever seeing an unknown example, is an empirical question for each signal domain.

We report a controlled answer for two domains that are kept strictly apart. *Simulated GEO observations* come from a payload simulation with multiplexer filters, a nonlinear travelling-wave-tube amplifier (TWTA) and multicarrier traffic; no measured GEO data are used anywhere in this work. *Measured GNSS laboratory spectrograms* come from the Fraunhofer FIOT release [@brieger2026spectrum]; they are measured, but they are neither satellite-communication downlinks nor field data. No number is transferred from one domain to the other.

**Contribution.** To our knowledge from a bounded literature search, this is the first openly reproducible study that evaluates a multi-class interference classifier with five post-hoc unknown scores under a strictly known-only, frozen calibration protocol on simulated GEO bent-pipe transponder spectra with an explicit payload chain and operator-plan input, and that repeats the protocol on measured GNSS laboratory spectrograms. The contribution is the controlled evaluation and its evidence limits, including negative results. We propose no new recognizer and no new score, and open-set recognition of interference types has been studied before [@chen2022efficient; @zhou2022intelligent; @wu2023improved]. This text is a condensed version; the full manuscript in the project repository (`paper/geo_cnn_paper.pdf`) adds the complete related work, all diagnostics and 26 appendix tables.

## 2. Related work

Most learning-based satellite work treats interference as an anomaly relative to interference-free operation [@henarejos2019deep; @pellaco2019spectrum]; closed-set typing has been reported for a few interference types [@ujan2020hierarchical]. We did not find a multi-class evaluation with rejection of unseen interference families on GEO transponder spectra, nor a learning benchmark whose simulator models the transponder chain explicitly. Several full texts of this literature could not be read, so these are search outcomes and not priority claims. For GNSS, unsupervised outlier detectors have been benchmarked on low-cost sensor time series [@heublein2024evaluation]; we did not find post-hoc scores with unknown-class rejection evaluated on the FIOT spectrogram images. Dedicated open-set models exist for interference and jamming types [@chen2022efficient; @zhou2022intelligent; @wu2023improved]; we instead ask what a plain classifier's post-hoc scores deliver. Two protocol points matter here. Several post-hoc methods were originally tuned with out-of-distribution examples [@lee2018simple]; a monitor that has never seen the unknown cannot do this, so we tune nothing on unknown data. Threshold-free ranking metrics say little about the operating point, so we report rejection at thresholds frozen on known calibration data next to AUROC [@dhamija2018reducing].

## 3. Method

### 3.1 Simulated GEO observations

All GEO observations come from the project's open simulator (`src/geosim`). A random frequency plan places up to eight carriers in a 36 MHz transponder (twelve in 72 MHz), filling 50–95 % of the bandwidth; carriers are QPSK, 8PSK, 16APSK or 32APSK with square-root raised-cosine shaping. Interference is added on the uplink together with uplink noise. The composite passes an input multiplexer filter, a memoryless nonlinear amplifier and an output multiplexer filter, and downlink noise is added. The filters realize the reference responses of the DVB-S2X implementation guidelines [@etsi2021dvbs2guide]. The nominal amplifier is the non-linearized TWTA characteristic of the DVB-S2 standard [@etsi2014dvbs2]; the linearized characteristic and the Saleh model [@saleh1981frequency] serve as alternatives. Intermodulation products therefore arise from the simulated waveforms. The input back-off is 9–13 dB (1–4 dB for overdrive), uplink and downlink carrier-to-noise ratios are 15–30 dB, and continuous-wave interferers have a carrier-to-interference ratio (C/I) of 5–35 dB. The monitor estimates one 512-bin Welch power spectrum [@welch1967use] per snapshot over 96 MHz (187.5 kHz per bin); an observation has 128 snapshots. The second input is a 512-bin mask of the planned carrier bands, produced before, and independently of, any interference.

The simulation omits amplifier memory, receiver imperfections, framing and power control, cross-polar and adjacent-channel entries, propagation effects and frequency-conversion errors, and it has not been compared with measured GEO downlinks. It is a controlled test bed in which the cause of every observation is known, not evidence about any real transponder.

**Conditions and roles.** The four known conditions are *clean*, *continuous wave* (CW, a narrow tone with slow drift), *unauthorized carrier* (an additional modulated carrier outside the plan) and *overdrive* (reduced back-off). Unknown observations come from four families that never enter training, checkpoint selection or calibration: swept CW, pulsed interference, intermittent bursts and wideband noise. A scenario seed fixes the carrier plan and link conditions; all conditions generated from one seed form a scenario group, and a group belongs to exactly one role. The primary arm trains on 320 groups (1,265 observations), selects the checkpoint on 40 groups (158) and calibrates thresholds on 40 groups (159). The in-distribution test has 240 groups with 474 known and 480 unknown observations (120 per family). Four shifted tests of 120 groups each change one payload factor: back-off outside the training range, a 72 MHz transponder, the linearized TWTA or the Saleh amplifier. None of these groups was generated by earlier runs in the repository.

### 3.2 Classifier, scores and calibration

The classifier is a compact residual network [@he2016deep] with four stages of 8, 16, 32 and 64 channels, a 128-dimensional embedding and 78,132 parameters. Its input is the spectrogram (32 × 512 after averaging every four snapshots) in decibels relative to the mean power in the planned-carrier bins, plus the plan mask as a second channel. Training uses cross-entropy, AdamW [@loshchilov2017decoupled], a one-cycle learning-rate schedule, batches of 16, frequency mirroring and circular time shifts; the checkpoint with the highest macro-F1 on the selection observations is kept. Every configuration is run with three training seeds.

Five unknown scores are computed from each trained network; for all of them a larger value means "more unknown-like". MSP is one minus the largest softmax probability [@hendrycks2017baseline]. Energy is the negative log-sum-exp of the logits [@liu2020energy]. Mahalanobis is the squared distance from the embedding to the nearest class mean under a pooled covariance [@lee2018simple]. k-NN is the distance to the fifth-nearest training embedding after L2 normalization [@sun2022out]. ViM is virtual-logit matching with 64 principal directions [@wang2022vim]. All settings were fixed before data generation. The threshold of each score is the empirical 95th percentile of the known calibration scores, so that about 95 % of known observations are accepted; an observation with a score above it is reported as unknown. No unknown example is used to train the classifier, to select a checkpoint, to choose a score setting or to set a threshold.

### 3.3 Protocols and statistics

Protocol GEO-PUB/1 compares six training configurations (arms), all of which are reported: 40, 160 or 320 training groups at ten epochs (A40, A160 and A320; A320 was declared the primary arm in advance), 40 groups at 80 epochs (A40x80), and two input variants on 320 groups, one with the spectrogram referred to a fixed level instead of the planned carriers (M320) and one without any plan input (N320). The follow-up protocol GEO-PUB/2 (Section 4.3) adds a 40-epoch arm (L320) and a new test set. Model weights, score statistics and thresholds of all fits were written to a freeze record, together with hashes of the code, configuration and data manifest, before the first test observation was loaded; the test stage refuses to run if any of them has changed.

The three seeds share one test set. We report the mean over seeds and a 95 % percentile interval from 2,000 resamples of test scenario groups, with the fitted models and thresholds held fixed; the intervals therefore exclude the uncertainty of drawing another training or calibration set. Paired differences use the same resamples. No p-values are computed, and the intervals are not adjusted for the number of contrasts. We keep apart the recognition of known conditions (accuracy, recall), the ranking of unknown above known observations (AUROC, unknown as the positive class) and the operating point at the frozen threshold (fractions of known observations accepted and of unknown observations rejected).

## 4. Results on simulated GEO observations

All numbers in this section come from simulation. They are means over three training seeds, with 95 % group-bootstrap intervals in parentheses.

### 4.1 Recognition and rejection

**Table 1.** Known-class recognition on the in-distribution tests of GEO-PUB/1 and GEO-PUB/2 (474 known observations each; the two protocols use different test sets). Accuracy: seed mean with 95 % group-bootstrap interval; recall: seed mean. Simulated data.

| Protocol and arm | Accuracy | Recall clean | Recall CW | Recall unauthorized | Recall overdrive |
|:-------------------------------------------|--------------------:|---------:|---------:|-------------:|-----------:|
| GEO-PUB/1, A40 (40 groups, 10 epochs) | 0.670 (0.648–0.692) | 0.311 | 0.578 | 0.851 | 0.950 |
| GEO-PUB/1, A320 (primary, 10 epochs) | 0.793 (0.774–0.813) | 0.669 | 0.547 | 0.994 | 0.972 |
| GEO-PUB/1, M320 (fixed reference level) | 0.801 (0.784–0.817) | 0.669 | 0.544 | 1.000 | 1.000 |
| GEO-PUB/1, N320 (no plan input) | 0.691 (0.669–0.715) | 0.578 | 0.533 | 0.652 | 1.000 |
| GEO-PUB/2, A320 (refit, 10 epochs) | 0.795 (0.776–0.814) | 0.733 | 0.531 | 0.977 | 0.947 |
| GEO-PUB/2, L320 (40 epochs) | 0.890 (0.867–0.911) | 0.964 | 0.639 | 0.994 | 0.967 |

**Table 2.** Open-set results for the pooled unknown mixture (unknown positive; 474 known and 480 unknown observations in each protocol). Seed mean with 95 % group-bootstrap interval. Known acceptance = known observations at or below the frozen threshold; unknown rejection = unknown observations above it. Simulated data.

| Arm and score | AUROC | Known acceptance | Unknown rejection |
|:-------------------------------|--------------------:|--------------------:|--------------------:|
| GEO-PUB/1, A320, MSP | 0.730 (0.711–0.750) | 0.930 (0.910–0.949) | 0.118 (0.097–0.142) |
| GEO-PUB/1, A320, Energy | 0.720 (0.694–0.746) | 0.936 (0.916–0.954) | 0.151 (0.123–0.181) |
| GEO-PUB/1, A320, Mahalanobis | 0.321 (0.294–0.347) | 0.936 (0.917–0.953) | 0.022 (0.013–0.033) |
| GEO-PUB/1, A320, k-NN | 0.612 (0.577–0.644) | 0.922 (0.902–0.940) | 0.160 (0.133–0.187) |
| GEO-PUB/1, A320, ViM | 0.626 (0.593–0.657) | 0.937 (0.911–0.958) | 0.095 (0.072–0.120) |
| GEO-PUB/2, L320, MSP | 0.767 (0.745–0.789) | 0.954 (0.938–0.968) | 0.130 (0.108–0.156) |
| GEO-PUB/2, L320, Energy | 0.741 (0.715–0.766) | 0.953 (0.934–0.970) | 0.117 (0.090–0.145) |
| GEO-PUB/2, L320, Mahalanobis | 0.316 (0.289–0.344) | 0.936 (0.917–0.954) | 0.019 (0.010–0.031) |
| GEO-PUB/2, L320, k-NN | 0.725 (0.698–0.752) | 0.950 (0.933–0.966) | 0.169 (0.143–0.199) |
| GEO-PUB/2, L320, ViM | 0.660 (0.629–0.690) | 0.950 (0.932–0.965) | 0.085 (0.065–0.108) |

The primary arm classifies 79.3 % of known observations correctly (Table 1). Unauthorized carriers and overdrive are recognized almost always (recall 0.994 and 0.972), while clean and CW observations are confused with each other: the two recalls add up to 1.22, where 1.00 would mean no separation at all.

No score gives a useful operating point (Table 2). The best ranking is that of MSP (AUROC 0.730) and Energy (0.720). At the thresholds frozen on known calibration data, the scores reject between 2 % and 16 % of the unknown observations while accepting 92–94 % of the known ones. The two added feature scores do not improve on MSP: the paired difference in pooled AUROC is −0.118 for k-NN and −0.104 for ViM, with intervals that exclude zero. Mahalanobis ranks unknown observations *below* known ones (AUROC 0.321); the score direction was fixed in advance and is not inverted after the fact. No unknown family is separated well: MSP reaches AUROC 0.70–0.74 for each of them, and no family is rejected in more than 22 % of cases by any score.

### 4.2 Why rejection fails

Descriptive diagnostics declared in the protocol point to one explanation. Before rejection, the classifier assigns 44–59 % of the unknown observations of each family to clean and 30–50 % to CW; these are the two classes it confuses with each other. The pooled AUROC of the logit scores mostly reflects the composition of the known set. Against unauthorized-carrier and overdrive observations alone, MSP ranks unknowns higher with AUROC 0.974 and 0.948; against clean observations alone its AUROC is 0.440, and against CW 0.569. A pooled AUROC of 0.73 therefore does not mean that unknown events are separated from normal operation. The Mahalanobis result has the same cause with the opposite sign: unauthorized-carrier and overdrive embeddings lie farther from their class means than unknown embeddings lie from the clean and CW means. As an alarm, the system is weak for the same reason: 49–54 % of unknown observations raise any alarm (rejected, or assigned a non-clean class), and so do 33–40 % of clean observations.

### 4.3 More training data and longer training

More training scenes help recognition and, modestly, rejection. Accuracy rises from 0.670 with 40 training groups to 0.755 with 160 and 0.793 with 320. Training eight times longer on 40 groups recovers less than half of that gain (+0.047 against +0.123). The MSP rejection rate rises from 6.6 % to 11.8 %, and the highest rejection rate of any score in any arm is 16.0 % (k-NN, A320).

A check on validation data, made after the GEO-PUB/1 test had been scored, showed that the ten-epoch recipe was under-trained. A hand-written spectral-peak statistic with no fitted parameter separated validation CW from validation clean observations with AUROC 0.825, and training the same network for 40 instead of 10 epochs raised the mean selection macro-F1 from 0.797 to 0.876, whereas doubling the network width changed nothing. Because this was found after the test, the GEO-PUB/1 results stand as reported, and the longer recipe was evaluated under a second protocol, GEO-PUB/2, fixed before its test data were generated, with a new test set of 240 scenario groups (474 known and 480 unknown observations). The hypothesis stated in advance was that the 40-epoch arm L320 is more accurate, mainly on clean and CW observations; whether it also rejects unknown events better was left open.

![](../docs/figures/geo_pub_2/geo_pub2_training_length.png){width=100%}

**Figure 1.** GEO-PUB/2 on a new in-distribution test set (simulated; 474 known and 480 unknown observations): the ten-epoch recipe of GEO-PUB/1 and the 40-epoch recipe. Left: recall per known class (mean of three fits). Centre: pooled AUROC; dashed line: random ranking. Right: fraction of unknown observations rejected at the frozen threshold. Markers are seed means with 95 % scenario-group bootstrap intervals.

The earlier result replicates: the three A320 refits are bit-identical to the GEO-PUB/1 checkpoints and give accuracy 0.795 and MSP AUROC 0.736 on the new test set. Longer training gives a clearly better classifier. Accuracy rises to 0.890, a paired gain of +0.095 (+0.076 to +0.114), with clean recall rising from 0.733 to 0.964 and CW recall from 0.531 to 0.639 (Table 1). The remaining errors are mostly weak tones: CW recall is 1.000 for C/I of 5–15 dB, 0.675 for 15–25 dB and 0.260 for 25–35 dB.

Rejection improves little (Table 2, Figure 1). The pooled AUROC rises by 0.031 for MSP and by 0.134 for k-NN, and known acceptance is at the 0.95 target for four scores. At the frozen thresholds the best score still rejects only 16.9 % of the unknown observations (k-NN), and MSP 13.0 % against 9.7 % with ten epochs; the paired change in rejection excludes zero only for MSP (+0.033). The assigned classes show why. L320 assigns 61–78 % of the unknown observations of each family to the clean class before rejection, and MSP still cannot separate unknown from clean observations (AUROC 0.490). False alarms on clean observations fall from 31 % to 9 %, and with them the share of unknown observations that raise any alarm, from 48 % to 41 %. Under-fitting thus explains a large part of the weak recognition in GEO-PUB/1 and little of the weak rejection.

### 4.4 Carrier plan and payload shift

**Table 3.** Primary arm of GEO-PUB/1 when the plan mask is shifted in frequency at inference (same observations, model and thresholds) and under payload shift (each condition has its own scenario groups). Seed means; acceptance = fraction of known observations at or below the threshold frozen on nominal calibration data (target 0.95). Simulated data.

| Condition | Accuracy | Acceptance MSP | Acceptance Energy | Acceptance Mahalanobis | Acceptance k-NN | Acceptance ViM |
|:--------------------|---------:|-----------:|-----------:|-------------:|---------------:|-----------:|
| Nominal (in-distribution) | 0.793 | 0.930 | 0.936 | 0.936 | 0.922 | 0.937 |
| Mask shift −0.25 MHz | 0.707 | 0.968 | 0.937 | 0.842 | 0.690 | 0.762 |
| Mask shift +0.25 MHz | 0.718 | 0.971 | 0.926 | 0.882 | 0.627 | 0.805 |
| Mask shift −0.50 MHz | 0.622 | 0.987 | 0.929 | 0.530 | 0.385 | 0.420 |
| Mask shift +0.50 MHz | 0.634 | 0.983 | 0.909 | 0.511 | 0.364 | 0.392 |
| Mask shift −1.00 MHz | 0.389 | 0.977 | 0.985 | 0.079 | 0.240 | 0.101 |
| Mask shift +1.00 MHz | 0.357 | 0.982 | 0.982 | 0.091 | 0.310 | 0.120 |
| Back-off shift | 0.784 | 0.933 | 0.930 | 0.912 | 0.913 | 0.915 |
| 72 MHz transponder | 0.814 | 0.971 | 0.988 | 0.840 | 0.938 | 0.175 |
| Linearized TWTA | 0.759 | 0.923 | 0.904 | 0.925 | 0.901 | 0.943 |
| Saleh TWTA | 0.720 | 0.931 | 0.906 | 0.948 | 0.902 | 0.955 |

Removing the plan mask lowers accuracy from 0.801 (M320) to 0.691 (N320). About three quarters of the lost decisions are in the unauthorized-carrier class, whose recall falls from 1.000 to 0.652 (Table 1): a carrier can only be recognized as unauthorized relative to a plan. The plan is also a point of failure (Table 3). A mask shift of 0.25 MHz, which is 1.3 frequency bins of the monitor, lowers accuracy from 0.793 to about 0.71, and a post hoc breakdown shows that only 11 % of clean observations are then still labelled clean. A shift of 0.5 MHz lowers accuracy to about 0.63 and 1 MHz to 0.36–0.39. MSP and Energy keep accepting 91–99 % of the known observations, although many of them are now misclassified. Mahalanobis, k-NN and ViM reject most known observations at ±1 MHz: they register the inconsistency between spectrum and plan, but as "unknown" and without a cause. The better-fitted L320 model is more sensitive still: a mask shift of 0.5 MHz lowers its accuracy from 0.890 to about 0.40.

Under payload shift, accuracy stays within a few points for a back-off range outside the training interval and for a 72 MHz transponder, and falls to 0.759 with the linearized amplifier and 0.720 with the Saleh amplifier. The loss is mainly in the overdrive class (recall 0.800 and 0.728 against 0.972): overdrive is learned as the signature of one amplifier characteristic. The thresholds of MSP and Energy transfer (known acceptance between 0.90 and 0.99 in every condition), and the k-NN threshold survives the change of bandwidth (0.938). In the 72 MHz transponder, however, ViM accepts only 17.5 % of known observations and Mahalanobis 84.0 %.

## 5. Results on measured GNSS laboratory spectrograms

This section uses measured laboratory data from another service and band. It contains no GEO evidence. The FIOT release [@brieger2026spectrum] provides rendered RGB spectrogram images with nine labels (no interference and eight interference types) and a publisher split of 878 training and 243 test parent recordings. It gives neither complex samples nor acquisition-session identifiers, and there is no carrier plan. An earlier run held out one class (Chirp, 16 test recordings, three seeds), which cannot carry a general statement. Protocol FIOT-CNN/2, fixed before execution, therefore holds out each of the eight interference classes in turn: its training recordings are removed from fitting, selection and calibration, and its test recordings form the unknown population against all other test recordings. The classifier recipe, the five scores and the calibration rule are those of Section 3, with three input channels. Chirp is run with ten training seeds, the other classes with three (31 fits). The publisher test split had already been scored once by the earlier run; no element of FIOT-CNN/2 was chosen from those outcomes.

**Table 4.** FIOT-CNN/2: AUROC by held-out class (held-out class positive). Seed mean with 95 % record-bootstrap interval of that mean; ten seeds for Chirp, three for the other classes. Measured GNSS laboratory data.

| Held-out class (n unknown) | MSP | Energy | Mahalanobis | k-NN | ViM |
|-----------------|-----------------:|-----------------:|-----------------:|-----------------:|-----------------:|
| Chirp (16) | 0.85 (0.81–0.89) | 0.86 (0.82–0.90) | 0.75 (0.68–0.81) | 0.85 (0.80–0.89) | 0.87 (0.82–0.92) |
| Noise (38) | 0.89 (0.84–0.93) | 0.86 (0.81–0.91) | 0.73 (0.66–0.79) | 0.89 (0.84–0.94) | 0.76 (0.70–0.82) |
| FreqHopper (17) | 0.90 (0.85–0.94) | 0.91 (0.87–0.95) | 0.62 (0.54–0.69) | 0.79 (0.72–0.84) | 0.72 (0.65–0.79) |
| Modulated (15) | 0.82 (0.75–0.88) | 0.74 (0.62–0.85) | 0.90 (0.86–0.94) | 0.95 (0.93–0.97) | 0.85 (0.77–0.91) |
| Multitone (15) | 0.78 (0.69–0.86) | 0.74 (0.67–0.83) | 0.95 (0.90–0.98) | 0.95 (0.91–0.98) | 0.97 (0.94–0.99) |
| Pulsed (39) | 0.61 (0.52–0.69) | 0.60 (0.52–0.69) | 0.53 (0.44–0.62) | 0.58 (0.49–0.67) | 0.55 (0.46–0.64) |
| Cw (20) | 0.56 (0.47–0.65) | 0.45 (0.32–0.57) | 0.96 (0.93–0.98) | 0.90 (0.87–0.93) | 0.95 (0.92–0.97) |
| Tone (2) | 0.61 (0.46–0.77) | 0.47 (0.40–0.54) | 0.96 (0.90–1.00) | 0.93 (0.89–0.96) | 0.89 (0.76–0.99) |

Which score works depends on which class is unknown (Table 4). The logit-based scores rank Chirp, Noise and frequency-hopper recordings well (AUROC 0.85–0.91) and CW and Tone recordings near random ranking (0.45–0.61). Mahalanobis does the opposite: it reaches 0.96 for CW and Tone and 0.62–0.75 for Chirp, Noise and frequency hopper. Pulsed interference is not separated by any score (0.53–0.61). Averaged over the eight classes with equal weight, k-NN has the highest AUROC (0.854) and MSP and Energy the lowest (0.752 and 0.705). This average is descriptive: the classes have between 2 and 39 test recordings. A single held-out class can mislead: the earlier run suggested that Mahalanobis is useless on these data, yet it is the weakest score for Chirp and the strongest for CW and Tone. Operating points are also unstable across training seeds. With Chirp held out, the number of rejected Chirps (of 16) ranges from 0 to 9 for MSP and from 0 to 13 for Energy over ten seeds. Known acceptance is 0.91–0.94 on average, below the 0.95 target.

## 6. Discussion and limitations

Under a protocol in which nothing is tuned on unknown data, post-hoc scores on a compact classifier did not provide usable rejection of unseen interference families in simulated GEO transponder spectra. The result held on fresh scenes, with eight times more training scenes, with three input views, with five scores and with a longer-trained, more accurate classifier. Weak uplink events leave small traces in the downlink spectrum; the ten-epoch classifier scores unseen events like its own uncertain known observations, and the more accurate classifier labels them as clean with confidence. In this setting the limit lies mainly in what the outputs of a closed-set classifier encode about weak events, and only partly in how well that classifier is fitted. Post-hoc scoring of a small closed-set classifier is therefore not a substitute for a detector designed for weak events. Methods that use more of the signal, for example residuals after cancelling the planned carriers [@politis2017weak], were not evaluated here.

A system that conditions on plan information needs the accuracy of that information to be monitored as carefully as the spectrum, and a deployment that calibrates once and then changes configuration would need recalibration for ViM and Mahalanobis. Across the two domains the ranking of the scores does not carry over: Mahalanobis is below random ranking in the simulation and the best score for two held-out classes in the laboratory data. The two data sets differ in service, band, signal representation, class definitions and size, so we make no transfer claim. The common observation is methodological: a conclusion about "the best unknown score" drawn from one data set, one held-out class or three training seeds was not stable in our experiments, in agreement with the benchmark literature [@yang2022openood; @heublein2024evaluation].

**Limitations.** (i) Every GEO statement is about a simulation that has not been validated against measured transponder downlinks; operational thresholds cannot be derived from it. (ii) The four synthetic unknown families do not span operational interference; they share the uplink injection point and the C/I range of the known events. (iii) A single compact architecture and recipe were pre-declared; the follow-up changed only the training length, and dedicated open-set training methods were out of scope. (iv) The intervals resample test groups or test recordings at fixed fitted models and thresholds. They exclude training-set and calibration-set sampling, three seeds describe optimization variability only coarsely, and the contrasts are descriptive. (v) Payload shifts change one factor each, and plan errors are pure frequency shifts. (vi) The FIOT images are rendered spectrograms without session identifiers, test classes are small (Tone: two recordings) and the test split has been scored by two protocols. (vii) Results are not bit-identical across software environments. A rerun of an archived campaign with other library versions moved its seed-mean accuracy from 0.703 to 0.658 with identical data partitions; we claim reproducibility of the procedure and of the qualitative result, and bit-level reproducibility only within one pinned environment.

## 7. Reproducibility and data availability

The simulator, training code, protocol texts, configurations, freeze records, per-observation score tables of all simulation fits and summaries with all intervals are in the project repository. Simulated observations and checkpoints are regenerated by the staged commands of the package `research.geo_pub`; its audit recomputes every ranking metric and count of the simulation from the score tables with a second implementation and checks that scenario groups of all roles are disjoint. The experiments ran on four CPU cores with Python 3.13.18, NumPy 2.5.5 and PyTorch 2.15.0.

The FIOT images are third-party data, and the licence statements of the source are inconsistent: the structured licence field of the Zenodo record names CC BY-SA 4.0, while the record description and the README of the data repository name CC BY-NC-SA 4.0. We have not obtained a clarification. Until the rights holders clarify the terms, we treat the data under the more restrictive reading: no image, per-recording score table or trained weight derived from FIOT is redistributed, and only aggregate statistics are reported.

## 8. Conclusion

We evaluated a compact spectrogram classifier and five post-hoc unknown scores under a known-only, frozen calibration protocol, on simulated GEO transponder observations and, separately, on measured GNSS laboratory spectrograms. In the simulation the classifier recognized gross conditions reliably and weak tones poorly, and no score rejected more than 16 % of the pooled unseen interference at the calibrated threshold. Four times longer training raised accuracy from 0.795 to 0.890 on a further fresh test set and left rejection at 17 % or less. The carrier plan was necessary to recognize an unauthorized carrier and became a source of false reports when misregistered by 0.25 MHz. In the laboratory data, which score separated an unseen class depended on the class. The evidence supports a reproducible baseline and documented limits, not a claim of operational GEO performance, of a new method or of transfer between the two domains. Measured GEO transponder data are the missing element.

## Statements

**Authors and affiliations.** Not yet provided; names, affiliations, corresponding author and contribution roles must be supplied by the responsible researchers. **Funding and competing interests.** To be declared by the authors. **Use of AI tools.** An AI coding assistant was used under the researchers' direction to implement analysis code, run the pre-declared experiments and draft text. The authors must review and take responsibility for all content and adapt this statement to the venue's policy.

## References

::: {#refs}
:::
