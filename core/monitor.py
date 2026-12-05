import threading
import time
from enum import Enum, auto

import psutil

from core.windows import visible_pids


class State(Enum):
    IDLE = auto()      # Roblox cerrado
    LOCKED = auto()    # Roblox abierto, bloque de ejercicios en pantalla
    PLAYING = auto()   # Roblox abierto, temporizador corriendo


class Monitor:
    def __init__(self, cfg, api, ui, reload_config=None, config_path=None):
        self.cfg, self.api, self.ui = cfg, api, ui
        self.names = {n.lower() for n in cfg["process_names"]}
        # Si config.json cambia (por ejemplo, desde configurar.py), se vuelve a leer
        # cuando no hay un bloque en pantalla.
        self._reload_config = reload_config
        self._config_path = config_path
        self._config_mtime = self._mtime()
        self.state = State.IDLE
        self.next_due = 0.0
        self.deadline = 0.0
        self._mutex = threading.Lock()

    # ---- procesos ----
    def _procs(self):
        out = []
        for p in psutil.process_iter(["name"]):
            n = p.info["name"]
            if n and n.lower() in self.names:
                out.append(p)
        return out

    def _running(self):
        """Roblox 'abierto' = proceso existente y (si se pide) con ventana visible."""
        procs = self._procs()
        if not procs:
            return False
        if not self.cfg["require_window"]:
            return True
        pids = visible_pids(self.cfg["ignore_minimized"])
        if pids is None:  # sin soporte de ventanas: solo se usa el proceso
            return True
        return any(p.pid in pids for p in procs)

    def _kill(self):
        for p in self._procs():
            try:
                p.kill()
            except psutil.Error:
                pass

    # ---- transiciones ----
    def _begin_block(self, kind):
        self.api._begin(kind)
        if kind == "initial" and not self.cfg["initial_has_timeout"]:
            self.deadline = float("inf")  # el bloque inicial (más largo) no cierra Roblox por tiempo
        else:
            self.deadline = time.monotonic() + self.cfg["block_timeout_seconds"]
        self.state = State.LOCKED
        self.ui.show_block()

    def extend_deadline(self, seconds):
        """Da más tiempo al bloque actual (cuando se le agrega un ejercicio)."""
        with self._mutex:
            if self.state == State.LOCKED and self.deadline != float("inf"):
                self.deadline += seconds

    def block_finished(self):
        """Llamado desde la API cuando el bloque se resuelve u omite."""
        with self._mutex:
            if self.state != State.LOCKED:
                return
            self.state = State.PLAYING
            self.next_due = time.monotonic() + self.cfg["interval_minutes"] * 60
        self.ui.hide()

    def _mtime(self):
        try:
            return self._config_path.stat().st_mtime if self._config_path else None
        except OSError:
            return None

    def _check_config(self):
        if not self._reload_config or self.state == State.LOCKED:
            return
        mtime = self._mtime()
        if mtime != self._config_mtime:
            self._config_mtime = mtime
            self._reload_config()
            self.names = {n.lower() for n in self.cfg["process_names"]}

    def _tick(self):
        self._check_config()
        running = self._running()
        now = time.monotonic()

        if self.state == State.IDLE:
            if running:
                self._begin_block("initial")
        elif self.state == State.PLAYING:
            if not running:
                self.state = State.IDLE
            elif now >= self.next_due:
                self._begin_block("periodic")
        elif self.state == State.LOCKED:
            if not running:
                self.state = State.IDLE
                self.ui.hide()
            elif now >= self.deadline:
                self._kill()
                self.state = State.IDLE
                self.ui.hide()

    def run(self):
        self.ui.wait_ready()
        while True:
            with self._mutex:
                self._tick()
            time.sleep(self.cfg["poll_seconds"])
