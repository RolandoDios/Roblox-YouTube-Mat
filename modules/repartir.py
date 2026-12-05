import random
from .base import ExerciseModule

# (plural, emoji, es femenino)
COSAS = [("galletas", "🍪", True), ("fresas", "🍓", True), ("manzanas", "🍎", True),
         ("dulces", "🍬", False), ("globos", "🎈", False), ("carritos", "🚗", False)]
NINOS = ["🧒", "👧", "👦"]


class Repartir(ExerciseModule):
    name = "repartir"

    def generate(self, difficulty):
        # Dificultad 1: 2 o 3 niños, 1 a 4 cosas para cada uno, todo dibujado. 3 opciones.
        # Dificultad 2: 2 a 4 niños, 2 a 5 cosas para cada uno, todo dibujado. 3 opciones.
        # Dificultad 3: 2 a 5 niños, 2 a 10 para cada uno, sin dibujo y con «20 ÷ 4». 4 opciones.
        # Siempre es un reparto exacto (no sobra nada). Error típico: responder cuántos niños hay.
        difficulty = min(max(difficulty, 1), 3)
        if difficulty == 1:
            ninos, cada = random.randint(2, 3), random.randint(1, 4)
        elif difficulty == 2:
            ninos, cada = random.randint(2, 4), random.randint(2, 5)
        else:
            ninos, cada = random.randint(2, 5), random.randint(2, 10)
        total = ninos * cada
        plural, emoji, fem = random.choice(COSAS)
        cuantos = "Cuántas" if fem else "Cuántos"
        texto = f"Hay {total} {plural} para {ninos} niños. ¿{cuantos} le tocan a cada uno?"

        if difficulty < 3:
            caras = "".join(random.choice(NINOS) for _ in range(ninos))
            html = (f'<div style="font-size:48px;line-height:1.3;max-width:900px">{emoji * total}</div>'
                    f'<div style="font-size:64px;margin:12px 0">{caras}</div>'
                    f'<div style="font-size:34px">{texto}</div>')
        else:
            html = (f'<div style="font-size:38px;line-height:1.45;max-width:900px">{texto} {emoji}</div>'
                    f'<div style="font-size:64px;margin-top:12px">{total} ÷ {ninos} = ?</div>')

        return {
            "title": "Reparte en partes iguales 🤝",
            "prompt": texto,
            "html": html,
            "kind": "choice",
            "options": self.options_from(cada, [cada + 1, cada - 1, ninos, total - ninos, cada + 2],
                                         count=4 if difficulty == 3 else 3, minimum=1),
            "answer": cada,
        }
