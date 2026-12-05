import random
from .base import ExerciseModule

OBJETOS = ["🍎", "⭐", "🐶", "🚗", "🍓", "🐟", "🎈", "🍪"]


class SumasEmoji(ExerciseModule):
    name = "sumas_emoji"

    def generate(self, difficulty):
        # Dificultad 1: sumas y restas con emojis, números del 1 al 5. 3 opciones.
        # Dificultad 2: sumas y restas con emojis, números del 1 al 8. 3 opciones.
        # Dificultad 3: sumas y restas de dos dígitos sin llevar ni pedir prestado
        #               (ej. 23 + 14, 58 − 21). 4 opciones; distractores ±1 y ±10.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 3:
            return self._dos_digitos()

        top = 5 if difficulty == 1 else 8
        obj = random.choice(OBJETOS)
        if random.random() < 0.7:
            a, b = random.randint(1, top), random.randint(1, top)
            ans, op = a + b, "+"
        else:
            a = random.randint(2, top)
            b = random.randint(1, a - 1)
            ans, op = a - b, "−"

        return {
            "title": "¿Cuántos hay?",
            "prompt": f"{obj * a} {op} {obj * b} = ?",
            "kind": "choice",
            "options": self.choices(ans, minimum=0),
            "answer": ans,
        }

    def _dos_digitos(self):
        if random.random() < 0.7:
            ta = random.randint(1, 8)
            tb = random.randint(1, 9 - ta)
            ua = random.randint(0, 9)
            ub = random.randint(0, 9 - ua)
            a, b = 10 * ta + ua, 10 * tb + ub
            ans, op = a + b, "+"
        else:
            ta = random.randint(2, 9)
            tb = random.randint(1, ta - 1)
            ua = random.randint(0, 9)
            ub = random.randint(0, ua)
            a, b = 10 * ta + ua, 10 * tb + ub
            ans, op = a - b, "−"

        return {
            "title": "¿Cuánto es?",
            "prompt": f"{a} {op} {b} = ?",
            "kind": "choice",
            "options": self.options_from(ans, [ans + 10, ans - 10, ans + 1, ans - 1], count=4),
            "answer": ans,
        }
