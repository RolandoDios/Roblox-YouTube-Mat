@echo off
rem Abre Roblox Guard y Roblox (sin ventana negra). Si ya habia una copia abierta, main.py la cierra.
rem Si algo falla, aparece un mensaje y los detalles quedan en error.log.
cd /d "%~dp0"
set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=%LOCALAPPDATA%\Programs\Python\Python313\pythonw.exe"
start "" "%PYW%" "%~dp0main.py" --abrir-roblox
