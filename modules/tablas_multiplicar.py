import random
from .base import ExerciseModule


class TablasMultiplicar(ExerciseModule):
    name = "tablas_multiplicar"

    def generate(self, difficulty):
        # Dificultad 1: tablas del 2, 5 y 10 (× 1 a 10), con la suma repetida como ayuda
        #               (3 × 5 → 5 + 5 + 5). 3 opciones.
        # Dificultad 2: tablas del 3 y del 4 (× 1 a 10), sin ayuda. 4 opciones.
        # Dificultad 3: tablas del 6 al 9 (× 2 a 10). Teclado numérico.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            tabla, f = random.choice([2, 5, 10]), random.randint(1, 10)
        elif difficulty == 2:
            tabla, f = random.choice([3, 4]), random.randint(1, 10)
        else:
            tabla, f = random.randint(6, 9), random.randint(2, 10)
        ans = tabla * f

        if difficulty == 1:
            # "f × tabla" = tabla sumado f veces
            ayuda = " + ".join([str(tabla)] * f)
            return {
                "title": "¿Cuánto es? ✖️",
                "prompt": f"{f} × {tabla} = ?",
                "html": (f'<div style="font-size:72px">{f} × {tabla} = ?</div>'
                         f'<div style="font-size:30px;color:#666;margin-top:10px">{ayuda}</div>'),
                "kind": "choice",
                "options": self.options_from(ans, [ans + tabla, ans - tabla, ans + 1, ans - 1]),
                "answer": ans,
            }

        a, b = random.choice([(f, tabla), (tabla, f)])
        ex = {"title": "¿Cuánto es? ✖️", "prompt": f"{a} × {b} = ?", "answer": ans}
        if difficulty == 3:
            ex["kind"] = "number"
        else:
            ex["kind"] = "choice"
            ex["options"] = self.options_from(
                ans, [ans + tabla, ans - tabla, ans + 1, ans - 1, tabla + f], count=4, minimum=1)
        return ex
