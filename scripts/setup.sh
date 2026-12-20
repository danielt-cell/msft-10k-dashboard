#!/usr/bin/env bash
# Mac / Linux: creates .venv and installs everything (run from the project folder)
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
echo "OK – run: .venv/bin/streamlit run app.py   (or F5 in VS Code)"
