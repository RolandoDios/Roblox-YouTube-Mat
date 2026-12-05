import random
from .base import ExerciseModule

FRUTAS = ["🍎", "🍓", "🍊", "🍐", "🍒", "🍉"]   # todas en femenino: manzanas, fresas, naranjas...

FILA = ('<div style="display:flex;align-items:center;gap:14px;margin:6px 0">'
        '<span style="border-right:4px solid #b197fc;padding-right:14px">{}</span>'
        '<span style="letter-spacing:4px">{}</span></div>')


def grafico_html(frutas, dibujos, vale):
    filas = "".join(FILA.format(f, f * d) for f, d in zip(frutas, dibujos))
    html = f'<div style="font-size:44px;line-height:1.2;text-align:left">{filas}</div>'
    if vale > 1:
        html += f'<div style="font-size:28px;color:#666;margin-top:10px">Cada dibujo vale {vale}</div>'
    return html


class Pictograma(ExerciseModule):
    name = "pictograma"

    def generate(self, difficulty):
        # Dificultad 1: 3 frutas (1 a 6 de cada una). «¿Cuántas 🍎 hay?» o «¿De cuál fruta hay más?».
        #               3 opciones.
        # Dificultad 2: 4 frutas (1 a 8). «¿Cuántas 🍎 más que 🍐?», «¿Cuántas 🍎 y 🍐 en total?» o
        #               «¿De cuál fruta hay menos?». 3 o 4 opciones.
        # Dificultad 3: 4 frutas y cada dibujo vale 2. Cuántas hay, diferencia o total. 4 opciones;
        #               error típico: contar los dibujos sin multiplicar por 2.
        difficulty = min(max(difficulty, 1), 3)
        n = 3 if difficulty == 1 else 4
        top = 6 if difficulty == 1 else 8
        vale = 2 if difficulty == 3 else 1
        frutas = random.sample(FRUTAS, n)
        dibujos = random.sample(range(1, top + 1), n)       # todos distintos: no hay empates
        valores = [d * vale for d in dibujos]
        html = grafico_html(frutas, dibujos, vale)

        if difficulty == 1:
            pregunta = random.choice(["cuantas", "mas"])
        elif difficulty == 2:
            pregunta = random.choice(["diferencia", "total", "menos"])
        else:
            pregunta = random.choice(["cuantas", "diferencia", "total"])

        if pregunta in ("mas", "menos"):
            elegir = max if pregunta == "mas" else min
            i = valores.index(elegir(valores))
            options = list(frutas)
            random.shuffle(options)
            return {
                "title": f"¿De cuál fruta hay {'más' if pregunta == 'mas' else 'menos'}? 📊",
                "prompt": " ".join(f"{f}×{v}" for f, v in zip(frutas, valores)),
                "html": html,
                "kind": "choice",
                "options": options,
                "answer": frutas[i],
            }

        count = 3 if difficulty < 3 else 4
        if pregunta == "cuantas":
            i = random.randrange(n)
            ans = valores[i]
            titulo = f"¿Cuántas {frutas[i]} hay? 📊"
            cands = [ans + 1, ans - 1, ans + 2, dibujos[i], ans + vale, ans - vale]
        else:
            i, j = random.sample(range(n), 2)
            if valores[i] < valores[j]:
                i, j = j, i
            a, b = valores[i], valores[j]
            if pregunta == "diferencia":
                ans = a - b
                titulo = f"¿Cuántas {frutas[i]} más que {frutas[j]} hay? 📊"
                cands = [a + b, ans + 1, ans - 1, a, b, dibujos[i] - dibujos[j]]
            else:
                ans = a + b
                titulo = f"¿Cuántas {frutas[i]} y {frutas[j]} hay en total? 📊"
                cands = [a - b, ans + 1, ans - 1, ans + 2, dibujos[i] + dibujos[j]]

        return {
            "title": titulo,
            "prompt": " ".join(f"{f}×{v}" for f, v in zip(frutas, valores)),
            "html": html,
            "kind": "choice",
            "options": self.options_from(ans, cands, count=count, minimum=1),
            "answer": ans,
        }
