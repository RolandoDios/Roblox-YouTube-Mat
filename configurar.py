"""Ventana para que el adulto cambie config.json y vea cómo son los ejercicios.

    python configurar.py

Los cambios se guardan en config.json. Si Roblox Guard está abierto, los usa desde el
próximo bloque de ejercicios (no hace falta reiniciarlo)."""
import os
import random
import sys
import time
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG = BASE / "config.json"

# Qué se puede cambiar desde la ventana: clave -> (mínimo, máximo)
LIMITES = {
    "initial_exercises": (1, 50),
    "periodic_exercises": (1, 20),
    "interval_minutes": (1, 240),
    "block_timeout_seconds": (30, 1800),
    "extra_after_wrong": (0, 10),
    "extra_seconds_per_added": (0, 300),
}


class ConfigApi:
    """Funciones que configurar.html llama con pywebview.api.*"""

    def __init__(self):
        self._answer = None
        self._unlocked = False

    # ---- candado para adultos ----
    def challenge(self):
        a, b = random.randint(11, 19), random.randint(6, 9)
        self._answer = a * b
        return f"{a} × {b} = ?"

    def unlock(self, value):
        try:
            self._unlocked = int(value) == self._answer
        except (TypeError, ValueError):
            self._unlocked = False
        return self._unlocked

    def _check(self):
        if not self._unlocked:
            raise PermissionError("Primero hay que responder la pregunta para adultos.")

    # ---- leer y guardar ----
    def load(self):
        self._check()
        from core.config import load_config
        from core.progress import DailyProgress
        from core.sistema import buscar_roblox, inicio_automatico
        import modules as modules_pkg
        import pkgutil

        cfg = load_config(CONFIG)
        disponibles = sorted(i.name for i in pkgutil.iter_modules(modules_pkg.__path__) if i.name != "base")
        progress = DailyProgress(BASE / "progreso.json", cfg["difficulty_steps"])
        activos = cfg["modules"] or disponibles  # lista vacía = todos
        return {
            "config": {k: cfg[k] for k in list(LIMITES) + ["initial_has_timeout", "keypad_after_wrong", "difficulty_steps"]},
            "activos": activos,
            "disponibles": disponibles,
            "hoy": {"aciertos": progress.solved_today, "nivel": progress.difficulty()},
            "inicio_automatico": inicio_automatico(),
            "roblox": buscar_roblox() or "",
        }

    def save(self, data):
        self._check()
        from core.config import save_config
        import modules as modules_pkg
        import pkgutil

        try:
            values = {}
            for key, (lo, hi) in LIMITES.items():
                v = int(data[key])
                if not lo <= v <= hi:
                    return {"ok": False, "error": f"El valor de «{key}» tiene que estar entre {lo} y {hi}."}
                values[key] = v
            values["initial_has_timeout"] = bool(data["initial_has_timeout"])
            values["keypad_after_wrong"] = bool(data["keypad_after_wrong"])
            steps = [int(x) for x in data["difficulty_steps"]]
            if len(steps) != 2 or not all(0 <= x <= 200 for x in steps):
                return {"ok": False, "error": "Los aciertos de cada nivel tienen que estar entre 0 y 200."}
            values["difficulty_steps"] = steps
            disponibles = {i.name for i in pkgutil.iter_modules(modules_pkg.__path__)} - {"base"}
            mods = [m for m in data["modules"] if m in disponibles]
            if not mods:
                return {"ok": False, "error": "Elige al menos un tipo de ejercicio."}
            values["modules"] = mods
        except (KeyError, TypeError, ValueError):
            return {"ok": False, "error": "Hay un número que no está bien escrito."}
        try:
            save_config(CONFIG, values)
        except OSError as e:
            return {"ok": False, "error": f"No se pudo guardar config.json: {e}"}
        return {"ok": True}

    # ---- computadora ----
    def set_autostart(self, on):
        self._check()
        from core.sistema import poner_inicio_automatico
        try:
            return {"ok": True, "on": poner_inicio_automatico(bool(on))}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def open_extension_folder(self):
        self._check()
        os.startfile(BASE / "extension_youtube")


def main():
    import webview
    webview.create_window("Configuración de Roblox Guard", str(BASE / "configurar.html"),
                          js_api=ConfigApi(), width=1280, height=860, min_size=(900, 600),
                          maximized=True)
    webview.start()


if __name__ == "__main__":
    sys.path.insert(0, str(BASE))
    try:
        main()
    except Exception:
        log = BASE / "error.log"
        log.write_text(time.strftime("%Y-%m-%d %H:%M:%S\n") + traceback.format_exc(), encoding="utf-8")
        from core.sistema import mostrar_error
        mostrar_error(f"La configuración no se pudo abrir.\n\nLos detalles están en:\n{log}")
        raise
