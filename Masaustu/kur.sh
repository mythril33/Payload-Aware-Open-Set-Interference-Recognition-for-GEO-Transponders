#!/usr/bin/env bash
# KUR / INSTALL: create the local demo environment `.venv_demo` next to this script and
# install the three demo packages (numpy, scipy, matplotlib; no torch) from PyPI.
# This is the only launcher that uses the network. Run it once; it is safe to run again.
# Works on Linux and macOS. Exit codes: 0 ok, 2 final_project not found, 3 Python 3.12+ missing,
# 4 venv creation failed, 5 pip install failed.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV="$HERE/.venv_demo"
PINS="numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2"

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

# 2. find a Python 3.12+ interpreter (the pinned numpy/scipy wheels need >= 3.12)
PY=""
for candidate in python3 python3.13 python3.12 python; do
    if command -v "$candidate" >/dev/null 2>&1 \
       && "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' >/dev/null 2>&1; then
        PY="$candidate"
        break
    fi
done
if [ -z "$PY" ]; then
    echo "ERROR: no Python 3.12 or newer was found on PATH (tried python3, python3.13, python3.12, python)." >&2
    echo "  Install Python 3.12 or newer from https://www.python.org/downloads/ (or your package manager)" >&2
    echo "  and run this script again. The pinned packages ($PINS) need Python >= 3.12." >&2
    exit 3
fi
echo "python: $("$PY" -c 'import sys; print(sys.executable, sys.version.split()[0])')"

# 3. create the venv if it does not exist yet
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

echo
echo "versions in .venv_demo:"
"$VENV/bin/python" -c 'import sys, numpy, scipy, matplotlib; print("  python", sys.version.split()[0]); print("  numpy", numpy.__version__); print("  scipy", scipy.__version__); print("  matplotlib", matplotlib.__version__)'
echo
echo "INSTALL DONE. Next: run demo_calistir.sh (demo) or sekiller.sh (figures)."
