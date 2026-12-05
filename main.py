"""Roblox Guard: ejercicios de matemáticas antes de jugar Roblox y de vez en cuando mientras juega.

    python main.py                  vigila Roblox (así arranca al encender la computadora)
    python main.py --abrir-roblox   además abre Roblox (así lo usa el acceso directo del escritorio)
"""
import sys
import threading
import time
import traceback
from pathlib import Path

BASE = Path(__file__).resolve().parent
CONFIG = BASE / "config.json"
LOG = BASE / "error.log"


def main():
    import webview

    from core.api import Api
    from core.config import load_config
    from core.monitor import Monitor
    from core.progress import DailyProgress
    from core.registry import load_modules
    from core.sistema import abrir_roblox, cerrar_otras_copias
    from core.ui import UI

    cerrar_otras_copias(__file__)  # nunca corren dos copias a la vez

    cfg = load_config(CONFIG)
    modules = load_modules(cfg["modules"])
    if not modules:
        raise SystemExit("No hay módulos de ejercicios activos.")

    progress = DailyProgress(BASE / "progreso.json", cfg["difficulty_steps"])
    api = Api(cfg, modules, progress)
    ui = UI(api, str(BASE / "ui" / "index.html"))

    def reload_config():
        """config.json cambió: se aplica desde el próximo bloque. Si tiene un error, se ignora."""
        try:
            new = load_config(CONFIG)
            new_modules = load_modules(new["modules"])
        except Exception:
            return
        if not new_modules:
            return
        cfg.clear()
        cfg.update(new)
        api._modules = new_modules
        progress.set_steps(cfg["difficulty_steps"])

    monitor = Monitor(cfg, api, ui, reload_config, CONFIG)
    api._attach(monitor, ui)

    if "--abrir-roblox" in sys.argv:
        # Roblox se abre 3 segundos después, mientras el programa termina de arrancar.
        threading.Thread(target=lambda: (time.sleep(3), abrir_roblox(cfg.get("roblox_launch", ""))),
                         daemon=True).start()

    webview.start(monitor.run)  # monitor.run corre en un hilo aparte


if __name__ == "__main__":
    try:
        main()
    except SystemExit as e:
        if e.code not in (None, 0):
            from core.sistema import mostrar_error
            mostrar_error(str(e.code))
        raise
    except Exception:
        LOG.write_text(time.strftime("%Y-%m-%d %H:%M:%S\n") + traceback.format_exc(), encoding="utf-8")
        try:
            from core.sistema import mostrar_error
            mostrar_error(f"Roblox Guard tuvo un problema y se cerró.\n\nLos detalles están en:\n{LOG}")
        except Exception:
            pass
        raise
