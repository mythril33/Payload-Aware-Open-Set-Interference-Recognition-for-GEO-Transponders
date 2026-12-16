---
title: "A Reproducible CNN Baseline and Open-Set Evaluation for Simulated GEO Transponder Spectrograms and Measured GNSS Laboratory Data"
author: "Authors and affiliations to be supplied (see Statements)"
date: "Manuscript draft, 8 December 2026"
abstract: |
  Learning-based interference monitoring for geostationary (GEO) bent-pipe transponders is usually evaluated as anomaly detection or closed-set classification. We report a reproducible evaluation of a compact convolutional classifier with five post-hoc unknown scores (maximum softmax probability, energy, Mahalanobis distance, nearest neighbours and virtual-logit matching) under a protocol in which nothing is tuned on unknown data and all weights and thresholds are frozen before test data are read. Two evidence domains are kept apart: a payload-level simulation of GEO downlink spectrograms (no measured GEO data are used) and measured GNSS laboratory spectrograms from the Fraunhofer FIOT release. In the simulation, on 474 known and 480 unknown test observations from 240 fresh scenario groups, the classifier reaches 79.3 % accuracy (95 % interval 77.4–81.3) and the best score an AUROC of 0.730; at thresholds calibrated on known data only, no score rejects more than 16 % of the unseen interference. Eight times more training scenes raise accuracy by 12 points and rejection only slightly. A pre-declared follow-up with four times longer training raises accuracy to 89.0 % on a further fresh test set, yet rejection stays at or below 17 %: the better classifier labels weak unseen events as clean. The operator's carrier plan is necessary to recognize an unauthorized carrier and becomes a source of false reports when misregistered by 0.25 MHz (1.3 frequency bins, the smallest shift tested); the thresholds of two feature-based scores do not survive a change of transponder bandwidth. In the laboratory data, with each of eight classes held out in turn, the best score depends on the held-out class, and operating points vary strongly between training seeds. We contribute a baseline, code and documented limits, not a new method.
---

**Keywords:** satellite interference recognition; bent-pipe transponder; open-set recognition; out-of-distribution detection; spectrogram classification; reproducibility; GNSS interference.

## 1. Introduction

A geostationary (GEO) bent-pipe transponder receives an uplink, filters it, amplifies it close to saturation and retransmits it. The operator's monitoring station sees the downlink after this processing. A narrow tone, a carrier that is absent from the frequency plan and an overdriven amplifier leave different traces in the monitored spectrum, and recognizing the trace helps an operator decide what to investigate. Published learning-based work on satellite interference mostly detects deviations from interference-free operation [@henarejos2019deep; @pellaco2019spectrum; @saifaldawla2024genai] or assigns one of a fixed set of labels [@ujan2020hierarchical; @daoud2023cnn].

A classifier with a fixed label set always answers with one of its training labels. An operational monitor also meets signals that were absent during training, and it should flag them instead of naming a familiar cause. This is the open-set recognition problem [@scheirer2013toward]. A common low-cost approach keeps an ordinary classifier and derives an "unknown" score from its outputs or internal features after training [@hendrycks2017baseline; @lee2018simple; @liu2020energy; @sun2022out; @wang2022vim]. These post-hoc scores were developed and benchmarked on image data [@yang2022openood]. Whether they separate unseen interference from known transponder conditions, at a threshold that can be fixed without ever seeing an unknown example, is an empirical question for each signal domain.

This paper reports a controlled answer for two domains that we keep strictly apart:

1. **Simulated GEO transponder observations.** A payload simulation with input and output multiplexer filters, a nonlinear travelling-wave-tube amplifier (TWTA) and multicarrier traffic produces single-polarization downlink spectrograms. No measured GEO data are used anywhere in this work.
2. **Measured GNSS laboratory spectrograms.** The Fraunhofer FIOT release [@brieger2026spectrum] contains rendered spectrogram images of laboratory GNSS interference. They are measured, but they are neither satellite-communication downlinks nor field data.

The work began as a small simulation campaign (716 observations) whose negative open-set result could not be explained from the data at hand. We therefore fixed new protocols, each before its test observations were scored. They ask (i) whether the earlier result holds on fresh and larger test populations, (ii) whether more training data or more optimization steps improve rejection, (iii) whether two further post-hoc scores behave differently, (iv) what the operator's carrier plan contributes as a model input, (v) whether a threshold calibrated under nominal payload conditions stays valid when the payload changes, and (vi) whether conclusions drawn from one held-out class in the measured data survive when every interference class is held out in turn. A follow-up protocol, fixed after the first simulation results and before its own test data were generated, asks (vii) whether a longer-trained, more accurate classifier rejects unseen events better.

**Contribution.** To our knowledge from a bounded search (Section 2), this is the first openly reproducible study that evaluates a multi-class interference classifier with five post-hoc unknown scores under a strictly known-only, frozen calibration protocol on simulated GEO bent-pipe transponder spectra with an explicit payload chain and operator-plan input, and that repeats the protocol on measured GNSS laboratory spectrograms without pooling the two domains. The contribution is the controlled evaluation and its evidence limits, including negative results. We propose no new recognizer and no new score. Open-set recognition of interference and jamming types has been studied before [@chen2022efficient; @zhou2022intelligent; @wu2023improved], and we do not claim it as new.

## 2. Related work

**Satellite interference detection.** Most learning-based satellite work treats interference as an anomaly relative to interference-free operation. Henarejos et al. train an autoencoder on interference-free DVB-S2 captures and classify three terrestrial interferer types with a recurrent network [@henarejos2019deep]; Pellaco et al. combine spectrum prediction with a detection threshold [@pellaco2019spectrum]; Gunn et al. use a recurrent predictor's error as an outlier score [@gunn2018anomaly]. A series on non-geostationary interference into geostationary ground stations uses autoencoders and generative models trained on interference-free signals [@saifaldawla2023ngso; @saifaldawla2024convolutional; @saifaldawla2024genai], and a recent preprint sets its detection threshold from the reconstruction loss on interference-free validation data [@yang2025dualattwavenet]. That is a binary analogue of the known-only calibration used here. Closed-set typing has been reported for a few radio-frequency interference types [@ujan2020hierarchical; @ujan2020efficient] and for the interfered sub-band on board [@daoud2023cnn]. Statistical detection after cancelling the desired signal needs a partly regenerative payload [@politis2017weak]. We did not find a multi-class evaluation with rejection of unseen interference families on GEO transponder spectra, nor a learning benchmark whose simulator models the transponder chain explicitly; several full texts of this literature could not be read (see `geo_cnn_literature_audit.md`), so these are search outcomes and not priority claims.

**GNSS interference classification.** Jammer classification from spectrogram images is established [@ferre2019jammer; @swinney2021gnss; @mehr2022detection]. The Fraunhofer line of work covers multimodal classification [@brieger2022multimodal], a low-cost monitoring system [@vandermerwe2023lowcost], adaptation to new labelled classes with few examples [@ott2024fewshot] and robustness across data sets [@heublein2024evaluation]. Heublein et al. benchmark unsupervised outlier detectors, including Mahalanobis-distance and nearest-neighbour scores, on low-cost sensor time series, with interference as the outlier class [@heublein2024evaluation]; one-class detection has also been applied to airborne data [@ivanov2024deep]. We did not find post-hoc logit or feature scores with unknown-class rejection evaluated on the FIOT spectrogram images.

**Open-set recognition of radio signals.** Open-set methods exist for transmitter authorization [@hanna2021open; @karunaratne2021open; @gritsenko2019finding], modulation recognition [@dong2021sr2cnn] and spectrum anomaly detection [@rajendran2018saife]. For interference and jamming types, Chen et al. use prototype learning on nine simulated interference types [@chen2022efficient], Zhou et al. study radar jamming with OpenMax-style rejection [@zhou2022intelligent], Wu et al. reject unknown interference with a learned acceptance factor [@wu2023improved], and an energy-based jamming approach has been published [@zhong2025energy]. These works train dedicated open-set models; we instead ask what a plain classifier's post-hoc scores deliver.

**Post-hoc scores and protocols.** The maximum softmax probability (MSP) baseline [@hendrycks2017baseline], the Mahalanobis feature distance [@lee2018simple], the energy score [@liu2020energy], deep nearest neighbours [@sun2022out] and virtual-logit matching (ViM) [@wang2022vim] are standard; OpenOOD compares many such scores on image benchmarks [@yang2022openood; @yang2024generalized]. A strong closed-set classifier tends to give better open-set ranking [@vaze2022openset]. Two protocol points matter here. First, several methods were originally tuned with out-of-distribution or adversarial examples [@lee2018simple; @liang2018enhancing] or trained with auxiliary outliers [@hendrycks2019deep]; a monitor that has never seen the unknown cannot do this, so we tune nothing on unknown data. Second, threshold-free ranking metrics say little about the operating point; we therefore report rejection at thresholds frozen on known calibration data next to AUROC and the open-set classification rate curve (OSCR) [@dhamija2018reducing].

## 3. Problem definition and scope

A monitor receives an observation $x$ and, where available, side information $m$ (the carrier plan). A classifier $f$ trained on $K$ known conditions returns logits $f(x, m) \in \mathbb{R}^K$ and an embedding $z$. An unknown score $s(x, m)$ is computed from the logits or the embedding; larger values mean "more unknown-like" for every score in this paper. The monitor reports *unknown* when $s > \tau$ and otherwise the class with the largest logit. The threshold $\tau$ is the empirical 95th percentile of the scores of known calibration observations, so that about 95 % of known observations are accepted. No unknown example is used to train the classifier, to select a checkpoint, to choose a score setting or to set $\tau$.

We evaluate three things and keep them apart: (a) recognition of known conditions (accuracy, macro-F1, confusion); (b) ranking of unknown above known observations at all thresholds (AUROC, average precision, false-positive rate at 95 % true-positive rate, OSCR), with unknown as the positive class; (c) the operating point at the frozen threshold (fraction of known observations accepted, fraction of unknown observations rejected). A score can do well on (b) and still fail on (c).

**Evidence domains.** Table 1 lists what each domain can and cannot support. No statement in this paper transfers a number from one domain to the other.

**Table 1.** Evidence domains used in this paper.

| Domain | What it is | What it can support | What it cannot support |
|:---|:---|:---|:---|
| Simulated GEO | Software model of a bent-pipe transponder and monitor (Sections 4–5) | Controlled comparisons with known ground truth; sensitivity to simulated payload changes | Any statement about measured GEO performance or operational thresholds |
| Measured GNSS laboratory | Rendered spectrogram images from the Fraunhofer FIOT release (Section 10) | Behaviour of the same protocol on measured signals of another service and band | Any statement about GEO transponders, field GNSS conditions or raw-signal performance |
| Measured GEO | Not available to this work | Nothing | Not applicable |

## 4. GEO transponder simulation

All GEO observations come from the project's open simulator (`src/geosim`, protocol A1, frozen on 9 October 2026). Table 2 separates what is modelled, what is simplified and what is missing.

**Signal chain.** A random frequency plan places up to eight carriers in a 36 MHz transponder (twelve in 72 MHz) so that they fill 50–95 % of the bandwidth with equal power spectral density within ±2 dB. Carriers are QPSK, 8PSK, 16APSK or 32APSK with square-root raised-cosine shaping (roll-off 0.20, 0.25 or 0.35), generated at 288 MHz complex sampling rate. Interference is added on the uplink together with uplink noise. The composite passes an input multiplexer filter, a memoryless nonlinear amplifier and an output multiplexer filter; downlink noise is added. The filters are finite-impulse-response realizations of the reference input and output multiplexer responses tabulated in the DVB-S2X implementation guidelines [@etsi2021dvbs2guide], scaled in frequency for 72 MHz. The nominal amplifier is the non-linearized TWTA characteristic (AM/AM and AM/PM) of the DVB-S2 standard [@etsi2014dvbs2], digitized and applied as a memoryless table; alternative amplifiers are the linearized characteristic from the same standard and the Saleh model [@saleh1981frequency]. Because the carriers share one nonlinear amplifier, intermodulation products and spectral regrowth arise from the simulated waveforms and are not added as a separate noise term.

**Operating ranges.** The input back-off of the interference-free carrier load is drawn from 9–13 dB for all conditions except overdrive, where it is 1–4 dB. Uplink and downlink carrier-to-noise ratios are drawn independently from 15–30 dB. Continuous-wave interferers have a carrier-to-interference ratio (C/I) of 5–35 dB relative to the total carrier power; an unauthorized carrier has a power spectral density between −10 and +3 dB relative to the plan's mean.

**Monitor.** The monitor decimates to 96 MHz and estimates one 512-bin Welch power spectrum [@welch1967use] per snapshot; an observation has 128 snapshots spaced 10 ms apart (1.28 s). The second input is a 512-bin mask of the planned carrier bands. The plan is the operator's intended occupancy; it is produced before, and independently of, any interference, and it is identical for all variants of a scenario.

**Table 2.** Physical scope of the GEO simulation used in this paper.

| Aspect | Status | Detail |
|:---|:---|:---|
| Multicarrier DVB-S2-like traffic | Modelled | Four constellations, three roll-offs, random plans, 50–95 % fill |
| Input/output multiplexer selectivity | Modelled | Reference responses of the DVB-S2X guidelines, 36 MHz; scaled for 72 MHz |
| TWTA nonlinearity, intermodulation | Modelled | Memoryless AM/AM–AM/PM tables (non-linearized, linearized) and Saleh model |
| Uplink and downlink thermal noise | Modelled | Independent C/N of 15–30 dB each |
| Input back-off and overdrive | Modelled | 9–13 dB nominal, 1–4 dB overdrive; shifted test condition outside these ranges |
| Uplink-injected interference | Modelled | Tone, swept tone, extra carrier, pulsed, burst and wideband-noise waveforms |
| Amplifier memory, frequency-dependent gain | Simplified | Memoryless amplifier; filter responses fixed |
| Monitor receiver | Simplified | Ideal decimation and Welch estimate; no receiver gain drift, spurs, quantization or calibration error |
| Carrier traffic | Simplified | Continuous carriers with random symbols; no framing, pilots, bursts, power control or adaptive coding |
| Polarization | Simplified | One polarization; no cross-polar leakage in this campaign |
| Adjacent transponders and satellites | Missing | No adjacent-channel, adjacent-satellite or cross-polar interference entries |
| Propagation | Missing | No rain fade, scintillation, Doppler or antenna pointing effects |
| Frequency conversion | Missing | No local-oscillator phase noise or frequency error in this campaign |
| Downlink-injected or terrestrial interference | Missing | All events enter on the uplink |
| Validation against measured transponder data | Missing | The simulator has not been compared with measured GEO downlinks |

The simulation is adequate for what it is used for here: a controlled test bed in which the cause of every observation is known and payload parameters can be changed one at a time. It is not evidence about any real transponder.

## 5. Simulated data and splits (protocol GEO-PUB/1)

**Conditions.** The four known conditions are *clean*, *continuous wave* (CW, a narrow tone with slow drift), *unauthorized carrier* (an additional modulated carrier outside the plan) and *overdrive* (reduced back-off). Unknown observations come from four families that never enter training, checkpoint selection or calibration: *swept CW* (a tone sweeping across the transponder), *pulsed* interference, *intermittent bursts* and *wideband noise*. Swept CW belongs to the simulator's class list; its training and validation variants are removed before any model call, and its test variants share scenario groups with the known test observations. The other three families come from a separate generator with their own seeds.

**Scenario groups.** A scenario seed fixes the carrier plan and link conditions; all conditions generated from one seed form a group. A group belongs to exactly one role. Uncertainty is computed by resampling groups, never individual observations.

**Fresh seeds.** The earlier campaign and other bounded runs in the repository used the first seeds of each split (at most 40 groups). GEO-PUB/1 uses only seeds from the far end of each frozen range and new seed ranges for the test-only families, so none of its groups was generated by those runs. Table 3 lists the development roles and Table 4 the test populations. Unauthorized-carrier variants without a feasible placement are skipped and counted, as in the simulator protocol.

**Table 3.** Development roles of the primary arm in GEO-PUB/1 (known conditions only; counts are scenario groups and observations). Simulated data.

@@G2@@

**Table 4.** Test populations of GEO-PUB/1 (counts are observations). Each shifted condition has its own scenario groups. Simulated data.

@@G1@@

**Test conditions.** The in-distribution test uses the training payload (36 MHz, non-linearized TWTA, nominal back-off range). Four shifted tests change one factor each: back-off outside the training range (8–9 or 13–14 dB nominal, 0–1 or 4–5 dB overdrive), a 72 MHz transponder, the linearized TWTA and the Saleh amplifier. Unknown families in a shifted test are generated with the same shifted payload.

## 6. Classifier

The classifier is the project's `SmallResNet`: a full-resolution convolutional stem followed by four residual stages [@he2016deep] with 8, 16, 32 and 64 channels. The global mean and maximum of each final feature map form a 128-dimensional embedding, and a linear layer produces the logits. It has 78,132 parameters with the two-channel input and 77,932 without the mask channel. Every four adjacent snapshots are averaged in linear power, giving an input of 32 × 512 per channel. Training uses cross-entropy, AdamW [@loshchilov2017decoupled], a one-cycle learning-rate schedule [@smith2017super] with peak 0.001, weight decay 0.0001, batches of 16, frequency mirroring and circular time shifts. The checkpoint with the highest macro-F1 on the known selection observations is kept. Three training seeds (0, 1, 2) are run for every configuration.

Three input views are compared (Section 8):

* **Plan-referenced + mask** (historical input): the spectrogram in decibels relative to the mean power in the planned-carrier bins of the same observation, plus the plan mask as a second channel.
* **Plan-free level + mask**: the spectrogram referred to one fixed level (the mean observed level of the training set, which does not use the plan), plus the plan mask.
* **No plan**: the plan-free spectrogram alone.

## 7. Unknown scores and calibration

Five scores are computed from each trained network. None has a parameter tuned on test or unknown data.

1. **MSP**: one minus the largest softmax probability [@hendrycks2017baseline].
2. **Energy**: the negative log-sum-exp of the logits at temperature 1 [@liu2020energy].
3. **Mahalanobis**: the squared distance from the embedding to the nearest class mean under a pooled covariance with shrinkage 0.1 [@lee2018simple], with statistics from the training embeddings. The input perturbation and the tuning on out-of-distribution data of the original method are not used.
4. **k-NN**: the distance to the fifth-nearest training embedding after L2 normalization [@sun2022out].
5. **ViM**: the norm of the embedding's component outside the 64 leading principal directions of the training embeddings, scaled so that its training mean matches the mean largest training logit, minus the log-sum-exp of the logits [@wang2022vim].

The values k = 5 and dimension 64 were fixed in the protocol before data generation; scores for other values are reported only as a sensitivity table (Appendix Table A12). For each fit and score, the threshold is the empirical 95th percentile of the known calibration scores, taking the higher observed value; an observation is rejected when its score is strictly above it. Model weights, score statistics and thresholds of all fits were written to a freeze record, together with hashes of the code, configuration and data manifest, before the first test observation was loaded; the test stage refuses to run if any of them has changed.

## 8. Experimental design and statistics

**Arms.** Table 5 lists the six training configurations. The smaller training sets are prefixes of the 320 training groups. All six arms are reported; none was selected from test results. A320 was declared the primary arm in advance. A follow-up protocol with one further arm (GEO-PUB/2) is described together with its results in Section 9.8.

**Table 5.** Training configurations of GEO-PUB/1 (three seeds each, 18 fits). Simulated data.

| Arm | Training groups | Epochs | Input view | Purpose |
|:---|---:|---:|:---|:---|
| A40 | 40 | 10 | Plan-referenced + mask | Size of the earlier campaign |
| A160 | 160 | 10 | Plan-referenced + mask | More data |
| A320 (primary) | 320 | 10 | Plan-referenced + mask | Most data |
| A40x80 | 40 | 80 | Plan-referenced + mask | Same number of optimizer steps as A320, less data |
| M320 | 320 | 10 | Plan-free level + mask | Plan only as mask |
| N320 | 320 | 10 | No plan | No plan information |

**Uncertainty.** The three seeds share one test set and are not three test populations. We report the mean over seeds and a 95 % percentile interval from 2,000 resamples of test scenario groups, applied to that mean with the fitted models and thresholds held fixed. The intervals therefore describe test-sampling uncertainty for these fitted models; they exclude the uncertainty of drawing another training or calibration set. Quantities that were not bootstrapped are given with the range over seeds. Paired differences between scores and between arms use the same resamples. The arm contrasts and, for the primary arm, the score-minus-MSP contrasts were declared in the protocol; score-minus-MSP differences on the other arms are descriptive. No p-values are computed, the intervals are not adjusted for the number of contrasts, and they are read descriptively. Shifted conditions use different groups and are reported with their own intervals.

**Diagnostics.** To examine why rejection succeeds or fails we also report, descriptively, the class assigned to unknown observations, AUROC against each single known class, AUROC by event strength, and the rate at which an unknown observation raises *any* alarm (rejected, or assigned a non-clean class).

## 9. Results on simulated GEO observations

All numbers in this section come from simulation. Unless stated otherwise they refer to the in-distribution test of GEO-PUB/1 (474 known and 480 unknown observations in 240 scenario groups) and are means over three training seeds with 95 % group-bootstrap intervals in parentheses.

### 9.1 Known-class recognition

**Table 6.** Known-class recognition on the in-distribution test. Accuracy: seed mean with 95 % group-bootstrap interval; macro-F1 and expected calibration error (ECE, 15 bins): seed mean with seed range; recall: seed mean. Population: 474 known observations (120 clean, 120 CW, 114 unauthorized carrier, 120 overdrive). Simulated data.

@@G3@@

The primary arm classifies 79.3 % of known observations correctly (Table 6). The error is concentrated in one pair of classes. Unauthorized carriers and overdrive are recognized almost always (recall 0.994 and 0.972), while clean and CW observations are confused with each other: summed over the three seeds, 106 of 360 clean observations are labelled CW and 152 of 360 CW observations are labelled clean (Appendix Table A1). The two recalls add up to 1.22, where 1.00 would mean no separation at all. In the smaller arms the balance between the two classes moves from one training-set size to the next (A40: 0.311 and 0.578; A160: 0.753 and 0.350) without the sum rising much above one.

### 9.2 Open-set scores at the frozen thresholds

**Table 7.** Open-set results of the primary arm on the in-distribution test, pooled unknown mixture. Unknown is the positive class. AUROC, known acceptance and unknown rejection: seed mean with 95 % group-bootstrap interval. Average precision (AUPR; chance level 0.503), false-positive rate at 95 % true-positive rate and OSCR: seed mean with seed range. Known acceptance = known observations with a score at or below the frozen threshold, of 474; unknown rejection = unknown observations above it, of 480. Simulated data.

@@G5@@

@@G5b@@

No score gives a useful operating point (Table 7, Figure 1). The best ranking is that of MSP (AUROC 0.730) and Energy (0.720). At the thresholds frozen on known calibration data, the scores reject between 2 % and 16 % of the unknown observations while accepting 92–94 % of the known ones. Known acceptance is slightly below the 95 % target; the thresholds come from 159 calibration observations, and the intervals do not include that calibration uncertainty.

The two added scores do not improve on MSP. On the primary arm the paired difference in pooled AUROC is −0.118 for k-NN and −0.104 for ViM, with intervals that exclude zero, and −0.010 for Energy, with an interval that includes zero (Table 8). In none of the six arms does any score exceed MSP with an interval that excludes zero. Mahalanobis ranks unknown observations *below* known ones (AUROC 0.321). The score direction was fixed in advance and is not inverted after the fact; Section 9.3 explains the value.

**Table 8.** Paired difference in pooled AUROC, score minus MSP, by arm (seed mean with 95 % interval from the same group resamples). In-distribution test, simulated data.

@@G8@@

![](../docs/figures/geo_pub_1/geo_pub_scores_by_family.png){width=100%}

**Figure 1.** Primary arm on the in-distribution test (simulated). Left: AUROC of each score for all unknown observations and for each unknown family (120 observations per family, 474 known observations); the dashed line is random ranking. Right: fraction of unknown observations rejected at the threshold frozen on known calibration data. Markers are means over three training seeds; bars are 95 % scenario-group bootstrap intervals of that mean.

No unknown family is separated well: MSP reaches AUROC 0.70–0.74 for each of them, and no family is rejected in more than 22 % of cases by any score (Appendix Tables A2 and A3). Energy, k-NN and ViM reject swept CW and wideband noise about twice as often as bursts and pulsed interference.

### 9.3 Why rejection fails

Four descriptive diagnostics, declared in the protocol, point to one explanation.

*Unknown events fall into the region where the classifier already cannot decide.* Before rejection, the classifier assigns 44–59 % of the unknown observations of each family to clean and 30–50 % to CW (Appendix Table A8). These are the two classes it confuses with each other.

*The pooled AUROC of the logit scores mostly reflects the composition of the known set.* Against unauthorized-carrier and overdrive observations alone, MSP ranks unknowns higher with AUROC 0.974 and 0.948. Against clean observations alone its AUROC is 0.440, and against CW 0.569 (Appendix Table A9). The classifier is confident about two known classes and unsure about the other two; unknown events are scored like the unsure ones. A pooled AUROC of 0.73 therefore does not mean that unknown events are separated from normal operation.

*The Mahalanobis result has the same cause with the opposite sign.* Unauthorized-carrier and overdrive embeddings lie farther from their class means than unknown embeddings lie from the clean and CW means (AUROC 0.051 and 0.146 against these two classes). A single pooled covariance does not describe classes with such different spread.

*Distance scores respond to event strength; MSP shows the reverse pattern.* For events with C/I between 5 and 15 dB, k-NN reaches AUROC 0.736 and rejects 32 % of unknowns; between 25 and 35 dB it is at 0.506 and 4 % (Appendix Table A10). The AUROC of MSP is lowest for the strongest events (0.677 against 0.748 and 0.758).

As an alarm, the system is weak for the same reason: 49–54 % of unknown observations raise any alarm (rejected, or assigned a non-clean class), and so do 33–40 % of clean observations (Appendix Table A11).

**Development-only check of the classifier.** The diagnostics raise the question whether weak events are invisible in the spectrogram or whether the classifier fails to use what is there. We examined this after the test results, using validation data only (no test observation was read; values in `docs/results/geo_pub_1/development_diagnostic.json`). A hand-written statistic with no fitted parameter, the largest excess of the time-averaged spectrum over its running median, separates validation CW from validation clean observations with AUROC 0.825: 1.00 for C/I of 5–15 dB, 0.85 for 15–25 dB and 0.66 for 25–35 dB. A back-of-envelope estimate agrees with this pattern: with the carriers spread over about 25 MHz and 187.5 kHz frequency bins, a tone at C/I = 25 dB raises an occupied bin by roughly 1.5 dB and a tone at 35 dB by roughly 0.2 dB. Strong tones are thus plainly visible, yet the primary arm recognizes only 69 % of the CW observations in the strongest bin (post hoc, Appendix Table A15). The classifier of the frozen recipe does not exhaust the information in its input. Two variants of the recipe were then fitted on the same training groups and compared on validation data (Appendix Table A16). Doubling the network width at ten epochs changed nothing (accuracy on the calibration half 0.795 against 0.788). Training the same network for 40 instead of 10 epochs raised the mean selection macro-F1 from 0.797 to 0.876 and the accuracy on the calibration half from 0.788 to 0.901, with clean recall rising from 0.69 to 0.97 and CW recall from 0.48 to 0.64. The frozen recipe was under-trained. Because this was found after the GEO-PUB/1 test had been scored, the GEO-PUB/1 results stand as reported, and the longer recipe was evaluated under a separate pre-declared protocol on fresh test scenes (Section 9.8).

### 9.4 More training data and more optimization steps

**Table 9.** Pre-declared paired contrasts between arms on the in-distribution test: difference of seed means with 95 % interval from the same group resamples. Accuracy over 474 known observations; AUROC for the pooled unknown mixture. Simulated data.

@@G11@@

@@G11b@@

More training scenes help recognition and, modestly, rejection (Table 9, Figure 2). Accuracy rises from 0.670 with 40 training groups to 0.755 with 160 and 0.793 with 320. Training eight times longer on 40 groups recovers less than half of that gain (+0.047 against +0.123), so the benefit comes from additional scenes and not only from additional optimizer steps. The MSP AUROC rises by 0.050 and its rejection rate from 6.6 % to 11.8 %. The highest rejection rate of any score in any arm is 16.0 % (k-NN, A320; Appendix Tables A4 and A5). Mahalanobis does not improve with data.

![](../docs/figures/geo_pub_1/geo_pub_training_size.png){width=100%}

**Figure 2.** Effect of training-set size and training length on the in-distribution test (simulated; 474 known and 480 unknown observations). Left: known-class accuracy. Centre: pooled AUROC; dashed line: random ranking. Right: fraction of unknown observations rejected at the frozen threshold. Seed means with 95 % scenario-group bootstrap intervals.

### 9.5 What the carrier plan contributes, and what it costs

Removing the plan mask lowers accuracy from 0.801 (M320) to 0.691 (N320), a paired difference of +0.110 (Table 9). About three quarters of the lost decisions are in the unauthorized-carrier class, whose recall falls from 1.000 to 0.652 (Table 6): a carrier can only be recognized as unauthorized relative to a plan. Clean recall also falls, from 0.669 to 0.578. With the mask, MSP and Energy also rank unknowns better (+0.090 and +0.117), while Mahalanobis and k-NN rank them worse. Referring the spectrogram level to the planned carriers, as the historical input does, brings no measurable accuracy gain over a fixed reference level (A320 − M320: −0.008, interval −0.025 to +0.010) and slightly lower MSP and Energy AUROC.

The plan is also a point of failure. Table 10 shifts the plan mask in frequency at inference while the observation, the model and the thresholds stay unchanged. A shift of 0.25 MHz, which is 1.3 frequency bins of the monitor, lowers accuracy from 0.793 to about 0.71; 0.5 MHz lowers it to about 0.63 and 1 MHz to 0.36–0.39. A post hoc breakdown shows where the errors arise: at ±0.25 MHz only 11 % of clean observations are still labelled clean, and most are labelled CW (Appendix Table A15). The scores react in opposite ways. MSP and Energy keep accepting 91–99 % of the known observations, although many of them are now misclassified. Mahalanobis, k-NN and ViM reject most known observations at ±1 MHz (acceptance 0.08–0.31): they register the inconsistency between spectrum and plan, but as "unknown" and without a cause. The plan-free-level arm behaves in the same way (Appendix Table A7, Figure 3).

**Table 10.** Plan-mask misregistration at inference, primary arm, in-distribution test (seed means). The mask is shifted in frequency; observations, model and thresholds are unchanged. Acceptance = known observations at or below the frozen threshold, of 474. Simulated data.

@@G14a@@

![](../docs/figures/geo_pub_1/geo_pub_plan_input.png){width=100%}

**Figure 3.** Role of the plan input (simulated, in-distribution test). Left: recall per known class for the three input views (mean of three fits). Right: known-class accuracy when the plan mask is shifted in frequency at inference; the lines use the colours of the left panel.

### 9.6 Payload shift

**Table 11.** Primary arm under payload shift: accuracy and known acceptance at the thresholds frozen on nominal calibration data (target 0.95). Seed means with 95 % group-bootstrap intervals; each shifted condition has its own 120 scenario groups (238–240 known observations). Simulated data.

@@G12@@

Accuracy stays within a few points under a back-off range outside the training interval and in a 72 MHz transponder, and falls to 0.759 with the linearized amplifier and 0.720 with the Saleh amplifier (Table 11, Figure 4). The loss with other amplifiers is mainly in the overdrive class (recall 0.800 and 0.728 against 0.972; Appendix Table A6): overdrive is learned as the signature of one amplifier characteristic.

The thresholds of the logit-based scores transfer: known acceptance of MSP and Energy stays between 0.90 and 0.99 in every condition. The thresholds of two feature-based scores do not. In the 72 MHz transponder, ViM accepts only 17.5 % of known observations and rejects 93 % of unknown ones, so it flags almost everything, and Mahalanobis accepts 84.0 %. A change of transponder bandwidth moves the embeddings away from the training distribution without changing the class. The ranking itself changes little under shift (MSP AUROC 0.68–0.76; Appendix Table A6).

![](../docs/figures/geo_pub_1/geo_pub_payload_shift.png){width=100%}

**Figure 4.** Primary arm under payload shift (simulated). Left: known-class accuracy. Centre: fraction of known observations accepted at the threshold frozen on nominal calibration data; dashed line: 0.95 target. Right: pooled AUROC; dashed line: random ranking. Seed means with 95 % scenario-group bootstrap intervals; each condition has its own scenario groups.

### 9.7 Relation to the earlier campaign and reproducibility across environments

The earlier campaign (CPU-delivery-B1/1, 4 November 2026) trained on 40 scenario groups and tested on 158 known and 160 unknown observations. It reported 70.3 % accuracy, AUROC 0.619 (MSP), 0.565 (Energy) and 0.331 (Mahalanobis), and less than 3 % rejection. Arm A40 uses the same training size and recipe on fresh scenes and a three times larger test set. It gives 67.0 % accuracy (64.8–69.2), AUROC 0.680, 0.617 and 0.342, and 1–8 % rejection (Appendix Tables A4 and A5). The qualitative finding of the earlier campaign is replicated: moderate recognition, MSP ahead of Energy, Mahalanobis below random ranking and almost no rejection.

Exact numerical reproduction is a separate matter. Rerunning the archived campaign with the same code revision, configuration and scenario seeds in a different software environment (Python 3.13, NumPy 2.5 and another build of the same PyTorch version, instead of Python 3.12, NumPy 2.3 and the CPU-only build) did not reproduce the archived numbers bit for bit (Table 12). Data partitions and counts were identical; the fitted networks were not, and seed-mean accuracy moved from 0.703 to 0.658. Per-seed accuracy was 0.703, 0.709 and 0.696 in the archived run and 0.715, 0.576 and 0.684 in the rerun: one seed moved by 0.13, about ten times the seed range of the archived run. We therefore claim reproducibility of the procedure and of the qualitative result, and bit-level reproducibility only within one pinned environment. In that pinned environment, a full GEO-PUB/1 rerun on 12 December 2026 reproduced all 18 fitted networks and every reported number exactly; 14 of the stored k-NN test scores differed at the 10^−15^ level (`docs/guides/geo_pub_yeniden_uretim.md`).

**Table 12.** Archived CPU-delivery-B1/1 campaign and its rerun in a different software environment (seed means over three seeds; 158 known and 160 unknown observations; same code, configuration and scenario seeds). The archived values remain the record of the 4 November run. Simulated data.

@@R1@@

### 9.8 Follow-up with a longer-trained classifier (protocol GEO-PUB/2)

The development check of Section 9.3 was made after the GEO-PUB/1 test had been scored. Its consequence was therefore tested under a second protocol, fixed before its test data were generated (`research/geo_pub/PROTOCOL2.md`). The protocol lists what had been seen at that point and contains a decision rule written while the last diagnostic fit was still running: the follow-up is run only if a recipe variant exceeds the mean selection macro-F1 of the frozen recipe by at least 0.02. The 40-epoch variant met the rule (0.876 against 0.797). GEO-PUB/2 has two arms on the training and validation data of GEO-PUB/1: A320 (ten epochs, the GEO-PUB/1 primary recipe, refitted) and L320 (40 epochs, primary). The test set is new: 240 scenario groups from seeds that no earlier run recorded in the repository had used, with 474 known and 480 unknown observations (Appendix Table A18). Scores, settings, calibration rule and statistics are unchanged. The hypothesis stated in advance was that L320 is more accurate, mainly on clean and CW observations; whether it also rejects unknown events better was left open.

**Table 13.** GEO-PUB/2: known-class recognition on the new in-distribution test (474 known observations) for A320 (ten epochs) and L320 (40 epochs). Accuracy: seed mean with 95 % group-bootstrap interval; macro-F1 and ECE: seed mean with seed range; recall: seed mean. Simulated data.

@@H2@@

**Table 14.** GEO-PUB/2: open-set results for the pooled unknown mixture (unknown positive; 474 known and 480 unknown observations). AUROC, known acceptance and unknown rejection at the frozen threshold: seed mean with 95 % group-bootstrap interval; OSCR: seed mean with seed range. Simulated data.

@@H3@@

**Table 15.** GEO-PUB/2: pre-declared paired contrast L320 − A320 (difference of seed means with 95 % interval from the same group resamples). Simulated data.

@@H4@@

*The earlier result replicates.* The three A320 refits are bit-identical to the GEO-PUB/1 checkpoints. On the new test set they give accuracy 0.795 (0.793 in GEO-PUB/1), MSP AUROC 0.736 (0.730) and rejection rates between 2 % and 15 % (Tables 13 and 14).

*Longer training gives a clearly better classifier.* Accuracy rises to 0.890, a paired gain of +0.095 (Table 15). Clean recall rises from 0.733 to 0.964 and CW recall from 0.531 to 0.639, so the stated hypothesis holds. The remaining errors are mostly CW observations labelled clean, and these are weak tones: CW recall is 1.000 for C/I of 5–15 dB, 0.675 for 15–25 dB and 0.260 for 25–35 dB (Appendix Table A25).

*Rejection improves little.* The ranking improves for four of the five scores (pooled AUROC +0.031 for MSP, +0.046 for Energy, +0.134 for k-NN and +0.044 for ViM), and known acceptance is at the 0.95 target for four scores (0.950–0.954; Mahalanobis 0.936). At the frozen thresholds the best score still rejects only 16.9 % of the unknown observations (k-NN), and MSP 13.0 % against 9.7 % with ten epochs (Figure 5). The paired change in rejection excludes zero only for MSP (+0.033). MSP remains the best-ranking score; every other score is below it with an interval that excludes zero (Appendix Table A19). No unknown family is rejected in more than 22 % of cases (Appendix Table A21).

![](../docs/figures/geo_pub_2/geo_pub2_training_length.png){width=100%}

**Figure 5.** GEO-PUB/2 on a new in-distribution test set (simulated; 474 known and 480 unknown observations): the ten-epoch recipe of GEO-PUB/1 and the 40-epoch recipe. Left: recall per known class (mean of three fits). Centre: pooled AUROC; dashed line: random ranking. Right: fraction of unknown observations rejected at the frozen threshold. Markers are seed means with 95 % scenario-group bootstrap intervals.

*The better classifier calls weak unseen events clean.* L320 assigns 61–78 % of the unknown observations of each family to the clean class before rejection (Appendix Table A22), and MSP still cannot separate unknown from clean observations (AUROC 0.490; Appendix Table A20). False alarms on clean observations fall from 31 % to 9 %, and with them the share of unknown observations that raise any alarm, from 48 % to 41 % (Appendix Table A24). Longer training removed false alarms; it did not make weak unseen events visible to the scores. k-NN gains most: against clean observations alone its AUROC is 0.654, and for strong events (C/I of 5–15 dB) it reaches 0.802 and rejects 33 % (Appendix Table A23).

Under-fitting thus explains a large part of the weak recognition in GEO-PUB/1 and little of the weak rejection. For these scores and this classifier the answer to the open question is negative. The sensitivity to the plan mask also remains and is sharper for the better-fitted model: a mask shift of 0.5 MHz lowers its accuracy from 0.890 to about 0.40, while MSP and Energy keep accepting more than 94 % of the known observations (Appendix Table A26).

## 10. Results on measured GNSS laboratory spectrograms

This section uses measured laboratory data from another service and band. It contains no GEO evidence.

**Data.** The Fraunhofer FIOT release [@brieger2026spectrum] provides rendered RGB spectrogram images of GNSS interference recorded in a laboratory, with nine labels (no interference and eight interference types) and a publisher split of 878 training and 243 test parent recordings. We use one crop per parent recording, area-averaged to 3 × 128 × 64. The release gives neither complex samples nor acquisition-session identifiers, and there is no carrier plan. The image palette may carry rendering or acquisition settings.

**Earlier result (FIOT-CNN/1, 24 November 2026).** With Chirp held out and three training seeds, each fit classified 208 of 227 known test recordings correctly, the Energy score reached a mean AUROC of 0.891 for the 16 test Chirps, and Mahalanobis rejected none of them. Sixteen recordings and three seeds cannot carry a general statement, and the rerun in another software environment (Appendix Table A17) gave 208, 195 and 203 correct recordings and a mean Energy AUROC of 0.795.

**Protocol FIOT-CNN/2.** We therefore fixed a second protocol before execution. The classifier recipe is unchanged (the same network family with three input channels, width 8, ten epochs). The five scores and the calibration rule are those of Section 7, with the settings fixed for the simulation. Each of the eight interference classes is held out in turn (Appendix Table A13): its training recordings are removed from fitting, selection and calibration, and its test recordings form the unknown population against all other test recordings. Chirp is run with ten training seeds, the other classes with three (31 fits). All weights, score statistics and thresholds were written to a freeze record before the first test image was read. The publisher test split had already been scored once by FIOT-CNN/1; no element of FIOT-CNN/2 was chosen from those outcomes. Intervals resample test recordings at fixed fits and cannot account for dependence between recordings of one session.

**Table 16.** FIOT-CNN/2: AUROC by held-out class (held-out class positive). Seed mean with 95 % record-bootstrap interval of that mean; ten seeds for Chirp, three for the other classes. The known test population is the remaining 204–241 test recordings. Measured GNSS laboratory data.

@@F2@@

**Which score works depends on which class is unknown** (Table 16, Figure 6). The logit-based scores rank Chirp, Noise and frequency-hopper recordings well (AUROC 0.85–0.91) and CW and Tone recordings near random ranking (0.45–0.61). Mahalanobis does the opposite: it reaches 0.96 for CW and Tone and 0.62–0.75 for Chirp, Noise and frequency hopper. k-NN and ViM are also high for CW and Tone (0.89–0.95), and k-NN ranks Chirp and Noise as well as the logit-based scores do. Pulsed interference is not separated by any score (0.53–0.61). Averaged over the eight classes with equal weight, k-NN has the highest AUROC (0.854) and MSP and Energy the lowest (0.752 and 0.705; Table 18). This average is descriptive: the classes have between 2 and 39 test recordings.

![](../docs/figures/geo_pub_1/fiot_cnn2_leave_one_class_out.png){width=100%}

**Figure 6.** FIOT-CNN/2 on measured GNSS laboratory spectrograms. Left: AUROC for each held-out class (number of held-out test recordings in brackets); bars are 95 % record-bootstrap intervals of the seed mean; dashed line: random ranking. Right: fraction of held-out recordings rejected at the frozen threshold; bars span the range over training seeds.

**A single held-out class can mislead.** FIOT-CNN/1 suggested that Mahalanobis is useless on these data. It is the weakest score for Chirp and the strongest for CW and Tone.

**Operating points are unstable across training seeds.** With Chirp held out, the number of rejected Chirps (of 16) ranges from 0 to 9 for MSP and from 0 to 13 for Energy over ten seeds, at a mean known acceptance of 0.91–0.93 (Table 17). A mean over three seeds of such counts is not a stable estimate, and one more or one fewer rejected recording changes a fit's rate by 6.25 percentage points.

**Table 17.** FIOT-CNN/2 with Chirp held out: ten training seeds on the same 227 known and 16 Chirp test recordings. Measured GNSS laboratory data.

@@F4@@

**Table 18.** FIOT-CNN/2: equal-weight average over the eight held-out classes (descriptive; class sizes between 2 and 39 test recordings). Measured GNSS laboratory data.

@@F5@@

Known acceptance on the publisher test split is 0.91–0.94 on average, below the 0.95 target set on 145–171 calibration recordings, depending on the held-out class (Table 18). Rejection rates by class are in Appendix Table A14.

## 11. Discussion

**What the simulation shows.** Under a protocol in which nothing is tuned on unknown data, post-hoc scores on a compact classifier did not provide usable rejection of unseen interference families in simulated GEO transponder spectra. The result held on fresh scenes, with eight times more training scenes, with three input views and with five scores. The diagnostics give a specific reason. Weak uplink events leave small traces in the downlink spectrum, the ten-epoch classifier separates clean operation from a weak tone only slightly better than chance, and unseen events are scored like these uncertain known observations. The logit scores then measure how certain the classifier is about its own classes, which is high for two classes with gross signatures and low for the two that matter for early warning. The follow-up on a further fresh test set qualifies this. Training four times longer raised accuracy from 0.795 to 0.890 and removed most false alarms on clean observations, yet the best score still rejected only 17 % of the unseen events, because the more accurate classifier labels weak unseen events as clean with confidence. In this setting the limit lies mainly in what the outputs of a closed-set classifier encode about weak events, and only partly in how well that classifier is fitted.

**What the plan contributes.** In this simulation the operator plan is what makes an unauthorized carrier recognizable, which is expected, since "unauthorized" is defined relative to the plan. The less obvious finding is the cost: a plan mask misregistered by little more than one frequency bin turns most clean observations into reported interference, and the logit-based scores give no warning. A system that conditions on plan information needs the accuracy of that information to be monitored as carefully as the spectrum. These statements rest on simulation only.

**What transfers between conditions and what does not.** Thresholds of logit-based scores kept their known-acceptance rate under the simulated payload changes. The thresholds of ViM and Mahalanobis did not survive a change of transponder bandwidth, while the k-NN threshold did (known acceptance 0.938). A deployment that calibrates once and then changes configuration would need recalibration for ViM and Mahalanobis.

**What the two domains have in common.** The ranking of the scores does not carry over. Mahalanobis is below random ranking in the simulation and the best score for two held-out classes in the laboratory data; k-NN has the best average in the laboratory data and is behind MSP in the simulation. Within the laboratory data alone, the best score changes with the held-out class. The two data sets differ in service, band, signal representation, class definitions and size, so these differences cannot be attributed to any single factor and we make no transfer claim in either direction. The common observation is methodological: a conclusion about "the best unknown score" drawn from one data set, one held-out class or three training seeds was not stable in our experiments. This agrees with reports of strong data-set dependence in GNSS interference classification [@heublein2024evaluation] and with the benchmark literature on post-hoc scores [@yang2022openood].

**Practical reading.** For the simulated GEO setting studied here, post-hoc scoring of a small closed-set classifier is not a substitute for a detector designed for weak events. Methods that use more of the signal (for example residuals after cancelling the planned carriers [@politis2017weak]) or that are trained with an explicit unknown model address a different part of the problem and were not evaluated here.

## 12. Limitations

* **No measured GEO data.** Every GEO statement is about a simulation that has not been validated against measured transponder downlinks (Table 2 lists what it omits). Operational thresholds cannot be derived from it.
* **Synthetic unknown families.** Four waveforms do not span operational interference. They share the uplink injection point and the C/I range of the known events.
* **One compact classifier.** A single architecture and recipe were pre-declared. The follow-up changed only the training length, chosen among three candidates on 40 selection groups; longer schedules, other architectures and wider searches were not explored. Dedicated open-set training methods were out of scope.
* **Scope of the intervals.** Intervals resample test scenario groups (simulation) or test recordings (laboratory data) at fixed fitted models and thresholds. They exclude training-set and calibration-set sampling, and three training seeds describe optimization variability only coarsely. Contrasts are descriptive and unadjusted for multiplicity.
* **One factor at a time.** Payload shifts change one factor each and plan errors are pure frequency shifts; combinations, missing carriers and stale plans were not tested here.
* **Laboratory data.** FIOT images are rendered spectrograms without session identifiers; test classes are small (Tone: two recordings); the test split has been scored by two protocols; the palette may leak acquisition settings.
* **Post hoc analyses.** The breakdowns in Appendix Tables A15 and A16 were made after the test results were seen and are labelled as such. The recipe evaluated in GEO-PUB/2 follows from them; that protocol discloses what was known when it was written.
* **Numerical reproducibility.** Results are not bit-identical across software environments (Section 9.7).

## 13. Reproducibility, data and code availability

**Code and protocols.** The simulator, training code, protocol texts, configurations and analysis scripts are in the project repository. The GEO-PUB/1 protocol (`research/geo_pub/PROTOCOL.md`, `configs/geo_pub.json`) and the FIOT-CNN/2 protocol (`research/public_data/FIOT_CNN2_PROTOCOL.md`) were committed before execution, and the GEO-PUB/2 protocol (`research/geo_pub/PROTOCOL2.md`, `configs/geo_pub2.json`) before its test data were generated. The stages are:

```text
python -m research.geo_pub.run generate --out <dir outside the repository>
python -m research.geo_pub.run fit      --out <dir>
python -m research.geo_pub.run freeze   --out <dir>
python -m research.geo_pub.run test     --out <dir>
python -m research.geo_pub.analyze --run <dir> --out docs/results/geo_pub_1
python -m research.geo_pub.audit --results docs/results/geo_pub_1 --paper paper/geo_cnn_paper.md
```

The freeze record binds the configuration, the protocol text, the execution code, 73 simulator and training source files, the data manifest and every checkpoint, score statistic and threshold by SHA-256; the test stage refuses to run if any of them differs. GEO-PUB/2 runs the same stages with `--config configs/geo_pub2.json`, its analysis module is `research.geo_pub.analyze2`, its audit takes the same `--config` option, and its protocol text is bound through the recorded code revision. For both protocols the repository contains the freeze record, the per-observation score tables of all fits (18 and 6), the summary with all intervals, and the generated tables. An audit script recomputes every ranking metric and count of the simulation from the score tables with a second implementation, reproduces the bootstrap intervals of the pooled AUROC of each primary arm, checks that scenario groups of all roles are disjoint and verifies that every generated table row appears verbatim in this paper (all tables except Tables 1, 2 and 5, which are descriptive). Rows of the laboratory-data and rerun tables are copied from the committed aggregate records and are not recomputed by this audit. Simulated observations (4,851 in GEO-PUB/1 and 954 new test observations in GEO-PUB/2) and checkpoints are regenerated by the commands above and are not stored in the repository.

**Environment.** GEO-PUB/1 and FIOT-CNN/2 ran on four CPU cores with Python 3.13.18, NumPy 2.5.5 and PyTorch 2.15.0 (PyPI build, CPU execution). On this machine, with parallel processes, data generation and the 18 fits of GEO-PUB/1 each took well under one hour of wall-clock time, and FIOT-CNN/2 took 14 minutes. As Section 9.7 shows, another environment gives numerically different fits.

**Third-party data and licence.** The FIOT images are third-party data. The licence statements of the source are inconsistent: the structured licence field of the Zenodo record names CC BY-SA 4.0, while the record description and the README of the data repository name CC BY-NC-SA 4.0, for the same single version. We have not obtained a clarification. Until the rights holders clarify the terms, we treat the data under the more restrictive reading: no image, per-recording score table or trained weight derived from FIOT is redistributed, and only aggregate statistics are reported. Readers must obtain the data from the publisher and check the terms themselves. Details are in `paper/DATASET_LICENSE_REVIEW.md`.

**Evidence records.** The runs are described in the repository under `docs/results/`:

* `GEO_PUB_1_2026-12-08.md` and `GEO_PUB_2_2026-12-08.md` (simulation);
* `FIOT_CNN2_2026-12-08.md` (laboratory data);
* `CPU_DELIVERY_2026-11-04.md` and `FIOT_CNN_2026-11-24.md` (earlier campaigns, unchanged).

## 14. Conclusion

We evaluated a compact spectrogram classifier and five post-hoc unknown scores under a known-only, frozen calibration protocol, on simulated GEO transponder observations and, separately, on measured GNSS laboratory spectrograms. In the simulation the classifier recognized gross conditions (an unauthorized carrier, an overdriven amplifier) reliably and weak tones poorly, and on the in-distribution test no score rejected more than 16 % of the pooled unseen interference at the calibrated threshold. More training scenes improved recognition clearly and rejection slightly. The carrier plan was necessary to recognize an unauthorized carrier and became a source of false reports when misregistered by 0.25 MHz (1.3 frequency bins, the smallest shift tested). The thresholds of two of the three feature-based scores (ViM and Mahalanobis) did not survive a change of transponder bandwidth. In the laboratory data, which score separated an unseen class depended on the class, and operating points varied strongly between training seeds. A pre-declared follow-up with four times longer training raised accuracy from 0.795 to 0.890 on a further fresh test set and left rejection at 17 % or less. The evidence supports a reproducible baseline and a set of documented limits. It does not support a claim of operational GEO performance, of a new method or of transfer between the two domains. Measured GEO transponder data are the missing element.

## Statements

**Authors and affiliations.** Not yet provided. Names, affiliations, corresponding author, ORCID identifiers and contribution roles must be supplied by the responsible researchers (`paper/AUTHOR_METADATA_REQUIRED.md`). They are not inferred from repository history.

**Funding and competing interests.** To be declared by the authors.

**Use of AI tools.** An AI coding assistant was used under the researchers' direction to implement analysis code, run the pre-declared experiments and draft text. The authors must review and take responsibility for all content, and adapt this statement to the venue's policy.

**Data and code availability.** See Section 13.

## References

::: {#refs}
:::

## Appendix A. Additional tables

All tables in this appendix are generated from the committed summaries. Simulated data unless marked as measured GNSS laboratory data.

**Table A1.** Confusion counts of the primary arm on the in-distribution test, summed over the three training seeds (rows: true class; 3 × 474 known observation-fits).

@@G4@@

**Table A2.** AUROC by unknown family, primary arm, in-distribution test (120 unknown observations per family against 474 known; seed mean with 95 % group-bootstrap interval).

@@G6@@

**Table A3.** Unknown rejection at the frozen threshold by family, primary arm, in-distribution test (of 120 observations per family; seed mean with 95 % group-bootstrap interval).

@@G7@@

**Table A4.** Pooled AUROC by arm, in-distribution test (seed mean with 95 % group-bootstrap interval).

@@G9@@

**Table A5.** Pooled unknown rejection at the frozen threshold by arm, in-distribution test (of 480 unknown observations; seed mean with 95 % group-bootstrap interval).

@@G10@@

**Table A6.** Primary arm under payload shift: recall per known class (seed mean), pooled AUROC and pooled unknown rejection at the frozen threshold (seed means with 95 % group-bootstrap intervals; 240 unknown observations per shifted condition).

@@G12b@@

@@G13a@@

@@G13b@@

**Table A7.** Plan-mask misregistration at inference, arm M320 (plan-free level + mask), in-distribution test (seed means).

@@G14b@@

**Table A8.** Class assigned to unknown observations before rejection, primary arm, summed over three seeds (share of each family).

@@G15@@

**Table A9.** AUROC of the pooled unknown mixture against each single known class, primary arm (seed mean; descriptive).

@@G16@@

**Table A10.** AUROC and unknown rejection by carrier-to-interference ratio of the unknown event, primary arm (seed mean; descriptive; a lower ratio is a stronger event).

@@G17@@

**Table A11.** Any-alarm rate, primary arm (seed mean; descriptive). An observation raises an alarm when it is rejected or assigned a non-clean class.

@@G18@@

**Table A12.** Sensitivity of the two added scores to their setting (pooled AUROC, primary arm, seed mean). Computed after the fact; the fixed settings were not changed.

@@G19@@

**Table A13.** FIOT-CNN/2 populations for each held-out class (measured GNSS laboratory data).

@@F1@@

**Table A14.** FIOT-CNN/2: fraction of held-out recordings rejected at the frozen threshold (seed mean with seed range; measured GNSS laboratory data).

@@F3@@

**Table A15.** Post hoc breakdowns, not pre-declared (simulated, in-distribution test): recall of the CW class by carrier-to-interference ratio; recall per class and class assigned to clean observations when the plan mask is shifted (primary arm and, for recall, arm M320).

@@P1@@

@@P2a@@

@@P2b@@

@@P3@@

**Table A16.** Post hoc development diagnostic on the calibration half of the validation groups (no test observation read): the frozen primary fits and two variants of the recipe.

@@D1@@

**Table A17.** Archived FIOT-CNN/1 run and its rerun in a different software environment (seed means over three seeds; 227 known and 16 Chirp test recordings; measured GNSS laboratory data).

@@R2@@

**Table A18.** GEO-PUB/2 test population (counts are observations; seeds disjoint from all earlier runs recorded in the repository).

@@H1@@

**Table A19.** GEO-PUB/2: paired difference in pooled AUROC, score minus MSP, for A320 (ten epochs) and L320 (40 epochs) (seed mean with 95 % interval from the same group resamples).

@@H5@@

**Table A20.** GEO-PUB/2: AUROC of the pooled unknown mixture against each single known class (seed mean; descriptive). First block: A320 (ten epochs); second block: L320 (40 epochs).

@@H6-A320@@

@@H6-L320@@

**Table A21.** GEO-PUB/2, arm L320: AUROC (first block) and unknown rejection at the frozen threshold (second block) by unknown family (120 observations per family; seed mean with 95 % group-bootstrap interval).

@@H7@@

@@H8@@

**Table A22.** GEO-PUB/2, arm L320: class assigned to unknown observations before rejection, summed over three seeds (share of each family).

@@H9@@

**Table A23.** GEO-PUB/2, arm L320: AUROC and unknown rejection by carrier-to-interference ratio of the unknown event (seed mean; descriptive).

@@H10@@

**Table A24.** GEO-PUB/2: any-alarm rate with the MSP threshold (seed mean; descriptive). An observation raises an alarm when it is rejected or assigned a non-clean class.

@@H11@@

**Table A25.** GEO-PUB/2: recall of the CW class by carrier-to-interference ratio for A320 (ten epochs) and L320 (40 epochs) (seed mean; descriptive, not pre-declared).

@@H13@@

**Table A26.** GEO-PUB/2, arm L320: plan-mask misregistration at inference (seed means; observations, model and thresholds unchanged).

@@H12@@
