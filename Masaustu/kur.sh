#!/usr/bin/env bash
# KUR / INSTALL: create the local demo environment `.venv_demo` next to this script and
# install the three demo packages (numpy, scipy, matplotlib; no torch) from PyPI, then
# streamlit==1.65.0 for the dashboard launcher pano.sh (the demo and the figures do not need it); the
# second pip command restates the three demo pins so that it cannot move them.
# The demo packages need Python 3.12 or newer. The dashboard packages need a 64-bit Python 3.12,
# 3.13 or 3.14: pyarrow, a streamlit dependency, publishes prebuilt wheels only for those (checked
# on PyPI 2026-12-20); on any other Python pip would try to compile pyarrow from source and fail.
# This script therefore prefers python3.13 / python3.12 / python3.14 over the newest Python, installs
# the dashboard packages with --only-binary=:all: (never a source build), and skips that step with
# a clear message when the environment's Python cannot have prebuilt wheels.
# This is the only launcher that uses the network. Run it once; it is safe to run again.
# Works on Linux and macOS. Exit codes: 0 ok, 2 final_project not found, 3 Python 3.12+ missing,
# 4 venv creation failed, 5 pip install of the demo packages failed, 6 demo packages installed
# but the streamlit install failed or was skipped (pano.sh will not work; demo_calistir.sh and
# sekiller.sh do work).
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$HERE/.venv_demo"
PINS="numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2"
# keep PANO_PINS equal to final_project/demo/requirements_pano.txt (checked by the repository tests)
PANO_PINS="streamlit==1.65.0"
# Python that can run the dashboard: 64-bit, version 3.12 to 3.14 (prebuilt pyarrow wheels)
PANO_OK='import sys, struct; ok = (3, 12) <= sys.version_info[:2] <= (3, 14) and struct.calcsize("P") == 8; sys.exit(0 if ok else 1)'
DEMO_OK='import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)'
RC=0
PANO_SKIPPED=0

# 1. locate final_project: next to this script (extracted bundle) or one level up (repository checkout)
if [ -f "$HERE/final_project/demo/run_demo.py" ]; then
    FP="$HERE/final_project"
elif [ -f "$HERE/../final_project/demo/run_demo.py" ]; then
    FP="$(cd "$HERE/.." && pwd)/final_project"
else
    echo "ERROR: final_project was not found." >&2
    echo "  looked for: $HERE/final_project/demo/run_demo.py" >&2
    echo "         and: $HERE/../final_project/demo/run_demo.py" >&2
    echo "  Keep this folder next to final_project (bundle) or inside the repository checkout." >&2
    exit 2
fi
echo "final_project: $FP"

# 2. find a Python: first one that can also run the dashboard (python3.13, python3.12, python3.14),
#    then any Python 3.12+ (the pinned numpy/scipy wheels need >= 3.12)
PY=""
for candidate in python3.13 python3.12 python3.14; do
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c "$PANO_OK" >/dev/null 2>&1; then
        PY="$candidate"
        break
    fi
done
if [ -z "$PY" ]; then
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c "$DEMO_OK" >/dev/null 2>&1; then
            PY="$candidate"
            break
        fi
    done
fi
if [ -z "$PY" ]; then
    echo "ERROR: no Python 3.12 or newer was found on PATH (tried python3.13, python3.12, python3.14, python3, python)." >&2
    echo "  Install Python 3.13 from https://www.python.org/downloads/ (or your package manager)" >&2
    echo "  and run this script again. The pinned packages ($PINS) need Python >= 3.12." >&2
    exit 3
fi
echo "python: $("$PY" -c 'import sys; print(sys.executable, sys.version.split()[0])')"

# 3. create the venv if it does not exist yet; recreate it when it cannot run the dashboard but the
#    Python found above can (the folder is this script's own, created by an earlier run)
if [ -x "$VENV/bin/python" ] && ! "$VENV/bin/python" -c "$PANO_OK" >/dev/null 2>&1 \
   && "$PY" -c "$PANO_OK" >/dev/null 2>&1; then
    echo "the existing $VENV uses a Python without prebuilt dashboard wheels; recreating it with $PY ..."
    rm -rf "$VENV"
fi
if [ ! -x "$VENV/bin/python" ]; then
    echo "creating $VENV ..."
    if ! "$PY" -m venv "$VENV"; then
        echo "ERROR: could not create the virtual environment at $VENV." >&2
        echo "  On Debian/Ubuntu install the venv module first: sudo apt install python3-venv" >&2
        exit 4
    fi
else
    echo "using existing $VENV"
fi

# 4. install the pinned demo packages (PyPI; the only network access of these launchers)
echo "installing: $PINS"
# shellcheck disable=SC2086
if ! "$VENV/bin/python" -m pip install --disable-pip-version-check $PINS; then
    echo "ERROR: pip install failed. Check the internet connection and run this script again." >&2
    exit 5
fi

# 5. install the dashboard package for pano.sh; a failure here keeps the demo and the figures usable
if "$VENV/bin/python" -c "$PANO_OK" >/dev/null 2>&1; then
    echo "installing: $PANO_PINS   (dashboard, pano.sh; $PINS restated so pip keeps them; prebuilt wheels only)"
    # shellcheck disable=SC2086
    if ! "$VENV/bin/python" -m pip install --disable-pip-version-check --only-binary=:all: $PANO_PINS $PINS; then
        RC=6
    fi
else
    echo "skipping: $PANO_PINS   (this Python has no prebuilt pyarrow wheels; see the WARNING below)"
    RC=6
    PANO_SKIPPED=1
fi

echo
echo "versions in .venv_demo:"
"$VENV/bin/python" -c 'import sys, struct, platform, numpy, scipy, matplotlib; print("  python", sys.version.split()[0], str(struct.calcsize("P") * 8) + "-bit", platform.machine()); print("  numpy", numpy.__version__); print("  scipy", scipy.__version__); print("  matplotlib", matplotlib.__version__)'
if ! "$VENV/bin/python" -c 'import streamlit; print("  streamlit", streamlit.__version__)' 2>/dev/null; then
    echo "  streamlit: not installed (pano.sh will not work)"
fi
echo
if [ "$RC" -eq 6 ]; then
    if [ "$PANO_SKIPPED" -eq 1 ]; then
        echo "WARNING: the dashboard packages were NOT installed. The dashboard launcher pano.sh will NOT work." >&2
        echo "  Reason: the Python in .venv_demo is not a 64-bit Python 3.12, 3.13 or 3.14. pyarrow, a streamlit" >&2
        echo "  dependency, has prebuilt wheels only for those; any other Python would need a C++ compiler." >&2
    else
        echo "WARNING: pip install of $PANO_PINS failed. The dashboard launcher pano.sh will NOT work." >&2
        echo "  If pip reported 'No matching distribution' or a pyarrow build error, the Python in .venv_demo" >&2
        echo "  has no prebuilt wheels: it must be a 64-bit Python 3.12, 3.13 or 3.14. Otherwise check the" >&2
        echo "  internet connection." >&2
    fi
    echo "  demo_calistir.sh (demo) and sekiller.sh (figures) DO work: their packages are installed." >&2
    echo "  Fix: install Python 3.13 (python.org, Homebrew python@3.13 or your package manager), then run" >&2
    echo "  this script again; it finds python3.13 and recreates .venv_demo with it." >&2
    exit 6
fi
echo "INSTALL DONE. Next: run demo_calistir.sh (demo), sekiller.sh (figures) or pano.sh (dashboard)."
