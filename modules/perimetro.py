import math
import random
from .base import ExerciseModule

COLORES = ["#74c0fc", "#ff8787", "#8ce99a", "#e599f7", "#ffc078"]
CX, CY = 220, 170           # centro del dibujo


def figura_svg(puntos, etiquetas, color):
    """Polígono con el número de cada lado afuera, junto al medio del lado ('' = sin número)."""
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in puntos)
    s = (f'<polygon points="{pts}" fill="{color}" stroke="#333" stroke-width="6" '
         f'stroke-linejoin="round"/>')
    n = len(puntos)
    for i, texto in enumerate(etiquetas):
        if not texto:
            continue
        (x1, y1), (x2, y2) = puntos[i], puntos[(i + 1) % n]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - CX, my - CY
        largo = math.hypot(dx, dy) or 1
        lx, ly = mx + dx / largo * 42, my + dy / largo * 34 + 10
        s += (f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="28" font-weight="bold" text-anchor="middle" '
              f'font-family="Segoe UI" fill="#333">{texto}</text>')
    return (f'<svg viewBox="0 0 440 340" width="528" height="408" '
            f'style="max-width:85vw;height:auto">{s}</svg>')


def rectangulo(largo, ancho):
    w, h = 100 + 20 * largo, 60 + 16 * ancho
    x0, y0 = CX - w / 2, CY - h / 2
    return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]


def cuadrado(lado):
    t = 120 + 15 * lado
    x0, y0 = CX - t / 2, CY - t / 2
    return [(x0, y0), (x0 + t, y0), (x0 + t, y0 + t), (x0, y0 + t)]


def triangulo():
    return [(CX + random.randint(-50, 50), 50), (CX + 140, 280), (CX - 140, 280)]


def regular(n):
    return [(CX + 115 * math.cos(-math.pi / 2 + 2 * math.pi * i / n),
             CY + 115 * math.sin(-math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]


class Perimetro(ExerciseModule):
    name = "perimetro"

    def generate(self, difficulty):
        # Dificultad 1: rectángulo o triángulo con todos los lados escritos (1 a 5 cm). 3 opciones.
        # Dificultad 2: triángulo, rectángulo o pentágono con todos los lados escritos (2 a 9 cm).
        #               4 opciones; errores típicos: olvidar un lado o, en el rectángulo, multiplicar.
        # Dificultad 3: rectángulo con solo dos lados escritos o cuadrado con uno solo (los lados de
        #               enfrente miden igual). 4 opciones; errores típicos: sumar solo lo escrito, el área.
        difficulty = min(max(difficulty, 1), 3)
        color = random.choice(COLORES)
        ayuda = "Suma todos los lados"
        area = None

        if difficulty < 3:
            tipos = ["rect", "tri"] if difficulty == 1 else ["rect", "tri", "penta"]
            tipo = random.choice(tipos)
            lo, hi = (1, 5) if difficulty == 1 else (2, 9)
            if tipo == "rect":
                largo = random.randint(max(lo, 2), hi)
                ancho = random.randint(lo, largo)
                lados = [largo, ancho, largo, ancho]
                puntos = rectangulo(largo, ancho)
                area = largo * ancho
            elif tipo == "tri":
                lados = [random.randint(lo, hi) for _ in range(3)]
                puntos = triangulo()
            else:
                lados = [random.randint(lo, hi) for _ in range(5)]
                puntos = regular(5)
            etiquetas = [f"{v} cm" for v in lados]
            ans = sum(lados)
            cands = [ans + 1, ans - 1, ans + 2, ans - 2]
            if difficulty == 2:
                cands += [ans - v for v in lados]
                if area:
                    cands.append(area)
        elif random.random() < 0.6:
            largo = random.randint(3, 10)
            ancho = random.randint(2, min(8, largo - 1))
            puntos = rectangulo(largo, ancho)
            etiquetas = [f"{largo} cm", f"{ancho} cm", "", ""]
            ans = 2 * (largo + ancho)
            cands = [largo + ancho, largo * ancho, 2 * largo + ancho, largo + 2 * ancho, ans + 2]
            ayuda = "Los lados de enfrente miden lo mismo"
        else:
            lado = random.randint(2, 9)
            puntos = cuadrado(lado)
            etiquetas = [f"{lado} cm", "", "", ""]
            ans = 4 * lado
            cands = [lado, 2 * lado, 3 * lado, lado * lado, ans + 1]
            ayuda = "Es un cuadrado: todos sus lados miden lo mismo"

        return {
            "title": "¿Cuánto mide todo el borde? 📏",
            "prompt": " + ".join(e or "?" for e in etiquetas),
            "html": (figura_svg(puntos, etiquetas, color) +
                     f'<div style="font-size:28px;color:#666">{ayuda}</div>'),
            "kind": "choice",
            "options": self.options_from(ans, cands, count=3 if difficulty == 1 else 4, minimum=1),
            "answer": ans,
        }
