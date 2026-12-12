"""Manuscript tables generated from the committed summaries (no manual transcription).

    python -m research.geo_pub.tables --geo docs/results/geo_pub_1/summary.json \
        --fiot docs/results/fiot_cnn2_2026-12-08.json --out docs/results/geo_pub_1/tables.md

Every table row written here must appear verbatim in the manuscript; ``audit.py
--paper`` checks that. "mean" is the mean over training seeds; parentheses hold
the 95 % scenario-group bootstrap interval of that mean, brackets the seed range.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

NAMES = {"msp": "MSP", "energy": "Energy", "mahalanobis": "Mahalanobis", "knn": "k-NN", "vim": "ViM"}
FAMILY = {"pooled": "All unknowns", "swept_cw": "Swept CW", "pulsed": "Pulsed",
          "intermittent_bursts": "Intermittent bursts", "wideband_noise": "Wideband noise"}
CONDITION = {"test_id": "In-distribution", "test_ibo": "Back-off shift", "test_bw72": "72 MHz",
             "test_amp_lin": "Linearized TWTA", "test_amp_saleh": "Saleh TWTA"}
# Short labels keep the tables narrow; Table 5 of the manuscript and the configuration define the arms.
ARM = {arm: arm for arm in ("A40", "A160", "A320", "A40x80", "M320", "N320")}
CLASS = {"clean": "Clean", "cw": "CW", "unauthorized": "Unauthorized", "overdrive": "Overdrive"}


def ci(entry, digits=3) -> str:
    low, high = entry["ci95"]
    return f"{entry['mean']:.{digits}f} ({low:.{digits}f}–{high:.{digits}f})"


def signed(entry, digits=3) -> str:
    low, high = entry["ci95"]
    return f"{entry['mean']:+.{digits}f} ({low:+.{digits}f} to {high:+.{digits}f})"


def spread(values, digits=3) -> str:
    return f"{np.mean(values):.{digits}f} [{min(values):.{digits}f}, {max(values):.{digits}f}]"


def table(title, header, rows) -> str:
    """Pipe table; pandoc sets column widths in proportion to the separator dash counts.

    A column gets the width of its widest data cell or of the longest word of its header, so a long
    header wraps instead of starving the other columns.
    """
    rows = [[str(c) for c in row] for row in rows]
    word = lambda text: max(len(part) for part in text.split()) if text.split() else 0
    widths = [max(word(header[i]) + 1, *(len(row[i]) for row in rows), 6) + 2 for i in range(len(header))]
    lines = [f"**{title}**", "", "| " + " | ".join(header) + " |",
             "|" + "|".join("-" * w if i == 0 else "-" * (w - 1) + ":" for i, w in enumerate(widths)) + "|"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def geo_tables(s: dict) -> list:
    arms = [a for a in ARM if a in s["seed_mean"]]
    primary = s["contrasts"]["primary_arm"]
    seeds = sorted({int(k.rsplit("-s", 1)[1]) for k in s["fits"]})
    fits = lambda arm: [s["fits"][f"{arm}-s{seed}"] for seed in seeds]
    scorers = list(NAMES)
    labels = s["known_labels"]
    out = []

    first = fits(primary)[0]
    families = sorted(first["test_id"]["unknown_per_family"])
    slash = lambda values: " / ".join(str(v) for v in values)
    out.append(table("Table G1. GEO-PUB/1 test populations (simulated; counts are observations)",
                     ["Condition", "Groups", "Known", "Clean / CW / unauthorized / overdrive", "Unknown",
                      "Bursts / pulsed / swept CW / wideband noise"],
                     [[CONDITION[c], first[c]["n_groups"], first[c]["n_known"],
                       slash(first[c]["known_per_class"][x] for x in labels), first[c]["n_unknown"],
                       slash(first[c]["unknown_per_family"][f] for f in families)] for c in CONDITION]))

    dev = first["development"]["partitions"]
    out.append(table("Table G2. GEO-PUB/1 development roles of the primary arm (known classes only)",
                     ["Role", "Groups", "Observations", *[CLASS[c] for c in labels]],
                     [[role.capitalize(), dev[role]["n_groups"], dev[role]["n_samples"], *dev[role]["per_class"]]
                      for role in ("train", "selection", "calibration")]))

    rows = []
    for arm in arms:
        f = [x["test_id"] for x in fits(arm)]
        rows.append([ARM[arm], ci(s["seed_mean"][arm]["test_id"]["accuracy"]),
                     spread([x["macro_f1"] for x in f]), spread([x["ece_15_bins"] for x in f]),
                     *[f"{np.mean([x['recall_per_class'][c] for x in f]):.3f}" for c in labels]])
    out.append(table("Table G3. Known-class recognition on the in-distribution test (seed mean; accuracy with 95 % group-bootstrap interval; macro-F1 and ECE with seed range)",
                     ["Arm", "Accuracy", "Macro-F1", "ECE", *[f"Recall {CLASS[c]}" for c in labels]], rows))

    confusion = np.sum([x["test_id"]["confusion"] for x in fits(primary)], axis=0)
    out.append(table(f"Table G4. Confusion counts of the primary arm on the in-distribution test, summed over the {len(seeds)} training seeds (rows: true class)",
                     ["True class", *[f"Pred. {CLASS[c]}" for c in labels]],
                     [[CLASS[c], *confusion[i]] for i, c in enumerate(labels)]))

    block = s["seed_mean"][primary]["test_id"]
    f = [x["test_id"]["scorers"] for x in fits(primary)]
    out.append(table("Table G5. Open-set scores of the primary arm on the in-distribution test, pooled unknown mixture (unknown positive; seed mean with 95 % group-bootstrap interval)",
                     ["Score", "AUROC", "Known acceptance", "Unknown rejection"],
                     [[NAMES[m], ci(block[f"{m}|pooled|auroc"]),
                       ci(block[f"{m}|pooled|known_acceptance"]), ci(block[f"{m}|pooled|unknown_rejection"])]
                      for m in scorers]))
    out.append(table("Table G5b. Further ranking metrics of the primary arm, pooled unknown mixture (seed mean with seed range)",
                     ["Score", "AUPR", "FPR at 95 % TPR", "OSCR"],
                     [[NAMES[m], spread([x[m]["pooled"]["aupr"] for x in f]),
                       spread([x[m]["pooled"]["fpr_at_95_tpr"] for x in f]), spread([x[m]["pooled"]["oscr"] for x in f])]
                      for m in scorers]))

    out.append(table("Table G6. AUROC by unknown family, primary arm, in-distribution test",
                     ["Score", *[FAMILY[x] for x in families]],
                     [[NAMES[m], *[ci(block[f"{m}|{x}|auroc"]) for x in families]] for m in scorers]))
    out.append(table("Table G7. Unknown rejection at the frozen threshold by family, primary arm, in-distribution test",
                     ["Score", *[FAMILY[x] for x in families]],
                     [[NAMES[m], *[ci(block[f"{m}|{x}|unknown_rejection"]) for x in families]] for m in scorers]))

    contrast = s["contrasts"]["scorer_minus_msp_pooled_auroc"]
    out.append(table("Table G8. Paired difference in pooled AUROC, score minus MSP (same group resamples)",
                     ["Arm", *[NAMES[m] for m in scorers if m != "msp"]],
                     [[ARM[arm], *[signed(contrast[arm][m]) for m in scorers if m != "msp"]] for arm in arms]))

    out.append(table("Table G9. Pooled AUROC by arm, in-distribution test",
                     ["Arm", *[NAMES[m] for m in scorers]],
                     [[ARM[arm], *[ci(s["seed_mean"][arm]["test_id"][f"{m}|pooled|auroc"]) for m in scorers]]
                      for arm in arms]))
    out.append(table("Table G10. Pooled unknown rejection at the frozen threshold by arm, in-distribution test",
                     ["Arm", *[NAMES[m] for m in scorers]],
                     [[ARM[arm], *[ci(s["seed_mean"][arm]["test_id"][f"{m}|pooled|unknown_rejection"]) for m in scorers]]
                      for arm in arms]))

    differences = s["contrasts"]["arm_differences"]
    contrast_rows = lambda keys: [[name.replace("-", " − "), *[signed(d[k]) for k in keys]] for name, d in differences.items()]
    out.append(table("Table G11. Pre-declared paired arm contrasts on the in-distribution test (difference of seed means): accuracy and pooled AUROC of the logit-based scores",
                     ["Contrast", "Accuracy", "AUROC MSP", "AUROC Energy"],
                     contrast_rows(["accuracy", "msp|pooled|auroc", "energy|pooled|auroc"])))
    out.append(table("Table G11b. Pre-declared paired arm contrasts: pooled AUROC of the feature-based scores",
                     ["Contrast", "AUROC Mahalanobis", "AUROC k-NN", "AUROC ViM"],
                     contrast_rows([f"{m}|pooled|auroc" for m in ("mahalanobis", "knn", "vim")])))

    rows = []
    for cond in CONDITION:
        b = s["seed_mean"][primary][cond]
        rows.append([CONDITION[cond], ci(b["accuracy"]), *[ci(b[f"{m}|pooled|known_acceptance"]) for m in scorers]])
    out.append(table("Table G12. Primary arm under payload shift: accuracy and known acceptance at the threshold frozen on nominal calibration data (target 0.95)",
                     ["Condition", "Accuracy", *[f"Acceptance {NAMES[m]}" for m in scorers]], rows))
    out.append(table("Table G12b. Primary arm under payload shift: recall per known class (seed mean)",
                     ["Condition", *[CLASS[c] for c in labels]],
                     [[CONDITION[c], *[f"{np.mean([x[c]['recall_per_class'][k] for x in fits(primary)]):.3f}" for k in labels]]
                      for c in CONDITION]))
    out.append(table("Table G13a. Primary arm under payload shift: pooled AUROC",
                     ["Condition", *[NAMES[m] for m in scorers]],
                     [[CONDITION[c], *[ci(s["seed_mean"][primary][c][f"{m}|pooled|auroc"]) for m in scorers]]
                      for c in CONDITION]))
    out.append(table("Table G13b. Primary arm under payload shift: pooled unknown rejection at the frozen threshold",
                     ["Condition", *[NAMES[m] for m in scorers]],
                     [[CONDITION[c], *[ci(s["seed_mean"][primary][c][f"{m}|pooled|unknown_rejection"]) for m in scorers]]
                      for c in CONDITION]))

    for arm in (primary, "M320"):
        if arm not in s["seed_mean"]:
            continue
        f = [x["test_id"] for x in fits(arm)]
        shifts = sorted(f[0]["plan_shift"], key=float_shift)
        rows = [["0 (as planned)", f"{np.mean([x['accuracy'] for x in f]):.3f}",
                 *[f"{np.mean([x['scorers'][m]['pooled']['known_acceptance'] for x in f]):.3f}" for m in scorers],
                 *[f"{np.mean([x['scorers'][m]['pooled']['auroc'] for x in f]):.3f}" for m in ("msp", "knn")]]]
        rows += [[shift.replace("MHz", " MHz"), f"{np.mean([x['plan_shift'][shift]['accuracy'] for x in f]):.3f}",
                  *[f"{np.mean([x['plan_shift'][shift][m]['known_acceptance'] for x in f]):.3f}" for m in scorers],
                  *[f"{np.mean([x['plan_shift'][shift][m]['auroc'] for x in f]):.3f}" for m in ("msp", "knn")]]
                 for shift in shifts]
        out.append(table(f"Table G14{'a' if arm == primary else 'b'}. Plan-mask misregistration at inference, arm {arm}, in-distribution test (seed means; the model and thresholds are unchanged)",
                         ["Mask shift", "Accuracy", *[f"Acceptance {NAMES[m]}" for m in scorers],
                          "AUROC MSP", "AUROC k-NN"], rows))

    f = [x["test_id"] for x in fits(primary)]
    total = {fam: sum(sum(x["unknown_predicted_as"][fam].values()) for x in f) for fam in families}
    out.append(table(f"Table G15. Class assigned to unknown observations before rejection, primary arm, summed over {len(seeds)} seeds (share of the family)",
                     ["Unknown family", "n × seeds", *[CLASS[c] for c in labels]],
                     [[FAMILY[fam], total[fam],
                       *[f"{sum(x['unknown_predicted_as'][fam][c] for x in f) / total[fam]:.3f}" for c in labels]]
                      for fam in families]))
    out.append(table("Table G16. Pooled-unknown AUROC against each single known class, primary arm (seed mean; descriptive)",
                     ["Score", *[CLASS[c] for c in labels]],
                     [[NAMES[m], *[f"{np.mean([x['auroc_vs_known_class'][m][c] for x in f]):.3f}" for c in labels]]
                      for m in scorers]))
    bins = list(f[0]["auroc_by_c_over_i"]["msp"])
    out.append(table("Table G17. AUROC and rejection by event carrier-to-interference bin, primary arm (seed mean; descriptive; lower C/I = stronger event)",
                     ["Score", *[f"AUROC {b} dB (n={f[0]['auroc_by_c_over_i']['msp'][b]['n_unknown']})" for b in bins],
                      *[f"Rejection {b} dB" for b in bins]],
                     [[NAMES[m], *[f"{np.mean([x['auroc_by_c_over_i'][m][b]['auroc'] for x in f]):.3f}" for b in bins],
                       *[f"{np.mean([x['auroc_by_c_over_i'][m][b]['unknown_rejection'] for x in f]):.3f}" for b in bins]]
                      for m in scorers]))
    out.append(table("Table G18. Any-alarm rate (rejected or assigned a non-clean class), primary arm (seed mean; descriptive)",
                     ["Score", f"Clean false alarm (n={f[0]['any_alarm']['msp']['n_clean']})", "All unknowns",
                      *[FAMILY[x] for x in families]],
                     [[NAMES[m], f"{np.mean([x['any_alarm'][m]['clean_false_alarm'] for x in f]):.3f}",
                       f"{np.mean([x['any_alarm'][m]['pooled_unknown'] for x in f]):.3f}",
                       *[f"{np.mean([x['any_alarm'][m][fam] for x in f]):.3f}" for fam in families]] for m in scorers]))
    extra = list(f[0]["sensitivity_auroc"])
    out.append(table("Table G19. Post-hoc sensitivity of the two added scores (pooled AUROC, primary arm, seed mean); the fixed settings are k = 5 and dimension 64",
                     ["Setting", "AUROC"],
                     [["k-NN, k = 5 (fixed)", f"{np.mean([x['scorers']['knn']['pooled']['auroc'] for x in f]):.3f}"],
                      ["ViM, dimension 64 (fixed)", f"{np.mean([x['scorers']['vim']['pooled']['auroc'] for x in f]):.3f}"],
                      *[[name.replace("knn_k", "k-NN, k = ").replace("vim_d", "ViM, dimension "),
                         f"{np.mean([x['sensitivity_auroc'][name] for x in f]):.3f}"] for name in extra]]))
    return out


def float_shift(key: str) -> float:
    return float(key.replace("MHz", ""))


def fiot_tables(s: dict) -> list:
    scorers = list(NAMES)
    out = []
    holdouts = s["holdouts"]
    out.append(table("Table F1. FIOT-CNN/2 leave-one-class-out populations (measured laboratory test split; one model family per held-out class)",
                     ["Held-out class", "Training seeds", "Known test", "Unknown test", "Known accuracy (seed mean)"],
                     [[name, len(h["seeds"]), h["n_known"], h["n_unknown"], f"{h['known_accuracy_mean']:.3f}"]
                      for name, h in holdouts.items()]))
    out.append(table("Table F2. FIOT-CNN/2 AUROC by held-out class (seed mean; 95 % record-bootstrap interval of the seed mean)",
                     ["Held-out class (n unknown)", *[NAMES[m] for m in scorers]],
                     [[f"{name} ({h['n_unknown']})", *[ci(h["seed_mean_auroc"][m], 2) for m in scorers]]
                      for name, h in holdouts.items()]))
    out.append(table("Table F3. FIOT-CNN/2 unknown rejection at the frozen threshold by held-out class (seed mean [seed range])",
                     ["Held-out class (n unknown)", *[NAMES[m] for m in scorers]],
                     [[f"{name} ({h['n_unknown']})",
                       *[f"{h['scorers'][m]['unknown_rejection']['mean']:.2f} [{h['scorers'][m]['unknown_rejection']['min']:.2f}, {h['scorers'][m]['unknown_rejection']['max']:.2f}]"
                         for m in scorers]] for name, h in holdouts.items()]))
    chirp = holdouts["Chirp"]
    out.append(table(f"Table F4. FIOT-CNN/2 Chirp hold-out over {len(chirp['seeds'])} training seeds ({chirp['n_unknown']} unknown records)",
                     ["Score", "AUROC mean [seed range]", "Known acceptance mean", "Rejected of 16, by seed", "Mean rejection"],
                     [[NAMES[m], f"{chirp['scorers'][m]['auroc']['mean']:.3f} [{chirp['scorers'][m]['auroc']['min']:.3f}, {chirp['scorers'][m]['auroc']['max']:.3f}]",
                       f"{chirp['scorers'][m]['known_acceptance']['mean']:.3f}",
                       ", ".join(str(v) for v in chirp["scorers"][m]["unknown_rejected_by_seed"]),
                       f"{chirp['scorers'][m]['unknown_rejection']['mean']:.3f}"] for m in scorers]))
    macro = s["leave_one_class_out_macro"]
    out.append(table("Table F5. FIOT-CNN/2 macro average over the eight held-out classes (classes weighted equally; descriptive)",
                     ["Score", "AUROC", "Unknown rejection", "Known acceptance"],
                     [[NAMES[m], f"{macro[m]['auroc_mean_over_classes']:.3f}",
                       f"{macro[m]['unknown_rejection_mean_over_classes']:.3f}",
                       f"{macro[m]['known_acceptance_mean_over_classes']:.3f}"] for m in scorers]))
    return out


ARM2 = {"A320": "A320", "L320": "L320"}   # ten and 40 epochs; defined in the captions and in PROTOCOL2.md


def follow_up_tables(s: dict, posthoc=None) -> list:
    """GEO-PUB/2: two arms on one fresh in-distribution test set."""
    arms = [a for a in ARM2 if a in s["seed_mean"]]
    primary = s["contrasts"]["primary_arm"]
    seeds = sorted({int(k.rsplit("-s", 1)[1]) for k in s["fits"]})
    fits = lambda arm: [s["fits"][f"{arm}-s{seed}"]["test_id"] for seed in seeds]
    scorers, labels = list(NAMES), s["known_labels"]
    first = fits(primary)[0]
    families = sorted(first["unknown_per_family"])
    slash = lambda values: " / ".join(str(v) for v in values)
    out = [table("Table H1. GEO-PUB/2 test population (simulated, fresh seeds; counts are observations)",
                 ["Condition", "Groups", "Known", "Clean / CW / unauthorized / overdrive", "Unknown",
                  "Bursts / pulsed / swept CW / wideband noise"],
                 [["In-distribution (fresh)", first["n_groups"], first["n_known"],
                   slash(first["known_per_class"][x] for x in labels), first["n_unknown"],
                   slash(first["unknown_per_family"][f] for f in families)]])]
    out.append(table("Table H2. GEO-PUB/2 known-class recognition (seed mean; accuracy with 95 % group-bootstrap interval; macro-F1 and ECE with seed range)",
                     ["Arm", "Accuracy", "Macro-F1", "ECE", *[f"Recall {CLASS[c]}" for c in labels]],
                     [[ARM2[arm], ci(s["seed_mean"][arm]["test_id"]["accuracy"]),
                       spread([x["macro_f1"] for x in fits(arm)]), spread([x["ece_15_bins"] for x in fits(arm)]),
                       *[f"{np.mean([x['recall_per_class'][c] for x in fits(arm)]):.3f}" for c in labels]] for arm in arms]))
    rows = []
    for arm in arms:
        block = s["seed_mean"][arm]["test_id"]
        for m in scorers:
            rows.append([f"{arm} {NAMES[m]}", ci(block[f"{m}|pooled|auroc"]),
                         spread([x["scorers"][m]["pooled"]["oscr"] for x in fits(arm)]),
                         ci(block[f"{m}|pooled|known_acceptance"]), ci(block[f"{m}|pooled|unknown_rejection"])])
    out.append(table("Table H3. GEO-PUB/2 open-set scores, pooled unknown mixture (unknown positive; seed mean with 95 % group-bootstrap interval; OSCR with seed range)",
                     ["Arm and score", "AUROC", "OSCR", "Known acceptance", "Unknown rejection"], rows))
    d = s["contrasts"]["arm_differences"]["L320-A320"]
    out.append(table("Table H4. GEO-PUB/2 pre-declared paired contrast L320 − A320 (difference of seed means, same group resamples)",
                     ["Quantity", "Difference"],
                     [["Known-class accuracy", signed(d["accuracy"])],
                      *[[f"{label}, {NAMES[m]}", signed(d[f"{m}|pooled|{q}"])]
                        for q, label in (("auroc", "Pooled AUROC"), ("unknown_rejection", "Unknown rejection"),
                                         ("known_acceptance", "Known acceptance")) for m in scorers]]))
    contrast = s["contrasts"]["scorer_minus_msp_pooled_auroc"]
    out.append(table("Table H5. GEO-PUB/2 paired difference in pooled AUROC, score minus MSP",
                     ["Arm", *[NAMES[m] for m in scorers if m != "msp"]],
                     [[ARM2[arm], *[signed(contrast[arm][m]) for m in scorers if m != "msp"]] for arm in arms]))
    for arm in arms:
        f = fits(arm)
        out.append(table(f"Table H6-{arm}. GEO-PUB/2 pooled-unknown AUROC against each single known class, arm {arm} (seed mean; descriptive)",
                         ["Score", *[CLASS[c] for c in labels]],
                         [[NAMES[m], *[f"{np.mean([x['auroc_vs_known_class'][m][c] for x in f]):.3f}" for c in labels]]
                          for m in scorers]))
    f = fits(primary)
    block = s["seed_mean"][primary]["test_id"]
    out.append(table(f"Table H7. GEO-PUB/2 AUROC by unknown family, arm {primary}",
                     ["Score", *[FAMILY[x] for x in families]],
                     [[NAMES[m], *[ci(block[f"{m}|{x}|auroc"]) for x in families]] for m in scorers]))
    out.append(table(f"Table H8. GEO-PUB/2 unknown rejection at the frozen threshold by family, arm {primary}",
                     ["Score", *[FAMILY[x] for x in families]],
                     [[NAMES[m], *[ci(block[f"{m}|{x}|unknown_rejection"]) for x in families]] for m in scorers]))
    total = {fam: sum(sum(x["unknown_predicted_as"][fam].values()) for x in f) for fam in families}
    out.append(table(f"Table H9. GEO-PUB/2 class assigned to unknown observations before rejection, arm {primary}, summed over {len(seeds)} seeds (share of the family)",
                     ["Unknown family", "n × seeds", *[CLASS[c] for c in labels]],
                     [[FAMILY[fam], total[fam],
                       *[f"{sum(x['unknown_predicted_as'][fam][c] for x in f) / total[fam]:.3f}" for c in labels]]
                      for fam in families]))
    bins = list(f[0]["auroc_by_c_over_i"]["msp"])
    out.append(table(f"Table H10. GEO-PUB/2 AUROC and rejection by event carrier-to-interference bin, arm {primary} (seed mean; descriptive)",
                     ["Score", *[f"AUROC {b} dB (n={f[0]['auroc_by_c_over_i']['msp'][b]['n_unknown']})" for b in bins],
                      *[f"Rejection {b} dB" for b in bins]],
                     [[NAMES[m], *[f"{np.mean([x['auroc_by_c_over_i'][m][b]['auroc'] for x in f]):.3f}" for b in bins],
                       *[f"{np.mean([x['auroc_by_c_over_i'][m][b]['unknown_rejection'] for x in f]):.3f}" for b in bins]]
                      for m in scorers]))
    rows = []
    for arm in arms:
        g = fits(arm)
        rows.append([f"{arm} MSP", f"{np.mean([x['any_alarm']['msp']['clean_false_alarm'] for x in g]):.3f}",
                     f"{np.mean([x['any_alarm']['msp']['pooled_unknown'] for x in g]):.3f}",
                     *[f"{np.mean([x['any_alarm']['msp'][fam] for x in g]):.3f}" for fam in families]])
    out.append(table(f"Table H11. GEO-PUB/2 any-alarm rate with the MSP threshold (rejected or assigned a non-clean class; seed mean; descriptive; n clean = {f[0]['any_alarm']['msp']['n_clean']})",
                     ["Arm and score", "Clean false alarm", "All unknowns", *[FAMILY[x] for x in families]], rows))
    shifts = sorted(f[0]["plan_shift"], key=float_shift)
    rows = [["0 (as planned)", f"{np.mean([x['accuracy'] for x in f]):.3f}",
             *[f"{np.mean([x['scorers'][m]['pooled']['known_acceptance'] for x in f]):.3f}" for m in scorers]]]
    rows += [[shift.replace("MHz", " MHz"), f"{np.mean([x['plan_shift'][shift]['accuracy'] for x in f]):.3f}",
              *[f"{np.mean([x['plan_shift'][shift][m]['known_acceptance'] for x in f]):.3f}" for m in scorers]]
             for shift in shifts]
    out.append(table(f"Table H12. GEO-PUB/2 plan-mask misregistration at inference, arm {primary} (seed means)",
                     ["Mask shift", "Accuracy", *[f"Acceptance {NAMES[m]}" for m in scorers]], rows))
    if posthoc:
        block = posthoc["cw_recall_by_c_over_i"]
        bins = list(next(iter(block.values())))
        out.append(table("Table H13. GEO-PUB/2 recall of the CW class by carrier-to-interference ratio (seed mean; descriptive)",
                         ["Arm", *[f"{b} dB (n={next(iter(block.values()))[b]['n']})" for b in bins]],
                         [[ARM2[arm], *[f"{block[arm][b]['recall_seed_mean']:.3f}" for b in bins]] for arm in arms]))
    return out


def extra_tables(posthoc, dev, repro) -> list:
    out = []
    if posthoc:
        block = posthoc["cw_recall_by_c_over_i"]
        bins = list(next(iter(block.values())))
        out.append(table("Table P1. Post hoc: recall of the CW class by carrier-to-interference ratio, in-distribution test (seed mean; not pre-declared)",
                         ["Arm", *[f"{b} dB (n={next(iter(block.values()))[b]['n']})" for b in bins]],
                         [[ARM[arm], *[f"{block[arm][b]['recall_seed_mean']:.3f}" for b in bins]] for arm in ARM if arm in block]))
        shift = posthoc["recall_under_plan_shift"]
        for arm in ("A320", "M320"):
            if arm in shift:
                out.append(table(f"Table P2{'a' if arm == 'A320' else 'b'}. Post hoc: per-class recall under plan-mask misregistration, arm {arm} (seed mean; not pre-declared)",
                                 ["Mask shift", *[CLASS[c] for c in CLASS]],
                                 [[name.replace("MHz", " MHz"), *[f"{shift[arm][name][c]:.3f}" for c in CLASS]]
                                  for name in sorted(shift[arm], key=float_shift)]))
        assigned = posthoc["clean_assigned_under_plan_shift"]["A320"]
        out.append(table("Table P3. Post hoc: class assigned to clean observations under plan-mask misregistration, arm A320 (share of 360 clean observation-fits; not pre-declared)",
                         ["Mask shift", *[CLASS[c] for c in CLASS]],
                         [[name.replace("MHz", " MHz"), *[f"{assigned[name][c]:.3f}" for c in CLASS]]
                          for name in sorted(assigned, key=float_shift)]))
    if dev:
        names = {"A320": "A320 as frozen (width 8, 10 epochs)", "E40": "E40 (width 8, 40 epochs)",
                 "W16": "W16 (width 16, 10 epochs)"}
        rows = []
        for key, block in dev["variants"].items():
            seeds = block["by_seed"]
            rows.append([names[key], seeds[0]["n_parameters"], spread([r["accuracy"] for r in seeds]),
                         f"{block['macro_f1_mean']:.3f}", *[f"{block['recall_mean'][c]:.3f}" for c in CLASS]])
        out.append(table(f"Table D1. Post hoc development diagnostic on the calibration half of the validation groups ({dev['variants']['A320']['by_seed'][0]['n']} known observations, {dev['calibration_groups']} groups; no test data)",
                         ["Variant", "Parameters", "Accuracy mean [seed range]", "Macro-F1", *[f"Recall {CLASS[c]}" for c in CLASS]], rows))
    if repro:
        for key, title, quantities in (
                ("cpu_delivery", "Table R1. Archived CPU-delivery-B1/1 campaign (4 November 2026) and its rerun in a different software environment (seed means; same code, configuration and scenario seeds)",
                 (("known_closed_accuracy", "Known accuracy"), ("unknown_auroc", "AUROC"), ("unknown_rejection", "Unknown rejection"))),
                ("fiot_cnn_1", "Table R2. Archived FIOT-CNN/1 run (24 November 2026) and its rerun in a different software environment (seed means; Chirp held out)",
                 (("unknown_auroc", "AUROC"), ("known_acceptance", "Known acceptance"), ("unknown_rejection", "Unknown rejection")))):
            means = repro[key]["seed_means"]
            out.append(table(title, ["Score", *[f"{label}, {which}" for _, label in quantities for which in ("archived", "rerun")]],
                             [[NAMES[m], *[f"{means[m][q][which]:.3f}" for q, _ in quantities for which in ("archived", "rerun")]]
                              for m in ("msp", "energy", "mahalanobis")]))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--geo", type=Path)
    parser.add_argument("--geo2", type=Path, help="GEO-PUB/2 summary; writes only the follow-up tables")
    parser.add_argument("--fiot", type=Path)
    parser.add_argument("--posthoc", type=Path)
    parser.add_argument("--dev", type=Path)
    parser.add_argument("--repro", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    load = lambda path: json.loads(path.read_text()) if path else None
    if args.geo2:
        blocks = follow_up_tables(load(args.geo2), load(args.posthoc))
    else:
        blocks = (geo_tables(load(args.geo)) + fiot_tables(load(args.fiot))
                  + extra_tables(load(args.posthoc), load(args.dev), load(args.repro)))
    args.out.write_text("# Generated tables (do not edit; see research/geo_pub/tables.py)\n\n" + "\n".join(blocks))
    print(f"wrote {len(blocks)} tables to {args.out}")


if __name__ == "__main__":
    main()
