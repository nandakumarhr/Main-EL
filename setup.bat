@echo off
REM ==========================================================================
REM  One-click setup for Windows
REM  Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids
REM
REM  Double-click this file (or run "setup.bat" in a terminal).
REM  It will:
REM    1. Find Python 3.10+ on this laptop
REM    2. Create a virtual environment in .venv
REM    3. Install every required package from requirements.txt
REM    4. Run the automated tests to confirm everything works
REM ==========================================================================
setlocal
cd /d "%~dp0"

echo.
echo ==========================================================================
echo   PROJECT SETUP - Industrial Microgrid Energy Trading
echo ==========================================================================
echo.

REM ---- 1. Find Python ------------------------------------------------------
set "PY="
where py >nul 2>nul && (py -3 --version >nul 2>nul && set "PY=py -3")
if not defined PY (
    where python >nul 2>nul && (python --version >nul 2>nul && set "PY=python")
)
if not defined PY (
    echo [ERROR] Python was not found on this computer.
    echo.
    echo   Please install Python 3.10 or newer from:
    echo       https://www.python.org/downloads/
    echo   IMPORTANT: tick "Add Python to PATH" during installation.
    echo   Then run setup.bat again.
    echo.
    pause
    exit /b 1
)

%PY% -c "import sys; exit(0 if sys.version_info >= (3,10) else 1)"
if errorlevel 1 (
    echo [ERROR] Python 3.10 or newer is required. You have:
    %PY% --version
    echo   Please install a newer version from https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [1/4] Found Python:
%PY% --version

REM ---- 2. Create virtual environment --------------------------------------
if exist ".venv\Scripts\python.exe" (
    echo [2/4] Virtual environment .venv already exists - reusing it.
) else (
    echo [2/4] Creating virtual environment in .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Could not create the virtual environment.
        pause
        exit /b 1
    )
)

REM ---- 3. Install requirements ---------------------------------------------
echo [3/4] Installing required packages (needs internet, may take a few minutes) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Package installation failed. Check your internet connection
    echo         and run setup.bat again.
    pause
    exit /b 1
)

REM ---- 4. Verify with tests ------------------------------------------------
echo [4/4] Running automated tests to verify the installation ...
".venv\Scripts\python.exe" -m pytest -q
if errorlevel 1 (
    echo.
    echo [WARNING] Some tests failed. The packages are installed, but please
    echo           share the output above with the team.
) else (
    echo.
    echo All tests passed.
)

echo.
echo ==========================================================================
echo   SETUP COMPLETE
echo ==========================================================================
echo   To run the project, double-click  run_project.bat
echo   or use these commands in this folder:
echo.
echo     .venv\Scripts\python.exe main.py                     (full simulation)
echo     .venv\Scripts\python.exe -m streamlit run app.py     (web dashboard)
echo     .venv\Scripts\python.exe -m pytest -v                (tests)
echo ==========================================================================
echo.
pause
endlocal

