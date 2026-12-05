import random
from .base import ExerciseModule

C, G = 22, 10                       # tamaño de un cuadrito y separación en el dibujo
AZUL, NARANJA = "#4dabf7", "#ff922b"
LEYENDA = ('<div style="font-size:26px;color:#666;margin-top:12px">'
           'barra azul = 10 &nbsp;·&nbsp; cuadrito naranja = 1</div>')
LUGARES = [("centenas", 0), ("decenas", 1), ("unidades", 2)]


def bloques_svg(dec, uni):
    """Barras de 10 (azules) y cuadritos de 1 (naranjas), en columnas de 5."""
    s = ""
    x = 10
    for _ in range(dec):
        for j in range(10):
            s += (f'<rect x="{x}" y="{10 + j * C}" width="{C}" height="{C}" '
                  f'fill="{AZUL}" stroke="#1c7ed6" stroke-width="2"/>')
        x += C + G
    x += 20
    for j in range(uni):
        col, fila = divmod(j, 5)
        s += (f'<rect x="{x + col * (C + G)}" y="{10 + 9 * C - fila * (C + G)}" width="{C}" '
              f'height="{C}" fill="{NARANJA}" stroke="#e8590c" stroke-width="2"/>')
    ancho = x + 2 * (C + G) + 10
    alto = 10 * C + 20
    return (f'<svg viewBox="0 0 {ancho} {alto}" width="{int(ancho * 1.3)}" height="{int(alto * 1.3)}" '
            f'style="max-width:85vw;height:auto">{s}</svg>')


def partes_html(c, d, u):
    return (f'<div style="font-size:48px;line-height:1.5;text-align:left">'
            f'🟪 {c} centenas<br>🟦 {d} decenas<br>🟧 {u} unidades</div>')


class ValorPosicional(ExerciseModule):
    name = "valor_posicional"

    def generate(self, difficulty):
        # Dificultad 1: contar barras de 10 y cuadritos de 1 (número de 10 a 99). 3 opciones;
        #               errores típicos: dígitos al revés (34 por 43) o sumar todo (4 + 3 = 7).
        # Dificultad 2: «¿Cuántas decenas tiene 347?» o «3 centenas, 4 decenas y 7 unidades».
        #               3 o 4 opciones.
        # Dificultad 3: con canje: «3 centenas, 12 decenas y 5 unidades» = 425. Teclado numérico.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            dec, uni = random.randint(1, 9), random.randint(0, 9)
            n = 10 * dec + uni
            cands = [n + 10, n - 10, n + 1, n - 1, dec + uni]
            if uni:
                cands.append(10 * uni + dec)
            return {
                "title": "¿Qué número forman los bloques?",
                "prompt": f"{dec} barras y {uni} cuadritos",
                "html": bloques_svg(dec, uni) + LEYENDA,
                "kind": "choice",
                "options": self.options_from(n, cands, count=3, minimum=10),
                "answer": n,
            }

        if difficulty == 2:
            n = random.randint(101, 999)
            digitos = [n // 100, n // 10 % 10, n % 10]
            if random.random() < 0.5:
                lugar, i = random.choice(LUGARES)
                ans = digitos[i]
                return {
                    "title": f"¿Cuántas {lugar} tiene?",
                    "prompt": str(n),
                    "html": f'<div style="font-size:96px">{n}</div>',
                    "kind": "choice",
                    "options": self.options_from(ans, digitos, count=3),
                    "answer": ans,
                }
            c, d, u = digitos
            cands = [100 * c + 10 * u + d, c + d + u, n + 10, n - 10, n + 100]
            if d:
                cands.append(100 * d + 10 * c + u)
            return {
                "title": "¿Qué número es? 🔢",
                "prompt": f"{c} centenas, {d} decenas y {u} unidades",
                "html": partes_html(c, d, u),
                "kind": "choice",
                "options": self.options_from(n, cands, count=4, minimum=100),
                "answer": n,
            }

        c = random.randint(1, 8)
        if random.random() < 0.5:
            d, u = random.randint(10, 19), random.randint(0, 9)
        else:
            d, u = random.randint(0, 9), random.randint(10, 19)
        return {
            "title": "¿Qué número es? 🔢",
            "prompt": f"{c} centenas, {d} decenas y {u} unidades",
            "html": partes_html(c, d, u),
            "kind": "number",
            "answer": 100 * c + 10 * d + u,
        }
