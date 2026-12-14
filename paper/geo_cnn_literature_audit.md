# Literature, novelty and source audit for the comparative-methods paper (8 December 2026)

This audit supports `geo_cnn_paper.md` (and its condensed, IEEE and review
versions). The earlier audit for manuscript V1 (26 October 2026) is
`literature_audit.md`; it is hash-bound to that manuscript's evidence record
(`geo_b2_evidence.json`) and is kept unchanged.

## 1. Scope and honesty limits

This is a **bounded, structured search, not a systematic review**, and it cannot
establish priority. Bibliographic data (title, authors, venue, year, DOI or
arXiv identifier) of every entry below were checked against Crossref, arXiv or
Zenodo records. *Content* was verified to very different depths, marked per row:
full text (`FT`), abstract (`AB`), search-engine extract (`SE`), described in
another paper (`2nd`) or metadata only (`MD`). IEEE Xplore, ION, PMLR, NeurIPS
and ETSI pages and the University of Luxembourg repository were **not
reachable** from the audit environment, so the Luxembourg satellite papers and
the ION GNSS+ papers were not read in full. Rows marked `SE`, `2nd` or `MD`
support a citation of existence and topic only; the manuscript makes no
detailed claim about them. Performance numbers of other papers appear here only
where they were read in the cited source, and are never placed next to this
project's numbers as a comparison: populations, representations, splits and
label sets differ. BibTeX for all entries is in `geo_cnn_references.bib`.

**Legend**
- Verification: `CR` = Crossref record read; `AX` = arXiv record read; `ZN` = Zenodo record read; `WS` = web search only.
- Content basis: `FT` = full text read (arXiv copy); `AB` = abstract read; `SE` = search-engine extract of an author or publisher copy; `2nd` = described in another paper I read in full; `MD` = metadata only. Anything marked `SE`, `2nd` or `MD` should be re-read before detailed claims are made.

---

## 2. Literature comparison matrix

### 2.1. Satellite interference detection and recognition

| Reference | Year | Venue | DOI / arXiv (verified?) | Domain | Data type | Architecture / method | Known classes | Open-set evaluation | Main contribution | Limitation relevant to us |
|---|---|---|---|---|---|---|---|---|---|---|
| Politis et al., Weak interference detection with signal cancellation | 2017 | IEEE ICASSP, pp. 6289–6293 | 10.1109/ICASSP.2017.7953366 (yes, CR) | On-board satcom interference detection | Not determined (`SE`) | Energy detector after decoding and cancelling the desired signal; studies imperfect cancellation; not ML | None (binary) | No | Statistical weak-interference detection needing a partially regenerative payload | No learning, no interference typing; assumes on-board demodulation, not operator downlink monitoring |
| Gunn et al., Anomaly detection in satcom systems using LSTM | 2018 | MilCIS, pp. 1–6 | 10.1109/MilCIS.2018.8574109 (yes, CR) | Satcom carrier monitoring | Not determined (`SE`) | LSTM prediction error as outlier score, compared with threshold, moving-average and static predictors | None | No (unsupervised anomaly score) | Unlabelled spectral anomaly detection; a search extract mentions a per-carrier template baseline | Single-carrier anomaly flagging; no classes, no calibrated rejection |
| Henarejos et al., DL for experimental hybrid terrestrial and satellite interference management | 2019 | IEEE SPAWC, pp. 1–5 | 10.1109/SPAWC.2019.8815532 (yes, CR); arXiv 1906.03012 (yes, AX) | Terrestrial-into-satellite interference | Hybrid: separately captured real DVB-S2 (Ku-band) and LTE/UMTS/GSM, 50 MHz, summed with a scale factor to set SIR (`FT`) | (1) Autoencoder trained on interference-free signal, statistics of the reconstruction-error vector; (2) LSTM (128 hidden units) + softmax on four features of 512-sample vectors (time- and spectrum-domain magnitude and phase) | 3 (LTE, UMTS, GSM) | No | Detection plus classification on captured signals. Overall accuracy 96.3% at SIR 0 dB and 60.7% at 20 dB (confusion matrices, Fig. 6 of the arXiv PDF) | Interference is superimposed in software, no transponder chain, closed set, single carrier |
| Pellaco et al., Spectrum prediction and interference detection for satcom | 2019 | 37th ICSSC (IET) | 10.1049/cp.2019.1269 (yes, CR); book-chapter reprint 10.1049/pbte095e_ch63 (yes, CR); arXiv 1912.04716 (yes, AX) | Ground-station spectrum monitoring | Hybrid: real 1024-bin spectra from 14 satellite passes (Swedish Space Corporation; pass-based, so not a GEO transponder), with crafted interference added to test spectra (`FT`) | LSTM next-spectrum predictor trained on anomaly-free data; threshold on prediction error; secondary classifier for 4 spectrum-shape classes | 4 spectrum-shape classes (8PSK/16QAM × modulated/noise), not interference types | No | Time–frequency localisation of short and long interference, compared with a least-squares baseline | Synthetic interference, no interference typing, no rejection calibration protocol |
| Ujan et al., Hierarchical classification for RFI recognition in satcom | 2020 | Applied Sciences 10(13):4608 | 10.3390/app10134608 (yes, CR) | Satcom RFI recognition | Abstract does not settle measured vs simulated: a DBS video stream with CWI, multiple-CWI or chirp interference (`AB`) | Hierarchical MLP with feature selection | 4 modulations (QPSK, 8/16/32APSK) × 3 RFI types | No ("unknown signals" in the abstract means unseen SNRs) | Joint modulation and RFI-type recognition | Hand-crafted features, closed set |
| Vázquez et al., ML for satellite communications operations | 2021 | IEEE Commun. Mag. 59(2):22–27 | 10.1109/MCOM.001.2000367 (yes, CR) | Satellite operations centre | Real operational data, per abstract extract (`SE`) | Three use cases; interference detection by a CNN autoencoder trained on interference-free data (secondary summary, not confirmed) | n/a | No | Operator-side ML use cases | Magazine overview; method details not read |
| Daoud et al., CNN-based on-board interference detection: dataset impact | 2023 | IEEE ICASSPW, pp. 1–5 | 10.1109/ICASSPW59220.2023.10193395 (yes, CR) | On-board GSO, GSO/NGSO uplink sharing | Appears synthetic; generation procedure not read (`SE`). Public "Satellite On-board Interference" dataset: 12,000 train / 3,000 validation points, four FFT representations | CNN on frequency-domain A/D samples | 6 (no interference; interference in subband 1–5) | No | Effect of input representation and feature dimension on an on-board CNN | Subband localisation only, closed set; payload modelling not confirmed |
| Saifaldawla et al., NGSO-to-GSO interference detection based on autoencoder | 2023 | IEEE PIMRC, pp. 1–7 | 10.1109/PIMRC56721.2023.10293839 (yes, CR) | NGSO→GSO downlink at GSO ground station | Simulated (emulated commercial NGSO orbit) (`SE`) | Autoencoder; compares time- and frequency-domain inputs | None (one-class) | Anomaly detection only | First of the Luxembourg autoencoder series; single NGSO system and single ModCod (per later-paper extract) | Binary, simulated, no interference typing |
| Saifaldawla et al., Convolutional autoencoders for NGSO interference detection | 2024 | IEEE ICC Workshops, pp. 1334–1339 | 10.1109/ICCWorkshops59551.2024.10615457 (yes, CR) | Same | Simulated (`SE`) | 1-D convolutional autoencoder on amplitudes, trained on interference-free GSO signals only | None | Anomaly detection only | Convolutional variant | Same |
| Saifaldawla et al., GenAI-based models for NGSO interference detection | 2024 | IEEE TMLCN 2:904–924 | 10.1109/TMLCN.2024.3418933 (yes, CR) | Same | Simulated. Described in two later papers I read as a 48-hour MATLAB Ku-band simulation with 17,281 snapshots (`SE` + `2nd`) | VAE and transformer-based interference detector (TrID); error against generated interference-free signal | None | Anomaly detection only | Abstract extract reports time-domain beats frequency-domain. A thesis-record extract reports up to 31.23% accuracy gain (not read in the paper) | Binary, simulated; no known-class classifier, no payload nonlinearity confirmed |
| Yang et al., DualAttWaveNet | 2025 | arXiv preprint | arXiv 2504.17187 (yes, AX) | NGSO–GSO | Simulated: the public dataset above; train and validation interference-free only (`FT`) | Bidirectional attention fusion of time and frequency inputs, wavelet-regularised reconstruction | None | Anomaly detection. Threshold = mean + 1 std of reconstruction loss on the interference-free validation set | Cross-domain fusion; quotes TrID at AUC 0.8318, F1 0.8321 | Preprint; binary; internal inconsistency in its stated AUC gain |
| Yang et al., Agon | 2026 | arXiv preprint | arXiv 2606.14147 (yes, AX) | NGSO–GSO and NGSO–NGSO | Simulated (public dataset plus own TLE/SGP4 NGSO–NGSO simulation); simulated waveforms replayed through an indoor RF testbed, which the authors say adds phase noise and non-linear amplifier distortion (`FT`) | Masked-autoencoder pre-training of a dual-attention transformer, then a direct binary classifier with a modulation-classification auxiliary task | Binary detection (+ modulation labels) | No | Replaces reconstruction thresholds with a classifier; AUC 0.9327 on the public dataset | Preprint; the nonlinearity is test-bench hardware, not a transponder model |
| Eappen et al., Neuromorphic models for on-board interference detection | 2025 | IEEE TAES 61(6):17682–17702 | 10.1109/TAES.2025.3608092 (yes, CR) | On-board detection and classification | Reduced-size DFT dataset, public (`SE`) | Spiking/neuromorphic models | Not read | Not read | Energy-efficient on-board inference | Content not read |

### 2.2. GNSS interference classification

| Reference | Year | Venue | DOI / arXiv (verified?) | Domain | Data type | Architecture / method | Known classes | Open-set evaluation | Main contribution | Limitation relevant to us |
|---|---|---|---|---|---|---|---|---|---|---|
| Ferre et al., Jammer classification in GNSS bands via ML | 2019 | Sensors 19(22):4841 | 10.3390/s19224841 (yes, CR); dataset 10.5281/zenodo.3783969 (yes, ZN) | GNSS jammer classification | Simulated: binary spectrogram images from a MATLAB generator (`AB` + `ZN`) | SVM and CNN on black-and-white time–frequency images | 6 (5 jammer types + none) | No | Image-based formulation; 94.90% SVM, 91.36% CNN (abstract) | Simulated, closed set |
| Swinney & Woods, GNSS jamming classification via CNN and transfer learning | 2021 | IEEE CyberSA, pp. 1–9 | 10.1109/CyberSA52016.2021.9478250 (yes, CR); dataset 10.5281/zenodo.4629685 (yes, ZN) | GNSS jamming | Simulated, generated with Ferre's MATLAB generator (`ZN`) | PSD, spectrogram, raw-constellation and histogram images; VGG16 features with SVM, logistic regression, random forest (`2nd`) | 6 (DME, narrowband, AM, chirp, FM, none) | No | Concatenated signal representations with transfer learning | Paper text not read; simulated; closed set |
| Mehr & Dovis, Detection and classification of GNSS jammers using CNNs | 2022 | ICL-GNSS, pp. 1–6 | 10.1109/ICL-GNSS54081.2022.9797030 (yes, CR) | GNSS chirp jammers | Not read | CNN on Wigner–Ville and Fourier representations (`2nd`) | Chirp classes (not read) | No | Time–frequency CNN for chirps | Content `2nd` only |
| Brieger et al., Multimodal learning for reliable interference classification | 2022 | ION GNSS+, pp. 3210–3234 | 10.33012/2022.18586 (yes, CR) | GNSS interference, Fraunhofer IIS | Measured laboratory, controlled indoor small-scale environment (`2nd` + `ZN`) | ResNet18 (spectrogram images) + TS-Transformer (raw IQ), joint loss, late fusion (`SE` + `2nd`) | The published FIOT dataset has 9 classes (none + 8). The class set used in the paper was not read | No evidence found; full text not read | Multimodal fusion on measured lab data; origin of the FIOT/LC data | ION full text not accessible, so no numbers taken |
| Brieger et al., Spectrum & LC Laboratory Dataset (FIOT) | 2026 record | Zenodo data paper, CC-BY-SA-4.0 | 10.5281/zenodo.21333335 (yes, ZN) | Dataset | Measured laboratory: 20 ms IQ snapshots at 62.5 MHz, 50 MHz bandwidth, 8 bit, E1/E6 | n/a | 9. Counts before cropping: 404 none, 174 noise, 65 chirp, 68 frequency hopper, 70 modulated, 72 multitone, 173 pulsed, 96 CW, 7 tone; six crops each | n/a | Public train/test split files | Record dated 2026-07-13 but description says "latest update 2024-10-30". "Tone" has only 7 recordings (42 with crops). Crops of one recording must stay in one role |
| Raichur et al., ML-assisted GNSS interference monitoring through crowdsourcing | 2022 | ION GNSS+, pp. 1151–1175 | 10.33012/2022.18492 (yes, CR) | Crowdsourced monitoring | Not read | Smartphone-based features to localise interference (`2nd`) | Not read | Not read | Crowdsourced monitoring | Full text not accessible |
| Jdidi et al., Unsupervised disentanglement for post-identification of GNSS interference in the wild | 2022 | ION GNSS+, pp. 1176–1208 | 10.33012/2022.18493 (yes, CR) | Field GNSS interference | Not read | Unsupervised adaptation; uncertain classifications need human intervention (`2nd`) | Not read | Partially related; not read | Unsupervised post-identification | Full text not accessible |
| van der Merwe et al., Low-cost COTS GNSS interference monitoring | 2023 | Sensors 23(7):3452 | 10.3390/s23073452 (yes, CR) | Monitoring receiver | Measured, controlled interference scenarios (`AB`) | ML on pre-processed raw samples and GNSS measurements | Not in abstract | No | Low-cost hardware for dense deployment | System paper |
| Wu et al., Jammer classification with federated learning | 2023 | IEEE/ION PLANS, pp. 228–234 | 10.1109/PLANS53410.2023.10140124 (yes, CR); arXiv 2306.02587 (yes, AX) | GNSS jammers | Simulated spectrogram images (`AB`) | FedAvg CNN | 6 jammer types | No | Privacy-preserving training comparable to centralised | Simulated, closed set. Not a Fraunhofer paper |
| Ott et al., Few-shot learning with uncertainty-based quadruplet selection | 2024 | ICL-GNSS, pp. 1–7 | 10.1109/ICL-GNSS60721.2024.10578525 (yes, CR); arXiv 2402.09466 (yes, AX) | GNSS, Fraunhofer | Measured real-world motorway snapshots (`FT`) | Prototypical network on ImageNet-pretrained ResNet18; quadruplet loss with pairs chosen by aleatoric and epistemic uncertainty | 11 (3 no-interference intensity levels + 8 interference) | No rejection; adapts to new classes with a few labels | 97.66% accuracy (abstract) | Novel classes are learned with labels, not rejected as unknown |
| Ivanov et al., Deep temporal semi-supervised one-class classification for GNSS RFI | 2024 | J. Navigation 77(1):59–81 | 10.1017/S0373463324000134 (yes, CR) | Airborne GNSS RFI | Measured aircraft GPS/AHRS data with real jamming (`AB`) | Deep one-class classification | One class (nominal) | One-class anomaly detection | 83.5% accuracy (abstract) | Not spectrogram-based; no interference typing |
| Heublein et al., Evaluation of (un-)supervised ML methods with real-world data discrepancies | 2024 | ION GNSS+, pp. 1260–1293 | 10.33012/2024.19887 (yes, CR); arXiv 2503.23775 (yes, AX) | GNSS, Fraunhofer + DLR | Measured: two highways, controlled indoor small and large scale, Seetal Alps (`FT`) | 20 supervised models on snapshots (ResNet18 reference); PyOD outlier-detection benchmark on low-cost sensor time series; 24 domain-adaptation methods; pseudo-labelling | Dataset-dependent | **Yes, partially.** Unsupervised outlier detection treats interference as the outlier (binary), on low-cost time-series data rather than spectrograms. Methods include Mahalanobis-distance and k-NN-distance scores, isolation forest, LOF, autoencoder, VAE | Shows large cross-dataset shift; outlier detectors reach up to 100% on highway 1 but 50–70% on Seetal Alps | No unknown-class rejection inside a multi-class classifier; no MSP/Energy/ViM. Paper says "29 outlier methods" in contributions and "20" in conclusion |
| Heublein et al., Generalization through pseudo-labeling | 2024 | DGON POSNAV (no DOI) | arXiv 2410.14686 (yes, AX; venue from arXiv journal-ref only) | GNSS, Fraunhofer | Measured indoor → highway (`FT`) | ResNet18, semi-supervised with MC-dropout and deep-ensemble voting | Dataset-dependent | No | Under 5% labels needed for adaptation | Uncertainty used for label selection, not rejection |
| Gaikwad et al., Federated learning with MMD-based early stopping | 2025 | IEEE NOMS, pp. 1–10 | 10.1109/NOMS57970.2025.11073735 (yes, CR); arXiv 2410.15681 (yes, AX) | GNSS, Fraunhofer | Measured: highway and controlled indoor sets, including the Brieger small-scale set (`FT`) | FedAvgM with few-shot prototypical ResNet18; MMD between local and global embeddings | Subsets, adapting to 3 new classes | No. "Out-of-distribution classes" means new labelled classes | Adaptation to novel classes and multipath | Not detection of unlabelled unknowns |
| Raichur et al., Bayesian learning-driven prototypical contrastive loss | 2025 | TMLR (no DOI) | arXiv 2405.11067 (yes, AX; venue from arXiv journal-ref) | Class-incremental learning | CIFAR-10/100, ImageNet100 and a measured GNSS image dataset (`AB`) | Prototypical network with Bayesian-weighted contrastive loss | Incremental | No | Continual addition of interference classes | Labels needed for new classes |
| Heublein et al., Evaluating ML robustness | 2025 | ICL-GNSS, pp. 1–7 | 10.1109/ICL-GNSS65520.2025.11046126 (yes, CR); arXiv 2409.15114 (yes, AX) | GNSS, Fraunhofer | Measured controlled indoor large-scale, signal generator, controlled multipath (`FT` partial) | 129 vision encoders; aleatoric and epistemic uncertainty | 6 interference classes | No (uncertainty analysis only) | 99.88% interference-type accuracy at snapshot length 34 | Closed set |
| Heublein et al., Jammertest Norway 2025 | 2026 | ION GNSS+, pp. 400–414 | 10.33012/2026.20736 (yes, CR); arXiv 2608.15819 (yes, AX) | Field GNSS jamming, spoofing, meaconing | Measured outdoor (`AB`) | 17 architectures; YOLOv8s and RF-DETR for multi-emitter spectrograms | CW, PRN, sweep/chirp and others | No | Near-99% within-area accuracy, large cross-area drops | Domain shift is treated as accuracy loss, not rejection |
| Zeng et al., SPOC-Net | 2026 | arXiv preprint | arXiv 2609.34875 (yes, AX) | Compound GNSS jamming | Measured, conductively combined RF mixtures; training mixtures synthesised from measured single components (`AB`) | Set prediction over jamming primitives | Primitive set | Unseen compositions of known primitives, not unknown primitives | 80.69% exact-set accuracy | Preprint; compositional generalisation only |

### 2.3. RF open-set recognition and spectrum anomaly detection

| Reference | Year | Venue | DOI / arXiv (verified?) | Domain | Data type | Architecture / method | Known classes | Open-set evaluation | Main contribution | Limitation relevant to us |
|---|---|---|---|---|---|---|---|---|---|---|
| Rajendran et al., SAIFE | 2018 / 2019 | IEEE DySPAN, pp. 1–9; journal version IEEE TCCN 5(3):637–647 | 10.1109/DySPAN.2018.8610471 (yes, CR); 10.1109/TCCN.2019.2911524 (yes, CR); arXiv 1807.08316 (yes, AX) | Wideband spectrum monitoring | Hybrid: synthetic signals and anomalies, plus measured HackRF and Electrosense PSD (`FT` partial) | Adversarial autoencoder on PSD; reconstruction-based detection and localisation | Semi-supervised signal classes | Unsupervised anomaly detection, ROC per SNR | Interpretable features, compression, 500-hour sensor test | No known-class rejection protocol; terrestrial bands |
| Gritsenko et al., Finding a "new" needle in the haystack | 2019 | IEEE DySPAN, pp. 1–10 | 10.1109/DySPAN.2019.8935862 (yes, CR) | RF fingerprinting | Not read | CNN with statistical inference to detect unseen devices without retraining (`SE`) | Device identities | Yes (novel-device detection) | Early unseen-radio detection | Datasets and metrics not read |
| Hanna et al., Open set wireless transmitter authorization | 2021 | IEEE TCCN 7(1):59–72 | 10.1109/TCCN.2020.3043332 (yes, CR); arXiv 2005.00954 (yes, AX) | RF fingerprinting | Measured WiFi captures on the ORBIT testbed over several days (`FT` partial) | Discriminator, discriminating classifier, one-vs-all, OpenMax, autoencoder | 10 authorised transmitters in the headline result | **Yes.** Outlier-detection accuracy 98% same-day, 80% different-day with 50 known unauthorised transmitters | Compares open-set approaches and dataset design, including known outliers | Uses known outliers in training (close to Outlier Exposure); device-level, not interference |
| Karunaratne et al., Open set RF fingerprinting using generative outlier augmentation | 2021 | IEEE GLOBECOM, pp. 1–7 | 10.1109/GLOBECOM46510.2021.9685335 (yes, CR); arXiv 2108.13099 (yes, AX) | RF fingerprinting | Measured WiFi testbed (`AB`) | Generative models emulate unauthorised samples | Authorised set | Yes | Removes the need for real known outliers | Synthetic outliers in training |
| Dong et al., SR2CNN | 2021 | IEEE TSP 69:2316–2329 | 10.1109/TSP.2021.3070186 (yes, CR); arXiv 2004.04892 (yes, AX) | Signal and modulation recognition | Not stated in abstract | CNN with cross-entropy, centre and autoencoder losses; distance-based unknown discrimination | Modulation classes | Yes (zero-shot unknown-class discrimination) | Unknown signal classes separated in feature space | Distance metric learned during training, not post-hoc |
| Chen et al., Efficient open-set recognition for interference signals (HCPL) | 2022 | Applied Sciences 12(9):4380 | 10.3390/app12094380 (yes, CR) | Communication jamming and interference | Simulated (`AB`) | Hollow convolutional prototype learning with centre and radius losses; attention feature-reuse net | 9 interference types, split by openness | **Yes.** Rejection performance vs openness; 0.9883 at openness 0.030, above 0.89 at 0.397 (abstract) | Open-set recognition of interference types | Simulated generic jamming, no satellite channel |
| Zhou et al., Intelligent radar jamming recognition in open set environment | 2022 | Remote Sensing 14(24):6220 | 10.3390/rs14246220 (yes, CR) | Radar jamming | Not stated in abstract | Confidence-score thresholding and OpenMax, small-sample | Jamming types | **Yes** | OpenMax and confidence baselines for jamming | Radar domain |
| Wu et al., Improved deep residual shrinkage network with unknown interference | 2023 | Sensors 23(18):7909 | 10.3390/s23187909 (yes, CR) | FANET communication interference | Not stated in abstract | Residual shrinkage net, cross-entropy plus centre loss, "acceptance factor" for unknowns | Interference types | **Yes.** Unknown-class FPR down to 9% (abstract) | Joint known and unknown interference recognition | Data origin and calibration protocol not read |
| Rajendran et al., Crowdsourced wireless spectrum anomaly detection | 2020 | IEEE TCCN 6(2):694–703 | 10.1109/TCCN.2019.2947512 (yes, CR) | Spectrum monitoring | Not read | Not read | – | – | Follow-up to SAIFE | `MD` only; optional citation |

### 2.4. General out-of-distribution and open-set methods

| Reference | Year | Venue | DOI / arXiv (verified?) | Domain | Data type | Architecture / method | Known classes | Open-set evaluation | Main contribution | Limitation relevant to us |
|---|---|---|---|---|---|---|---|---|---|---|
| Scheirer et al., Toward open set recognition | 2013 | IEEE TPAMI 35(7):1757–1772 | 10.1109/TPAMI.2012.256 (yes, CR) | Vision | Image benchmarks | Open-space risk; 1-vs-set machine | – | Defines the problem | Formal open-set definition | Pre-deep-learning |
| Bendale & Boult, Towards open set deep networks | 2016 | IEEE CVPR, pp. 1563–1572 | 10.1109/CVPR.2016.173 (yes, CR) | Vision | Image benchmark | OpenMax: Weibull-calibrated activation vectors | – | Yes | First deep open-set layer | Needs per-class tail fitting, weak on small classes |
| Hendrycks & Gimpel, A baseline for detecting misclassified and OOD examples | 2017 | ICLR | arXiv 1610.02136 (yes, AX) | Vision, NLP, speech | Benchmarks | Maximum softmax probability | – | Yes | MSP baseline | Over-confident softmax |
| Guo et al., On calibration of modern neural networks | 2017 | ICML | arXiv 1706.04599 (yes, AX) | Vision, NLP | Benchmarks | Temperature scaling | – | No | Confidence calibration | Calibrates in-distribution confidence, not OOD |
| Liang et al., ODIN | 2018 | ICLR | arXiv 1706.02690 (yes, AX) | Vision | Image benchmarks | Temperature plus input perturbation | – | Yes | Stronger softmax-based score | Original tuning uses OOD data |
| Lee et al., A simple unified framework for detecting OOD samples and adversarial attacks | 2018 | NeurIPS | arXiv 1807.03888 (yes, AX) | Vision | Image benchmarks | Class-conditional Gaussian, Mahalanobis distance | – | Yes | Mahalanobis score | Original feature ensemble tuned with OOD or adversarial samples; tied covariance |
| Dhamija et al., Reducing network agnostophobia | 2018 | NeurIPS | arXiv 1811.04110 (yes, AX) | Vision | Image benchmarks | Entropic open-set and objectosphere losses; introduces OSCR | – | Yes | OSCR metric | Losses need background samples |
| Hendrycks et al., Deep anomaly detection with outlier exposure | 2019 | ICLR | arXiv 1812.04606 (yes, AX) | Vision, NLP | Benchmarks | Auxiliary outlier training | – | Yes | Outlier Exposure | Needs an outlier set, so not known-only |
| Liu et al., Energy-based OOD detection | 2020 | NeurIPS | arXiv 2010.03759 (yes, AX; venue confirmed by web search only) | Vision | Image benchmarks | Free-energy score from logits | – | Yes | Energy score | Fine-tuned variant needs outliers |
| Ren et al., A simple fix to Mahalanobis distance for near-OOD | 2021 | arXiv preprint | arXiv 2106.09022 (yes, AX) | Vision, genomics | Benchmarks | Relative Mahalanobis distance | – | Yes | Near-OOD fix | Preprint; cite as arXiv |
| Geng et al., Recent advances in open set recognition: a survey | 2021 | IEEE TPAMI 43(10):3614–3631 | 10.1109/TPAMI.2020.2981604 (yes, CR) | Survey | – | – | – | – | Taxonomy | – |
| Vaze et al., Open-set recognition: a good closed-set classifier is all you need? | 2022 | ICLR (oral) | arXiv 2110.06207 (yes, AX) | Vision | Image benchmarks | Maximum-logit baseline; closed-set vs open-set correlation | – | Yes | Strong baselines | Vision semantic shift only |
| Sun et al., OOD detection with deep nearest neighbors | 2022 | ICML | arXiv 2204.06507 (yes, AX) | Vision | Image benchmarks | k-NN distance on normalised penultimate features | – | Yes | Non-parametric score | Memory scales with training set; needs k |
| Wang et al., ViM | 2022 | IEEE/CVF CVPR, pp. 4911–4920 | 10.1109/CVPR52688.2022.00487 (yes, CR); arXiv 2203.10807 (yes, AX) | Vision | Image benchmark | Virtual logit from feature residual, matched to logits | – | Yes | Combines feature and logit information | Needs a principal-subspace dimension |
| Hendrycks et al., Scaling OOD detection for real-world settings | 2022 | ICML | arXiv 1911.11132 (yes, AX) | Vision | Image benchmarks | Maximum logit | – | Yes | Large-scale baseline | – |
| Yang et al., OpenOOD | 2022 | NeurIPS Datasets and Benchmarks | arXiv 2210.07242 (yes, AX) | Benchmark | Image benchmarks | Unified evaluation | – | Yes | Benchmark and codebase | Image-only |
| Yang et al., Generalized OOD detection: a survey | 2024 | IJCV 132(12):5635–5662 | 10.1007/s11263-024-02117-4 (yes, CR); arXiv 2110.11334 (yes, AX) | Survey | – | – | – | – | Unifies anomaly, novelty, open-set and OOD detection | – |

### 2.5. Payload and transponder modelling

| Reference | Year | Venue | DOI / arXiv (verified?) | Domain | Data type | Architecture / method | Known classes | Open-set evaluation | Main contribution | Limitation relevant to us |
|---|---|---|---|---|---|---|---|---|---|---|
| Saleh, Frequency-independent and frequency-dependent nonlinear models of TWT amplifiers | 1981 | IEEE Trans. Commun. 29(11):1715–1720 | 10.1109/TCOM.1981.1094911 (yes, CR) | TWTA modelling | Fitted to measured TWT data | Two-parameter AM/AM and AM/PM formulas | – | – | Standard memoryless TWTA model | Memoryless form does not cover frequency-dependent multicarrier behaviour |
| ETSI EN 302 307-1 V1.4.1, DVB-S2 Part 1 | 2014-11 | ETSI European Standard | No DOI. Number, version and title confirmed by web search only; a 2014-07 draft of V1.4.1 also circulates | Waveform standard | – | Framing, coding, modulation | – | – | Carrier waveform definition | Document not fetched; check the date on etsi.org |

DOI-verified but content not read (metadata only; usable as supporting citations, not for detailed claims):
- Open-set RF: Xu 2020 (WCSP), Han 2022 (IEEE WCL), Zhang 2022 (IEEE Commun. Lett.), Wang & Gao 2024 (IEEE SPL), Zhong 2025 (PLOS ONE, energy-based jamming open-set recognition), Yang 2025 (Open-ICL, IEEE TNNLS).
- Satellite and GNSS: Politis 2016 (SPAWC), Politis 2017 (IEEE TWC), Politis 2018 (IEEE Access, SDR testbed), Ujan 2020b (Applied Sciences), Ott 2025 (IEEE JISPIN).

## 3. Gap analysis

### Already demonstrated

- **Satellite interference as one-class anomaly detection.** Henarejos 2019, Pellaco 2019, Gunn 2018, Vázquez 2021 and the Luxembourg series (Saifaldawla 2023–2024) with DualAttWaveNet 2025 all train on interference-free data and flag deviations.
- **Closed-set satellite interference typing.** Henarejos (LTE, UMTS, GSM into DVB-S2), Ujan 2020 (CW, multi-CW, chirp), Daoud 2023 (interfered subband).
- **Measured GNSS interference classification with ResNet18-family models.** The Fraunhofer line covers multimodal fusion, few-shot, continual and federated adaptation to new labelled classes, pseudo-labelling, domain adaptation and uncertainty analysis.
- **Open-set recognition of RF signals.** Transmitter authorisation (Hanna 2021, Karunaratne 2021, Gritsenko 2019), modulation (Dong 2021), and interference or jamming types.
- **Post-hoc OOD scores and benchmarks on image data.** MSP, ODIN, Mahalanobis, Energy, k-NN, ViM, OSCR, OpenOOD.

### Prior work that already does open-set, unknown-class or anomaly detection

Cite these explicitly; none should be glossed over.

1. **Open-set recognition of interference and jamming types exists.**
   - Read in abstract: Chen 2022 (prototype learning, 9 simulated interference types, rejection vs openness); Zhou 2022 (radar jamming, OpenMax and confidence thresholds); Wu 2023 ("unknown interference", acceptance factor).
   - Metadata only: Xu 2020, Han 2022, Wang & Gao 2024, Zhong 2025.
   - Zhong 2025 is titled "Energy-based jamming pattern open set recognition", so an energy-style score in a jamming open-set setting has a precedent.
   - Consequence: "open-set interference recognition" as such cannot be presented as new.
2. **Satellite detectors are effectively one-class novelty detectors with thresholds set on interference-free data.**
   - DualAttWaveNet states its threshold as mean plus one standard deviation of validation loss on interference-free data.
   - Consequence: "calibration on known-only data" has a binary analogue in satcom. Phrase the distinction as multi-class known-interference recognition with rejection of unseen interference families.
3. **GNSS.**
   - Heublein 2024 benchmarks unsupervised outlier detectors, including Mahalanobis-distance and k-NN-distance scores, on measured Fraunhofer low-cost sensor data.
   - Ivanov 2024 uses deep one-class classification on measured aircraft data.
   - Jdidi 2022 addresses unsupervised post-identification with uncertain cases (not read).
   - Ott 2024, Raichur 2025 and Gaikwad 2025 handle "novel" or "out-of-distribution" classes by adapting with labels, not by rejecting unlabelled unknowns.
   - Zeng 2026 tests unseen compositions of known jamming primitives.
4. **Mask- or template-referenced monitoring.**
   - Gunn 2018 is reported (search extract only) to use a per-carrier template baseline.
   - An ESA project page, "SkyMon PIA", is reported (search extract only, not peer-reviewed) to do anomaly detection against a predefined mask on carrier-monitoring spectra.
   - Consequence: operator practice already compares spectra with a reference mask. Confine any plan-conditioning statement to learned classifiers that take the plan mask as an input channel.

### Not found in this bounded search

These are search outcomes under the access limits in section D, not priority claims.

- A multi-class open-set evaluation on GEO bent-pipe transponder downlink spectra, with a known-class classifier, post-hoc scores (MSP, Energy, Mahalanobis, k-NN, ViM), thresholds frozen on known-class calibration data, and test-only unknown families.
- An ML interference-detection benchmark whose simulator explicitly models the transponder chain (input multiplexer, TWTA AM/AM and AM/PM in multicarrier operation, intermodulation, output multiplexer).
  - The nearest item is Agon's indoor testbed, where the authors say hardware adds non-linear amplifier distortion. That is test-bench hardware, not a payload model.
  - A search extract mentioned an autoencoder paper for transparent payloads using the Saleh model, but that is end-to-end communication, not interference detection, and it is unverified.
  - The Luxembourg full texts were not read, so "no payload nonlinearity" there is unconfirmed.
- A learned classifier that takes the operator carrier-plan mask as a second input alongside the spectrum.
- Post-hoc logit- or feature-based OOD scores with unknown-class rejection on the Fraunhofer FIOT spectrogram snapshots. The ION GNSS+ 2022 full texts were not read, so this is the least certain of the four.
- A study comparing the same open-set protocol across a simulated satcom set and a measured GNSS set.

### Protocol caveats the paper should acknowledge

- The original Mahalanobis and ODIN recipes tune hyperparameters with OOD or adversarial data, and Outlier Exposure and Hanna 2021 train with known outliers. A strictly known-only protocol therefore differs from how several baselines were first reported.
- FIOT has very unequal class sizes ("Tone": 7 recordings), which limits any leave-class-out design.
- Fraunhofer's own papers report large cross-dataset shift (Heublein 2024, 2026), so open-set scores on FIOT will mix semantic and covariate shift unless splits are controlled.

## 4. What the evidence supports claiming

Candidate contributions were tested against section 3 and against the executed
experiments (`docs/results/GEO_PUB_1_2026-12-08.md`, `docs/results/FIOT_CNN2_2026-12-08.md`).

| Candidate | Literature status | Evidence in this repository | Verdict |
|---|---|---|---|
| A. Reproducible simulated GEO transponder recognition baseline | Closed-set satellite interference typing and one-class satellite anomaly detection exist; a public multi-class benchmark with an explicit IMUX–TWTA–OMUX chain was not found in this search (Luxembourg full texts unread) | Frozen protocols, source/data hashes, staged runner, audit script; cross-environment rerun is *not* bit-identical | **Supported as a reproducible baseline, not as a first** |
| B. Controlled comparison of post-hoc open-set scores under a known-only frozen calibration protocol | Post-hoc scores are standard; open-set interference/jamming recognition exists (Chen 2022, Zhou 2022, Wu 2023, Zhong 2025); binary known-only thresholds exist in satcom (DualAttWaveNet) | Five scores, six training arms, grouped intervals, paired contrasts, all results kept | **Supported: the core contribution.** The comparison and its mostly negative outcome, not the scores |
| C. Simulated GEO and measured GNSS laboratory data as two separate evidence domains | A study applying one protocol to a simulated satcom set and a measured GNSS set was not found | Both run under the same recipe family; no pooling | **Supported as a design feature**; it is not a transfer result |
| D. Limits of transferring conclusions between the domains | Cross-dataset shift is well documented for GNSS (Heublein 2024, 2026) | Scorer rankings and rejection levels differ between the domains | **Supported as an observation** with n-of-two domains; not a general law |
| E. Contribution of carrier-plan information | Operators already compare spectra with masks; a learned classifier with the plan mask as an input channel was not found | Three-arm input ablation and plan-misregistration test in GEO-PUB/1 | **Supported only to the extent the ablation shows**, see the results file; simulation only |

**Not supportable:** a new recognizer or scoring method; "first" open-set
interference recognition (prior work exists); validated GEO performance;
cross-domain generalization; any statistically confirmed advantage of one score
that the intervals do not show.

**Novelty statement used in the manuscript.** *To our knowledge from a bounded
search, this is the first openly reproducible study that evaluates a multi-class
interference classifier with five post-hoc unknown scores under a strictly
known-only, frozen calibration protocol on simulated GEO bent-pipe transponder
spectra with an explicit payload chain and operator-plan input, and that repeats
the protocol on measured GNSS laboratory spectrograms without pooling the two
domains. The contribution is the controlled evaluation and its evidence limits,
including negative results; no new method is proposed.* The phrase "to our
knowledge from a bounded search" must stay.

## 5. Could not verify, and why

**Access failures**
- `orbilu.uni.lu` and `www.mdpi.com`: allowlisted with approval, but the download commands were denied by the auto-mode check ("Unauthorized Access"). I stopped there.
  - Effect: Politis 2017, Daoud 2023, Saifaldawla 2023/2024 (three papers) and Eappen 2025 were not read in full. Their data type, classes and numbers rest on search-engine extracts or on descriptions in the two arXiv papers by Yang et al.
- IEEE Xplore, ION, Aalto, ESA, PMC, PLOS, PMLR, NeurIPS, OpenReview and ETSI were not reachable. Crossref carries no abstracts for the IEEE and ION items.
  - Effect: content is not directly verified for Brieger 2022, Raichur 2022, Jdidi 2022, Swinney 2021, Mehr 2022, Gunn 2018, Gritsenko 2019, Vázquez 2021, Xu 2020, Han 2022, Zhang 2022, Wang 2024, Zhong 2025, Yang 2025 (Open-ICL), Ott 2025, Ujan 2020b and the Politis companion papers. Bibliographic data for all of them is Crossref-verified.

**Bibliographic items not fully verified**
- Page numbers for NeurIPS, ICML and ICLR papers, so they are omitted.
- The NeurIPS 2020 venue of Liu et al. is confirmed only by web search; the arXiv record has no venue comment.
- DGON POSNAV 2024 (Heublein) and TMLR 2025 (Raichur): venue taken from arXiv journal-ref; no DOI found.
- ETSI EN 302 307-1: no DOI. Search results show V1.4.1 dated both 2014-07 (draft) and 2014-11.
- No arXiv version was found for Brieger 2022, Daoud 2023, the Saifaldawla papers or Gritsenko 2019.

**Specific claims to treat as unverified**
- The 31.23% accuracy gain attributed to the Saifaldawla TMLCN work (thesis-record extract).
- The 32% and 10% figures for Vázquez 2021 (third-party summary); not used in the table.
- The roughly 98% figure on the ESA SkyMon PIA page (project claim).
- Whether Daoud's dataset is fully synthetic and whether any Luxembourg paper models payload nonlinearity.
- Datasets used by Gritsenko 2019 and Gunn 2018.
- Measured vs simulated for Ujan 2020, Zhou 2022 and Wu 2023 (abstracts do not say).

**Discrepancies noticed**
- Heublein 2024 says "29 outlier detection methods" in its contributions and "20" in its conclusion.
- DualAttWaveNet's abstract and text disagree on the size of its AUC gain.
- The FIOT Zenodo record is dated 2026-07-13 but its description says "latest update 2024-10-30".
- FIOT has 9 classes on Zenodo, while Gaikwad 2025 describes the Brieger small-scale dataset as having five interference classes; this is probably a subset, but I did not resolve it.
- One search extract attributed the Daoud ICASSPW paper to "Saifaldawla and colleagues"; Crossref's author list (Daoud, Eappen, Ortiz, Lagunas, Martins, Chatzinotas) is used.
- arXiv 2306.02587 ("Jammer classification with federated learning") is by Wu, Calatrava, Imbiriba and Closas, not a Fraunhofer paper.

**Leads found but not assessed**
- Dupuis et al., IET Conf. Proc. 2025, 10.1049/icp.2025.4034 (LEO interference detection on synthetic data; DOI verified, content not read).
- De Silva et al., arXiv 2509.00286 (survey on intelligent spectrum management in satcom).
- Kodheli et al., IEEE COMST 2021, 10.1109/COMST.2020.3028247, and Fourati & Alouini 2021, 10.23919/ICN.2021.0015 (surveys; DOIs verified).
- Jiang et al., ACSNet, IEEE TCCN 2026, 10.1109/TCCN.2025.3607284 (simulated compound GNSS jamming, closed set).
- Dual-polarisation interference recognition and carrier-ID (DVB-CID) were not searched specifically.
