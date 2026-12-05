import random
from .base import ExerciseModule

FIGURAS = ["🔴", "🟦", "⭐", "🔺", "🟩", "💜"]


class ContarFiguras(ExerciseModule):
    name = "contar_figuras"

    def generate(self, difficulty):
        n_tipos = 2 if difficulty == 1 else 3
        max_n = {1: 5, 2: 7, 3: 9}.get(difficulty, 5)

        tipos = random.sample(FIGURAS, n_tipos)
        cuentas = [random.randint(1, max_n) for _ in tipos]
        objetivo = random.randrange(n_tipos)

        items = [t for t, c in zip(tipos, cuentas) for _ in range(c)]
        random.shuffle(items)

        return {
            "title": f"¿Cuántos {tipos[objetivo]} hay?",
            "prompt": " ".join(items),
            "kind": "choice",
            "options": self.choices(cuentas[objetivo], minimum=1),
            "answer": cuentas[objetivo],
        }
