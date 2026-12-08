# Generated tables (do not edit; see research/geo_pub/tables.py)

**Table H1. GEO-PUB/2 test population (simulated, fresh seeds; counts are observations)**

| Condition | Groups | Known | Clean / CW / unauthorized / overdrive | Unknown | Bursts / pulsed / swept CW / wideband noise |
|-------------------------|--------:|-------:|----------------------:|---------:|----------------------:|
| In-distribution (fresh) | 240 | 474 | 120 / 120 / 114 / 120 | 480 | 120 / 120 / 120 / 120 |

**Table H2. GEO-PUB/2 known-class recognition (seed mean; accuracy with 95 % group-bootstrap interval; macro-F1 and ECE with seed range)**

| Arm | Accuracy | Macro-F1 | ECE | Recall Clean | Recall CW | Recall Unauthorized | Recall Overdrive |
|--------|--------------------:|---------------------:|---------------------:|--------:|--------:|--------------:|-----------:|
| A320 | 0.795 (0.776–0.814) | 0.797 [0.762, 0.837] | 0.032 [0.026, 0.039] | 0.733 | 0.531 | 0.977 | 0.947 |
| L320 | 0.890 (0.867–0.911) | 0.889 [0.880, 0.895] | 0.026 [0.017, 0.031] | 0.964 | 0.639 | 0.994 | 0.967 |

**Table H3. GEO-PUB/2 open-set scores, pooled unknown mixture (unknown positive; seed mean with 95 % group-bootstrap interval; OSCR with seed range)**

| Arm and score | AUROC | OSCR | Known acceptance | Unknown rejection |
|------------------|--------------------:|---------------------:|--------------------:|--------------------:|
| A320 MSP | 0.736 (0.716–0.758) | 0.647 [0.626, 0.679] | 0.945 (0.927–0.960) | 0.097 (0.078–0.119) |
| A320 Energy | 0.695 (0.667–0.723) | 0.599 [0.540, 0.654] | 0.942 (0.924–0.957) | 0.118 (0.094–0.146) |
| A320 Mahalanobis | 0.317 (0.292–0.343) | 0.204 [0.192, 0.219] | 0.932 (0.915–0.948) | 0.017 (0.010–0.025) |
| A320 k-NN | 0.590 (0.555–0.625) | 0.480 [0.425, 0.575] | 0.913 (0.894–0.931) | 0.147 (0.119–0.178) |
| A320 ViM | 0.616 (0.583–0.646) | 0.511 [0.446, 0.571] | 0.935 (0.910–0.955) | 0.074 (0.056–0.092) |
| L320 MSP | 0.767 (0.745–0.789) | 0.721 [0.720, 0.722] | 0.954 (0.938–0.968) | 0.130 (0.108–0.156) |
| L320 Energy | 0.741 (0.715–0.766) | 0.692 [0.681, 0.698] | 0.953 (0.934–0.970) | 0.117 (0.090–0.145) |
| L320 Mahalanobis | 0.316 (0.289–0.344) | 0.252 [0.248, 0.256] | 0.936 (0.917–0.954) | 0.019 (0.010–0.031) |
| L320 k-NN | 0.725 (0.698–0.752) | 0.665 [0.622, 0.692] | 0.950 (0.933–0.966) | 0.169 (0.143–0.199) |
| L320 ViM | 0.660 (0.629–0.690) | 0.603 [0.593, 0.613] | 0.950 (0.932–0.965) | 0.085 (0.065–0.108) |

**Table H4. GEO-PUB/2 pre-declared paired contrast L320 − A320 (difference of seed means, same group resamples)**

| Quantity | Difference |
|--------------------------------|--------------------------:|
| Known-class accuracy | +0.095 (+0.076 to +0.114) |
| Pooled AUROC, MSP | +0.031 (+0.011 to +0.050) |
| Pooled AUROC, Energy | +0.046 (+0.025 to +0.066) |
| Pooled AUROC, Mahalanobis | -0.002 (-0.019 to +0.015) |
| Pooled AUROC, k-NN | +0.134 (+0.102 to +0.168) |
| Pooled AUROC, ViM | +0.044 (+0.014 to +0.074) |
| Unknown rejection, MSP | +0.033 (+0.007 to +0.060) |
| Unknown rejection, Energy | -0.001 (-0.025 to +0.020) |
| Unknown rejection, Mahalanobis | +0.002 (-0.007 to +0.012) |
| Unknown rejection, k-NN | +0.022 (-0.011 to +0.054) |
| Unknown rejection, ViM | +0.010 (-0.009 to +0.031) |
| Known acceptance, MSP | +0.008 (-0.009 to +0.026) |
| Known acceptance, Energy | +0.011 (-0.005 to +0.027) |
| Known acceptance, Mahalanobis | +0.004 (-0.012 to +0.020) |
| Known acceptance, k-NN | +0.037 (+0.014 to +0.060) |
| Known acceptance, ViM | +0.015 (-0.002 to +0.033) |

**Table H5. GEO-PUB/2 paired difference in pooled AUROC, score minus MSP**

| Arm | Energy | Mahalanobis | k-NN | ViM |
|--------|--------------------------:|--------------------------:|--------------------------:|--------------------------:|
| A320 | -0.041 (-0.066 to -0.016) | -0.419 (-0.456 to -0.382) | -0.146 (-0.185 to -0.108) | -0.121 (-0.155 to -0.086) |
| L320 | -0.027 (-0.045 to -0.009) | -0.452 (-0.492 to -0.408) | -0.043 (-0.069 to -0.017) | -0.108 (-0.137 to -0.080) |

**Table H6-A320. GEO-PUB/2 pooled-unknown AUROC against each single known class, arm A320 (seed mean; descriptive)**

| Score | Clean | CW | Unauthorized | Overdrive |
|-------------|-------:|-------:|--------------:|-----------:|
| MSP | 0.461 | 0.598 | 0.976 | 0.922 |
| Energy | 0.515 | 0.584 | 0.950 | 0.744 |
| Mahalanobis | 0.616 | 0.451 | 0.051 | 0.139 |
| k-NN | 0.614 | 0.460 | 0.723 | 0.572 |
| ViM | 0.543 | 0.545 | 0.871 | 0.517 |

**Table H6-L320. GEO-PUB/2 pooled-unknown AUROC against each single known class, arm L320 (seed mean; descriptive)**

| Score | Clean | CW | Unauthorized | Overdrive |
|-------------|-------:|-------:|--------------:|-----------:|
| MSP | 0.490 | 0.719 | 0.973 | 0.897 |
| Energy | 0.477 | 0.731 | 0.961 | 0.805 |
| Mahalanobis | 0.662 | 0.327 | 0.081 | 0.182 |
| k-NN | 0.654 | 0.614 | 0.894 | 0.746 |
| ViM | 0.547 | 0.674 | 0.888 | 0.541 |

**Table H7. GEO-PUB/2 AUROC by unknown family, arm L320**

| Score | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|-------------|--------------------:|--------------------:|--------------------:|--------------------:|
| MSP | 0.722 (0.683–0.759) | 0.745 (0.709–0.781) | 0.810 (0.786–0.832) | 0.792 (0.763–0.819) |
| Energy | 0.667 (0.626–0.709) | 0.699 (0.658–0.738) | 0.805 (0.778–0.830) | 0.791 (0.758–0.823) |
| Mahalanobis | 0.300 (0.259–0.342) | 0.264 (0.226–0.304) | 0.279 (0.249–0.311) | 0.421 (0.370–0.480) |
| k-NN | 0.692 (0.649–0.733) | 0.673 (0.632–0.713) | 0.748 (0.714–0.783) | 0.786 (0.750–0.822) |
| ViM | 0.595 (0.552–0.637) | 0.607 (0.564–0.648) | 0.691 (0.664–0.716) | 0.746 (0.706–0.783) |

**Table H8. GEO-PUB/2 unknown rejection at the frozen threshold by family, arm L320**

| Score | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|-------------|--------------------:|--------------------:|--------------------:|--------------------:|
| MSP | 0.081 (0.052–0.113) | 0.106 (0.073–0.142) | 0.167 (0.121–0.216) | 0.167 (0.120–0.218) |
| Energy | 0.061 (0.029–0.100) | 0.056 (0.026–0.093) | 0.164 (0.110–0.226) | 0.186 (0.134–0.242) |
| Mahalanobis | 0.006 (0.000–0.014) | 0.006 (0.000–0.014) | 0.011 (0.000–0.033) | 0.056 (0.024–0.093) |
| k-NN | 0.147 (0.100–0.198) | 0.097 (0.057–0.142) | 0.214 (0.159–0.272) | 0.219 (0.165–0.282) |
| ViM | 0.036 (0.014–0.063) | 0.031 (0.011–0.057) | 0.089 (0.056–0.126) | 0.183 (0.131–0.238) |

**Table H9. GEO-PUB/2 class assigned to unknown observations before rejection, arm L320, summed over 3 seeds (share of the family)**

| Unknown family | n × seeds | Clean | CW | Unauthorized | Overdrive |
|---------------------|-------:|-------:|-------:|--------------:|-----------:|
| Intermittent bursts | 360 | 0.606 | 0.389 | 0.000 | 0.006 |
| Pulsed | 360 | 0.681 | 0.314 | 0.000 | 0.006 |
| Swept CW | 360 | 0.783 | 0.158 | 0.025 | 0.033 |
| Wideband noise | 360 | 0.658 | 0.078 | 0.169 | 0.094 |

**Table H10. GEO-PUB/2 AUROC and rejection by event carrier-to-interference bin, arm L320 (seed mean; descriptive)**

| Score | AUROC 5-15 dB (n=161) | AUROC 15-25 dB (n=148) | AUROC 25-35 dB (n=171) | Rejection 5-15 dB | Rejection 15-25 dB | Rejection 25-35 dB |
|-------------|---------:|---------:|---------:|-----------:|-----------:|-----------:|
| MSP | 0.681 | 0.814 | 0.808 | 0.153 | 0.158 | 0.084 |
| Energy | 0.673 | 0.776 | 0.774 | 0.141 | 0.140 | 0.074 |
| Mahalanobis | 0.510 | 0.250 | 0.190 | 0.058 | 0.000 | 0.000 |
| k-NN | 0.802 | 0.710 | 0.665 | 0.327 | 0.137 | 0.049 |
| ViM | 0.690 | 0.658 | 0.632 | 0.182 | 0.056 | 0.018 |

**Table H11. GEO-PUB/2 any-alarm rate with the MSP threshold (rejected or assigned a non-clean class; seed mean; descriptive; n clean = 120)**

| Arm and score | Clean false alarm | All unknowns | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|----------|-------:|----------:|--------------:|--------:|-------:|----------:|
| A320 MSP | 0.311 | 0.485 | 0.447 | 0.397 | 0.508 | 0.586 |
| L320 MSP | 0.094 | 0.406 | 0.456 | 0.389 | 0.331 | 0.447 |

**Table H12. GEO-PUB/2 plan-mask misregistration at inference, arm L320 (seed means)**

| Mask shift | Accuracy | Acceptance MSP | Acceptance Energy | Acceptance Mahalanobis | Acceptance k-NN | Acceptance ViM |
|----------------|----------:|------------:|------------:|-------------:|------------:|------------:|
| 0 (as planned) | 0.890 | 0.954 | 0.953 | 0.936 | 0.950 | 0.950 |
| -1.00 MHz | 0.347 | 0.942 | 0.997 | 0.041 | 0.141 | 0.060 |
| -0.50 MHz | 0.388 | 0.980 | 0.994 | 0.136 | 0.501 | 0.168 |
| -0.25 MHz | 0.695 | 0.974 | 0.973 | 0.705 | 0.656 | 0.581 |
| +0.25 MHz | 0.700 | 0.973 | 0.978 | 0.721 | 0.643 | 0.586 |
| +0.50 MHz | 0.405 | 0.977 | 0.993 | 0.134 | 0.486 | 0.171 |
| +1.00 MHz | 0.352 | 0.947 | 0.994 | 0.058 | 0.206 | 0.076 |

**Table H13. GEO-PUB/2 recall of the CW class by carrier-to-interference ratio (seed mean; descriptive)**

| Arm | 5-15 dB (n=39) | 15-25 dB (n=40) | 25-35 dB (n=41) |
|--------|--------:|--------:|--------:|
| A320 | 0.769 | 0.467 | 0.366 |
| L320 | 1.000 | 0.675 | 0.260 |
