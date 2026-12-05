import importlib
import pkgutil

import modules as modules_pkg
from modules.base import ExerciseModule


def load_modules(enabled=None):
    """Descubre los módulos de modules/. 'enabled' es una lista de nombres de archivo;
    vacía o None carga todos."""
    found = {}
    for info in pkgutil.iter_modules(modules_pkg.__path__):
        if info.name == "base" or (enabled and info.name not in enabled):
            continue
        mod = importlib.import_module(f"modules.{info.name}")
        for obj in vars(mod).values():
            if (isinstance(obj, type) and issubclass(obj, ExerciseModule)
                    and obj is not ExerciseModule and obj.__module__ == mod.__name__):
                found[obj.name] = obj()
    return found
