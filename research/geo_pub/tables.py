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
CONDITION = {"test_id": "In-distribution", "test_ibo": "Back-off shift", "test_bw72": "72 MHz transponder",
             "test_amp_lin": "Linearized TWTA", "test_amp_saleh": "Saleh TWTA"}
ARM = {"A40": "A40 (40 groups, 10 epochs)", "A160": "A160 (160 groups, 10 epochs)",
       "A320": "A320 (320 groups, 10 epochs)", "A40x80": "A40x80 (40 groups, 80 epochs)",
       "M320": "M320 (plan-free level + mask)", "N320": "N320 (plan-free level, no mask)"}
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
    lines = [f"**{title}**", "", "| " + " | ".join(header) + " |",
             "|" + "|".join("---" if i == 0 else "---:" for i in range(len(header))) + "|"]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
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
    out.append(table("Table G1. GEO-PUB/1 test populations (simulated; counts are observations)",
                     ["Condition", "Groups", "Known", *[CLASS[c] for c in labels], "Unknown",
                      *[FAMILY[f] for f in families]],
                     [[CONDITION[c], first[c]["n_groups"], first[c]["n_known"],
                       *[first[c]["known_per_class"][x] for x in labels], first[c]["n_unknown"],
                       *[first[c]["unknown_per_family"][f] for f in families]] for c in CONDITION]))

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
    out.append(table("Table G5. Open-set scores of the primary arm on the in-distribution test, pooled unknown mixture (unknown positive)",
                     ["Score", "AUROC", "AUPR", "FPR at 95 % TPR", "OSCR", "Known acceptance", "Unknown rejection"],
                     [[NAMES[m], ci(block[f"{m}|pooled|auroc"]), spread([x[m]["pooled"]["aupr"] for x in f]),
                       spread([x[m]["pooled"]["fpr_at_95_tpr"] for x in f]), spread([x[m]["pooled"]["oscr"] for x in f]),
                       ci(block[f"{m}|pooled|known_acceptance"]), ci(block[f"{m}|pooled|unknown_rejection"])]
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
    out.append(table("Table G11. Pre-declared paired arm contrasts on the in-distribution test (difference of seed means)",
                     ["Contrast", "Accuracy", *[f"AUROC {NAMES[m]}" for m in scorers]],
                     [[name.replace("-", " − "), signed(d["accuracy"]), *[signed(d[f"{m}|pooled|auroc"]) for m in scorers]]
                      for name, d in differences.items()]))

    rows = []
    for cond in CONDITION:
        b = s["seed_mean"][primary][cond]
        rows.append([CONDITION[cond], ci(b["accuracy"]), *[ci(b[f"{m}|pooled|known_acceptance"]) for m in scorers]])
    out.append(table("Table G12. Primary arm under payload shift: accuracy and known acceptance at the threshold frozen on nominal calibration data (target 0.95)",
                     ["Condition", "Accuracy", *[f"Acceptance {NAMES[m]}" for m in scorers]], rows))
    out.append(table("Table G13. Primary arm under payload shift: pooled AUROC and unknown rejection",
                     ["Condition", *[f"AUROC {NAMES[m]}" for m in scorers], *[f"Rejection {NAMES[m]}" for m in scorers]],
                     [[CONDITION[c], *[ci(s["seed_mean"][primary][c][f"{m}|pooled|auroc"], 2) for m in scorers],
                       *[ci(s["seed_mean"][primary][c][f"{m}|pooled|unknown_rejection"], 2) for m in scorers]]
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--geo", type=Path, required=True)
    parser.add_argument("--fiot", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    blocks = geo_tables(json.loads(args.geo.read_text())) + fiot_tables(json.loads(args.fiot.read_text()))
    args.out.write_text("# Generated tables (do not edit; see research/geo_pub/tables.py)\n\n" + "\n".join(blocks))
    print(f"wrote {len(blocks)} tables to {args.out}")


if __name__ == "__main__":
    main()
