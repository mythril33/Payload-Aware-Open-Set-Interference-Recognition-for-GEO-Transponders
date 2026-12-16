@echo off
rem SEKILLER / FIGURES: run python final_project\demo\run_demo.py --figures with the local .venv_demo.
rem Regenerates the GEO-PUB figures into final_project\demo\out_figures and compares them with the recorded hashes.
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
echo command:       python demo\run_demo.py --figures   (OMP_NUM_THREADS=2 PYTHONHASHSEED=0)
echo ----------------------------------------------------------------------
set "OMP_NUM_THREADS=2"
set "PYTHONHASHSEED=0"
set "PYTHONUTF8=1"
"%VENV_PY%" "%FP%\demo\run_demo.py" --figures
set "RC=%ERRORLEVEL%"
echo ----------------------------------------------------------------------
if "%RC%"=="0" goto :passed
echo RESULT: figures step FAILED with exit code %RC% (2 input mismatch, 3 output mismatch, 4 missing dependency).
echo   The committed figures are in "%FP%\figures" (see final_project\demo\fallback\README.md).
goto :end

:passed
echo RESULT: figures step passed (exit code 0).
echo   PNG files: "%FP%\demo\out_figures"
echo   A line "regenerated, hash differs (toolchain)" means the PNG bytes differ from the recorded hash
echo   but the image shape matches; the committed PNGs in final_project\figures stay the reference.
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
