import random
from .base import ExerciseModule

SIMBOLOS = ["❤️", "⭐", "🍎", "🐶", "🍓", "🎈", "🍪", "🌙"]


class IncognitaEmoji(ExerciseModule):
    name = "incognita_emoji"

    def generate(self, difficulty):
        # Dificultad 1: suma con una incógnita. Sumando 1-5, valor 1-5, total máx. 10.
        #               Botones (3 opciones). Ej: 5 + ❤️ = 7
        # Dificultad 2: sumas (valor 1-9, total máx. 15) y restas (a − ❤️ = r, a máx. 15).
        #               Botones (4 opciones).
        # Dificultad 3: números mayores y dobles. Ej: ⭐ + ⭐ = 8, ⭐ + ⭐ + 3 = 11,
        #               4 + ⭐ = 19 (total máx. 25). Respuesta con teclado numérico.
        difficulty = min(max(difficulty, 1), 3)
        s = random.choice(SIMBOLOS)
        kind = "choice"

        if difficulty == 1:
            x, a = random.randint(1, 5), random.randint(1, 5)
            prompt = random.choice([f"{a} + {s} = {a + x}", f"{s} + {a} = {a + x}"])

        elif difficulty == 2:
            if random.random() < 0.6:
                x = random.randint(1, 9)
                a = random.randint(1, 15 - x)
                prompt = random.choice([f"{a} + {s} = {a + x}", f"{s} + {a} = {a + x}"])
            else:
                a = random.randint(2, 15)
                x = random.randint(1, a - 1)
                prompt = f"{a} − {s} = {a - x}"

        else:
            kind = "number"
            tipo = random.choice(["doble", "doble_mas", "suma"])
            if tipo == "doble":
                x = random.randint(2, 10)
                prompt = f"{s} + {s} = {2 * x}"
            elif tipo == "doble_mas":
                x, a = random.randint(2, 8), random.randint(1, 6)
                prompt = random.choice([
                    f"{s} + {s} + {a} = {2 * x + a}",
                    f"{a} + {s} + {s} = {2 * x + a}",
                ])
            else:
                x, a = random.randint(5, 15), random.randint(3, 10)
                prompt = random.choice([f"{a} + {s} = {a + x}", f"{s} + {a} = {a + x}"])

        ex = {
            "title": f"¿Cuánto vale {s}?",
            "prompt": prompt,
            "kind": kind,
            "answer": x,
        }
        if kind == "choice":
            ex["options"] = self.choices(x, count=3 if difficulty == 1 else 4, spread=2, minimum=1)
        return ex
