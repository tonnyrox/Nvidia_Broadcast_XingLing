@echo off
cd /d "%~dp0"
echo Instalando o Contato Visual (precisa de internet)...
py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo.
  echo ERRO: Python 3.12 de 64 bits nao encontrado. Veja o PROJETO.md, passo 1.
  pause
  exit /b 1
)
py -3.12 -m venv .venv
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erro
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 (
  echo.
  echo AVISO: o pip encontrou conflito de versoes acima. Rode o verificar.bat
  echo e copie a saida para analise antes de continuar.
)
echo.
echo Pronto. Agora rode o verificar.bat e depois o iniciar.bat
pause
exit /b 0
:erro
echo.
echo A instalacao falhou. Copie as mensagens acima e envie para analise.
pause
exit /b 1
