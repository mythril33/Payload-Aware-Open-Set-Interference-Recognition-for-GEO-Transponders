@echo off
rem KUR / INSTALL: create the local demo environment .venv_demo next to this file and install
rem numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 (no torch) from PyPI, then streamlit==1.65.0
rem for the dashboard launcher PANO.bat (the demo and the figures do not need streamlit); the second
rem pip command restates the three demo pins so that it cannot move them.
rem This is the only launcher that uses the network. Run it once; running it again is safe.
rem Exit codes: 0 ok, 2 final_project not found, 3 Python 3.12 or newer missing,
rem 4 venv creation failed, 5 pip install of the demo packages failed,
rem 6 demo packages installed but the streamlit install failed (PANO.bat will not work;
rem   DEMO_CALISTIR.bat and SEKILLER.bat do work).
setlocal
set "RC=0"
set "HERE=%~dp0"
set "VENV=%HERE%.venv_demo"
set "PINS=numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2"
rem keep PANO_PINS equal to final_project\demo\requirements_pano.txt (checked by the repository tests)
set "PANO_PINS=streamlit==1.65.0"

rem locate final_project: next to this file (extracted bundle) or one level up (repository checkout)
set "FP="
if exist "%HERE%final_project\demo\run_demo.py" set "FP=%HERE%final_project"
if not defined FP if exist "%HERE%..\final_project\demo\run_demo.py" for %%I in ("%HERE%..\final_project") do set "FP=%%~fI"
if not defined FP goto :no_fp
echo final_project: "%FP%"

rem find Python 3.12 or newer: the python.org launcher "py -3" first, then "python"
set "PY="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto :py_ok
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>nul
if not errorlevel 1 set "PY=python"
if not defined PY goto :no_py
:py_ok
%PY% -c "import sys; print('python:', sys.executable, sys.version.split()[0])"

rem create the venv if it does not exist yet
if exist "%VENV%\Scripts\python.exe" goto :venv_ok
echo creating "%VENV%" ...
%PY% -m venv "%VENV%"
if errorlevel 1 goto :venv_failed
goto :venv_ready
:venv_ok
echo using existing "%VENV%"
:venv_ready

rem install the pinned demo packages (PyPI; the only network access of these launchers)
echo installing: %PINS%
"%VENV%\Scripts\python.exe" -m pip install --disable-pip-version-check %PINS%
if errorlevel 1 goto :pip_failed

rem install the dashboard package for PANO.bat; a failure here keeps the demo and the figures usable
echo installing: %PANO_PINS%   (dashboard, PANO.bat; %PINS% restated so pip keeps them)
"%VENV%\Scripts\python.exe" -m pip install --disable-pip-version-check %PANO_PINS% %PINS%
if errorlevel 1 set "RC=6"

echo.
echo versions in .venv_demo:
"%VENV%\Scripts\python.exe" -c "import sys, numpy, scipy, matplotlib; print('  python', sys.version.split()[0]); print('  numpy', numpy.__version__); print('  scipy', scipy.__version__); print('  matplotlib', matplotlib.__version__)"
"%VENV%\Scripts\python.exe" -c "import streamlit; print('  streamlit', streamlit.__version__)" 2>nul
if errorlevel 1 echo   streamlit: not installed (PANO.bat will not work)
echo.
if "%RC%"=="6" goto :pano_failed
echo INSTALL DONE. Next: double-click DEMO_CALISTIR.bat (demo), SEKILLER.bat (figures) or PANO.bat (dashboard).
goto :end

:no_fp
echo ERROR: final_project was not found.
echo   looked for: "%HERE%final_project\demo\run_demo.py"
echo          and: "%HERE%..\final_project\demo\run_demo.py"
echo   Keep this folder next to final_project (bundle) or inside the repository checkout.
set "RC=2"
goto :end

:no_py
echo ERROR: no Python 3.12 or newer was found (tried "py -3" and "python").
echo   Install Python 3.12 or newer from https://www.python.org/downloads/
echo   and tick "Add python.exe to PATH" in the installer, then run this file again.
echo   The pinned packages (%PINS%) need Python 3.12 or newer.
set "RC=3"
goto :end

:venv_failed
echo ERROR: could not create the virtual environment at "%VENV%".
echo   Check that the Python installation is complete (the "venv" module is part of python.org installers).
set "RC=4"
goto :end

:pip_failed
echo ERROR: pip install failed. Check the internet connection and run this file again.
set "RC=5"
goto :end

:pano_failed
echo WARNING: pip install of %PANO_PINS% failed. The dashboard launcher PANO.bat will NOT work.
echo   DEMO_CALISTIR.bat (demo) and SEKILLER.bat (figures) DO work: their packages are installed.
echo   To retry the dashboard install, check the internet connection and run this file again.
goto :end

:end
echo.
echo (exit code %RC%) Press any key to close this window.
pause >nul
exit /b %RC%
