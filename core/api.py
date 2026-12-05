import random

from core.session import BlockSession


class Api:
    """Objeto expuesto a JavaScript (pywebview.api.*).
    Los atributos y métodos con guion bajo no se exponen."""

    def __init__(self, cfg, modules, progress):
        self._cfg = cfg
        self._modules = modules
        self._progress = progress
        self._session = None
        self._monitor = None
        self._ui = None
        self._parent_answer = None

    # ---- uso interno ----
    def _attach(self, monitor, ui):
        self._monitor = monitor
        self._ui = ui

    def _begin(self, kind):
        total = self._cfg["initial_exercises"] if kind == "initial" else self._cfg["periodic_exercises"]
        self._session = BlockSession(self._modules, total, self._progress,
                                     self._cfg["extra_after_wrong"],
                                     self._cfg["keypad_after_wrong"])

    # ---- expuesto a JS ----
    def next_exercise(self):
        return self._session.next_exercise()

    def answer(self, value):
        r = self._session.answer(value)
        if r["added"]:
            self._monitor.extend_deadline(self._cfg["extra_seconds_per_added"])
        return r

    def finish(self):
        if self._session and self._session.done:
            self._monitor.block_finished()

    def parent_challenge(self):
        a, b = random.randint(11, 19), random.randint(6, 9)
        self._parent_answer = a * b
        return f"{a} × {b} = ?"

    def parent_action(self, value, action):
        try:
            ok = int(value) == self._parent_answer
        except (TypeError, ValueError):
            ok = False
        if not ok:
            return False
        if action == "skip":
            self._monitor.block_finished()
        elif action == "exit":
            self._ui.quit()
        return True
