#!/usr/bin/env bash
# PANO / DASHBOARD: run the read-only GEO-PUB training dashboard `final_project/demo/pano_app.py`
# (streamlit) with the local `.venv_demo` (created by kur.sh) and open it in the default browser at
# http://127.0.0.1:8501. The page shows the bundled training records only (per-epoch loss and
# val-select macro-F1, selected epoch, recorded hashes and runtimes); it trains nothing, starts
# nothing else and writes no file. The server listens on 127.0.0.1 only; nothing is downloaded and
# usage statistics are off. Stop it with Ctrl+C.
# Exit codes: 2 final_project not found, 3 .venv_demo missing, 4 streamlit not importable (run kur.sh),
# otherwise streamlit's own exit code after the server stopped.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PY="$HERE/.venv_demo/bin/python"
URL="http://127.0.0.1:8501"

if [ -f "$HERE/final_project/demo/pano_app.py" ]; then
    FP="$HERE/final_project"
elif [ -f "$HERE/../final_project/demo/pano_app.py" ]; then
    FP="$(cd "$HERE/.." && pwd)/final_project"
else
    echo "ERROR: final_project was not found next to this script or one level up." >&2
    echo "  looked for: $HERE/final_project/demo/pano_app.py" >&2
    echo "         and: $HERE/../final_project/demo/pano_app.py" >&2
    echo "  Keep this folder next to final_project (bundle) or inside the repository checkout." >&2
    exit 2
fi

if [ ! -x "$VENV_PY" ]; then
    echo "ERROR: the demo environment $HERE/.venv_demo does not exist." >&2
    echo "  Run kur.sh once first (it needs an internet connection), then run this script again." >&2
    exit 3
fi

if ! "$VENV_PY" -c 'import streamlit' >/dev/null 2>&1; then
    echo "ERROR: streamlit is not installed in $HERE/.venv_demo." >&2
    echo "  Run kur.sh again (it installs streamlit==1.65.0 after the demo packages; it needs an internet" >&2
    echo "  connection and must end with exit code 0), then run this script again." >&2
    exit 4
fi

echo "final_project: $FP"
echo "python:        $VENV_PY"
echo "command:       python -m streamlit run demo/pano_app.py --server.address 127.0.0.1 --server.port 8501"
echo
echo "The dashboard opens in the browser at $URL"
echo "  If no browser window appears, type that address into the browser yourself."
echo "  To stop the server: press Ctrl+C in this terminal."
echo "----------------------------------------------------------------------"
set +e
PYTHONUTF8=1 MPLBACKEND=Agg "$VENV_PY" -m streamlit run "$FP/demo/pano_app.py" \
    --server.address 127.0.0.1 --server.port 8501 --server.headless false \
    --server.showEmailPrompt false --browser.gatherUsageStats false
RC=$?
set -e
echo "----------------------------------------------------------------------"
echo "RESULT: dashboard server stopped (exit code $RC)."
echo "  If it stopped at once with 'Port 8501 is not available', close the other dashboard or change"
echo "  8501 in this file (both --server.port and URL) and run it again."
exit "$RC"
