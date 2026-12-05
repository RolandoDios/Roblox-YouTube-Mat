import random
from .base import ExerciseModule

OBJETOS = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟", "🐶", "🚗"]
SIGNOS = ["<", "=", ">"]  # orden fijo de los botones

GRUPO = ('<span style="display:inline-block;border:4px dashed #b197fc;border-radius:24px;'
         'padding:2px 12px;margin:6px;white-space:nowrap;vertical-align:middle">{}</span>')
CAJA = ('<span style="display:inline-block;width:80px;height:80px;border:5px solid #888;'
        'border-radius:16px;background:#f3f0ff;vertical-align:middle;margin:0 24px"></span>')
LEYENDA = ('<div style="font-size:26px;color:#666;margin-top:16px">'
           '&gt; mayor que &nbsp;·&nbsp; &lt; menor que &nbsp;·&nbsp; = igual</div>')


class CompararNumeros(ExerciseModule):
    name = "comparar_numeros"
    admite_teclado = False  # la respuesta es un signo (<, = o >)

    def generate(self, difficulty):
        # Dificultad 1: dos grupos de emojis (1 a 7 cada uno); contar y comparar.
        # Dificultad 2: números de dos dígitos (10-99). A veces la misma decena (45 y 48)
        #               o los dígitos al revés (47 y 74).
        # Dificultad 3: números de tres dígitos (100-999). A veces la misma centena (523 y 587)
        #               o la misma centena y decena (523 y 527).
        # Siempre 3 botones fijos: <  =  >. Más o menos 1 de cada 5 es "=".
        difficulty = min(max(difficulty, 1), 3)
        a, b = self._par(difficulty)
        ans = ">" if a > b else "<" if a < b else "="

        if difficulty == 1:
            obj = random.choice(OBJETOS)
            centro = GRUPO.format(obj * a) + CAJA + GRUPO.format(obj * b)
            html = f'<div style="font-size:44px;line-height:1.2;white-space:nowrap">{centro}</div>'
        else:
            html = f'<div style="font-size:72px;white-space:nowrap">{a}{CAJA}{b}</div>'

        return {
            "title": "¿Qué signo va en el cuadro?",
            "prompt": f"{a}  ?  {b}",
            "html": html + LEYENDA,
            "kind": "choice",
            "options": list(SIGNOS),
            "answer": ans,
        }

    @staticmethod
    def _par(difficulty):
        r = random.random()
        if difficulty == 1:
            a = random.randint(1, 7)
            if r < 0.2:
                return a, a
            return a, random.choice([x for x in range(1, 8) if x != a])

        if difficulty == 2:
            a = random.randint(10, 99)
            dec, uni = divmod(a, 10)
            if r < 0.2:
                return a, a
            if r < 0.55:  # misma decena: hay que fijarse en las unidades
                return a, dec * 10 + random.choice([u for u in range(10) if u != uni])
            if r < 0.7 and uni not in (0, dec):  # dígitos al revés
                return a, uni * 10 + dec
            return a, random.choice([x for x in range(10, 100) if x != a])

        a = random.randint(100, 999)
        cen, resto = divmod(a, 100)
        if r < 0.2:
            return a, a
        if r < 0.45:  # misma centena
            return a, cen * 100 + random.choice([x for x in range(100) if x != resto])
        if r < 0.65:  # misma centena y decena
            base = a - a % 10
            return a, base + random.choice([u for u in range(10) if u != a % 10])
        return a, random.choice([x for x in range(100, 1000) if x != a])
