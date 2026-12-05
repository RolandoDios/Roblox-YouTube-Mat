import json
from pathlib import Path

DEFAULTS = {
    "process_names": ["RobloxPlayerBeta.exe"],  # procesos que activan el bloqueo
    "poll_seconds": 1.0,             # frecuencia de revisión del proceso
    "require_window": True,          # solo cuenta como abierto si el proceso tiene una ventana visible
    "ignore_minimized": False,       # True: una ventana minimizada cuenta como cerrada
    "initial_exercises": 10,         # ejercicios del bloqueo inicial
    "periodic_exercises": 5,         # ejercicios de cada bloque periódico
    "interval_minutes": 30,          # minutos de juego entre bloques
    "block_timeout_seconds": 600,    # si no resuelve un bloque periódico en este tiempo, se cierra Roblox
    "initial_has_timeout": False,    # False: el bloque inicial (al abrir Roblox) no tiene tiempo límite
    "extra_after_wrong": 2,          # errores seguidos que agregan un ejercicio más al bloque (0 = nunca)
    "extra_seconds_per_added": 30,   # segundos extra de plazo por cada ejercicio agregado
    "keypad_after_wrong": True,      # tras un error: otro ejercicio del mismo módulo, con teclado numérico
    "difficulty_steps": [3, 5],      # aciertos del día en dificultad 1, luego en 2; el resto en 3
    "modules": [],                   # nombres de archivo en modules/ (vacío = todos)
    "roblox_launch": "",             # cómo abrir Roblox con --abrir-roblox ("" = buscarlo solo)
}


def read_config_file(path):
    """Solo lo que está escrito en config.json (sin los valores por defecto)."""
    p = Path(path)
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def load_config(path):
    cfg = dict(DEFAULTS)
    cfg.update(read_config_file(path))
    return cfg


def save_config(path, values):
    """Guarda en config.json conservando las claves que no se cambian.
    Se escribe primero un archivo temporal para no dejar config.json a medias."""
    p = Path(path)
    data = read_config_file(p)
    data.update(values)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)
