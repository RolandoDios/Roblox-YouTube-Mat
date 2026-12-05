import random
from .base import ExerciseModule


class SumasLlevando(ExerciseModule):
    name = "sumas_llevando"

    def generate(self, difficulty):
        # Dificultad 1: sumas de dos dígitos llevando (38 + 25), resultado hasta 98. 3 opciones.
        #               Error típico: olvidar la decena que se lleva (53 en vez de 63).
        # Dificultad 2: mitad sumas llevando, mitad restas pidiendo prestado (52 − 27). 4 opciones.
        #               Error típico en la resta: restar el dígito chico del grande (52 − 27 = 35).
        # Dificultad 3: tres dígitos llevando o pidiendo prestado (hasta 999). Teclado numérico.
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 3:
            a, b, op = self._tres_digitos()
            return {
                "title": "¿Cuánto es? ✏️",
                "prompt": f"{a} {op} {b} = ?",
                "kind": "number",
                "answer": a + b if op == "+" else a - b,
            }

        if difficulty == 1 or random.random() < 0.5:
            a, b = self._suma()
            ans, op = a + b, "+"
            cands = [ans - 10, ans + 10, ans + 1, ans - 1]
        else:
            a, b = self._resta()
            ans, op = a - b, "−"
            sin_prestar = (a // 10 - b // 10) * 10 + (b % 10 - a % 10)
            cands = [sin_prestar, ans + 10, ans + 1, ans - 1]

        return {
            "title": "¿Cuánto es? ✏️",
            "prompt": f"{a} {op} {b} = ?",
            "kind": "choice",
            "options": self.options_from(ans, cands, count=3 if difficulty == 1 else 4),
            "answer": ans,
        }

    @staticmethod
    def _suma():
        # Las unidades suman 10 o más; el resultado no pasa de 98.
        ta = random.randint(1, 7)
        tb = random.randint(1, 8 - ta)
        ua = random.randint(1, 9)
        ub = random.randint(10 - ua, 9)
        return 10 * ta + ua, 10 * tb + ub

    @staticmethod
    def _resta():
        # Las unidades de arriba son menores que las de abajo; el resultado es positivo.
        ta = random.randint(2, 9)
        tb = random.randint(1, ta - 1)
        ua = random.randint(0, 8)
        ub = random.randint(ua + 1, 9)
        return 10 * ta + ua, 10 * tb + ub

    @staticmethod
    def _tres_digitos():
        # Al menos una vez hay que llevar (suma) o pedir prestado (resta).
        while True:
            if random.random() < 0.5:
                a = random.randint(100, 899)
                b = random.randint(100, 999 - a)
                if a % 10 + b % 10 >= 10 or a // 10 % 10 + b // 10 % 10 >= 10:
                    return a, b, "+"
            else:
                a = random.randint(200, 999)
                b = random.randint(100, a - 1)
                if a % 10 < b % 10 or a // 10 % 10 < b // 10 % 10:
                    return a, b, "−"
