"""Cosas de Windows que no son parte de los ejercicios:
una sola copia del programa, abrir Roblox, iniciar con Windows y mostrar errores."""
import ctypes
import os
import subprocess
import sys
from pathlib import Path

import psutil

BASE = Path(__file__).resolve().parent.parent
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW: que PowerShell no abra una ventana negra
STARTUP_LNK = Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs\Startup\Roblox Guard.lnk"


# ---------- una sola copia ----------
def _ancestros():
    pids = {os.getpid()}
    try:
        for p in psutil.Process().parents():
            pids.add(p.pid)
    except psutil.Error:
        pass
    return pids


def cerrar_otras_copias(script):
    """Cierra otras copias que estén ejecutando el mismo script (por ejemplo, la que se abrió
    al encender la computadora). En un entorno virtual hay dos procesos por copia: los dos se cierran."""
    target = os.path.normcase(str(Path(script).resolve()))
    propios = _ancestros()
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            name = (p.info["name"] or "").lower()
            if p.info["pid"] in propios or not name.startswith(("python", "py.exe", "pyw.exe")):
                continue
            for arg in (p.info["cmdline"] or [])[1:]:
                path = arg if os.path.isabs(arg) else os.path.join(p.cwd(), arg)
                if os.path.normcase(os.path.abspath(path)) == target:
                    p.kill()
                    break
        except (psutil.Error, OSError):
            pass


# ---------- abrir Roblox ----------
def _roblox_tienda():
    """Roblox de Microsoft Store: devuelve 'shell:AppsFolder\\<familia>!<app>' o None."""
    cmd = ("$p = Get-AppxPackage -Name '*Roblox*' | Select-Object -First 1; "
           "if ($p) { $id = (Get-AppxPackageManifest $p).Package.Applications.Application | "
           "Select-Object -First 1 -ExpandProperty Id; $p.PackageFamilyName + '!' + $id }")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True,
                             text=True, timeout=20, creationflags=NO_WINDOW).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return f"shell:AppsFolder\\{out}" if "!" in out else None


def _roblox_web():
    """Roblox descargado de roblox.com: el acceso directo del menú Inicio o el ejecutable."""
    menus = [Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
             Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs"]
    for menu in menus:
        for rel in (r"Roblox\Roblox Player.lnk", "Roblox Player.lnk"):
            if (menu / rel).exists():
                return str(menu / rel)
    versions = Path(os.environ.get("LOCALAPPDATA", "")) / "Roblox" / "Versions"
    exes = sorted(versions.glob("*/RobloxPlayerBeta.exe"), key=lambda f: f.stat().st_mtime, reverse=True)
    return str(exes[0]) if exes else None


def buscar_roblox():
    return _roblox_tienda() or _roblox_web()


def abrir_roblox(destino=""):
    """Abre Roblox. 'destino' viene de config.json ("roblox_launch"); vacío = buscarlo."""
    destino = destino or buscar_roblox()
    if not destino:
        return None
    try:
        if destino.lower().startswith("shell:"):
            subprocess.Popen(["explorer.exe", destino])
        else:
            os.startfile(destino)
    except OSError:
        return None
    return destino


# ---------- iniciar con Windows ----------
def _pythonw():
    exe = Path(sys.executable)
    w = exe.with_name("pythonw.exe")
    return w if w.exists() else exe


def crear_acceso(lnk, script, args="", icono="icono.ico"):
    """Crea un acceso directo .lnk que ejecuta un script de este programa sin ventana negra."""
    env = dict(os.environ, RG_LNK=str(lnk), RG_TARGET=str(_pythonw()),
               RG_ARGS=f'"{BASE / script}" {args}'.strip(), RG_DIR=str(BASE),
               RG_ICON=str(BASE / "ui" / icono))
    cmd = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:RG_LNK); "
           "$s.TargetPath = $env:RG_TARGET; $s.Arguments = $env:RG_ARGS; "
           "$s.WorkingDirectory = $env:RG_DIR; "
           "if (Test-Path $env:RG_ICON) { $s.IconLocation = $env:RG_ICON }; $s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-Command", cmd], env=env, timeout=30,
                   creationflags=NO_WINDOW, check=True)


def inicio_automatico():
    return STARTUP_LNK.exists()


def poner_inicio_automatico(activar):
    if activar:
        STARTUP_LNK.parent.mkdir(parents=True, exist_ok=True)
        crear_acceso(STARTUP_LNK, "main.py")
    elif STARTUP_LNK.exists():
        STARTUP_LNK.unlink()
    return inicio_automatico()


# ---------- errores ----------
def mostrar_error(texto, titulo="Roblox Guard"):
    """Muestra un cuadro de mensaje (con pythonw no hay consola donde ver errores)."""
    try:
        ctypes.windll.user32.MessageBoxW(None, texto, titulo, 0x10)
    except (AttributeError, OSError):
        print(texto, file=sys.stderr)
