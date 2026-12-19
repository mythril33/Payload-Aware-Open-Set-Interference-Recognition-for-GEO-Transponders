@echo off
rem PANO / DASHBOARD: run the read-only GEO-PUB training dashboard final_project\demo\pano_app.py
rem (streamlit) with the local .venv_demo and open it in the default browser at http://127.0.0.1:8501.
rem The page shows the bundled training records only (per-epoch loss and val-select macro-F1, selected
rem epoch, recorded hashes and runtimes). It trains nothing, starts nothing else and writes no file.
rem Needs the .venv_demo created by KUR.bat with streamlit installed (KUR.bat exit code 0).
rem Network: the server listens on 127.0.0.1 only; nothing is downloaded, usage statistics are off.
rem Stop: press Ctrl+C in this window (answer Y to "Terminate batch job") or close the window.
rem Exit codes: 2 final_project not found, 3 .venv_demo missing, 4 streamlit not importable (run KUR.bat),
rem otherwise streamlit's own exit code after the server stopped.
setlocal
set "RC=0"
set "HERE=%~dp0"
set "VENV_PY=%HERE%.venv_demo\Scripts\python.exe"
set "URL=http://127.0.0.1:8501"

rem locate final_project: next to this file (extracted bundle) or one level up (repository checkout)
set "FP="
if exist "%HERE%final_project\demo\pano_app.py" set "FP=%HERE%final_project"
if not defined FP if exist "%HERE%..\final_project\demo\pano_app.py" for %%I in ("%HERE%..\final_project") do set "FP=%%~fI"
if not defined FP goto :no_fp
if not exist "%VENV_PY%" goto :no_venv
"%VENV_PY%" -c "import streamlit" >nul 2>nul
if errorlevel 1 goto :no_streamlit
echo final_project: "%FP%"
echo python:        "%VENV_PY%"
echo command:       python -m streamlit run demo\pano_app.py --server.address 127.0.0.1 --server.port 8501
echo.
echo The dashboard opens in the browser at %URL%
echo   If no browser window appears, type that address into the browser yourself.
echo   To stop the server: press Ctrl+C here (then Y) or close this window.
echo ----------------------------------------------------------------------
set "PYTHONUTF8=1"
set "MPLBACKEND=Agg"
"%VENV_PY%" -m streamlit run "%FP%\demo\pano_app.py" --server.address 127.0.0.1 --server.port 8501 --server.headless false --server.showEmailPrompt false --browser.gatherUsageStats false
set "RC=%ERRORLEVEL%"
echo ----------------------------------------------------------------------
echo RESULT: dashboard server stopped (exit code %RC%).
echo   If it stopped at once with "Port 8501 is not available", close the other dashboard window
echo   or change 8501 in this file (both --server.port and URL) and run it again.
goto :end

:no_fp
echo ERROR: final_project was not found.
echo   looked for: "%HERE%final_project\demo\pano_app.py"
echo          and: "%HERE%..\final_project\demo\pano_app.py"
echo   Keep this folder next to final_project (bundle) or inside the repository checkout.
set "RC=2"
goto :end

:no_venv
echo ERROR: the demo environment "%HERE%.venv_demo" does not exist.
echo   Double-click KUR.bat once first (it needs an internet connection), then run this file again.
set "RC=3"
goto :end

:no_streamlit
echo ERROR: streamlit is not installed in "%HERE%.venv_demo".
echo   Double-click KUR.bat again (it installs streamlit==1.65.0 after the demo packages; it needs an
echo   internet connection and must end with exit code 0), then run this file again.
set "RC=4"
goto :end

:end
echo.
echo (exit code %RC%) Press any key to close this window.
pause >nul
exit /b %RC%
