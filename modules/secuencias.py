import random
from .base import ExerciseModule

FIGURAS = ["🔴", "🔵", "🟡", "🟢", "🟣", "⭐", "🍎", "🐶"]
PATRONES = ["AB", "ABC", "AAB", "ABB"]


class Secuencias(ExerciseModule):
    name = "secuencias"

    def generate(self, difficulty):
        # Dificultad 1: contar de 1 en 1 o de 2 en 2 (3, 5, 7, ❓), o figuras que se repiten
        #               (🔴🔵🔴🔵❓). 3 opciones.
        # Dificultad 2: de 2 en 2, de 5 en 5 o de 10 en 10, o hacia atrás de 1 o 2; o figuras
        #               con patrones ABC, AAB, ABB. 3 opciones; error típico: sumar 1.
        # Dificultad 3: de 3, 4, 5, 10 o 100 hacia adelante, o de 2, 5, 10 hacia atrás; el número
        #               que falta puede estar en el medio. Teclado numérico.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty < 3 and random.random() < 0.5:
            return self._figuras("AB" if difficulty == 1 else random.choice(PATRONES[1:]))

        if difficulty == 1:
            paso = random.choice([1, 2])
            inicio = random.randint(0, 10)
        elif difficulty == 2:
            paso = random.choice([2, 5, 10, -1, -2])
            if paso in (5, 10):
                inicio = paso * random.randint(0, 5)
            elif paso == 2:
                inicio = random.randint(0, 10)
            else:
                inicio = random.randint(10, 20)
        else:
            paso = random.choice([3, 4, 5, 10, 100, -2, -5, -10])
            if paso in (3, 4):
                inicio = random.randint(0, 20)
            elif paso in (5, 10):
                inicio = paso * random.randint(0, 10)
            elif paso == 100:
                inicio = 100 * random.randint(1, 5)
            else:
                inicio = -paso * random.randint(4, 10)

        largo = 4 if difficulty < 3 else 5
        nums = [inicio + paso * i for i in range(largo + 1)]

        if difficulty < 3:
            ans, visibles = nums[-1], nums[:-1]
            ultimo = visibles[-1]
            uno = 1 if paso > 0 else -1
            cands = [ans + 1, ans - 1, ultimo + uno, ans + paso]
            return {
                "title": "¿Qué número sigue?",
                "prompt": ", ".join(map(str, visibles)) + ", ❓",
                "kind": "choice",
                "options": self.options_from(ans, cands, count=3),
                "answer": ans,
            }

        nums = nums[:largo]
        hueco = random.randint(1, largo - 1)
        ans = nums[hueco]
        texto = ", ".join("❓" if i == hueco else str(v) for i, v in enumerate(nums))
        return {
            "title": "¿Qué número sigue?" if hueco == largo - 1 else "¿Qué número falta?",
            "prompt": texto,
            "kind": "number",
            "answer": ans,
        }

    def _figuras(self, patron):
        letras = sorted(set(patron))
        figs = random.sample(FIGURAS, len(letras) + 1)   # una más para usar de distractor
        mapa = dict(zip(letras, figs))
        total = random.randint(len(patron) + 3, 2 * len(patron) + 2)
        serie = [mapa[patron[i % len(patron)]] for i in range(total + 1)]
        ans = serie[-1]
        options = list(dict.fromkeys(figs))[:3]
        random.shuffle(options)
        return {
            "title": "¿Qué sigue? 🤔",
            "prompt": " ".join(serie[:-1]) + " ❓",
            "kind": "choice",
            "options": options,
            "answer": ans,
        }
