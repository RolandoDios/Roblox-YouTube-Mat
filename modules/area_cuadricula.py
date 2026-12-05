import random
from .base import ExerciseModule

CELDA = 44
N = 6            # cuadrícula de 6 × 6
M = 10           # margen del dibujo
COLORES = ["#4dabf7", "#ff6b6b", "#51cf66", "#cc5de8", "#ff922b"]


class AreaCuadricula(ExerciseModule):
    name = "area_cuadricula"

    def generate(self, difficulty):
        # Dificultad 1: rectángulo de 1 a 2 filas × 2 a 3 columnas (máx. 6 cuadritos). 3 opciones.
        # Dificultad 2: rectángulo de 2 a 3 filas × 2 a 4 columnas (máx. 12). 3 opciones.
        # Dificultad 3: rectángulo de 2 a 5 filas × 3 a 6 columnas (máx. 30); conviene contar
        #               filas × columnas. 4 opciones; un distractor es filas + columnas.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            filas, cols = random.randint(1, 2), random.randint(2, 3)
        elif difficulty == 2:
            filas, cols = random.randint(2, 3), random.randint(2, 4)
        else:
            filas, cols = random.randint(2, 5), random.randint(3, 6)
        if random.random() < 0.5:
            filas, cols = cols, filas  # a veces vertical

        f0, c0 = random.randint(0, N - filas), random.randint(0, N - cols)
        ans = filas * cols

        return {
            "title": "¿Cuántos cuadritos de color?",
            "prompt": "Cuenta los cuadritos",
            "html": self._svg(f0, c0, filas, cols, random.choice(COLORES)),
            "kind": "choice",
            "options": self.options_from(ans, [ans + 1, ans - 1, filas + cols, ans + cols, ans - cols,
                                               ans + filas, ans - filas],
                                         count=4 if difficulty == 3 else 3, minimum=1),
            "answer": ans,
        }

    @staticmethod
    def _svg(f0, c0, filas, cols, color):
        lado = N * CELDA
        partes = [f'<rect x="{M + c0 * CELDA}" y="{M + f0 * CELDA}" width="{cols * CELDA}" '
                  f'height="{filas * CELDA}" fill="{color}"/>']
        for i in range(N + 1):
            p = M + i * CELDA
            partes.append(f'<line x1="{M}" y1="{p}" x2="{M + lado}" y2="{p}" stroke="#555" stroke-width="2"/>')
            partes.append(f'<line x1="{p}" y1="{M}" x2="{p}" y2="{M + lado}" stroke="#555" stroke-width="2"/>')
        total = lado + 2 * M
        return (f'<svg viewBox="0 0 {total} {total}" width="{total}" height="{total}">'
                + "".join(partes) + "</svg>")
