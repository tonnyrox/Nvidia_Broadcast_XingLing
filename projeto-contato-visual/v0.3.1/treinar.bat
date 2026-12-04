@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Rode primeiro o instalar.bat
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -c "import torch, onnx" >nul 2>&1
if errorlevel 1 (
  echo Instalando as bibliotecas de treino, cerca de 130 MB para baixar...
  ".venv\Scripts\python.exe" -m pip install -r requirements-treino.txt
)
".venv\Scripts\python.exe" treinar.py %*
pause
