# Frozen split files (GEO-PUB/1 and GEO-PUB/2)

`frozen_split_files/` lists every scenario group that each role of the two
GEO-PUB protocols used. The files are **derived** by `export_splits.py` from
the frozen rule below; they are not a copy of a stored record, because the
protocol never wrote its group lists to disk. `export_splits.py --check`
re-derives them and confirms that they agree with the frozen evidence that
*is* stored (score tables and `FREEZE.json`).

## What the files are

| File | Content |
|---|---|
| `geo_pub_1_train.csv` | the 320 GEO-PUB/1 training groups; the `arms` column lists which arms train on the group |
| `geo_pub_1_selection.csv` | 40 validation groups used only for checkpoint selection |
| `geo_pub_1_calibration.csv` | 40 validation groups used only for threshold calibration (known classes) |
| `geo_pub_1_test_<cond>_known.csv` | known-class test groups of condition `id`, `ibo`, `bw72`, `amp_lin`, `amp_saleh` |
| `geo_pub_1_test_<cond>_unknown.csv` | test-only (unknown-family) groups of the same condition |
| `geo_pub_2_train.csv`, `_selection.csv`, `_calibration.csv` | GEO-PUB/2 development roles (same groups as GEO-PUB/1; arms `A320`, `L320`) |
| `geo_pub_2_test_id_known.csv`, `geo_pub_2_test_id_unknown.csv` | GEO-PUB/2 in-distribution test groups |
| `SPLITS.json` | one machine-readable document: all lists, the rule text, counts and the configuration values the rule used |

CSV format: header row `group_id,role,arms`, LF line endings, rows sorted by
`group_id` ascending. `arms` is a semicolon-separated list of the arms that use
the group (training rows: prefix membership per arm; selection and calibration
rows: every arm) or `-` where membership is not arm specific (test rows: every
arm is evaluated on every test group).

## The rule

Sources: `configs/geo_pub.json`, `configs/geo_pub2.json`,
`src/geosim/dataset.py` (`SPLITS`), `research/geo_pub/run.py`
(`development_parts`), `research/geo_pub/PROTOCOL.md`.

1. A scenario-group id is the A1 scenario seed. The A1 splits start at
   `train_nl` 100000 (2000 seeds), `val_nl` 200000 (300), `test_id_nl` 300000
   (500), `test_ibo` 310000, `test_bw72` 320000, `test_amp_lin` 330000,
   `test_amp_saleh` 340000 (300 each).
2. A known role takes `first_seed + offset .. first_seed + offset + n - 1`:
   GEO-PUB/1 train 101680-101999, val 200220-200299, test_id 300380-300499,
   test_ibo 310240-310299, test_bw72 320240-320299, test_amp_lin 330240-330299,
   test_amp_saleh 340240-340299. GEO-PUB/2 uses the same train and val ranges
   and test_id 300140-300259.
3. Unknown (test-only) families take `first_seed .. first_seed + n - 1`:
   GEO-PUB/1 910000-910119, 920000-920059, 930000-930059, 940000-940059,
   950000-950059; GEO-PUB/2 960000-960119.
4. An arm trains on the first `train_groups` training groups in ascending
   order (`np.unique(train seeds)[:train_groups]`): A40 and A40x80 on
   101680-101719, A160 on 101680-101839, A320/M320/N320 (and GEO-PUB/2
   A320/L320) on all 320.
5. Validation groups are permuted once with
   `numpy.random.default_rng(split_seed=0).permutation(sorted val groups)`;
   the first `ceil(80 * 0.5) = 40` are calibration, the remaining 40 are
   selection. The first five sorted calibration ids are
   200222, 200223, 200224, 200225, 200228.

## Caveat: selection and calibration ids are derived, not recorded

The GEO-PUB runs stored only the *counts* of the selection and calibration
partitions (`FREEZE.json` `fits[*].partitions`) and the group ids of the test
observations (`scores/*.npz` `test_<cond>__group`). The selection and
calibration id lists in this directory are therefore a re-execution of the
frozen rule with the frozen inputs. `--check` verifies what can be verified:

* the known and unknown group sets of every test condition equal the unique
  `test_<cond>__group` values of all 18 GEO-PUB/1 and 6 GEO-PUB/2 score tables
  (known `< 900000`, unknown `>= 900000`);
* the derived group counts equal `n_groups` of every fit's train, selection
  and calibration partition in both `FREEZE.json` files;
* the first five sorted calibration ids are the expected ones.

Whether a particular validation group was in the selection or in the
calibration half of a stored run cannot be checked against a stored list,
because none exists.

## Commands

```bash
cd final_project
OMP_NUM_THREADS=2 python splits/export_splits.py --write   # regenerate frozen_split_files/
OMP_NUM_THREADS=2 python splits/export_splits.py --check   # re-derive, compare, verify; exit 0 on success
```

Defaults read the package copies (`configs/`, `src/geosim/dataset.py`,
`results/raw_seed_outputs/geo_pub_{1,2}`). `--results-root <dir>` points the
verification at another results tree, for example the repository's
`docs/results`. Only `numpy` is required; nothing under `data/` or `/opt` is
read and torch is never imported.
