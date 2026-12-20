# Windows (PowerShell): creates .venv and installs everything (run from the project folder)
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt -r requirements-dev.txt
Write-Host "OK - run: .\.venv\Scripts\streamlit.exe run app.py   (or F5 in VS Code)"
