#!/usr/bin/env bash
# SEKILLER / FIGURES: run `python final_project/demo/run_demo.py --figures` with the local
# `.venv_demo` (created by kur.sh). Regenerates the GEO-PUB figures into
# final_project/demo/out_figures/ and compares them with the recorded hashes. No network.
# Exit code: the demo's own exit code, or 2 if final_project is missing, 3 if .venv_demo is missing.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PY="$HERE/.venv_demo/bin/python"

if [ -f "$HERE/final_project/demo/run_demo.py" ]; then
    FP="$HERE/final_project"
elif [ -f "$HERE/../final_project/demo/run_demo.py" ]; then
    FP="$(cd "$HERE/.." && pwd)/final_project"
else
    echo "ERROR: final_project was not found next to this script or one level up." >&2
    echo "  Keep this folder next to final_project (bundle) or inside the repository checkout." >&2
    exit 2
fi

if [ ! -x "$VENV_PY" ]; then
    echo "ERROR: the demo environment $HERE/.venv_demo does not exist." >&2
    echo "  Run kur.sh once first (it needs an internet connection), then run this script again." >&2
    exit 3
fi

echo "final_project: $FP"
echo "python:        $VENV_PY"
echo "command:       python demo/run_demo.py --figures   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)"
echo "----------------------------------------------------------------------"
set +e
OMP_NUM_THREADS=2 PYTHONHASHSEED=0 "$VENV_PY" "$FP/demo/run_demo.py" --figures
RC=$?
set -e
echo "----------------------------------------------------------------------"
if [ "$RC" -eq 0 ]; then
    echo "RESULT: figures step passed (exit code 0). PNG files: $FP/demo/out_figures/"
    echo "  A line 'regenerated, hash differs (toolchain)' means the PNG bytes differ from the recorded"
    echo "  hash but the image shape matches; the committed PNGs in final_project/figures/ stay the reference."
else
    echo "RESULT: figures step FAILED with exit code $RC." >&2
    echo "  The committed figures are in $FP/figures/ (see final_project/demo/fallback/README.md)." >&2
fi
exit "$RC"
