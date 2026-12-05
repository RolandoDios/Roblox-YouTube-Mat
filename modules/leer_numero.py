import random
from .base import ExerciseModule

HASTA_29 = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
            "diez", "once", "doce", "trece", "catorce", "quince",
            "dieciséis", "diecisiete", "dieciocho", "diecinueve",
            "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco",
            "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
DECENAS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta",
           7: "setenta", 8: "ochenta", 9: "noventa"}
CENTENAS = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos",
            6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}


def en_palabras(n: int) -> str:
    """Número de 0 a 999 escrito en español. Ej: 567 -> 'quinientos sesenta y siete'."""
    if n < 30:
        return HASTA_29[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DECENAS[d] + ("" if u == 0 else " y " + HASTA_29[u])
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    return CENTENAS[c] + ("" if r == 0 else " " + en_palabras(r))


def distractores(n: int) -> list:
    """Errores típicos al pasar de palabras a número."""
    if n < 100:
        d, u = divmod(n, 10)
        cands = [10 * u + d, n + 10, n - 10, n + 1, n - 1]  # 73 -> 37
        return [x for x in cands if 10 <= x <= 99]
    c, d, u = n // 100, (n // 10) % 10, n % 10
    cands = [
        100 * c + 10 * u + d,   # 567 -> 576 (decena y unidad al revés)
        100 * c + u,            # 567 -> 507 (se salta la decena)
        100 * c + 10 * d,       # 567 -> 560
        100 * d + 10 * c + u,   # 567 -> 657
        n + 10, n - 10, n + 100, n - 100,
    ]
    return [x for x in cands if 100 <= x <= 999]


class LeerNumero(ExerciseModule):
    name = "leer_numero"

    def generate(self, difficulty):
        # Dificultad 1: números de dos dígitos (11-99) en palabras; elegir entre 3 opciones.
        # Dificultad 2: números de tres dígitos (100-999); elegir entre 4 opciones
        #               (errores típicos: 576 por 567, 507 por 567...).
        # Dificultad 3: números de tres dígitos; escribirlos con el teclado numérico.
        # En dificultad 2 y 3, más o menos 1 de cada 4 tiene un cero (507, 340).
        difficulty = min(max(difficulty, 1), 3)

        if difficulty == 1:
            n = random.randint(11, 99)
        elif random.random() < 0.25:
            c = random.randint(1, 9)
            n = random.choice([100 * c + random.randint(1, 9), 100 * c + 10 * random.randint(1, 9)])
        else:
            n = random.randint(100, 999)

        texto = en_palabras(n)
        ex = {
            "title": "Escribe el número 🔢" if difficulty == 3 else "¿Qué número es? 🔢",
            "prompt": texto[0].upper() + texto[1:],
            "kind": "number" if difficulty == 3 else "choice",
            "answer": n,
        }
        if difficulty < 3:
            ex["options"] = self.options_from(n, distractores(n), count=3 if difficulty == 1 else 4,
                                              minimum=10)
        return ex
