@echo off
setlocal
cd /d "%~dp0"
py -3.12 --version >nul 2>&1
if errorlevel 1 (
  echo Necesitas instalar Python 3.12 desde https://www.python.org/downloads/
  echo Activa la opcion del instalador para agregar Python al PATH.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if errorlevel 1 goto fallo
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fallo
.venv\Scripts\python.exe -m streamlit run app.py --server.headless false
pause
exit /b
:fallo
echo No se pudo preparar la app. Revisa el mensaje anterior y tu conexion.
pause
exit /b 1
