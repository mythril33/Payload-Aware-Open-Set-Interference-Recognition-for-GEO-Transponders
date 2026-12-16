@echo off
rem DEMO_CALISTIR / RUN DEMO: run python final_project\demo\run_demo.py with the local .venv_demo.
rem A passing run ends with a line starting "DEMO PASS sha256=".
rem Needs the .venv_demo created by KUR.bat. No network.
rem Exit code: the demo's own exit code (0 pass, 2 input mismatch, 3 output mismatch,
rem 4 missing dependency), or 2 if final_project is missing, 3 if .venv_demo is missing.
setlocal
set "RC=0"
set "HERE=%~dp0"
set "VENV_PY=%HERE%.venv_demo\Scripts\python.exe"

rem locate final_project: next to this file (extracted bundle) or one level up (repository checkout)
set "FP="
if exist "%HERE%final_project\demo\run_demo.py" set "FP=%HERE%final_project"
if not defined FP if exist "%HERE%..\final_project\demo\run_demo.py" for %%I in ("%HERE%..\final_project") do set "FP=%%~fI"
if not defined FP goto :no_fp
if not exist "%VENV_PY%" goto :no_venv
echo final_project: "%FP%"
echo python:        "%VENV_PY%"
echo command:       python demo\run_demo.py   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)
echo ----------------------------------------------------------------------
set "OMP_NUM_THREADS=2"
set "PYTHONHASHSEED=0"
set "PYTHONUTF8=1"
"%VENV_PY%" "%FP%\demo\run_demo.py"
set "RC=%ERRORLEVEL%"
echo ----------------------------------------------------------------------
if "%RC%"=="0" goto :passed
echo RESULT: demo FAILED with exit code %RC% (2 input mismatch, 3 output mismatch, 4 missing dependency).
echo   See final_project\demo\fallback\README.md for what to show instead.
goto :end

:passed
echo RESULT: demo passed (exit code 0).
goto :end

:no_fp
echo ERROR: final_project was not found.
echo   looked for: "%HERE%final_project\demo\run_demo.py"
echo          and: "%HERE%..\final_project\demo\run_demo.py"
echo   Keep this folder next to final_project (bundle) or inside the repository checkout.
set "RC=2"
goto :end

:no_venv
echo ERROR: the demo environment "%HERE%.venv_demo" does not exist.
echo   Double-click KUR.bat once first (it needs an internet connection), then run this file again.
set "RC=3"
goto :end

:end
echo.
echo (exit code %RC%) Press any key to close this window.
pause >nul
exit /b %RC%
