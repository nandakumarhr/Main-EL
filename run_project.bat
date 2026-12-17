@echo off
REM ==========================================================================
REM  Run menu for Windows (run setup.bat once before using this)
REM ==========================================================================
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Project is not set up yet. Please run setup.bat first.
    pause
    exit /b 1
)

:menu
echo.
echo ==========================================================================
echo   Adaptive, Grid-Safe Decentralized Energy Trading - RUN MENU
echo ==========================================================================
echo   1. Run full simulation (main.py) - regenerates all CSVs and graphs
echo   2. Open web dashboard (Streamlit, http://localhost:8501)
echo   3. Run automated tests (pytest)
echo   4. Exit
echo.
set "choice="
set /p choice="Enter choice (1-4): "

if "%choice%"=="1" (
    ".venv\Scripts\python.exe" main.py
    goto menu
)
if "%choice%"=="2" (
    echo Starting dashboard... press Ctrl+C in this window to stop it.
    ".venv\Scripts\python.exe" -m streamlit run app.py
    goto menu
)
if "%choice%"=="3" (
    ".venv\Scripts\python.exe" -m pytest -v
    goto menu
)
if "%choice%"=="4" goto end
echo Invalid choice.
goto menu

:end
endlocal

