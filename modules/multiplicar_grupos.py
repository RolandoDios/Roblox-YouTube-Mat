import random
from .base import ExerciseModule

OBJETOS = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟"]

GRUPO = ('<span style="display:inline-block;border:4px dashed #b197fc;border-radius:24px;'
         'padding:2px 12px;margin:6px;white-space:nowrap">{}</span>')


class MultiplicarGrupos(ExerciseModule):
    name = "multiplicar_grupos"

    def generate(self, difficulty):
        # Dificultad 1: 2 a 4 grupos de 2 objetos dibujados; contar el total (máx. 8). 3 opciones.
        # Dificultad 2: 2 a 4 grupos de 2, 3 o 5 dibujados, con su multiplicación "3 × 2". 3 opciones.
        # Dificultad 3: tablas del 2, 5 y 10 sin dibujo (× 1 a 10). 4 opciones.
        difficulty = min(max(difficulty, 1), 3)
        obj = random.choice(OBJETOS)

        if difficulty == 3:
            tabla, f = random.choice([2, 5, 10]), random.randint(1, 10)
            a, b = random.choice([(f, tabla), (tabla, f)])
            ans = a * b
            return {
                "title": "¿Cuánto es?",
                "prompt": f"{a} × {b} = ?",
                "kind": "choice",
                "options": self.options_from(ans, [ans + tabla, ans - tabla, ans + 1, ans - 1], count=4),
                "answer": ans,
            }

        size = 2 if difficulty == 1 else random.choice([2, 3, 5])
        grupos = random.randint(2, 4)
        ans = size * grupos
        dibujo = "".join(GRUPO.format(obj * size) for _ in range(grupos))
        html = f'<div style="font-size:52px;line-height:1.2">{dibujo}</div>'
        if difficulty == 2:
            html += f'<div style="font-size:56px;margin-top:10px">{grupos} × {size} = ?</div>'

        return {
            "title": f"¿Cuántos {obj} hay?",
            "prompt": " ".join([obj * size] * grupos),
            "html": html,
            "kind": "choice",
            "options": self.options_from(ans, [ans + 1, ans - 1, ans + size, ans - size, ans + 2], minimum=1),
            "answer": ans,
        }
