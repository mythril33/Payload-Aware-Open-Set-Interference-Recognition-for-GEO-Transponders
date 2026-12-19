# demo/pano_runs: training records of the original GEO-PUB runs (records only)

These two directories are what `demo/pano_app.py` (the "GEO-PUB training" page) opens by default.

| Directory | Protocol | Files | Source |
|---|---|---|---|
| `geo-pub-1/` | GEO-PUB/1 | `FREEZE.json` + `fits/<arm>-s<seed>/freeze.json` for the 18 fits (A40, A40x80, A160, A320, M320, N320 x seeds 0, 1, 2) | byte copies from the original paper run directory `/opt/runs/geo-pub` on the machine that produced the paper |
| `geo-pub-2/` | GEO-PUB/2 | `FREEZE.json` + `fits/<arm>-s<seed>/freeze.json` for the 6 fits (A320, L320 x seeds 0, 1, 2) | byte copies from `/opt/runs/geo-pub2` |

Every file is a byte copy; its SHA-256 is pinned in `build_package.py` (`EXTERNAL_COPIES`) and
checked by `python final_project/build_package.py --check`.

## What is deliberately absent

* `fits/*/model.pt` (checkpoints) and `fits/*/train_outputs.npz`: weights are not redistributed
  (binding repository rule, see `checkpoints/README.md`); the frozen records carry their SHA-256.
* `scores/*.npz`: the per-observation score tables are shipped once, under
  `results/raw_seed_outputs/geo_pub_<n>/scores/`, not a second time here.
* `data/`, `devfits/` (GEO-PUB/1 only; the E40 / W16 development fits) and the `test_started` marker:
  generated observations and development fits stay outside Git.

Consequence on the page: every fit reads `missing (model.pt and train_outputs.npz absent; checkpoint
hash equal)`, the badges read `0/18 checkpoints match the committed FREEZE.json` (`0/6` for GEO-PUB/2)
and `18 fits: model.pt or train_outputs.npz absent, not hashed (recorded hash only)`, and the warning
line reads `RESULT: 0/18 fits reproduced bit for bit; 0 DIFFERENT, 18 MISSING ...`. This is the frozen
page's wording for "nothing was re-hashed because the files are absent"; the recorded hashes are
equal to the committed ones. It does not mean that anything differs.

## Equalities

* `geo-pub-1/FREEZE.json` is byte-identical to `results/raw_seed_outputs/geo_pub_1/FREEZE.json`
  and to `docs/results/geo_pub_1/FREEZE.json` (both byte copies of the repository's committed
  record); likewise `geo-pub-2/FREEZE.json` for GEO-PUB/2.
* The `fits/` directory names equal the keys of `FREEZE.json["fits"]`.

## Keys of `fits/<fit>/freeze.json`

`arm`, `seed`, `train_config`, `checkpoint_sha256`, `train_outputs_sha256`, `thresholds`,
`calibration_acceptance`, `partitions`, `best_epoch`, `best_val_macro_f1`, `history`,
`n_parameters`, `runtime`. `history` is the per-epoch list of `{epoch, train_loss, val_macro_f1}`
(the training curves of the page; not stored in the committed `FREEZE.json`); `best_epoch` is the
selected epoch (0-based); `thresholds` and `calibration_acceptance` are the frozen per-fit values
(compared for equality by the page, never displayed); `partitions` holds the train / selection /
calibration sample and group counts; `runtime` records python, numpy, torch and thread count.
