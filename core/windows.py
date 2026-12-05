"""Detección de procesos con ventana visible (solo Windows, sin dependencias extra)."""
import ctypes
from ctypes import wintypes

try:
    _user32 = ctypes.windll.user32
    _dwm = ctypes.windll.dwmapi
except AttributeError:  # no es Windows
    _user32 = _dwm = None

_DWMWA_CLOAKED = 14

if _user32:
    _EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    _user32.EnumWindows.argtypes = [_EnumProc, wintypes.LPARAM]
    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsIconic.argtypes = [wintypes.HWND]
    _user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    _user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    _dwm.DwmGetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]


def visible_pids(ignore_minimized=False):
    """PIDs con al menos una ventana visible, con título y no 'cloaked'.
    Devuelve None si el sistema no soporta la consulta (el monitor usa solo el proceso)."""
    if not _user32:
        return None
    pids = set()

    def cb(hwnd, _):
        try:
            if not _user32.IsWindowVisible(hwnd):
                return True
            if ignore_minimized and _user32.IsIconic(hwnd):
                return True
            cloaked = wintypes.DWORD(0)
            _dwm.DwmGetWindowAttribute(hwnd, _DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
            if cloaked.value:
                return True
            if _user32.GetWindowTextLengthW(hwnd) == 0:
                return True
            pid = wintypes.DWORD(0)
            _user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            pids.add(pid.value)
        except Exception:
            pass
        return True

    _user32.EnumWindows(_EnumProc(cb), 0)
    return pids
