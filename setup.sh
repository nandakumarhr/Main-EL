#!/usr/bin/env bash
# ==========================================================================
#  One-command setup for macOS / Linux
#  Usage:   bash setup.sh
# ==========================================================================
set -e
cd "$(dirname "$0")"

echo "=========================================================================="
echo "  PROJECT SETUP - Industrial Microgrid Energy Trading"
echo "=========================================================================="

if command -v python3 >/dev/null 2>&1; then PY=python3
elif command -v python >/dev/null 2>&1; then PY=python
else
  echo "[ERROR] Python 3.10+ not found. Install it from https://www.python.org/downloads/"
  exit 1
fi

$PY -c "import sys; exit(0 if sys.version_info >= (3,10) else 1)" || {
  echo "[ERROR] Python 3.10 or newer is required. Found: $($PY --version)"; exit 1; }
echo "[1/4] Found $($PY --version)"

if [ ! -x ".venv/bin/python" ]; then
  echo "[2/4] Creating virtual environment in .venv ..."
  $PY -m venv .venv
else
  echo "[2/4] Reusing existing .venv"
fi

echo "[3/4] Installing required packages ..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "[4/4] Running automated tests ..."
.venv/bin/python -m pytest -q || echo "[WARNING] Some tests failed - share the output with the team."

echo ""
echo "SETUP COMPLETE. Run the project with:"
echo "  .venv/bin/python main.py                    # full simulation"
echo "  .venv/bin/python -m streamlit run app.py    # web dashboard"
echo "  .venv/bin/python -m pytest -v               # tests"

