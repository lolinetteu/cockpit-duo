@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv || python -m venv .venv || goto erreur
)
".venv\Scripts\python.exe" -c "import importlib.util as u; assert u.find_spec('SimConnect')" 2>nul || ".venv\Scripts\python.exe" -m pip install SimConnect==0.4.26 || goto erreur
".venv\Scripts\python.exe" cockpit.py
:erreur
pause
