import random
from .base import ExerciseModule

X0, DX, Y = 40, 62, 110     # dónde empieza la recta, distancia entre marcas, altura de la recta


def recta_svg(inicio, paso, flecha, con_medio):
    """Recta con 11 marcas (0 a 10). Tiene número solo en los extremos (y en el medio si
    con_medio). Una flecha roja señala la marca 'flecha'."""
    s = (f'<line x1="{X0 - 25}" y1="{Y}" x2="{X0 + 10 * DX + 25}" y2="{Y}" '
         f'stroke="#333" stroke-width="5" stroke-linecap="round"/>')
    for j in range(11):
        x = X0 + j * DX
        con_numero = j in (0, 10) or (con_medio and j == 5)
        largo = 20 if con_numero else 13
        s += f'<line x1="{x}" y1="{Y - largo}" x2="{x}" y2="{Y + largo}" stroke="#333" stroke-width="4"/>'
        if con_numero:
            s += (f'<text x="{x}" y="{Y + 55}" font-size="30" font-weight="bold" text-anchor="middle" '
                  f'font-family="Segoe UI" fill="#333">{inicio + j * paso}</text>')
    x = X0 + flecha * DX
    s += f'<polygon points="{x - 16},{Y - 62} {x + 16},{Y - 62} {x},{Y - 22}" fill="#e03131"/>'
    return (f'<svg viewBox="0 0 {2 * X0 + 10 * DX} 180" width="840" height="216" '
            f'style="max-width:85vw;height:auto">{s}</svg>')


class RectaNumerica(ExerciseModule):
    name = "recta_numerica"

    def generate(self, difficulty):
        # Dificultad 1: de 0 a 10 de 1 en 1, con el 0, el 5 y el 10 escritos. 3 opciones.
        # Dificultad 2: desde 0, de 2 en 2, de 5 en 5 o de 10 en 10, con el medio escrito. 3 opciones;
        #               error típico: contar las marcas de 1 en 1.
        # Dificultad 3: empieza en otro número (o de 100 en 100) y solo están escritos los extremos.
        #               4 opciones.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            inicio, paso = 0, 1
        elif difficulty == 2:
            inicio, paso = 0, random.choice([2, 5, 10])
        else:
            paso = random.choice([2, 5, 10, 100])
            inicio = 0 if paso == 100 else paso * random.randint(1, 10)
        con_medio = difficulty < 3
        flecha = random.choice([j for j in range(1, 10) if not (con_medio and j == 5)])
        ans = inicio + flecha * paso

        cands = [ans + paso, ans - paso, inicio + flecha, ans + 1, ans - 1]
        if paso == 1:
            cands += [ans + 2, ans - 2]
        return {
            "title": "¿Qué número marca la flecha? 🔻",
            "prompt": f"Recta de {inicio} a {inicio + 10 * paso}",
            "html": recta_svg(inicio, paso, flecha, con_medio),
            "kind": "choice",
            "options": self.options_from(ans, cands, count=4 if difficulty == 3 else 3),
            "answer": ans,
        }
