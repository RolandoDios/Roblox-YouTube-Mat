import random
from .base import ExerciseModule

CM = 50          # píxeles por centímetro en el dibujo
X0 = 30          # dónde está el 0 de la regla
COLORES = ["#4dabf7", "#ff6b6b", "#51cf66", "#cc5de8", "#ff922b"]


class MedirRegla(ExerciseModule):
    name = "medir_regla"

    def generate(self, difficulty):
        # Dificultad 1: barra que empieza en 0 y mide 1 a 5 cm. 3 opciones.
        # Dificultad 2: barra que empieza en 0 y mide 3 a 10 cm. 3 opciones.
        # Dificultad 3: barra que empieza en 1 a 4 y mide 2 a 6 cm (hay que restar). 4 opciones;
        #               uno de los distractores es el número donde termina la barra.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            start, length = 0, random.randint(1, 5)
        elif difficulty == 2:
            start, length = 0, random.randint(3, 10)
        else:
            start = random.randint(1, 4)
            length = random.randint(2, min(6, 10 - start))
        end = start + length

        cands = [length - 1, length + 1, length + 2, length - 2]
        if difficulty == 3:
            cands.append(end)
        options = self.options_from(length, cands, count=4 if difficulty == 3 else 3, minimum=1)

        return {
            "title": "¿Cuántos cm mide?",
            "prompt": "Mide la barra",
            "html": self._svg(start, end, random.choice(COLORES)),
            "kind": "choice",
            "options": options,
            "answer": length,
        }

    @staticmethod
    def _svg(start, end, color):
        partes = [f'<rect x="{X0 - 18}" y="80" width="{10 * CM + 36}" height="64" rx="8" '
                  f'fill="#ffe8a3" stroke="#d9a800" stroke-width="3"/>']
        for i in range(11):
            x = X0 + i * CM
            partes.append(f'<line x1="{x}" y1="80" x2="{x}" y2="104" stroke="#333" stroke-width="3"/>')
            partes.append(f'<text x="{x}" y="132" font-size="24" text-anchor="middle" '
                          f'font-family="Segoe UI" fill="#333">{i}</text>')
        xa, xb = X0 + start * CM, X0 + end * CM
        partes.append(f'<rect x="{xa}" y="26" width="{xb - xa}" height="34" rx="6" fill="{color}"/>')
        for x in (xa, xb):
            partes.append(f'<line x1="{x}" y1="60" x2="{x}" y2="80" stroke="{color}" '
                          f'stroke-width="3" stroke-dasharray="5 4"/>')
        return ('<svg viewBox="0 0 560 160" width="840" height="240" style="max-width:85vw;height:auto">'
                + "".join(partes) + "</svg>")
