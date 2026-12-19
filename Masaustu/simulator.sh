#!/usr/bin/env bash
# SIMULATOR / SIMULATOR: open the offline concept simulator
# `final_project/demo/simulator/geo_openset_simulator.html` in the default browser (xdg-open on
# Linux, open on macOS; if neither exists the path is printed). A single HTML file with toy data and
# simplified physics (teaching aid; none of the paper's numbers). Needs no Python and no .venv_demo.
# No network: the file is opened from disk and loads nothing else.
# Exit codes: 0 handed to the browser or path printed, 2 final_project or the HTML file not found,
# otherwise the exit code of xdg-open / open.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REL="demo/simulator/geo_openset_simulator.html"

if [ -f "$HERE/final_project/$REL" ]; then
    FP="$HERE/final_project"
elif [ -f "$HERE/../final_project/$REL" ]; then
    FP="$(cd "$HERE/.." && pwd)/final_project"
else
    echo "ERROR: the simulator file was not found." >&2
    echo "  looked for: $HERE/final_project/$REL" >&2
    echo "         and: $HERE/../final_project/$REL" >&2
    echo "  Keep this folder next to final_project (bundle) or inside the repository checkout." >&2
    exit 2
fi
HTML="$FP/$REL"

echo "final_project: $FP"
echo "opening:       $HTML"
if command -v xdg-open >/dev/null 2>&1; then
    OPENER="xdg-open"
elif command -v open >/dev/null 2>&1; then
    OPENER="open"
else
    echo "No xdg-open or open command was found. Open this file in any modern browser yourself:"
    echo "  file://$HTML"
    exit 0
fi
set +e
"$OPENER" "$HTML"
RC=$?
set -e
if [ "$RC" -ne 0 ]; then
    echo "ERROR: $OPENER exited with code $RC. Open this file in any modern browser yourself:" >&2
    echo "  file://$HTML" >&2
    exit "$RC"
fi
echo
echo "The simulator runs entirely inside the browser tab (offline, no Python). Close the tab to finish."
