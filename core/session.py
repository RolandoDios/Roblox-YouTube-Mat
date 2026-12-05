import random


class BlockSession:
    """Un bloque de N ejercicios. La dificultad de cada ejercicio la decide el progreso diario (DailyProgress).

    Después de un error:
      - con keypad_after_wrong, el siguiente ejercicio es del mismo módulo (con otros números) y se
        responde con el teclado numérico. Pasa una sola vez: si también falla ese, el siguiente es de
        otro módulo. Si el módulo no se puede responder con teclado («<», «Par», «3/4»), se repite
        el módulo con botones.
      - sin keypad_after_wrong, el siguiente es de un módulo distinto.
    Cada 'extra_after_wrong' errores seguidos se agrega un ejercicio más al bloque (0 = nunca)."""

    def __init__(self, modules: dict, total: int, progress, extra_after_wrong: int = 0,
                 keypad_after_wrong: bool = False):
        self.modules = list(modules.values())
        self.total = total
        self.progress = progress
        self.extra_after_wrong = extra_after_wrong
        self.keypad_after_wrong = keypad_after_wrong
        self.wrong_streak = 0
        self.solved = 0
        self.current = None
        self.current_module = None
        self.retry_next = False   # el próximo ejercicio repite el módulo (después de un error)
        self.is_retry = False     # el ejercicio actual es esa repetición

    @property
    def done(self):
        return self.solved >= self.total

    def next_exercise(self) -> dict:
        difficulty = self.progress.difficulty()
        self.is_retry = self.retry_next and self.current_module is not None
        self.retry_next = False
        if self.is_retry:
            module = self.current_module
            self.current = module.generate_keypad(difficulty) or module.generate(difficulty)
        else:
            # Evita repetir el módulo anterior (si hay más de uno activo)
            candidatos = [m for m in self.modules if m is not self.current_module] or self.modules
            self.current_module = random.choice(candidatos)
            self.current = self.current_module.generate(difficulty)
        public = {k: v for k, v in self.current.items() if k != "answer"}
        public.setdefault("kind", "choice")
        public["solved"] = self.solved
        public["total"] = self.total
        return public

    def answer(self, value) -> dict:
        ok = self.current_module.check(self.current, value)
        added = False
        if ok:
            self.solved += 1
            self.wrong_streak = 0
            self.progress.add_solved()
        else:
            self.wrong_streak += 1
            if self.extra_after_wrong and self.wrong_streak >= self.extra_after_wrong:
                self.total += 1
                self.wrong_streak = 0
                added = True
            self.retry_next = self.keypad_after_wrong and not self.is_retry
        return {"correct": ok, "added": added, "retry": self.retry_next,
                "solved": self.solved, "total": self.total, "done": self.done}
