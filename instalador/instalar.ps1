# Instalador de Roblox Guard. Se abre con doble clic en INSTALAR.bat.
# Revisa Windows, WebView2, .NET y Python 3.13; pide permiso antes de instalar algo;
# copia el programa a %LOCALAPPDATA%\RobloxGuard y crea los accesos directos.
# No necesita permisos de administrador: todo se instala solo para este usuario.
# Este archivo tiene que quedar guardado como UTF-8 con BOM (si no, Windows PowerShell rompe los acentos).
#
# Opcional, para probarlo:  instalar.ps1 -Destino C:\otra\carpeta -Desatendido
#   -Desatendido responde «Sí» a todo y no muestra ventanas (los mensajes salen solo en la consola).
param([string]$Destino = (Join-Path $env:LOCALAPPDATA 'RobloxGuard'), [switch]$Desatendido)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.Windows.Forms
$Host.UI.RawUI.WindowTitle = 'Instalar Roblox Guard'

$PyVersion = '3.13.17'   # versión de Python que se instala si no hay un Python 3.13
$Origen    = Split-Path -Parent $PSScriptRoot
$Log       = Join-Path $env:TEMP 'RobloxGuard-instalacion.log'
$Titulo    = 'Instalar Roblox Guard'
Start-Transcript -Path $Log -Force | Out-Null

# ---------------------------------------------------------------- mensajes
$Dueno = New-Object System.Windows.Forms.Form -Property @{ TopMost = $true }   # para que los mensajes queden adelante

function Paso($texto)  { Write-Host ''; Write-Host "  $texto" -ForegroundColor Cyan }
function Ok($texto)    { Write-Host "     [OK] $texto" -ForegroundColor Green }
function Aviso($texto) { Write-Host "     [!]  $texto" -ForegroundColor Yellow }
function Preguntar($texto) {
    if ($Desatendido) { Write-Host "     ? $($texto.Split([char]10)[0]) -> Sí"; return $true }
    return [System.Windows.Forms.MessageBox]::Show($Dueno, $texto, $Titulo, 'YesNo', 'Question') -eq 'Yes'
}
function Mensaje($texto, $icono = 'Information') {
    if ($Desatendido) { Write-Host "     $texto"; return }
    [void][System.Windows.Forms.MessageBox]::Show($Dueno, $texto, $Titulo, 'OK', $icono)
}
function Fallar($texto) {
    Write-Host ''; Write-Host "  $texto" -ForegroundColor Red
    try { Stop-Transcript | Out-Null } catch {}
    Mensaje "$texto`n`nNo se instaló Roblox Guard.`nSi necesitas ayuda, envía este archivo a quien te pasó el programa:`n$Log" 'Error'
    exit 1
}

# ---------------------------------------------------------------- ayudas
function Descargar($url, $archivo) {
    if (Test-Path $archivo) { Remove-Item $archivo -Force }
    $curl = Join-Path $env:SystemRoot 'System32\curl.exe'
    if (Test-Path $curl) {
        & $curl -L --fail --progress-bar -o $archivo $url
        if ($LASTEXITCODE -ne 0) { throw "No se pudo descargar $url" }
    } else {
        Invoke-WebRequest -Uri $url -OutFile $archivo -UseBasicParsing
    }
}

function Firma-Valida($archivo, $empresa) {
    # Antes de ejecutar algo descargado, revisa que esté firmado por quien corresponde.
    $firma = Get-AuthenticodeSignature $archivo
    return ($firma.Status -eq 'Valid' -and $firma.SignerCertificate.Subject -like "*$empresa*")
}

function Version-Python($exe) {
    try {
        $v = & $exe -c "import sys; print('%d.%d' % sys.version_info[:2])"
        if ($LASTEXITCODE -eq 0) { return "$v".Trim() }
    } catch {}
    return ''
}

function Buscar-Python {
    $candidatos = @(
        (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'),
        (Join-Path $env:ProgramFiles 'Python313\python.exe')
    )
    $py = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $r = & $py.Source -3.13 -c "import sys; print(sys.executable)"
            if ($LASTEXITCODE -eq 0 -and $r) { $candidatos += "$r".Trim() }
        } catch {}
    }
    foreach ($c in $candidatos) {
        if ($c -and (Test-Path $c) -and (Version-Python $c) -eq '3.13') { return $c }
    }
    return $null
}

function Hay-WebView2 {
    $id = '{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'
    $claves = @("HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\$id",
                "HKLM:\SOFTWARE\Microsoft\EdgeUpdate\Clients\$id",
                "HKCU:\Software\Microsoft\EdgeUpdate\Clients\$id")
    foreach ($k in $claves) {
        $pv = (Get-ItemProperty -Path $k -Name pv -ErrorAction SilentlyContinue).pv
        if ($pv -and $pv -ne '0.0.0.0') { return $true }
    }
    return $false
}

function Buscar-Roblox {
    if (Get-AppxPackage -Name '*Roblox*' -ErrorAction SilentlyContinue) { return 'Microsoft Store' }
    if (Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Roblox\Versions') -Filter RobloxPlayerBeta.exe -Recurse -ErrorAction SilentlyContinue) {
        return 'roblox.com'
    }
    return $null
}

function Cerrar-RobloxGuard {
    Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match '^pythonw?\.exe$' -and $_.CommandLine -like "*$Destino*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

function Crear-Acceso($lnk, $objetivo, $argumentos, $icono, $descripcion) {
    $s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
    $s.TargetPath = $objetivo
    $s.Arguments = $argumentos
    $s.WorkingDirectory = $Destino
    $s.IconLocation = $icono
    $s.Description = $descripcion
    $s.Save()
}

# ================================================================ inicio
try {
    Write-Host ''
    Write-Host '  ==============================================' -ForegroundColor Magenta
    Write-Host '     Roblox Guard - instalacion' -ForegroundColor Magenta
    Write-Host '  ==============================================' -ForegroundColor Magenta
    Write-Host '  No cierres esta ventana: se cierra sola al terminar.'

    if (-not (Test-Path (Join-Path $Origen 'main.py'))) {
        Fallar ("No se encontraron los archivos del programa.`n`n" +
                "Primero hay que descomprimir: haz clic derecho sobre el archivo .zip y elige «Extraer todo». " +
                "Después abre la carpeta nueva y haz doble clic en INSTALAR.bat.")
    }

    $ok = Preguntar ("Roblox Guard pide ejercicios de matemáticas antes de jugar Roblox y de vez en cuando mientras se juega.`n`n" +
                     "Ahora se va a revisar esta computadora. Si falta algo, se te va a preguntar antes de instalarlo.`n`n" +
                     "¿Empezamos?")
    if (-not $ok) { Stop-Transcript | Out-Null; exit 0 }

    # ------------------------------------------------------------ 1. Windows
    Paso '1/7  Revisando Windows...'
    $os = [Environment]::OSVersion.Version
    if ($os.Major -lt 10 -or $os.Build -lt 17763) {
        Fallar "Roblox Guard necesita Windows 10 (versión 1809 o más nueva) o Windows 11."
    }
    if (-not [Environment]::Is64BitOperatingSystem) {
        Fallar "Roblox Guard necesita Windows de 64 bits."
    }
    $nombre = (Get-CimInstance Win32_OperatingSystem).Caption
    Ok "$nombre (compilación $($os.Build))"

    # ------------------------------------------------------------ 2. .NET Framework
    Paso '2/7  Revisando .NET Framework...'
    $release = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full' -Name Release -ErrorAction SilentlyContinue).Release
    if (-not $release -or $release -lt 461808) {
        Fallar ("Falta una parte de Windows (.NET Framework 4.7.2 o más nuevo).`n`n" +
                "Abre Configuración > Windows Update, instala las actualizaciones y vuelve a abrir INSTALAR.bat.")
    }
    Ok '.NET Framework instalado'

    # ------------------------------------------------------------ 3. WebView2
    Paso '3/7  Revisando Microsoft Edge WebView2 (muestra la pantalla de ejercicios)...'
    if (Hay-WebView2) {
        Ok 'WebView2 instalado'
    } else {
        Aviso 'Falta WebView2'
        if (-not (Preguntar ("Falta «Microsoft Edge WebView2», un componente gratuito de Microsoft que se usa para mostrar la pantalla de ejercicios.`n`n" +
                             "¿Lo descargamos e instalamos? (Tarda uno o dos minutos.)"))) {
            Fallar 'Sin WebView2 no se puede mostrar la pantalla de ejercicios.'
        }
        $wv = Join-Path $env:TEMP 'MicrosoftEdgeWebview2Setup.exe'
        Write-Host '     Descargando WebView2...'
        Descargar 'https://go.microsoft.com/fwlink/p/?LinkId=2124703' $wv
        if (-not (Firma-Valida $wv 'Microsoft Corporation')) { Fallar 'El archivo de WebView2 descargado no tiene una firma válida de Microsoft.' }
        Write-Host '     Instalando WebView2...'
        $p = Start-Process $wv -ArgumentList '/silent /install' -Wait -PassThru
        Remove-Item $wv -Force -ErrorAction SilentlyContinue
        if (-not (Hay-WebView2)) { Fallar "No se pudo instalar WebView2 (código $($p.ExitCode))." }
        Ok 'WebView2 instalado'
    }

    # ------------------------------------------------------------ 4. Python
    Paso '4/7  Revisando Python 3.13 (el lenguaje en el que está hecho Roblox Guard)...'
    $Python = Buscar-Python
    if ($Python) {
        Ok "Python encontrado: $Python"
    } else {
        Aviso 'Falta Python 3.13'
        if (-not (Preguntar ("Roblox Guard necesita Python 3.13, un programa gratuito de python.org.`n`n" +
                             "¿Lo descargamos e instalamos? Se instala solo para este usuario y tarda unos minutos."))) {
            Fallar 'Sin Python no se puede usar Roblox Guard.'
        }
        $instalador = Join-Path $env:TEMP "python-$PyVersion-amd64.exe"
        Write-Host "     Descargando Python $PyVersion..."
        Descargar "https://www.python.org/ftp/python/$PyVersion/python-$PyVersion-amd64.exe" $instalador
        if (-not (Firma-Valida $instalador 'Python Software Foundation')) { Fallar 'El instalador de Python descargado no tiene una firma válida.' }
        Write-Host '     Instalando Python (puede tardar unos minutos)...'
        $p = Start-Process $instalador -Wait -PassThru -ArgumentList @(
            '/quiet', 'InstallAllUsers=0', 'PrependPath=0', 'Include_launcher=0', 'Include_test=0',
            'Include_doc=0', 'Shortcuts=0', 'AssociateFiles=0')
        Remove-Item $instalador -Force -ErrorAction SilentlyContinue
        $Python = Buscar-Python
        if (-not $Python) { Fallar "No se pudo instalar Python (código $($p.ExitCode))." }
        Ok "Python instalado: $Python"
    }

    # ------------------------------------------------------------ 5. Copiar el programa
    Paso "5/7  Copiando Roblox Guard a $Destino ..."
    Cerrar-RobloxGuard
    New-Item -ItemType Directory -Force -Path $Destino | Out-Null
    if ((Resolve-Path $Origen).Path.TrimEnd('\') -ne (Resolve-Path $Destino).Path.TrimEnd('\')) {
        $items = 'INSTALAR.bat', 'LEEME.txt', 'main.py', 'configurar.py', 'configurar.html', 'previsualizar.html',
                 'requirements.txt', 'core', 'modules', 'ui', 'extension_youtube', 'instalador'
        foreach ($i in $items) {
            $src = Join-Path $Origen $i
            if (Test-Path $src) { Copy-Item $src -Destination $Destino -Recurse -Force }
        }
        # config.json solo se copia la primera vez, para no borrar lo que ya se configuró.
        if (-not (Test-Path (Join-Path $Destino 'config.json'))) {
            Copy-Item (Join-Path $Origen 'config.json') -Destination $Destino
        } else {
            Write-Host '     Se conserva la configuración que ya había.'
        }
        Get-ChildItem $Destino -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
        Get-ChildItem $Destino -Recurse -File | Unblock-File -ErrorAction SilentlyContinue
    }
    Ok 'Archivos copiados'

    # ------------------------------------------------------------ 6. Librerías
    Paso '6/7  Instalando las piezas que usa el programa (pywebview y psutil)...'
    $Venv = Join-Path $Destino '.venv'
    $VenvPy = Join-Path $Venv 'Scripts\python.exe'
    $VenvPyw = Join-Path $Venv 'Scripts\pythonw.exe'
    if ((Test-Path $VenvPy) -and (Version-Python $VenvPy) -ne '3.13') {
        Remove-Item $Venv -Recurse -Force   # entorno roto o de otra versión: se rehace
    }
    if (-not (Test-Path $VenvPy)) {
        & $Python -m venv $Venv
        if ($LASTEXITCODE -ne 0) { Fallar 'No se pudo preparar el entorno de Python.' }
    }
    & $VenvPy -m pip install --disable-pip-version-check --no-warn-script-location -r (Join-Path $Destino 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { Fallar 'No se pudieron descargar las piezas del programa. Revisa que haya internet y vuelve a intentar.' }
    & $VenvPy -c "import webview, psutil"
    if ($LASTEXITCODE -ne 0) { Fallar 'Las piezas del programa se instalaron, pero no funcionan.' }
    Ok 'Todo instalado'

    # ------------------------------------------------------------ 7. Roblox y accesos directos
    Paso '7/7  Revisando Roblox y creando los accesos directos...'
    $roblox = Buscar-Roblox
    if ($roblox) {
        Ok "Roblox encontrado ($roblox)"
    } else {
        Aviso 'No se encontró Roblox'
        if (Preguntar ("No encontramos Roblox en esta computadora.`n`n" +
                       "Roblox Guard queda instalado igual y empieza a funcionar cuando instales Roblox.`n`n" +
                       "¿Abrimos la página de Roblox para descargarlo?")) {
            Start-Process 'https://www.roblox.com/download'
        }
    }

    $icono = Join-Path $Destino 'ui\icono.ico'
    $iconoCfg = Join-Path $Destino 'ui\configurar.ico'
    $main = '"' + (Join-Path $Destino 'main.py') + '"'
    $cfg = '"' + (Join-Path $Destino 'configurar.py') + '"'
    $desinstalar = '-NoProfile -ExecutionPolicy Bypass -File "' + (Join-Path $Destino 'instalador\desinstalar.ps1') + '"'
    $powershell = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'

    $escritorio = [Environment]::GetFolderPath('Desktop')
    Crear-Acceso (Join-Path $escritorio 'Roblox Guard.lnk') $VenvPyw "$main --abrir-roblox" $icono 'Abre Roblox con los ejercicios de matemáticas'
    Crear-Acceso (Join-Path $escritorio 'Configurar Roblox Guard.lnk') $VenvPyw $cfg $iconoCfg 'Cambiar cuántos ejercicios, cada cuánto y cuáles'

    $menu = Join-Path ([Environment]::GetFolderPath('Programs')) 'Roblox Guard'
    New-Item -ItemType Directory -Force -Path $menu | Out-Null
    Crear-Acceso (Join-Path $menu 'Roblox Guard.lnk') $VenvPyw "$main --abrir-roblox" $icono 'Abre Roblox con los ejercicios de matemáticas'
    Crear-Acceso (Join-Path $menu 'Configurar Roblox Guard.lnk') $VenvPyw $cfg $iconoCfg 'Cambiar cuántos ejercicios, cada cuánto y cuáles'
    Crear-Acceso (Join-Path $menu 'Desinstalar Roblox Guard.lnk') $powershell $desinstalar "$env:SystemRoot\System32\shell32.dll,31" 'Quitar Roblox Guard de esta computadora'
    Ok 'Accesos directos en el escritorio y en el menú Inicio'

    $inicio = Join-Path ([Environment]::GetFolderPath('Startup')) 'Roblox Guard.lnk'
    $auto = Preguntar ("¿Quieres que Roblox Guard se abra solo al encender la computadora? (Recomendado)`n`n" +
                       "Así los ejercicios aparecen aunque abran Roblox sin usar el ícono «Roblox Guard». " +
                       "No se ve nada en pantalla hasta que se abre Roblox.`n`n" +
                       "Se puede cambiar después en «Configurar Roblox Guard».")
    if ($auto) {
        Crear-Acceso $inicio $VenvPyw $main $icono 'Roblox Guard vigila si se abre Roblox'
        Start-Process $VenvPyw -ArgumentList $main -WorkingDirectory $Destino   # empieza a vigilar desde ya
        Ok 'Se abrirá al encender la computadora'
    } elseif (Test-Path $inicio) {
        Remove-Item $inicio -Force
    }

    try { Stop-Transcript | Out-Null } catch {}
    Write-Host ''
    Write-Host '  ¡Listo! Roblox Guard quedó instalado.' -ForegroundColor Green

    $abrir = Preguntar ("¡Listo! Roblox Guard quedó instalado.`n`n" +
                        "En el escritorio hay dos íconos nuevos:`n" +
                        "  • «Roblox Guard»: abre Roblox con los ejercicios.`n" +
                        "  • «Configurar Roblox Guard»: para elegir cuántos ejercicios, cada cuánto y cuáles.`n`n" +
                        "Para salir de los ejercicios (solo adultos): toca el candado 🔒 de la esquina y responde la multiplicación.`n`n" +
                        "¿Quieres abrir la configuración ahora?")
    if ($abrir -and -not $Desatendido) { Start-Process $VenvPyw -ArgumentList $cfg -WorkingDirectory $Destino }
    exit 0
}
catch {
    Fallar "Ocurrió un error inesperado:`n$($_.Exception.Message)"
}
