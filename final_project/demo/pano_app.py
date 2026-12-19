#!/usr/bin/env python3
"""Standalone Streamlit entry point for the "GEO-PUB training" page inside the final_project package.

Run from any current directory::

    python -m pip install -r demo/requirements_pano.txt
    python -m streamlit run demo/pano_app.py --server.address 127.0.0.1 --server.port 8501

The page itself is the repository's dashboard page ``dashboard/ui/geo_pub.py`` (a byte copy under
``final_project/dashboard/``); this file only prepares the import paths and the default run
directories and adds an explanatory block above the page. It is read-only: nothing is trained,
started or written. No torch import.

The byte-copied ``dashboard/geodash/paths.py`` resolves its repository root two levels above itself,
so inside the package every repository-relative path (``src/``, ``configs/``, ``research/geo_pub/``,
``docs/results/geo_pub_<n>/FREEZE.json``) is resolved below ``final_project/``.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]          # final_project/
BUNDLED_RUNS = {
    "GEO_PUB_RUN_DIR": PACKAGE / "demo" / "pano_runs" / "geo-pub-1",
    "GEO_PUB2_RUN_DIR": PACKAGE / "demo" / "pano_runs" / "geo-pub-2",
}

for entry in (PACKAGE / "dashboard", PACKAGE / "src", PACKAGE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

# Bundled training records are the default only while the variable is unset or empty, so a user
# who has a complete run directory can point the page at it before starting Streamlit.
for variable, bundled in BUNDLED_RUNS.items():
    if not os.environ.get(variable, "").strip():
        os.environ[variable] = str(bundled)

os.environ.setdefault("MPLBACKEND", "Agg")              # before matplotlib is imported by the page

import streamlit as st  # noqa: E402

st.set_page_config(page_title="GEO-PUB training (final project package)", layout="wide")

EXPLANATION = f"""
**What this page shows.** For every fit of GEO-PUB/1 (18 fits) or GEO-PUB/2 (6 fits): the per-epoch
training loss and validation-select macro-F1 curves of the selected arm, the selected epoch (0-based,
as stored), the recorded SHA-256 hashes, the recorded run environment (python, numpy, torch, thread
count), and whether each fit equals the committed `FREEZE.json`. Test observations, score values and
thresholds are never shown.

**Bundled run directories hold training records only.** `demo/pano_runs/geo-pub-1` and
`demo/pano_runs/geo-pub-2` contain `FREEZE.json` and `fits/<arm>-s<seed>/freeze.json` of the original
paper runs. `model.pt`, `train_outputs.npz` and the score tables are deliberately not shipped:
weights are not redistributed, and the score tables live in `results/raw_seed_outputs/`. Because the
checkpoint files are absent, every fit reads `missing (model.pt and train_outputs.npz absent;
checkpoint hash equal)` and the badge says `0/N checkpoints match`: nothing was re-hashed, the recorded
hashes equal the committed ones. It does not mean that anything differs. In the details expander the
second table ("This checkout compared with the committed code identity") reads `DIFFERENT` for the
`research/geo_pub package`: analysis-only files (audit, figures, tables) were edited after the freeze and
analyze2, devcheck, posthoc were added later; none of the training-relevant files (run.py, data.py,
scores.py, `__init__.py`) differ. That line describes the code copy in this package, not the run
directory. The expander shows no score-table row: the package copy of the committed record
(`docs/results/geo_pub_<n>/`) has no `scores/` directory. With a complete run directory and all fits
`same` the page shows the green `18/18 checkpoints match` badge (`6/6` for GEO-PUB/2) and no result line
(the `RESULT:` line appears only when some fit is not `same`); the expander then lists the note
`score tables without a committed counterpart: ...` because the run's score tables have nothing to be
compared with inside the package. The comparison's internal `bit_identical` flag stays False in the
package for the same reason, but the page does not display it.

**Using a complete run directory.** Type its path in "Run directory", or set `GEO_PUB_RUN_DIR` /
`GEO_PUB2_RUN_DIR` before starting Streamlit (the bundled records are used only while these variables
are unset or empty). Currently: `GEO_PUB_RUN_DIR={os.environ['GEO_PUB_RUN_DIR']}`,
`GEO_PUB2_RUN_DIR={os.environ['GEO_PUB2_RUN_DIR']}`.

**Read-only.** The page starts no process, trains nothing and writes no file.
"""

with st.expander("About this page (final project package)", expanded=True):
    st.info(EXPLANATION)

from ui import geo_pub  # noqa: E402  (final_project/dashboard/ui/geo_pub.py, byte copy)

geo_pub.render()
