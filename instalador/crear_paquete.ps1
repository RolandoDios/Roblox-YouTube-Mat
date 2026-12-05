# Arma RobloxGuard.zip para compartir con otros papás (lo ejecuta quien desarrolla, no los papás).
#   powershell -ExecutionPolicy Bypass -File instalador\crear_paquete.ps1
# El .zip queda en la carpeta del proyecto. Lleva config.json tal como está ahora (es la configuración inicial
# de quien lo instale), pero no progreso.json, error.log, __pycache__ ni .venv.

$ErrorActionPreference = 'Stop'
$Proyecto = Split-Path -Parent $PSScriptRoot
$Zip = Join-Path $Proyecto 'RobloxGuard.zip'
$Temp = Join-Path $env:TEMP ('RobloxGuard-paquete-' + [guid]::NewGuid().ToString('N'))
$Carpeta = Join-Path $Temp 'RobloxGuard'

$items = 'INSTALAR.bat', 'LEEME.txt', 'main.py', 'configurar.py', 'configurar.html', 'previsualizar.html',
         'requirements.txt', 'config.json', 'core', 'modules', 'ui', 'extension_youtube', 'instalador'
New-Item -ItemType Directory -Force -Path $Carpeta | Out-Null
foreach ($i in $items) { Copy-Item (Join-Path $Proyecto $i) -Destination $Carpeta -Recurse }
Get-ChildItem $Carpeta -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force

if (Test-Path $Zip) { Remove-Item $Zip -Force }
Compress-Archive -Path $Carpeta -DestinationPath $Zip
Remove-Item $Temp -Recurse -Force
Write-Host "Listo: $Zip ($([math]::Round((Get-Item $Zip).Length / 1KB)) KB)"
