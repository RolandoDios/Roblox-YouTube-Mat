import math
import random
from .base import ExerciseModule

COLORES = ["#4dabf7", "#ff6b6b", "#51cf66", "#cc5de8", "#ff922b"]
OBJETOS = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟"]
NOMBRES = {2: "la mitad", 3: "un tercio", 4: "un cuarto"}


def pizza_svg(n, pintadas, color):
    """Círculo dividido en n partes iguales; se pintan las de 'pintadas'."""
    s = ""
    for i in range(n):
        a0 = -math.pi / 2 + 2 * math.pi * i / n
        a1 = a0 + 2 * math.pi / n
        x0, y0 = 150 + 120 * math.cos(a0), 150 + 120 * math.sin(a0)
        x1, y1 = 150 + 120 * math.cos(a1), 150 + 120 * math.sin(a1)
        relleno = color if i in pintadas else "#fff"
        s += (f'<path d="M150,150 L{x0:.1f},{y0:.1f} A120,120 0 0 1 {x1:.1f},{y1:.1f} Z" '
              f'fill="{relleno}" stroke="#333" stroke-width="5" stroke-linejoin="round"/>')
    return f'<svg viewBox="0 0 300 300" width="300" height="300">{s}</svg>'


def barra_svg(n, pintadas, color):
    """Rectángulo dividido en n partes iguales."""
    ancho = 420 / n
    s = ""
    for i in range(n):
        relleno = color if i in pintadas else "#fff"
        s += (f'<rect x="{10 + i * ancho:.1f}" y="10" width="{ancho:.1f}" height="120" '
              f'fill="{relleno}" stroke="#333" stroke-width="5"/>')
    return f'<svg viewBox="0 0 440 140" width="572" height="182" style="max-width:85vw;height:auto">{s}</svg>'


class FraccionesFigura(ExerciseModule):
    name = "fracciones_figura"

    def generate(self, difficulty):
        # Dificultad 1: pizza o barra en 2, 3 o 4 partes con 1 pintada. Botones fijos 1/2, 1/3, 1/4.
        # Dificultad 2: en 2, 3, 4, 5, 6 u 8 partes, con varias pintadas (3/4). 3 opciones;
        #               errores típicos: contar las partes sin pintar (1/4) o pintadas/sin pintar (3/1).
        # Dificultad 3: «¿Cuánto es la mitad de 8?» (mitad, tercio o cuarto), con dibujos. 4 opciones.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 3:
            return self._parte_de()

        n = random.choice([2, 3, 4]) if difficulty == 1 else random.choice([2, 3, 4, 5, 6, 8])
        k = 1 if difficulty == 1 else random.randint(1, n - 1)
        dibujo = random.choice([pizza_svg, barra_svg])
        html = dibujo(n, random.sample(range(n), k), random.choice(COLORES))
        ans = f"{k}/{n}"

        if difficulty == 1:
            options = ["1/2", "1/3", "1/4"]
        else:
            cands = [(n - k, n), (k, n - k), (k + 1, n), (k, n + 1), (k, n + 2)]
            pool = list(dict.fromkeys(f"{a}/{b}" for a, b in cands if 1 <= a < b))
            pool = [p for p in pool if p != ans]
            options = [ans] + pool[:2]
            random.shuffle(options)

        return {
            "title": "¿Qué parte está pintada?",
            "prompt": f"{k} de {n} partes",
            "html": html,
            "kind": "choice",
            "options": options,
            "answer": ans,
        }

    def _parte_de(self):
        n = random.choice([2, 3, 4])
        cada = random.randint(1, 10 if n == 2 else 6 if n == 3 else 5)
        total = n * cada
        obj = random.choice(OBJETOS)
        nombre = NOMBRES[n]
        return {
            "title": f"¿Cuánto es {nombre} de {total}?",
            "prompt": f"1/{n} de {total} = ?",
            "html": (f'<div style="font-size:44px;line-height:1.3;max-width:900px">{obj * total}</div>'
                     f'<div style="font-size:64px;margin-top:12px">1/{n} de {total} = ?</div>'),
            "kind": "choice",
            "options": self.options_from(cada, [total, cada + 1, cada - 1, total - cada, 2 * cada, cada + n],
                                         count=4, minimum=1),
            "answer": cada,
        }
