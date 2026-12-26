@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import streamlit,pandas,numpy,plotly" >nul 2>&1
  if not errorlevel 1 (
    ".venv\Scripts\python.exe" -m streamlit run EduPath_Satya_Irvani_Rasya.py
    exit /b
  )
)
py -3.10 EduPath_Satya_Irvani_Rasya.py
if errorlevel 1 pause
