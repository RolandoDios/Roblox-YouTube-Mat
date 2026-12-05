import math
import random
from .base import ExerciseModule

COLORES = ["#74c0fc", "#ff8787", "#8ce99a", "#e599f7", "#ffc078"]
RECTANGULO = [(40, 95), (260, 95), (260, 205), (40, 205)]


class ContarLados(ExerciseModule):
    name = "contar_lados"

    def generate(self, difficulty):
        # Dificultad 1: triángulo, cuadrado o rectángulo, con las esquinas marcadas. 3 opciones.
        # Dificultad 2: figuras de 3 a 6 lados, girada al azar, sin marcas. 3 opciones.
        # Dificultad 3: figuras de 3 a 8 lados; a veces pregunta por esquinas en vez de lados. 4 opciones.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            n = random.choice([3, 4, "rect"])
        elif difficulty == 2:
            n = random.randint(3, 6)
        else:
            n = random.randint(3, 8)

        if n == "rect":
            puntos, n = RECTANGULO, 4
        else:
            giro = random.uniform(0, 2 * math.pi) if difficulty > 1 else -math.pi / 2
            if difficulty == 1 and n == 4:
                giro = math.pi / 4  # cuadrado derecho
            puntos = [(150 + 115 * math.cos(giro + 2 * math.pi * i / n),
                       150 + 115 * math.sin(giro + 2 * math.pi * i / n)) for i in range(n)]

        pregunta = "esquinas" if difficulty == 3 and random.random() < 0.4 else "lados"
        title = "¿Cuántas esquinas tiene?" if pregunta == "esquinas" else "¿Cuántos lados tiene?"

        return {
            "title": title,
            "prompt": "Mira la figura",
            "html": self._svg(puntos, random.choice(COLORES), marcar=difficulty == 1),
            "kind": "choice",
            "options": self.options_from(n, [n - 1, n + 1, n + 2, n - 2],
                                         count=4 if difficulty == 3 else 3, minimum=3),
            "answer": n,
        }

    @staticmethod
    def _svg(puntos, color, marcar):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in puntos)
        partes = [f'<polygon points="{pts}" fill="{color}" stroke="#333" stroke-width="6" '
                  f'stroke-linejoin="round"/>']
        if marcar:
            partes += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="#333"/>' for x, y in puntos]
        return ('<svg viewBox="0 0 300 300" width="300" height="300">'
                + "".join(partes) + "</svg>")
