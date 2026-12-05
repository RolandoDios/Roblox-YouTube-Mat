@echo off
rem Doble clic aqui para instalar Roblox Guard. El trabajo lo hace instalador\instalar.ps1.
title Instalar Roblox Guard
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalador\instalar.ps1"
if errorlevel 1 pause
