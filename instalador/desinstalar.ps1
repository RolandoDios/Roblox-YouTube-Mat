# Quita Roblox Guard: cierra el programa, borra los accesos directos y la carpeta %LOCALAPPDATA%\RobloxGuard.
# Python, WebView2 y Roblox no se tocan (se pueden quitar desde Configuración > Aplicaciones).
# Este archivo tiene que quedar guardado como UTF-8 con BOM.

$ErrorActionPreference = 'Continue'
Add-Type -AssemblyName System.Windows.Forms
$Destino = Join-Path $env:LOCALAPPDATA 'RobloxGuard'
$Titulo = 'Desinstalar Roblox Guard'
$Dueno = New-Object System.Windows.Forms.Form -Property @{ TopMost = $true }

$si = [System.Windows.Forms.MessageBox]::Show($Dueno,
    "¿Quitar Roblox Guard de esta computadora?`n`nSe borran el programa, su configuración y los accesos directos.",
    $Titulo, 'YesNo', 'Question') -eq 'Yes'
if (-not $si) { exit 0 }

Set-Location $env:TEMP   # para no dejar la carpeta en uso

Get-CimInstance Win32_Process |
    Where-Object { $_.Name -match '^pythonw?\.exe$' -and $_.CommandLine -like "*$Destino*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 1

$escritorio = [Environment]::GetFolderPath('Desktop')
Remove-Item (Join-Path $escritorio 'Roblox Guard.lnk'), (Join-Path $escritorio 'Configurar Roblox Guard.lnk') -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path ([Environment]::GetFolderPath('Startup')) 'Roblox Guard.lnk') -Force -ErrorAction SilentlyContinue
Remove-Item (Join-Path ([Environment]::GetFolderPath('Programs')) 'Roblox Guard') -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $Destino -Recurse -Force -ErrorAction SilentlyContinue

if (Test-Path $Destino) {
    [void][System.Windows.Forms.MessageBox]::Show($Dueno,
        "No se pudo borrar todo. Reinicia la computadora y vuelve a intentar, o borra a mano la carpeta:`n$Destino",
        $Titulo, 'OK', 'Warning')
} else {
    [void][System.Windows.Forms.MessageBox]::Show($Dueno,
        "Roblox Guard se quitó de esta computadora.`n`nPython y Roblox siguen instalados; si no los usas, puedes quitarlos desde Configuración > Aplicaciones.",
        $Titulo, 'OK', 'Information')
}
