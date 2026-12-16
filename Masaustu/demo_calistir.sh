#!/usr/bin/env bash
# DEMO_CALISTIR / RUN DEMO: run `python final_project/demo/run_demo.py` with the local `.venv_demo`
# (created by kur.sh). No network. A passing run ends with a line starting "DEMO PASS sha256=".
# Exit code: the demo's own exit code (0 pass, 2 input mismatch, 3 output mismatch, 4 missing
# dependency), or 2 if final_project is missing, 3 if .venv_demo is missing.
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
echo "command:       python demo/run_demo.py   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)"
echo "----------------------------------------------------------------------"
set +e
OMP_NUM_THREADS=2 PYTHONHASHSEED=0 "$VENV_PY" "$FP/demo/run_demo.py"
RC=$?
set -e
echo "----------------------------------------------------------------------"
if [ "$RC" -eq 0 ]; then
    echo "RESULT: demo passed (exit code 0)."
else
    echo "RESULT: demo FAILED with exit code $RC (2 input mismatch, 3 output mismatch, 4 missing dependency)." >&2
    echo "  See final_project/demo/fallback/README.md for what to show instead." >&2
fi
exit "$RC"
