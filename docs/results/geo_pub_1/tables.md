# Generated tables (do not edit; see research/geo_pub/tables.py)

**Table G1. GEO-PUB/1 test populations (simulated; counts are observations)**

| Condition | Groups | Known | Clean | CW | Unauthorized | Overdrive | Unknown | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| In-distribution | 240 | 474 | 120 | 120 | 114 | 120 | 480 | 120 | 120 | 120 | 120 |
| Back-off shift | 120 | 238 | 60 | 60 | 58 | 60 | 240 | 60 | 60 | 60 | 60 |
| 72 MHz transponder | 120 | 240 | 60 | 60 | 60 | 60 | 240 | 60 | 60 | 60 | 60 |
| Linearized TWTA | 120 | 239 | 60 | 60 | 59 | 60 | 240 | 60 | 60 | 60 | 60 |
| Saleh TWTA | 120 | 238 | 60 | 60 | 58 | 60 | 240 | 60 | 60 | 60 | 60 |

**Table G2. GEO-PUB/1 development roles of the primary arm (known classes only)**

| Role | Groups | Observations | Clean | CW | Unauthorized | Overdrive |
|---|---:|---:|---:|---:|---:|---:|
| Train | 320 | 1265 | 320 | 320 | 305 | 320 |
| Selection | 40 | 158 | 40 | 40 | 38 | 40 |
| Calibration | 40 | 159 | 40 | 40 | 39 | 40 |

**Table G3. Known-class recognition on the in-distribution test (seed mean; accuracy with 95 % group-bootstrap interval; macro-F1 and ECE with seed range)**

| Arm | Accuracy | Macro-F1 | ECE | Recall Clean | Recall CW | Recall Unauthorized | Recall Overdrive |
|---|---:|---:|---:|---:|---:|---:|---:|
| A40 (40 groups, 10 epochs) | 0.670 (0.648–0.692) | 0.657 [0.630, 0.688] | 0.052 [0.038, 0.069] | 0.311 | 0.578 | 0.851 | 0.950 |
| A160 (160 groups, 10 epochs) | 0.755 (0.737–0.772) | 0.749 [0.743, 0.762] | 0.034 [0.026, 0.040] | 0.753 | 0.350 | 0.962 | 0.967 |
| A320 (320 groups, 10 epochs) | 0.793 (0.774–0.813) | 0.793 [0.775, 0.828] | 0.031 [0.023, 0.039] | 0.669 | 0.547 | 0.994 | 0.972 |
| A40x80 (40 groups, 80 epochs) | 0.717 (0.696–0.737) | 0.715 [0.697, 0.736] | 0.058 [0.043, 0.083] | 0.594 | 0.414 | 0.915 | 0.956 |
| M320 (plan-free level + mask) | 0.801 (0.784–0.817) | 0.800 [0.786, 0.811] | 0.023 [0.014, 0.031] | 0.669 | 0.544 | 1.000 | 1.000 |
| N320 (plan-free level, no mask) | 0.691 (0.669–0.715) | 0.692 [0.614, 0.737] | 0.031 [0.024, 0.043] | 0.578 | 0.533 | 0.652 | 1.000 |

**Table G4. Confusion counts of the primary arm on the in-distribution test, summed over the 3 training seeds (rows: true class)**

| True class | Pred. Clean | Pred. CW | Pred. Unauthorized | Pred. Overdrive |
|---|---:|---:|---:|---:|
| Clean | 241 | 106 | 0 | 13 |
| CW | 152 | 197 | 3 | 8 |
| Unauthorized | 0 | 1 | 340 | 1 |
| Overdrive | 6 | 4 | 0 | 350 |

**Table G5. Open-set scores of the primary arm on the in-distribution test, pooled unknown mixture (unknown positive)**

| Score | AUROC | AUPR | FPR at 95 % TPR | OSCR | Known acceptance | Unknown rejection |
|---|---:|---:|---:|---:|---:|---:|
| MSP | 0.730 (0.711–0.750) | 0.648 [0.639, 0.664] | 0.510 [0.485, 0.530] | 0.644 [0.615, 0.685] | 0.930 (0.910–0.949) | 0.118 (0.097–0.142) |
| Energy | 0.720 (0.694–0.746) | 0.668 [0.636, 0.698] | 0.586 [0.504, 0.679] | 0.622 [0.565, 0.682] | 0.936 (0.916–0.954) | 0.151 (0.123–0.181) |
| Mahalanobis | 0.321 (0.294–0.347) | 0.392 [0.388, 0.398] | 0.969 [0.943, 0.985] | 0.209 [0.192, 0.219] | 0.936 (0.917–0.953) | 0.022 (0.013–0.033) |
| k-NN | 0.612 (0.577–0.644) | 0.612 [0.583, 0.669] | 0.837 [0.635, 0.964] | 0.499 [0.423, 0.614] | 0.922 (0.902–0.940) | 0.160 (0.133–0.187) |
| ViM | 0.626 (0.593–0.657) | 0.586 [0.553, 0.641] | 0.722 [0.673, 0.804] | 0.524 [0.461, 0.588] | 0.937 (0.911–0.958) | 0.095 (0.072–0.120) |

**Table G6. AUROC by unknown family, primary arm, in-distribution test**

| Score | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|---|---:|---:|---:|---:|
| MSP | 0.740 (0.715–0.765) | 0.740 (0.715–0.764) | 0.736 (0.717–0.755) | 0.703 (0.672–0.733) |
| Energy | 0.694 (0.660–0.728) | 0.698 (0.664–0.732) | 0.766 (0.744–0.789) | 0.723 (0.686–0.761) |
| Mahalanobis | 0.259 (0.226–0.295) | 0.256 (0.222–0.289) | 0.326 (0.301–0.352) | 0.443 (0.386–0.498) |
| k-NN | 0.553 (0.506–0.600) | 0.554 (0.506–0.599) | 0.663 (0.625–0.702) | 0.677 (0.628–0.725) |
| ViM | 0.580 (0.540–0.621) | 0.574 (0.532–0.613) | 0.660 (0.634–0.686) | 0.691 (0.643–0.735) |

**Table G7. Unknown rejection at the frozen threshold by family, primary arm, in-distribution test**

| Score | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|---|---:|---:|---:|---:|
| MSP | 0.094 (0.064–0.127) | 0.106 (0.075–0.139) | 0.122 (0.084–0.164) | 0.150 (0.112–0.190) |
| Energy | 0.097 (0.065–0.134) | 0.106 (0.070–0.142) | 0.192 (0.142–0.248) | 0.211 (0.155–0.273) |
| Mahalanobis | 0.006 (0.000–0.014) | 0.003 (0.000–0.009) | 0.000 (0.000–0.000) | 0.081 (0.044–0.124) |
| k-NN | 0.114 (0.075–0.156) | 0.103 (0.062–0.147) | 0.206 (0.148–0.267) | 0.217 (0.158–0.279) |
| ViM | 0.053 (0.025–0.084) | 0.053 (0.028–0.084) | 0.078 (0.047–0.114) | 0.197 (0.139–0.257) |

**Table G8. Paired difference in pooled AUROC, score minus MSP (same group resamples)**

| Arm | Energy | Mahalanobis | k-NN | ViM |
|---|---:|---:|---:|---:|
| A40 (40 groups, 10 epochs) | -0.063 (-0.087 to -0.037) | -0.337 (-0.379 to -0.294) | -0.140 (-0.174 to -0.105) | -0.218 (-0.269 to -0.169) |
| A160 (160 groups, 10 epochs) | -0.062 (-0.087 to -0.037) | -0.413 (-0.448 to -0.376) | -0.167 (-0.202 to -0.129) | -0.164 (-0.202 to -0.127) |
| A320 (320 groups, 10 epochs) | -0.010 (-0.034 to +0.014) | -0.409 (-0.446 to -0.372) | -0.118 (-0.154 to -0.081) | -0.104 (-0.141 to -0.067) |
| A40x80 (40 groups, 80 epochs) | -0.019 (-0.045 to +0.007) | -0.371 (-0.409 to -0.332) | -0.104 (-0.139 to -0.069) | -0.198 (-0.247 to -0.153) |
| M320 (plan-free level + mask) | +0.010 (-0.011 to +0.031) | -0.468 (-0.509 to -0.427) | -0.176 (-0.220 to -0.132) | -0.108 (-0.145 to -0.072) |
| N320 (plan-free level, no mask) | -0.017 (-0.046 to +0.011) | -0.268 (-0.311 to -0.225) | -0.043 (-0.079 to -0.007) | -0.048 (-0.085 to -0.011) |

**Table G9. Pooled AUROC by arm, in-distribution test**

| Arm | MSP | Energy | Mahalanobis | k-NN | ViM |
|---|---:|---:|---:|---:|---:|
| A40 (40 groups, 10 epochs) | 0.680 (0.656–0.704) | 0.617 (0.587–0.646) | 0.342 (0.311–0.374) | 0.540 (0.509–0.573) | 0.461 (0.421–0.503) |
| A160 (160 groups, 10 epochs) | 0.728 (0.706–0.750) | 0.666 (0.637–0.696) | 0.316 (0.286–0.345) | 0.562 (0.525–0.597) | 0.564 (0.524–0.601) |
| A320 (320 groups, 10 epochs) | 0.730 (0.711–0.750) | 0.720 (0.694–0.746) | 0.321 (0.294–0.347) | 0.612 (0.577–0.644) | 0.626 (0.593–0.657) |
| A40x80 (40 groups, 80 epochs) | 0.711 (0.692–0.731) | 0.693 (0.667–0.719) | 0.340 (0.310–0.372) | 0.608 (0.576–0.640) | 0.513 (0.472–0.554) |
| M320 (plan-free level + mask) | 0.758 (0.740–0.776) | 0.768 (0.748–0.788) | 0.290 (0.262–0.317) | 0.581 (0.547–0.616) | 0.650 (0.621–0.678) |
| N320 (plan-free level, no mask) | 0.668 (0.644–0.692) | 0.651 (0.627–0.676) | 0.401 (0.372–0.429) | 0.626 (0.600–0.651) | 0.621 (0.592–0.649) |

**Table G10. Pooled unknown rejection at the frozen threshold by arm, in-distribution test**

| Arm | MSP | Energy | Mahalanobis | k-NN | ViM |
|---|---:|---:|---:|---:|---:|
| A40 (40 groups, 10 epochs) | 0.066 (0.049–0.083) | 0.081 (0.060–0.102) | 0.010 (0.005–0.018) | 0.075 (0.058–0.093) | 0.056 (0.034–0.084) |
| A160 (160 groups, 10 epochs) | 0.076 (0.055–0.102) | 0.110 (0.086–0.137) | 0.016 (0.007–0.026) | 0.140 (0.112–0.171) | 0.077 (0.051–0.106) |
| A320 (320 groups, 10 epochs) | 0.118 (0.097–0.142) | 0.151 (0.123–0.181) | 0.022 (0.013–0.033) | 0.160 (0.133–0.187) | 0.095 (0.072–0.120) |
| A40x80 (40 groups, 80 epochs) | 0.072 (0.056–0.091) | 0.141 (0.115–0.170) | 0.010 (0.004–0.018) | 0.119 (0.096–0.146) | 0.044 (0.022–0.073) |
| M320 (plan-free level + mask) | 0.130 (0.109–0.150) | 0.144 (0.120–0.170) | 0.010 (0.004–0.019) | 0.135 (0.108–0.162) | 0.051 (0.036–0.067) |
| N320 (plan-free level, no mask) | 0.069 (0.052–0.087) | 0.072 (0.053–0.092) | 0.022 (0.013–0.031) | 0.074 (0.058–0.090) | 0.057 (0.042–0.073) |

**Table G11. Pre-declared paired arm contrasts on the in-distribution test (difference of seed means)**

| Contrast | Accuracy | AUROC MSP | AUROC Energy | AUROC Mahalanobis | AUROC k-NN | AUROC ViM |
|---|---:|---:|---:|---:|---:|---:|
| A160 − A40 | +0.085 (+0.062 to +0.110) | +0.048 (+0.019 to +0.077) | +0.049 (+0.023 to +0.075) | -0.027 (-0.046 to -0.008) | +0.021 (-0.007 to +0.050) | +0.103 (+0.069 to +0.136) |
| A320 − A40 | +0.123 (+0.099 to +0.149) | +0.050 (+0.024 to +0.076) | +0.103 (+0.074 to +0.132) | -0.021 (-0.044 to +0.001) | +0.072 (+0.040 to +0.102) | +0.165 (+0.128 to +0.202) |
| A40x80 − A40 | +0.047 (+0.027 to +0.068) | +0.032 (+0.006 to +0.057) | +0.076 (+0.053 to +0.097) | -0.002 (-0.018 to +0.013) | +0.067 (+0.045 to +0.091) | +0.052 (+0.028 to +0.075) |
| A320 − A40x80 | +0.076 (+0.058 to +0.095) | +0.018 (-0.004 to +0.041) | +0.027 (+0.007 to +0.046) | -0.019 (-0.042 to +0.001) | +0.004 (-0.023 to +0.031) | +0.113 (+0.077 to +0.147) |
| M320 − N320 | +0.110 (+0.085 to +0.133) | +0.090 (+0.064 to +0.115) | +0.117 (+0.085 to +0.148) | -0.111 (-0.140 to -0.081) | -0.044 (-0.078 to -0.010) | +0.030 (-0.004 to +0.064) |
| A320 − M320 | -0.008 (-0.025 to +0.010) | -0.028 (-0.048 to -0.008) | -0.048 (-0.073 to -0.022) | +0.031 (+0.010 to +0.053) | +0.030 (-0.004 to +0.067) | -0.024 (-0.053 to +0.007) |

**Table G12. Primary arm under payload shift: accuracy and known acceptance at the threshold frozen on nominal calibration data (target 0.95)**

| Condition | Accuracy | Acceptance MSP | Acceptance Energy | Acceptance Mahalanobis | Acceptance k-NN | Acceptance ViM |
|---|---:|---:|---:|---:|---:|---:|
| In-distribution | 0.793 (0.774–0.813) | 0.930 (0.910–0.949) | 0.936 (0.916–0.954) | 0.936 (0.917–0.953) | 0.922 (0.902–0.940) | 0.937 (0.911–0.958) |
| Back-off shift | 0.784 (0.757–0.811) | 0.933 (0.909–0.954) | 0.930 (0.904–0.953) | 0.912 (0.880–0.940) | 0.913 (0.887–0.939) | 0.915 (0.877–0.948) |
| 72 MHz transponder | 0.814 (0.788–0.840) | 0.971 (0.949–0.989) | 0.988 (0.975–0.997) | 0.840 (0.809–0.872) | 0.938 (0.921–0.955) | 0.175 (0.134–0.218) |
| Linearized TWTA | 0.759 (0.728–0.789) | 0.923 (0.894–0.948) | 0.904 (0.878–0.929) | 0.925 (0.901–0.948) | 0.901 (0.873–0.929) | 0.943 (0.909–0.970) |
| Saleh TWTA | 0.720 (0.688–0.752) | 0.931 (0.908–0.952) | 0.906 (0.879–0.930) | 0.948 (0.926–0.969) | 0.902 (0.871–0.930) | 0.955 (0.936–0.972) |

**Table G13. Primary arm under payload shift: pooled AUROC and unknown rejection**

| Condition | AUROC MSP | AUROC Energy | AUROC Mahalanobis | AUROC k-NN | AUROC ViM | Rejection MSP | Rejection Energy | Rejection Mahalanobis | Rejection k-NN | Rejection ViM |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| In-distribution | 0.73 (0.71–0.75) | 0.72 (0.69–0.75) | 0.32 (0.29–0.35) | 0.61 (0.58–0.64) | 0.63 (0.59–0.66) | 0.12 (0.10–0.14) | 0.15 (0.12–0.18) | 0.02 (0.01–0.03) | 0.16 (0.13–0.19) | 0.10 (0.07–0.12) |
| Back-off shift | 0.72 (0.69–0.75) | 0.71 (0.67–0.74) | 0.34 (0.30–0.38) | 0.60 (0.55–0.65) | 0.62 (0.57–0.67) | 0.15 (0.12–0.19) | 0.18 (0.14–0.22) | 0.03 (0.01–0.04) | 0.17 (0.14–0.22) | 0.07 (0.05–0.10) |
| 72 MHz transponder | 0.76 (0.74–0.79) | 0.76 (0.73–0.79) | 0.34 (0.31–0.38) | 0.67 (0.63–0.71) | 0.59 (0.54–0.63) | 0.10 (0.07–0.14) | 0.08 (0.05–0.10) | 0.06 (0.04–0.08) | 0.13 (0.10–0.17) | 0.93 (0.90–0.96) |
| Linearized TWTA | 0.68 (0.64–0.71) | 0.63 (0.59–0.67) | 0.31 (0.27–0.34) | 0.54 (0.50–0.58) | 0.62 (0.59–0.66) | 0.07 (0.05–0.10) | 0.10 (0.07–0.12) | 0.03 (0.01–0.04) | 0.15 (0.11–0.18) | 0.07 (0.05–0.09) |
| Saleh TWTA | 0.68 (0.64–0.71) | 0.62 (0.58–0.66) | 0.32 (0.28–0.36) | 0.54 (0.49–0.59) | 0.60 (0.56–0.64) | 0.08 (0.05–0.10) | 0.09 (0.06–0.12) | 0.03 (0.01–0.04) | 0.13 (0.10–0.17) | 0.11 (0.07–0.14) |

**Table G14a. Plan-mask misregistration at inference, arm A320, in-distribution test (seed means; the model and thresholds are unchanged)**

| Mask shift | Accuracy | Acceptance MSP | Acceptance Energy | Acceptance Mahalanobis | Acceptance k-NN | Acceptance ViM | AUROC MSP | AUROC k-NN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 (as planned) | 0.793 | 0.930 | 0.936 | 0.936 | 0.922 | 0.937 | 0.730 | 0.612 |
| -1.00 MHz | 0.389 | 0.977 | 0.985 | 0.079 | 0.240 | 0.101 | 0.563 | 0.515 |
| -0.50 MHz | 0.622 | 0.987 | 0.929 | 0.530 | 0.385 | 0.420 | 0.585 | 0.624 |
| -0.25 MHz | 0.707 | 0.968 | 0.937 | 0.842 | 0.690 | 0.762 | 0.690 | 0.642 |
| +0.25 MHz | 0.718 | 0.971 | 0.926 | 0.882 | 0.627 | 0.805 | 0.703 | 0.657 |
| +0.50 MHz | 0.634 | 0.983 | 0.909 | 0.511 | 0.364 | 0.392 | 0.587 | 0.626 |
| +1.00 MHz | 0.357 | 0.982 | 0.982 | 0.091 | 0.310 | 0.120 | 0.507 | 0.499 |

**Table G14b. Plan-mask misregistration at inference, arm M320, in-distribution test (seed means; the model and thresholds are unchanged)**

| Mask shift | Accuracy | Acceptance MSP | Acceptance Energy | Acceptance Mahalanobis | Acceptance k-NN | Acceptance ViM | AUROC MSP | AUROC k-NN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 (as planned) | 0.801 | 0.945 | 0.942 | 0.954 | 0.943 | 0.967 | 0.758 | 0.581 |
| -1.00 MHz | 0.404 | 0.978 | 0.990 | 0.079 | 0.295 | 0.200 | 0.504 | 0.488 |
| -0.50 MHz | 0.687 | 0.983 | 0.914 | 0.624 | 0.399 | 0.521 | 0.644 | 0.672 |
| -0.25 MHz | 0.758 | 0.963 | 0.852 | 0.919 | 0.741 | 0.899 | 0.748 | 0.662 |
| +0.25 MHz | 0.745 | 0.978 | 0.953 | 0.886 | 0.688 | 0.849 | 0.761 | 0.660 |
| +0.50 MHz | 0.687 | 0.987 | 0.983 | 0.529 | 0.398 | 0.395 | 0.643 | 0.666 |
| +1.00 MHz | 0.420 | 0.975 | 0.992 | 0.085 | 0.314 | 0.139 | 0.488 | 0.488 |

**Table G15. Class assigned to unknown observations before rejection, primary arm, summed over 3 seeds (share of the family)**

| Unknown family | n × seeds | Clean | CW | Unauthorized | Overdrive |
|---|---:|---:|---:|---:|---:|
| Intermittent bursts | 360 | 0.578 | 0.408 | 0.000 | 0.014 |
| Pulsed | 360 | 0.592 | 0.397 | 0.000 | 0.011 |
| Swept CW | 360 | 0.442 | 0.497 | 0.000 | 0.061 |
| Wideband noise | 360 | 0.439 | 0.297 | 0.131 | 0.133 |

**Table G16. Pooled-unknown AUROC against each single known class, primary arm (seed mean; descriptive)**

| Score | Clean | CW | Unauthorized | Overdrive |
|---|---:|---:|---:|---:|
| MSP | 0.440 | 0.569 | 0.974 | 0.948 |
| Energy | 0.542 | 0.587 | 0.941 | 0.820 |
| Mahalanobis | 0.609 | 0.463 | 0.051 | 0.146 |
| k-NN | 0.616 | 0.482 | 0.721 | 0.634 |
| ViM | 0.552 | 0.537 | 0.861 | 0.566 |

**Table G17. AUROC and rejection by event carrier-to-interference bin, primary arm (seed mean; descriptive; lower C/I = stronger event)**

| Score | AUROC 5-15 dB (n=147) | AUROC 15-25 dB (n=165) | AUROC 25-35 dB (n=168) | Rejection 5-15 dB | Rejection 15-25 dB | Rejection 25-35 dB |
|---|---:|---:|---:|---:|---:|---:|
| MSP | 0.677 | 0.748 | 0.758 | 0.102 | 0.135 | 0.115 |
| Energy | 0.725 | 0.738 | 0.697 | 0.215 | 0.149 | 0.097 |
| Mahalanobis | 0.463 | 0.291 | 0.226 | 0.073 | 0.000 | 0.000 |
| k-NN | 0.736 | 0.609 | 0.506 | 0.322 | 0.135 | 0.042 |
| ViM | 0.685 | 0.627 | 0.574 | 0.184 | 0.069 | 0.044 |

**Table G18. Any-alarm rate (rejected or assigned a non-clean class), primary arm (seed mean; descriptive)**

| Score | Clean false alarm (n=120) | All unknowns | Intermittent bursts | Pulsed | Swept CW | Wideband noise |
|---|---:|---:|---:|---:|---:|---:|
| MSP | 0.400 | 0.540 | 0.467 | 0.458 | 0.608 | 0.625 |
| Energy | 0.350 | 0.522 | 0.467 | 0.453 | 0.575 | 0.594 |
| Mahalanobis | 0.331 | 0.487 | 0.422 | 0.408 | 0.558 | 0.561 |
| k-NN | 0.339 | 0.504 | 0.436 | 0.425 | 0.567 | 0.589 |
| ViM | 0.350 | 0.512 | 0.450 | 0.433 | 0.575 | 0.589 |

**Table G19. Post-hoc sensitivity of the two added scores (pooled AUROC, primary arm, seed mean); the fixed settings are k = 5 and dimension 64**

| Setting | AUROC |
|---|---:|
| k-NN, k = 5 (fixed) | 0.612 |
| ViM, dimension 64 (fixed) | 0.626 |
| k-NN, k = 1 | 0.662 |
| k-NN, k = 10 | 0.589 |
| k-NN, k = 20 | 0.564 |
| ViM, dimension 32 | 0.605 |
| ViM, dimension 96 | 0.596 |

**Table F1. FIOT-CNN/2 leave-one-class-out populations (measured laboratory test split; one model family per held-out class)**

| Held-out class | Training seeds | Known test | Unknown test | Known accuracy (seed mean) |
|---|---:|---:|---:|---:|
| Chirp | 10 | 227 | 16 | 0.889 |
| Noise | 3 | 205 | 38 | 0.927 |
| FreqHopper | 3 | 226 | 17 | 0.917 |
| Modulated | 3 | 228 | 15 | 0.918 |
| Multitone | 3 | 228 | 15 | 0.905 |
| Pulsed | 3 | 204 | 39 | 0.892 |
| Cw | 3 | 223 | 20 | 0.889 |
| Tone | 3 | 241 | 2 | 0.893 |

**Table F2. FIOT-CNN/2 AUROC by held-out class (seed mean; 95 % record-bootstrap interval of the seed mean)**

| Held-out class (n unknown) | MSP | Energy | Mahalanobis | k-NN | ViM |
|---|---:|---:|---:|---:|---:|
| Chirp (16) | 0.85 (0.81–0.89) | 0.86 (0.82–0.90) | 0.75 (0.68–0.81) | 0.85 (0.80–0.89) | 0.87 (0.82–0.92) |
| Noise (38) | 0.89 (0.84–0.93) | 0.86 (0.81–0.91) | 0.73 (0.66–0.79) | 0.89 (0.84–0.94) | 0.76 (0.70–0.82) |
| FreqHopper (17) | 0.90 (0.85–0.94) | 0.91 (0.87–0.95) | 0.62 (0.54–0.69) | 0.79 (0.72–0.84) | 0.72 (0.65–0.79) |
| Modulated (15) | 0.82 (0.75–0.88) | 0.74 (0.62–0.85) | 0.90 (0.86–0.94) | 0.95 (0.93–0.97) | 0.85 (0.77–0.91) |
| Multitone (15) | 0.78 (0.69–0.86) | 0.74 (0.67–0.83) | 0.95 (0.90–0.98) | 0.95 (0.91–0.98) | 0.97 (0.94–0.99) |
| Pulsed (39) | 0.61 (0.52–0.69) | 0.60 (0.52–0.69) | 0.53 (0.44–0.62) | 0.58 (0.49–0.67) | 0.55 (0.46–0.64) |
| Cw (20) | 0.56 (0.47–0.65) | 0.45 (0.32–0.57) | 0.96 (0.93–0.98) | 0.90 (0.87–0.93) | 0.95 (0.92–0.97) |
| Tone (2) | 0.61 (0.46–0.77) | 0.47 (0.40–0.54) | 0.96 (0.90–1.00) | 0.93 (0.89–0.96) | 0.89 (0.76–0.99) |

**Table F3. FIOT-CNN/2 unknown rejection at the frozen threshold by held-out class (seed mean [seed range])**

| Held-out class (n unknown) | MSP | Energy | Mahalanobis | k-NN | ViM |
|---|---:|---:|---:|---:|---:|
| Chirp (16) | 0.30 [0.00, 0.56] | 0.41 [0.00, 0.81] | 0.06 [0.00, 0.19] | 0.23 [0.00, 0.69] | 0.49 [0.31, 0.75] |
| Noise (38) | 0.61 [0.53, 0.76] | 0.45 [0.37, 0.58] | 0.04 [0.00, 0.05] | 0.45 [0.37, 0.58] | 0.10 [0.08, 0.13] |
| FreqHopper (17) | 0.47 [0.29, 0.59] | 0.61 [0.41, 0.76] | 0.00 [0.00, 0.00] | 0.10 [0.06, 0.12] | 0.06 [0.00, 0.12] |
| Modulated (15) | 0.31 [0.20, 0.47] | 0.40 [0.33, 0.47] | 0.47 [0.33, 0.60] | 0.76 [0.60, 0.93] | 0.53 [0.40, 0.67] |
| Multitone (15) | 0.27 [0.20, 0.33] | 0.22 [0.13, 0.40] | 0.73 [0.67, 0.80] | 0.78 [0.67, 0.87] | 0.89 [0.87, 0.93] |
| Pulsed (39) | 0.09 [0.05, 0.13] | 0.10 [0.08, 0.13] | 0.12 [0.10, 0.15] | 0.09 [0.00, 0.18] | 0.12 [0.05, 0.21] |
| Cw (20) | 0.03 [0.00, 0.10] | 0.02 [0.00, 0.05] | 0.70 [0.60, 0.75] | 0.45 [0.30, 0.60] | 0.87 [0.80, 0.95] |
| Tone (2) | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.67 [0.50, 1.00] | 0.17 [0.00, 0.50] | 0.67 [0.50, 1.00] |

**Table F4. FIOT-CNN/2 Chirp hold-out over 10 training seeds (16 unknown records)**

| Score | AUROC mean [seed range] | Known acceptance mean | Rejected of 16, by seed | Mean rejection |
|---|---:|---:|---:|---:|
| MSP | 0.852 [0.661, 0.906] | 0.912 | 6, 0, 1, 6, 1, 8, 9, 9, 1, 7 | 0.300 |
| Energy | 0.864 [0.626, 0.941] | 0.920 | 3, 0, 6, 6, 3, 12, 9, 13, 4, 9 | 0.406 |
| Mahalanobis | 0.745 [0.657, 0.800] | 0.925 | 0, 1, 0, 3, 0, 1, 1, 2, 1, 0 | 0.056 |
| k-NN | 0.846 [0.778, 0.912] | 0.931 | 1, 3, 2, 6, 7, 0, 11, 2, 3, 1 | 0.225 |
| ViM | 0.875 [0.800, 0.924] | 0.911 | 12, 5, 7, 6, 7, 7, 10, 10, 8, 6 | 0.487 |

**Table F5. FIOT-CNN/2 macro average over the eight held-out classes (classes weighted equally; descriptive)**

| Score | AUROC | Unknown rejection | Known acceptance |
|---|---:|---:|---:|
| MSP | 0.752 | 0.260 | 0.924 |
| Energy | 0.705 | 0.275 | 0.920 |
| Mahalanobis | 0.799 | 0.347 | 0.929 |
| k-NN | 0.854 | 0.377 | 0.938 |
| ViM | 0.821 | 0.465 | 0.907 |
