import random
from .base import ExerciseModule

OBJETOS = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟", "🐶", "🚗"]
COLUMNA = ('<span style="display:inline-flex;flex-direction:column;margin:0 8px;'
           'vertical-align:top">{}</span>')
LEYENDA = ('<div style="font-size:26px;color:#666;margin-top:14px">'
           'Par: todos tienen pareja 👫 &nbsp;·&nbsp; Impar: sobra uno</div>')


def con_paridad(lo, hi, par):
    while True:
        x = random.randint(lo, hi)
        if (x % 2 == 0) == par:
            return x


class ParImpar(ExerciseModule):
    name = "par_impar"
    admite_teclado = False  # niveles 2-3: el número correcto se elige entre las opciones

    def generate(self, difficulty):
        # Dificultad 1: 2 a 10 emojis acomodados en parejas; ¿es par o impar? Botones Par / Impar.
        # Dificultad 2: «¿Cuál número es par?» (o impar) entre 3 números de 10 a 99.
        # Dificultad 3: igual con 4 números de 100 a 999; trampa: la decena tiene la paridad
        #               buscada pero la unidad no (583 no es par aunque tenga un 8).
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            n = random.randint(2, 10)
            obj = random.choice(OBJETOS)
            columnas = "".join(COLUMNA.format(f"<span>{obj}</span>" * min(2, n - i))
                               for i in range(0, n, 2))
            return {
                "title": "¿Es par o impar?",
                "prompt": obj * n,
                "html": f'<div style="font-size:56px;line-height:1.15">{columnas}</div>' + LEYENDA,
                "kind": "choice",
                "options": ["Par", "Impar"],
                "answer": "Par" if n % 2 == 0 else "Impar",
            }

        par = random.random() < 0.5
        if difficulty == 2:
            correcto = con_paridad(10, 99, par)
            otros = set()
            while len(otros) < 2:
                otros.add(con_paridad(10, 99, not par))
        else:
            # correcto: decena de la otra paridad; distractores: decena de la paridad buscada
            correcto = (100 * random.randint(1, 9) + 10 * con_paridad(0, 9, not par)
                        + con_paridad(0, 9, par))
            otros = set()
            while len(otros) < 3:
                otros.add(100 * random.randint(1, 9) + 10 * con_paridad(0, 9, par)
                          + con_paridad(0, 9, not par))
        options = [correcto] + list(otros)
        random.shuffle(options)
        return {
            "title": f"¿Cuál número es {'par' if par else 'impar'}?",
            "prompt": "  ".join(map(str, options)),
            "html": '<div style="font-size:36px">Toca el número correcto 👇</div>',
            "kind": "choice",
            "options": options,
            "answer": correcto,
        }
