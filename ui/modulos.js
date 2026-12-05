// Lista de módulos de ejercicios con su descripción por nivel.
// La usan previsualizar.html y configurar.html. Al agregar un módulo, sumarlo aquí.
//   nombre:    lo que ve el adulto
//   fn:        función generadora en extension_youtube/ejercicios.js
//   py:        nombre del archivo en modules/ (el que va en "modules" de config.json); null = solo YouTube
//   preparado: true = programado pero pensado para más adelante (3.º de primaria)
//   niveles:   qué se practica en el nivel 1, 2 y 3
const MODULOS = [
  { nombre: "Sumas con emojis", fn: "sumasEmoji", py: "sumas_emoji",
    niveles: ["Sumas y restas con emojis, números del 1 al 5", "Sumas y restas con emojis, números del 1 al 8", "Dos dígitos sin llevar ni pedir prestado (23 + 14)"] },
  { nombre: "Contar figuras", fn: "contarFiguras", py: "contar_figuras",
    niveles: ["2 tipos de figura, hasta 5 de cada una", "3 tipos, hasta 7", "3 tipos, hasta 9"] },
  { nombre: "Multiplicar grupos", fn: "multiplicarGrupos", py: "multiplicar_grupos",
    niveles: ["Grupos de 2 dibujados; contar el total", "Grupos de 2, 3 o 5 dibujados, con «3 × 2»", "Tablas del 2, 5 y 10 sin dibujo"] },
  { nombre: "Medir con regla", fn: "medirRegla", py: "medir_regla",
    niveles: ["Barra desde el 0, de 1 a 5 cm", "Desde el 0, de 3 a 10 cm", "Empieza en 1 a 4 (hay que restar), mide 2 a 6 cm"] },
  { nombre: "Contar lados", fn: "contarLados", py: "contar_lados",
    niveles: ["Triángulo, cuadrado o rectángulo con esquinas marcadas", "De 3 a 6 lados, girada", "De 3 a 8 lados; a veces pregunta por esquinas"] },
  { nombre: "Área en cuadrícula", fn: "areaCuadricula", py: "area_cuadricula",
    niveles: ["1-2 filas × 2-3 columnas", "2-3 × 2-4", "2-5 × 3-6"] },
  { nombre: "Mayor / menor / igual", fn: "compararNumeros", py: "comparar_numeros",
    niveles: ["Dos grupos de emojis (1 a 7)", "Números del 10 al 99", "Números del 100 al 999"] },
  { nombre: "Leer el número", fn: "leerNumero", py: "leer_numero",
    niveles: ["Del 11 al 99 en palabras; 3 opciones", "Del 100 al 999; 4 opciones con errores típicos", "Del 100 al 999; escribirlo con el teclado"] },
  { nombre: "¿Cuánto vale? (incógnita)", fn: "incognitaEmoji", py: "incognita_emoji",
    niveles: ["Suma con un emoji que falta (5 + ❤️ = 7), números del 1 al 5", "Sumas y restas hasta 15; 4 opciones", "Dobles y números mayores (⭐ + ⭐ + 3 = 11); con el teclado"] },
  { nombre: "📖 Lectura (solo YouTube)", fn: "lectura", py: null,
    niveles: ["Sumar o quitar del 2 al 10", "Hasta 20 y grupos pequeños", "Dos dígitos y grupos de 2, 3, 5 o 10"] },
  // ---- Preparados: programados, pensados para más adelante ----
  { nombre: "Sumas llevando", fn: "sumasLlevando", py: "sumas_llevando", preparado: true,
    niveles: ["Sumas de dos dígitos llevando (38 + 25)", "Sumas llevando y restas pidiendo prestado (52 − 27); 4 opciones", "Tres dígitos llevando o pidiendo prestado; con el teclado"] },
  { nombre: "Valor posicional", fn: "valorPosicional", py: "valor_posicional", preparado: true,
    niveles: ["Contar barras de 10 y cuadritos de 1 (10 a 99)", "«¿Cuántas decenas tiene 347?» o «3 centenas, 4 decenas y 7 unidades»", "Con canje: «3 centenas, 12 decenas y 5 unidades»; con el teclado"] },
  { nombre: "Tablas de multiplicar", fn: "tablasMultiplicar", py: "tablas_multiplicar", preparado: true,
    niveles: ["Tablas del 2, 5 y 10 con la suma repetida como ayuda", "Tablas del 3 y del 4; 4 opciones", "Tablas del 6 al 9; con el teclado"] },
  { nombre: "Repartir", fn: "repartir", py: "repartir", preparado: true,
    niveles: ["2 o 3 niños, hasta 4 cosas para cada uno, con dibujos", "2 a 4 niños, hasta 5 para cada uno, con dibujos", "Hasta 5 niños y 10 para cada uno, sin dibujos (20 ÷ 4)"] },
  { nombre: "Fracciones", fn: "fraccionesFigura", py: "fracciones_figura", preparado: true,
    niveles: ["Pizza o barra con 1 parte pintada: 1/2, 1/3 o 1/4", "Varias partes pintadas (3/4, 2/6…)", "La mitad, un tercio o un cuarto de un número"] },
  { nombre: "Dinero", fn: "dinero", py: "dinero", preparado: true,
    niveles: ["Sumar 2 a 4 monedas de 1, 2 y 5", "Monedas y billetes, hasta 50; 4 opciones", "¿Cuánto te sobra? (pagar con 10, 20 o 50); con el teclado"] },
  { nombre: "Secuencias", fn: "secuencias", py: "secuencias", preparado: true,
    niveles: ["De 1 en 1, de 2 en 2 o figuras AB", "De 2, 5 o 10, hacia atrás, o figuras ABC / AAB / ABB", "De 3, 4, 5, 10 o 100; falta uno en el medio; con el teclado"] },
  { nombre: "Recta numérica", fn: "rectaNumerica", py: "recta_numerica", preparado: true,
    niveles: ["De 0 a 10, con el 0, 5 y 10 escritos", "De 2, 5 o 10 en 10, con el medio escrito", "Empieza en otro número; solo los extremos escritos"] },
  { nombre: "Perímetro", fn: "perimetro", py: "perimetro", preparado: true,
    niveles: ["Rectángulo o triángulo, todos los lados escritos (1 a 5 cm)", "Triángulo, rectángulo o pentágono (2 a 9 cm); 4 opciones", "Rectángulo con 2 lados escritos o cuadrado con 1"] },
  { nombre: "Pictograma", fn: "pictograma", py: "pictograma", preparado: true,
    niveles: ["3 frutas: ¿cuántas hay? o ¿de cuál hay más?", "4 frutas: diferencia, total o ¿de cuál hay menos?", "Cada dibujo vale 2"] },
  { nombre: "Par o impar", fn: "parImpar", py: "par_impar", preparado: true,
    niveles: ["Emojis en parejas: ¿par o impar?", "¿Cuál número es par / impar? (10 a 99)", "Lo mismo de 100 a 999, con trampa en la decena"] },
];
