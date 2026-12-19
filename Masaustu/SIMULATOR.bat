@echo off
rem SIMULATOR / SIMULATOR: open the offline concept simulator
rem final_project\demo\simulator\geo_openset_simulator.html in the default browser.
rem A single HTML file with toy data and simplified physics (teaching aid; none of the paper's numbers).
rem Needs no Python and no .venv_demo. No network: the file is opened from disk and loads nothing else.
rem Exit codes: 0 handed to the browser, 2 final_project or the HTML file not found,
rem 1 the "start" command could not hand the file to a browser (open the printed path yourself).
setlocal
set "RC=0"
set "HERE=%~dp0"
set "REL=demo\simulator\geo_openset_simulator.html"

rem locate final_project: next to this file (extracted bundle) or one level up (repository checkout)
set "FP="
if exist "%HERE%final_project\%REL%" set "FP=%HERE%final_project"
if not defined FP if exist "%HERE%..\final_project\%REL%" for %%I in ("%HERE%..\final_project") do set "FP=%%~fI"
if not defined FP goto :no_fp
set "HTML=%FP%\%REL%"
echo final_project: "%FP%"
echo opening:       "%HTML%"
start "" "%HTML%"
if errorlevel 1 goto :start_failed
echo.
echo The simulator runs entirely inside the browser tab (offline, no Python). Close the tab to finish.
echo   If nothing opened, open the file above in any modern browser (double-click it, or drag it in).
goto :end

:no_fp
echo ERROR: the simulator file was not found.
echo   looked for: "%HERE%final_project\%REL%"
echo          and: "%HERE%..\final_project\%REL%"
echo   Keep this folder next to final_project (bundle) or inside the repository checkout.
set "RC=2"
goto :end

:start_failed
echo ERROR: Windows could not hand the file to a browser.
echo   Open it yourself: right-click "%HTML%", "Open with", choose a browser.
set "RC=1"
goto :end

:end
echo.
echo (exit code %RC%) Press any key to close this window.
pause >nul
exit /b %RC%
