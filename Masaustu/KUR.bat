@echo off
rem KUR / INSTALL: create the local demo environment .venv_demo next to this file and install
rem numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 (no torch) from PyPI, then streamlit==1.65.0
rem for the dashboard launcher PANO.bat (the demo and the figures do not need streamlit); the second
rem pip command restates the three demo pins so that it cannot move them.
rem The demo packages need Python 3.12 or newer. The dashboard packages need a 64-bit (AMD64)
rem Python 3.12, 3.13 or 3.14: pyarrow, a streamlit dependency, publishes prebuilt Windows wheels
rem only for those (checked on PyPI 2026-12-20); on any other Python pip would try to compile
rem pyarrow from source and fail (CMake, nmake, no C compiler). This file therefore prefers
rem "py -3.13", "py -3.12", "py -3.14" over the newest Python, installs the dashboard packages
rem with --only-binary=:all: (never a source build), and skips that step with a clear message
rem when the environment's Python cannot have prebuilt wheels.
rem This is the only launcher that uses the network. Run it once; running it again is safe.
rem Exit codes: 0 ok, 2 final_project not found, 3 Python 3.12 or newer missing,
rem 4 venv creation failed, 5 pip install of the demo packages failed,
rem 6 demo packages installed but the streamlit install failed or was skipped (PANO.bat will not
rem   work; DEMO_CALISTIR.bat and SEKILLER.bat do work).
setlocal
set "RC=0"
set "HERE=%~dp0"
set "VENV=%HERE%.venv_demo"
set "PINS=numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2"
rem keep PANO_PINS equal to final_project\demo\requirements_pano.txt (checked by the repository tests)
set "PANO_PINS=streamlit==1.65.0"
rem Python that can run the dashboard: 64-bit AMD64, version 3.12 to 3.14 (prebuilt pyarrow wheels)
set "PANO_OK=import sys, struct, platform; ok = (3, 12) <= sys.version_info[:2] <= (3, 14) and struct.calcsize('P') == 8 and platform.machine().upper() in ('AMD64', 'X86_64'); sys.exit(0 if ok else 1)"
set "DEMO_OK=import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)"

rem locate final_project: next to this file (extracted bundle) or one level up (repository checkout)
set "FP="
if exist "%HERE%final_project\demo\run_demo.py" set "FP=%HERE%final_project"
if not defined FP if exist "%HERE%..\final_project\demo\run_demo.py" for %%I in ("%HERE%..\final_project") do set "FP=%%~fI"
if not defined FP goto :no_fp
echo final_project: "%FP%"

rem find Python: first one that can also run the dashboard (py -3.13, py -3.12, py -3.14),
rem then any Python 3.12 or newer ("py -3", then "python")
set "PY="
py -3.13 -c "%PANO_OK%" >nul 2>nul
if not errorlevel 1 set "PY=py -3.13"
if defined PY goto :py_ok
py -3.12 -c "%PANO_OK%" >nul 2>nul
if not errorlevel 1 set "PY=py -3.12"
if defined PY goto :py_ok
py -3.14 -c "%PANO_OK%" >nul 2>nul
if not errorlevel 1 set "PY=py -3.14"
if defined PY goto :py_ok
py -3 -c "%DEMO_OK%" >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if defined PY goto :py_ok
python -c "%DEMO_OK%" >nul 2>nul
if not errorlevel 1 set "PY=python"
if not defined PY goto :no_py
:py_ok
%PY% -c "import sys; print('python:', sys.executable, sys.version.split()[0])"

rem create the venv if it does not exist yet; recreate it when it cannot run the dashboard
rem but the Python found above can (the folder is this launcher's own, created by an earlier run)
if not exist "%VENV%\Scripts\python.exe" goto :venv_create
"%VENV%\Scripts\python.exe" -c "%PANO_OK%" >nul 2>nul
if not errorlevel 1 goto :venv_ok
%PY% -c "%PANO_OK%" >nul 2>nul
if errorlevel 1 goto :venv_ok
echo the existing "%VENV%" uses a Python without prebuilt dashboard wheels; recreating it with %PY% ...
rmdir /s /q "%VENV%"
if exist "%VENV%\Scripts\python.exe" goto :venv_failed
:venv_create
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
"%VENV%\Scripts\python.exe" -c "%PANO_OK%" >nul 2>nul
if errorlevel 1 goto :pano_skip
echo installing: %PANO_PINS%   (dashboard, PANO.bat; %PINS% restated so pip keeps them; prebuilt wheels only)
"%VENV%\Scripts\python.exe" -m pip install --disable-pip-version-check --only-binary=:all: %PANO_PINS% %PINS%
if errorlevel 1 set "RC=6"
goto :versions
:pano_skip
echo skipping: %PANO_PINS%   (this Python has no prebuilt pyarrow wheels; see the WARNING below)
set "RC=6"
set "PANO_SKIPPED=1"

:versions
echo.
echo versions in .venv_demo:
"%VENV%\Scripts\python.exe" -c "import sys, struct, platform, numpy, scipy, matplotlib; print('  python', sys.version.split()[0], str(struct.calcsize('P') * 8) + '-bit', platform.machine()); print('  numpy', numpy.__version__); print('  scipy', scipy.__version__); print('  matplotlib', matplotlib.__version__)"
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
echo ERROR: no Python 3.12 or newer was found (tried "py -3.13", "py -3.12", "py -3.14", "py -3" and "python").
echo   Install the 64-bit Python 3.13 from https://www.python.org/downloads/windows/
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
if defined PANO_SKIPPED goto :pano_skipped_msg
echo WARNING: pip install of %PANO_PINS% failed. The dashboard launcher PANO.bat will NOT work.
echo   If pip reported "No matching distribution" or a pyarrow build error, the Python in .venv_demo
echo   has no prebuilt wheels: it must be a 64-bit Python 3.12, 3.13 or 3.14. Otherwise check the
echo   internet connection.
goto :pano_fix
:pano_skipped_msg
echo WARNING: the dashboard packages were NOT installed. The dashboard launcher PANO.bat will NOT work.
echo   Reason: the Python in .venv_demo is not a 64-bit Python 3.12, 3.13 or 3.14. pyarrow, a streamlit
echo   dependency, has prebuilt Windows wheels only for those; any other Python would need a C++ compiler.
:pano_fix
echo   DEMO_CALISTIR.bat (demo) and SEKILLER.bat (figures) DO work: their packages are installed.
echo   Fix: install the 64-bit Python 3.13 from https://www.python.org/downloads/windows/ ("Windows installer
echo   (64-bit)"), then run this file again; it finds "py -3.13" and recreates .venv_demo with it.
goto :end

:end
echo.
echo (exit code %RC%) Press any key to close this window.
pause >nul
exit /b %RC%
