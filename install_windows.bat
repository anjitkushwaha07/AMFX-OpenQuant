@echo off
cd /d "%~dp0"
py -3 -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install -e ".[dashboard,api]" || exit /b 1
.venv\Scripts\python -m unittest discover -s tests -v
