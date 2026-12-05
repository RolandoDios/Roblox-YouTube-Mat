import random
from .base import ExerciseModule

# Cambiar estos valores según las monedas y billetes del país.
SIMBOLO = "$"
MONEDAS_CHICAS = [1, 2, 5]           # nivel 1
MONEDAS = [1, 2, 5, 10]              # se dibujan redondas
BILLETES = [20, 50]                  # se dibujan rectangulares
PAGOS = [10, 20, 50]                 # con cuánto se paga en el nivel 3
TOPE_NIVEL_2 = 50                    # el total del nivel 2 no pasa de esto
COSAS = ["🍦", "🧃", "🍭", "🧸", "📒", "🎨", "🪀", "🍫"]


def dinero_svg(valores):
    """Monedas (círculos) y billetes (rectángulos) en una fila, de mayor a menor."""
    s, x = "", 10
    for v in sorted(valores, reverse=True):
        if v in BILLETES:
            s += (f'<rect x="{x}" y="15" width="150" height="80" rx="10" fill="#b2f2bb" '
                  f'stroke="#2f9e44" stroke-width="4"/>'
                  f'<text x="{x + 75}" y="67" font-size="34" font-weight="bold" text-anchor="middle" '
                  f'font-family="Segoe UI" fill="#2b8a3e">{SIMBOLO}{v}</text>')
            x += 164
        else:
            dorada = v >= 5
            s += (f'<circle cx="{x + 45}" cy="55" r="42" fill="{"#ffd43b" if dorada else "#dee2e6"}" '
                  f'stroke="{"#e0a800" if dorada else "#868e96"}" stroke-width="4"/>'
                  f'<text x="{x + 45}" y="65" font-size="28" font-weight="bold" text-anchor="middle" '
                  f'font-family="Segoe UI" fill="#333">{SIMBOLO}{v}</text>')
            x += 104
    return (f'<svg viewBox="0 0 {x} 110" width="{int(x * 1.2)}" height="132" '
            f'style="max-width:85vw;height:auto">{s}</svg>')


class Dinero(ExerciseModule):
    name = "dinero"

    def generate(self, difficulty):
        # Dificultad 1: 2 a 4 monedas chicas (1, 2, 5); ¿cuánto dinero hay? 3 opciones;
        #               error típico: contar las monedas en vez de sumar su valor.
        # Dificultad 2: 3 a 5 monedas y billetes, total hasta 50. 4 opciones.
        # Dificultad 3: «Tienes $20 y compras algo de $13. ¿Cuánto te sobra?». Teclado numérico.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 3:
            paga = random.choice(PAGOS)
            precio = random.randint(paga // 2 + 1, paga - 1)
            cosa = random.choice(COSAS)
            texto = f"Compras {cosa} que cuesta {SIMBOLO}{precio}. ¿Cuánto dinero te sobra?"
            return {
                "title": "¿Cuánto te sobra? 💰",
                "prompt": f"Tienes {SIMBOLO}{paga}. {texto}",
                "html": (f'<div style="font-size:38px">Tienes:</div>{dinero_svg([paga])}'
                         f'<div style="font-size:38px;line-height:1.45;max-width:900px;margin-top:8px">'
                         f'{texto}</div>'),
                "kind": "number",
                "answer": paga - precio,
            }

        if difficulty == 1:
            valores = [random.choice(MONEDAS_CHICAS) for _ in range(random.randint(2, 4))]
        else:
            while True:
                valores = [random.choice(MONEDAS + BILLETES) for _ in range(random.randint(3, 5))]
                if sum(valores) <= TOPE_NIVEL_2:
                    break
        total = sum(valores)
        cands = [total + 1, total - 1, len(valores), total + 2, total - 2]
        if difficulty == 2:
            cands += [total + 5, total - 5, total + 10, total - 10]
        return {
            "title": "¿Cuánto dinero hay? 💰",
            "prompt": " + ".join(f"{SIMBOLO}{v}" for v in valores),
            "html": dinero_svg(valores),
            "kind": "choice",
            "options": self.options_from(total, cands, count=3 if difficulty == 1 else 4, minimum=1),
            "answer": total,
        }
