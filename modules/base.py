"""Contrato de los módulos de ejercicios.

Para crear un módulo nuevo:
  1. Crear modules/<nombre>.py con una clase que herede de ExerciseModule.
  2. Implementar generate(difficulty) y devolver un dict con:
       title    (str, opcional)  texto sobre el problema
       prompt   (str)            el problema; admite emojis
       html     (str, opcional)  HTML/SVG que reemplaza a 'prompt' (formas, dibujos)
       kind     "choice" (botones, por defecto) o "number" (teclado numérico)
       options  (list)           solo si kind == "choice"
       answer   respuesta correcta
  3. Agregar <nombre> a "modules" en config.json (lista vacía = todos).
"""
import random
from abc import ABC, abstractmethod


class ExerciseModule(ABC):
    name = "sin_nombre"
    # False si la respuesta es un número pero hay que elegirla entre las opciones
    # («¿Cuál número es par?»): entonces nunca se pasa al teclado numérico.
    admite_teclado = True

    @abstractmethod
    def generate(self, difficulty: int) -> dict:
        ...

    def generate_keypad(self, difficulty: int, tries: int = 20):
        """Un ejercicio de este módulo para responder con el teclado numérico (se usa después
        de un error). Solo sirve si la respuesta es un número de 0 a 999; si en 'tries' intentos
        no sale uno así (por ejemplo «<» o «3/4»), devuelve None."""
        if not self.admite_teclado:
            return None
        for _ in range(tries):
            ex = self.generate(difficulty)
            answer = str(ex["answer"])
            if answer.isdigit() and int(answer) <= 999:
                ex["kind"] = "number"
                ex.pop("options", None)
                return ex
        return None

    def check(self, exercise: dict, answer) -> bool:
        """Comparación por defecto; sobrescribir si la respuesta no es un valor simple."""
        return str(answer).strip() == str(exercise["answer"])

    @staticmethod
    def choices(correct: int, count: int = 3, spread: int = 3, minimum: int = 0) -> list:
        """Opciones numéricas únicas, mezcladas, que incluyen la correcta."""
        opts = {correct}
        tries = 0
        while len(opts) < count and tries < 100:
            opts.add(max(minimum, correct + random.randint(-spread, spread)))
            tries += 1
        opts = list(opts)
        random.shuffle(opts)
        return opts

    @staticmethod
    def options_from(correct: int, candidates, count: int = 3, minimum: int = 0) -> list:
        """Opciones con distractores elegidos (errores típicos). Si faltan, rellena con vecinos."""
        pool = list({c for c in candidates if c != correct and c >= minimum})
        random.shuffle(pool)
        opts = [correct] + pool[:count - 1]
        step = 1
        while len(opts) < count and step < 100:
            for c in (correct + step, correct - step):
                if len(opts) < count and c >= minimum and c not in opts:
                    opts.append(c)
            step += 1
        random.shuffle(opts)
        return opts
