import json
import threading
from datetime import date
from pathlib import Path


class DailyProgress:
    """Cuenta los ejercicios resueltos en el día y decide la dificultad.

    steps = [3, 5] significa: los primeros 3 aciertos del día en dificultad 1,
    los siguientes 5 en dificultad 2 y el resto en dificultad 3.
    El contador vuelve a 0 cada día y se guarda en un archivo JSON."""

    MAX_LEVEL = 3

    def __init__(self, path, steps):
        self.path = Path(path)
        self._lock = threading.Lock()
        self.set_steps(steps)
        self._data = self._load()

    def set_steps(self, steps):
        thresholds = []
        total = 0
        for s in steps:
            total += int(s)
            thresholds.append(total)
        self.thresholds = thresholds

    # ---- uso interno ----
    @staticmethod
    def _today():
        return date.today().isoformat()

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        if data.get("date") != self._today() or not isinstance(data.get("solved"), int):
            data = {"date": self._today(), "solved": 0}
        return data

    def _roll(self):
        if self._data["date"] != self._today():
            self._data = {"date": self._today(), "solved": 0}

    def _save(self):
        try:
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data), encoding="utf-8")
            tmp.replace(self.path)
        except OSError:
            pass  # si no se puede guardar, el progreso sigue en memoria

    # ---- uso público ----
    @property
    def solved_today(self):
        with self._lock:
            self._roll()
            return self._data["solved"]

    def difficulty(self):
        with self._lock:
            self._roll()
            n = self._data["solved"]
        level = 1 + sum(1 for t in self.thresholds if n >= t)
        return min(level, self.MAX_LEVEL)

    def add_solved(self):
        with self._lock:
            self._roll()
            self._data["solved"] += 1
            self._save()
