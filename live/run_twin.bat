@echo off
title GGS Digital Twin
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Virtual environment not found. Run setup_v2.bat in the research project folder first.
  pause & exit /b 1
)
curl.exe -s -o nul http://127.0.0.1:8000/health
if errorlevel 1 (
  echo Starting the anomaly API...
  start "GGS API" cmd /k ".venv\Scripts\activate.bat && python -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --workers 1"
  for /l %%i in (1,1,30) do (
    curl.exe -s -o nul http://127.0.0.1:8000/health && goto ready
    timeout /t 1 /nobreak >nul
  )
)
:ready
echo Opening the 3D digital twin...
".venv\Scripts\python.exe" digital_twin\run_twin.py
pause
