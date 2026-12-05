@echo off
rem Abre la ventana de configuracion (sin ventana negra) con el Python que tiene pywebview:
rem el del .venv si existe, si no Python 3.13. No usar doble clic en configurar.py: Windows
rem puede abrirlo con otra version de Python que no tiene pywebview.
rem Si algo falla, aparece un mensaje y los detalles quedan en error.log.
cd /d "%~dp0"
set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"
start "" "%PYW%" "%~dp0configurar.py"
