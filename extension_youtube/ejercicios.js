// Generadores de ejercicios (mismos que el programa de Roblox) + problemas de lectura.
// "preparados": módulos ya programados que todavía no se usan.
// Cada generador recibe la dificultad (1, 2 o 3) y devuelve:
//   { title, prompt, html?, kind?, options, answer }
//   kind: "choice" (botones, por defecto) o "number" (teclado numérico, sin options)
var YTG = (() => {
  // ---------- utilidades ----------
  const rand = (a, b) => a + Math.floor(Math.random() * (b - a + 1));
  const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
  const shuffle = (arr) => {
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
  };
  const clamp = (d) => Math.min(Math.max(d | 0, 1), 3);

  // Opciones numéricas al azar alrededor de la correcta.
  function choices(correct, count = 3, spread = 3, minimum = 0) {
    const opts = new Set([correct]);
    let tries = 0;
    while (opts.size < count && tries < 100) {
      opts.add(Math.max(minimum, correct + rand(-spread, spread)));
      tries++;
    }
    return shuffle([...opts]);
  }

  // Opciones con distractores elegidos (errores típicos); rellena con vecinos si faltan.
  function optionsFrom(correct, candidates, count = 3, minimum = 0) {
    const pool = shuffle([...new Set(candidates.filter((c) => c !== correct && c >= minimum))]);
    const opts = [correct, ...pool.slice(0, count - 1)];
    for (let step = 1; opts.length < count && step < 100; step++) {
      for (const c of [correct + step, correct - step]) {
        if (opts.length < count && c >= minimum && !opts.includes(c)) opts.push(c);
      }
    }
    return shuffle(opts);
  }

  // ---------- sumas_emoji ----------
  const OBJ_SUMAS = ["🍎", "⭐", "🐶", "🚗", "🍓", "🐟", "🎈", "🍪"];

  function dosDigitos() {
    let a, b, ans, op;
    if (Math.random() < 0.7) {
      const ta = rand(1, 8), tb = rand(1, 9 - ta), ua = rand(0, 9), ub = rand(0, 9 - ua);
      a = 10 * ta + ua; b = 10 * tb + ub; ans = a + b; op = "+";
    } else {
      const ta = rand(2, 9), tb = rand(1, ta - 1), ua = rand(0, 9), ub = rand(0, ua);
      a = 10 * ta + ua; b = 10 * tb + ub; ans = a - b; op = "−";
    }
    return { a, b, ans, op };
  }

  function sumasEmoji(d) {
    // 1: sumas y restas con emojis, números del 1 al 5. 3 opciones.
    // 2: sumas y restas con emojis, números del 1 al 8. 3 opciones.
    // 3: dos dígitos sin llevar ni pedir prestado (23 + 14). 4 opciones.
    d = clamp(d);
    if (d === 3) {
      const { a, b, ans, op } = dosDigitos();
      return { title: "¿Cuánto es?", prompt: `${a} ${op} ${b} = ?`,
               options: optionsFrom(ans, [ans + 10, ans - 10, ans + 1, ans - 1], 4), answer: ans };
    }
    const top = d === 1 ? 5 : 8;
    const obj = pick(OBJ_SUMAS);
    let a, b, ans, op;
    if (Math.random() < 0.7) { a = rand(1, top); b = rand(1, top); ans = a + b; op = "+"; }
    else { a = rand(2, top); b = rand(1, a - 1); ans = a - b; op = "−"; }
    return { title: "¿Cuántos hay?", prompt: `${obj.repeat(a)} ${op} ${obj.repeat(b)} = ?`,
             options: choices(ans), answer: ans };
  }

  // ---------- contar_figuras ----------
  const FIGURAS = ["🔴", "🟦", "⭐", "🔺", "🟩", "💜"];

  function contarFiguras(d) {
    // 1: 2 tipos de figura, hasta 5 de cada una. 2: 3 tipos, hasta 7. 3: 3 tipos, hasta 9.
    d = clamp(d);
    const nTipos = d === 1 ? 2 : 3, maxN = { 1: 5, 2: 7, 3: 9 }[d];
    const tipos = shuffle([...FIGURAS]).slice(0, nTipos);
    const cuentas = tipos.map(() => rand(1, maxN));
    const obj = rand(0, nTipos - 1);
    const items = shuffle(tipos.flatMap((t, i) => Array(cuentas[i]).fill(t)));
    return { title: `¿Cuántos ${tipos[obj]} hay?`, prompt: items.join(" "),
             options: choices(cuentas[obj], 3, 3, 1), answer: cuentas[obj] };
  }

  // ---------- multiplicar_grupos ----------
  const OBJ_GRUPOS = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟"];

  function multiplicarGrupos(d) {
    // 1: 2 a 4 grupos de 2 dibujados; contar el total. 3 opciones.
    // 2: 2 a 4 grupos de 2, 3 o 5 dibujados con "3 × 2". 3 opciones.
    // 3: tablas del 2, 5 y 10 sin dibujo. 4 opciones.
    d = clamp(d);
    const obj = pick(OBJ_GRUPOS);
    if (d === 3) {
      const tabla = pick([2, 5, 10]), f = rand(1, 10);
      const [a, b] = pick([[f, tabla], [tabla, f]]);
      const ans = a * b;
      return { title: "¿Cuánto es?", prompt: `${a} × ${b} = ?`,
               options: optionsFrom(ans, [ans + tabla, ans - tabla, ans + 1, ans - 1], 4), answer: ans };
    }
    const size = d === 1 ? 2 : pick([2, 3, 5]), grupos = rand(2, 4), ans = size * grupos;
    const grupo = `<span style="display:inline-block;border:4px dashed #b197fc;border-radius:24px;padding:2px 12px;margin:6px;white-space:nowrap">${obj.repeat(size)}</span>`;
    let html = `<div style="font-size:52px;line-height:1.2">${grupo.repeat(grupos)}</div>`;
    if (d === 2) html += `<div style="font-size:56px;margin-top:10px">${grupos} × ${size} = ?</div>`;
    return { title: `¿Cuántos ${obj} hay?`, prompt: "", html,
             options: optionsFrom(ans, [ans + 1, ans - 1, ans + size, ans - size, ans + 2], 3, 1), answer: ans };
  }

  // ---------- medir_regla ----------
  const COLORES = ["#4dabf7", "#ff6b6b", "#51cf66", "#cc5de8", "#ff922b"];

  function reglaSvg(start, end, color) {
    const CM = 50, X0 = 30;
    let s = `<rect x="${X0 - 18}" y="80" width="${10 * CM + 36}" height="64" rx="8" fill="#ffe8a3" stroke="#d9a800" stroke-width="3"/>`;
    for (let i = 0; i <= 10; i++) {
      const x = X0 + i * CM;
      s += `<line x1="${x}" y1="80" x2="${x}" y2="104" stroke="#333" stroke-width="3"/>`;
      s += `<text x="${x}" y="132" font-size="24" text-anchor="middle" font-family="Segoe UI" fill="#333">${i}</text>`;
    }
    const xa = X0 + start * CM, xb = X0 + end * CM;
    s += `<rect x="${xa}" y="26" width="${xb - xa}" height="34" rx="6" fill="${color}"/>`;
    for (const x of [xa, xb]) s += `<line x1="${x}" y1="60" x2="${x}" y2="80" stroke="${color}" stroke-width="3" stroke-dasharray="5 4"/>`;
    return `<svg viewBox="0 0 560 160" width="840" height="240" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  function medirRegla(d) {
    // 1: barra desde 0, 1 a 5 cm. 2: desde 0, 3 a 10 cm. 3: empieza en 1 a 4, mide 2 a 6 (restar).
    d = clamp(d);
    let start, length;
    if (d === 1) { start = 0; length = rand(1, 5); }
    else if (d === 2) { start = 0; length = rand(3, 10); }
    else { start = rand(1, 4); length = rand(2, Math.min(6, 10 - start)); }
    const end = start + length;
    const cands = [length - 1, length + 1, length + 2, length - 2];
    if (d === 3) cands.push(end);
    return { title: "¿Cuántos cm mide?", prompt: "", html: reglaSvg(start, end, pick(COLORES)),
             options: optionsFrom(length, cands, d === 3 ? 4 : 3, 1), answer: length };
  }

  // ---------- contar_lados ----------
  function contarLados(d) {
    // 1: triángulo, cuadrado o rectángulo con esquinas marcadas. 2: 3 a 6 lados, girada.
    // 3: 3 a 8 lados; a veces pregunta por esquinas. 4 opciones.
    d = clamp(d);
    let n = d === 1 ? pick([3, 4, "rect"]) : d === 2 ? rand(3, 6) : rand(3, 8);
    let puntos;
    if (n === "rect") { puntos = [[40, 95], [260, 95], [260, 205], [40, 205]]; n = 4; }
    else {
      let giro = d > 1 ? Math.random() * 2 * Math.PI : -Math.PI / 2;
      if (d === 1 && n === 4) giro = Math.PI / 4;
      puntos = Array.from({ length: n }, (_, i) => [
        150 + 115 * Math.cos(giro + 2 * Math.PI * i / n),
        150 + 115 * Math.sin(giro + 2 * Math.PI * i / n)]);
    }
    const esquinas = d === 3 && Math.random() < 0.4;
    const pts = puntos.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    let svg = `<polygon points="${pts}" fill="${pick(["#74c0fc", "#ff8787", "#8ce99a", "#e599f7", "#ffc078"])}" stroke="#333" stroke-width="6" stroke-linejoin="round"/>`;
    if (d === 1) svg += puntos.map(([x, y]) => `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="10" fill="#333"/>`).join("");
    return { title: esquinas ? "¿Cuántas esquinas tiene?" : "¿Cuántos lados tiene?", prompt: "",
             html: `<svg viewBox="0 0 300 300" width="300" height="300">${svg}</svg>`,
             options: optionsFrom(n, [n - 1, n + 1, n + 2, n - 2], d === 3 ? 4 : 3, 3), answer: n };
  }

  // ---------- area_cuadricula ----------
  function areaCuadricula(d) {
    // 1: 1-2 filas × 2-3 columnas. 2: 2-3 × 2-4. 3: 2-5 × 3-6 (filas × columnas). 4 opciones.
    d = clamp(d);
    const CELDA = 44, N = 6, M = 10;
    let filas, cols;
    if (d === 1) { filas = rand(1, 2); cols = rand(2, 3); }
    else if (d === 2) { filas = rand(2, 3); cols = rand(2, 4); }
    else { filas = rand(2, 5); cols = rand(3, 6); }
    if (Math.random() < 0.5) [filas, cols] = [cols, filas];
    const f0 = rand(0, N - filas), c0 = rand(0, N - cols), ans = filas * cols, lado = N * CELDA;
    let s = `<rect x="${M + c0 * CELDA}" y="${M + f0 * CELDA}" width="${cols * CELDA}" height="${filas * CELDA}" fill="${pick(COLORES)}"/>`;
    for (let i = 0; i <= N; i++) {
      const p = M + i * CELDA;
      s += `<line x1="${M}" y1="${p}" x2="${M + lado}" y2="${p}" stroke="#555" stroke-width="2"/>`;
      s += `<line x1="${p}" y1="${M}" x2="${p}" y2="${M + lado}" stroke="#555" stroke-width="2"/>`;
    }
    const t = lado + 2 * M;
    return { title: "¿Cuántos cuadritos de color?", prompt: "",
             html: `<svg viewBox="0 0 ${t} ${t}" width="${t}" height="${t}">${s}</svg>`,
             options: optionsFrom(ans, [ans + 1, ans - 1, filas + cols, ans + cols, ans - cols, ans + filas, ans - filas], d === 3 ? 4 : 3, 1),
             answer: ans };
  }

  // ---------- comparar_numeros ----------
  const OBJ_COMPARAR = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟", "🐶", "🚗"];
  const CAJA = `<span style="display:inline-block;width:80px;height:80px;border:5px solid #888;border-radius:16px;background:#f3f0ff;vertical-align:middle;margin:0 24px"></span>`;
  const LEYENDA = `<div style="font-size:26px;color:#666;margin-top:16px">&gt; mayor que &nbsp;·&nbsp; &lt; menor que &nbsp;·&nbsp; = igual</div>`;
  const grupoCmp = (s) => `<span style="display:inline-block;border:4px dashed #b197fc;border-radius:24px;padding:2px 12px;margin:6px;white-space:nowrap;vertical-align:middle">${s}</span>`;
  const otro = (lo, hi, no) => { let x; do { x = rand(lo, hi); } while (x === no); return x; };

  function parComparar(d) {
    const r = Math.random();
    if (d === 1) {
      const a = rand(1, 7);
      return r < 0.2 ? [a, a] : [a, otro(1, 7, a)];
    }
    if (d === 2) {
      const a = rand(10, 99), dec = Math.floor(a / 10), uni = a % 10;
      if (r < 0.2) return [a, a];
      if (r < 0.55) return [a, dec * 10 + otro(0, 9, uni)];          // misma decena
      if (r < 0.7 && uni !== 0 && uni !== dec) return [a, uni * 10 + dec]; // dígitos al revés
      return [a, otro(10, 99, a)];
    }
    const a = rand(100, 999), cen = Math.floor(a / 100);
    if (r < 0.2) return [a, a];
    if (r < 0.45) return [a, cen * 100 + otro(0, 99, a % 100)];        // misma centena
    if (r < 0.65) return [a, a - (a % 10) + otro(0, 9, a % 10)];       // misma centena y decena
    return [a, otro(100, 999, a)];
  }

  function compararNumeros(d) {
    // 1: dos grupos de emojis (1 a 7); contar y comparar.
    // 2: dos dígitos (misma decena o dígitos al revés a veces). 3: tres dígitos.
    // Botones fijos: <  =  >. Más o menos 1 de cada 5 es "=".
    d = clamp(d);
    const [a, b] = parComparar(d);
    const ans = a > b ? ">" : a < b ? "<" : "=";
    let html;
    if (d === 1) {
      const obj = pick(OBJ_COMPARAR);
      html = `<div style="font-size:44px;line-height:1.2;white-space:nowrap">${grupoCmp(obj.repeat(a))}${CAJA}${grupoCmp(obj.repeat(b))}</div>`;
    } else {
      html = `<div style="font-size:72px;white-space:nowrap">${a}${CAJA}${b}</div>`;
    }
    return { title: "¿Qué signo va en el cuadro?", prompt: `${a}  ?  ${b}`, html: html + LEYENDA,
             options: ["<", "=", ">"], answer: ans };
  }

  // ---------- leer_numero ----------
  const HASTA_29 = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
    "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho", "diecinueve",
    "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco", "veintiséis",
    "veintisiete", "veintiocho", "veintinueve"];
  const DECENAS = { 3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa" };
  const CENTENAS = { 1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos",
    6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos" };

  function enPalabras(n) {   // 0 a 999. Ej: 567 -> "quinientos sesenta y siete"
    if (n < 30) return HASTA_29[n];
    if (n < 100) { const dd = Math.floor(n / 10), u = n % 10; return DECENAS[dd] + (u ? " y " + HASTA_29[u] : ""); }
    if (n === 100) return "cien";
    const c = Math.floor(n / 100), r = n % 100;
    return CENTENAS[c] + (r ? " " + enPalabras(r) : "");
  }

  function distractoresNumero(n) {   // errores típicos: 576 o 507 por 567, 37 por 73
    if (n < 100) {
      const dd = Math.floor(n / 10), u = n % 10;
      return [10 * u + dd, n + 10, n - 10, n + 1, n - 1].filter((x) => x >= 10 && x <= 99);
    }
    const c = Math.floor(n / 100), dd = Math.floor(n / 10) % 10, u = n % 10;
    return [100 * c + 10 * u + dd, 100 * c + u, 100 * c + 10 * dd, 100 * dd + 10 * c + u,
            n + 10, n - 10, n + 100, n - 100].filter((x) => x >= 100 && x <= 999);
  }

  function leerNumero(d) {
    // 1: dos dígitos (11-99) en palabras; 3 opciones.
    // 2: tres dígitos (100-999); 4 opciones con errores típicos.
    // 3: tres dígitos; escribirlo con el teclado numérico.
    // En 2 y 3, más o menos 1 de cada 4 tiene un cero (507, 340).
    d = clamp(d);
    let n;
    if (d === 1) n = rand(11, 99);
    else if (Math.random() < 0.25) { const c = rand(1, 9); n = pick([100 * c + rand(1, 9), 100 * c + 10 * rand(1, 9)]); }
    else n = rand(100, 999);
    const texto = enPalabras(n);
    const ex = { title: d === 3 ? "Escribe el número 🔢" : "¿Qué número es? 🔢",
                 prompt: texto[0].toUpperCase() + texto.slice(1), kind: d === 3 ? "number" : "choice", answer: n };
    if (d < 3) ex.options = optionsFrom(n, distractoresNumero(n), d === 1 ? 3 : 4, 10);
    return ex;
  }

  // ---------- incognita_emoji ----------
  const SIMBOLOS_INC = ["❤️", "⭐", "🍎", "🐶", "🍓", "🎈", "🍪", "🌙"];

  function incognitaEmoji(d) {
    // 1: suma con una incógnita (5 + ❤️ = 7), sumando y valor 1-5. 3 opciones.
    // 2: sumas (valor 1-9, total máx. 15) y restas (a − ❤️ = r, a máx. 15). 4 opciones.
    // 3: dobles y números mayores (⭐ + ⭐ = 8, ⭐ + ⭐ + 3 = 11, 4 + ⭐ = 19). Teclado numérico.
    d = clamp(d);
    const s = pick(SIMBOLOS_INC);
    let x, a, prompt, kind = "choice";
    const suma = () => pick([`${a} + ${s} = ${a + x}`, `${s} + ${a} = ${a + x}`]);
    if (d === 1) { x = rand(1, 5); a = rand(1, 5); prompt = suma(); }
    else if (d === 2) {
      if (Math.random() < 0.6) { x = rand(1, 9); a = rand(1, 15 - x); prompt = suma(); }
      else { a = rand(2, 15); x = rand(1, a - 1); prompt = `${a} − ${s} = ${a - x}`; }
    } else {
      kind = "number";
      const tipo = pick(["doble", "doble_mas", "suma"]);
      if (tipo === "doble") { x = rand(2, 10); prompt = `${s} + ${s} = ${2 * x}`; }
      else if (tipo === "doble_mas") {
        x = rand(2, 8); a = rand(1, 6);
        prompt = pick([`${s} + ${s} + ${a} = ${2 * x + a}`, `${a} + ${s} + ${s} = ${2 * x + a}`]);
      } else { x = rand(5, 15); a = rand(3, 10); prompt = suma(); }
    }
    const ex = { title: `¿Cuánto vale ${s}?`, prompt, kind, answer: x };
    if (kind === "choice") ex.options = choices(x, d === 1 ? 3 : 4, 2, 1);
    return ex;
  }

  // =====================================================================
  // Módulos PREPARADOS (todavía no se usan). Para activarlos en YouTube,
  // pasarlos de "preparados" a "normales" al final de este archivo.
  // =====================================================================
  const sample = (arr, k) => shuffle([...arr]).slice(0, k);

  // ---------- sumas_llevando ----------
  function sumasLlevando(d) {
    // 1: dos dígitos llevando (38 + 25). 3 opciones; error típico: olvidar la que se lleva.
    // 2: mitad sumas llevando, mitad restas pidiendo prestado (52 − 27). 4 opciones;
    //    error típico: restar el dígito chico del grande (52 − 27 = 35).
    // 3: tres dígitos llevando o pidiendo prestado. Teclado numérico.
    d = clamp(d);
    if (d === 3) {
      let a, b, op;
      for (;;) {
        if (Math.random() < 0.5) {
          a = rand(100, 899); b = rand(100, 999 - a); op = "+";
          if (a % 10 + b % 10 >= 10 || Math.floor(a / 10) % 10 + Math.floor(b / 10) % 10 >= 10) break;
        } else {
          a = rand(200, 999); b = rand(100, a - 1); op = "−";
          if (a % 10 < b % 10 || Math.floor(a / 10) % 10 < Math.floor(b / 10) % 10) break;
        }
      }
      return { title: "¿Cuánto es? ✏️", prompt: `${a} ${op} ${b} = ?`, kind: "number",
               answer: op === "+" ? a + b : a - b };
    }
    let a, b, ans, op, cands;
    if (d === 1 || Math.random() < 0.5) {
      const ta = rand(1, 7), tb = rand(1, 8 - ta), ua = rand(1, 9), ub = rand(10 - ua, 9);
      a = 10 * ta + ua; b = 10 * tb + ub; ans = a + b; op = "+";
      cands = [ans - 10, ans + 10, ans + 1, ans - 1];
    } else {
      const ta = rand(2, 9), tb = rand(1, ta - 1), ua = rand(0, 8), ub = rand(ua + 1, 9);
      a = 10 * ta + ua; b = 10 * tb + ub; ans = a - b; op = "−";
      cands = [(ta - tb) * 10 + (ub - ua), ans + 10, ans + 1, ans - 1];
    }
    return { title: "¿Cuánto es? ✏️", prompt: `${a} ${op} ${b} = ?`, kind: "choice",
             options: optionsFrom(ans, cands, d === 1 ? 3 : 4), answer: ans };
  }

  // ---------- valor_posicional ----------
  const VP_C = 22, VP_G = 10;
  const VP_LEYENDA = `<div style="font-size:26px;color:#666;margin-top:12px">barra azul = 10 &nbsp;·&nbsp; cuadrito naranja = 1</div>`;

  function bloquesSvg(dec, uni) {
    let s = "", x = 10;
    for (let i = 0; i < dec; i++) {
      for (let j = 0; j < 10; j++)
        s += `<rect x="${x}" y="${10 + j * VP_C}" width="${VP_C}" height="${VP_C}" fill="#4dabf7" stroke="#1c7ed6" stroke-width="2"/>`;
      x += VP_C + VP_G;
    }
    x += 20;
    for (let j = 0; j < uni; j++) {
      const col = Math.floor(j / 5), fila = j % 5;
      s += `<rect x="${x + col * (VP_C + VP_G)}" y="${10 + 9 * VP_C - fila * (VP_C + VP_G)}" width="${VP_C}" height="${VP_C}" fill="#ff922b" stroke="#e8590c" stroke-width="2"/>`;
    }
    const ancho = x + 2 * (VP_C + VP_G) + 10, alto = 10 * VP_C + 20;
    return `<svg viewBox="0 0 ${ancho} ${alto}" width="${Math.floor(ancho * 1.3)}" height="${Math.floor(alto * 1.3)}" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  const partesHtml = (c, dd, u) =>
    `<div style="font-size:48px;line-height:1.5;text-align:left">🟪 ${c} centenas<br>🟦 ${dd} decenas<br>🟧 ${u} unidades</div>`;

  function valorPosicional(d) {
    // 1: contar barras de 10 y cuadritos de 1 (10 a 99). 3 opciones; errores típicos: dígitos al revés, sumar todo.
    // 2: «¿Cuántas decenas tiene 347?» o «3 centenas, 4 decenas y 7 unidades». 3 o 4 opciones.
    // 3: con canje: «3 centenas, 12 decenas y 5 unidades» = 425. Teclado numérico.
    d = clamp(d);
    if (d === 1) {
      const dec = rand(1, 9), uni = rand(0, 9), n = 10 * dec + uni;
      const cands = [n + 10, n - 10, n + 1, n - 1, dec + uni];
      if (uni) cands.push(10 * uni + dec);
      return { title: "¿Qué número forman los bloques?", prompt: `${dec} barras y ${uni} cuadritos`,
               html: bloquesSvg(dec, uni) + VP_LEYENDA, kind: "choice",
               options: optionsFrom(n, cands, 3, 10), answer: n };
    }
    if (d === 2) {
      const n = rand(101, 999), dig = [Math.floor(n / 100), Math.floor(n / 10) % 10, n % 10];
      if (Math.random() < 0.5) {
        const [lugar, i] = pick([["centenas", 0], ["decenas", 1], ["unidades", 2]]);
        return { title: `¿Cuántas ${lugar} tiene?`, prompt: String(n),
                 html: `<div style="font-size:96px">${n}</div>`, kind: "choice",
                 options: optionsFrom(dig[i], dig, 3), answer: dig[i] };
      }
      const [c, dd, u] = dig;
      const cands = [100 * c + 10 * u + dd, c + dd + u, n + 10, n - 10, n + 100];
      if (dd) cands.push(100 * dd + 10 * c + u);
      return { title: "¿Qué número es? 🔢", prompt: `${c} centenas, ${dd} decenas y ${u} unidades`,
               html: partesHtml(c, dd, u), kind: "choice", options: optionsFrom(n, cands, 4, 100), answer: n };
    }
    const c = rand(1, 8);
    const [dd, u] = Math.random() < 0.5 ? [rand(10, 19), rand(0, 9)] : [rand(0, 9), rand(10, 19)];
    return { title: "¿Qué número es? 🔢", prompt: `${c} centenas, ${dd} decenas y ${u} unidades`,
             html: partesHtml(c, dd, u), kind: "number", answer: 100 * c + 10 * dd + u };
  }

  // ---------- tablas_multiplicar ----------
  function tablasMultiplicar(d) {
    // 1: tablas del 2, 5 y 10 con la suma repetida como ayuda (3 × 5 → 5 + 5 + 5). 3 opciones.
    // 2: tablas del 3 y del 4, sin ayuda. 4 opciones.
    // 3: tablas del 6 al 9 (× 2 a 10). Teclado numérico.
    d = clamp(d);
    let tabla, f;
    if (d === 1) { tabla = pick([2, 5, 10]); f = rand(1, 10); }
    else if (d === 2) { tabla = pick([3, 4]); f = rand(1, 10); }
    else { tabla = rand(6, 9); f = rand(2, 10); }
    const ans = tabla * f;
    if (d === 1) {
      const ayuda = Array(f).fill(String(tabla)).join(" + ");
      return { title: "¿Cuánto es? ✖️", prompt: `${f} × ${tabla} = ?`,
               html: `<div style="font-size:72px">${f} × ${tabla} = ?</div><div style="font-size:30px;color:#666;margin-top:10px">${ayuda}</div>`,
               kind: "choice", options: optionsFrom(ans, [ans + tabla, ans - tabla, ans + 1, ans - 1]), answer: ans };
    }
    const [a, b] = pick([[f, tabla], [tabla, f]]);
    const ex = { title: "¿Cuánto es? ✖️", prompt: `${a} × ${b} = ?`, answer: ans };
    if (d === 3) ex.kind = "number";
    else { ex.kind = "choice"; ex.options = optionsFrom(ans, [ans + tabla, ans - tabla, ans + 1, ans - 1, tabla + f], 4, 1); }
    return ex;
  }

  // ---------- repartir ----------
  const COSAS_REP = [["galletas", "🍪", true], ["fresas", "🍓", true], ["manzanas", "🍎", true],
                     ["dulces", "🍬", false], ["globos", "🎈", false], ["carritos", "🚗", false]];
  const NINOS = ["🧒", "👧", "👦"];

  function repartir(d) {
    // 1: 2 o 3 niños, 1 a 4 cosas para cada uno, dibujado. 3 opciones.
    // 2: 2 a 4 niños, 2 a 5 para cada uno, dibujado. 3 opciones.
    // 3: 2 a 5 niños, 2 a 10 para cada uno, sin dibujo y con «20 ÷ 4». 4 opciones.
    // Reparto exacto. Error típico: responder cuántos niños hay.
    d = clamp(d);
    let ninos, cada;
    if (d === 1) { ninos = rand(2, 3); cada = rand(1, 4); }
    else if (d === 2) { ninos = rand(2, 4); cada = rand(2, 5); }
    else { ninos = rand(2, 5); cada = rand(2, 10); }
    const total = ninos * cada;
    const [plural, emoji, fem] = pick(COSAS_REP);
    const texto = `Hay ${total} ${plural} para ${ninos} niños. ¿${fem ? "Cuántas" : "Cuántos"} le tocan a cada uno?`;
    let html;
    if (d < 3) {
      const caras = Array.from({ length: ninos }, () => pick(NINOS)).join("");
      html = `<div style="font-size:48px;line-height:1.3;max-width:900px">${emoji.repeat(total)}</div>` +
             `<div style="font-size:64px;margin:12px 0">${caras}</div><div style="font-size:34px">${texto}</div>`;
    } else {
      html = `<div style="font-size:38px;line-height:1.45;max-width:900px">${texto} ${emoji}</div>` +
             `<div style="font-size:64px;margin-top:12px">${total} ÷ ${ninos} = ?</div>`;
    }
    return { title: "Reparte en partes iguales 🤝", prompt: texto, html, kind: "choice",
             options: optionsFrom(cada, [cada + 1, cada - 1, ninos, total - ninos, cada + 2], d === 3 ? 4 : 3, 1),
             answer: cada };
  }

  // ---------- fracciones_figura ----------
  const OBJ_FRAC = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟"];
  const NOMBRES_FRAC = { 2: "la mitad", 3: "un tercio", 4: "un cuarto" };

  function pizzaSvg(n, pintadas, color) {
    let s = "";
    for (let i = 0; i < n; i++) {
      const a0 = -Math.PI / 2 + 2 * Math.PI * i / n, a1 = a0 + 2 * Math.PI / n;
      const x0 = 150 + 120 * Math.cos(a0), y0 = 150 + 120 * Math.sin(a0);
      const x1 = 150 + 120 * Math.cos(a1), y1 = 150 + 120 * Math.sin(a1);
      s += `<path d="M150,150 L${x0.toFixed(1)},${y0.toFixed(1)} A120,120 0 0 1 ${x1.toFixed(1)},${y1.toFixed(1)} Z" fill="${pintadas.includes(i) ? color : "#fff"}" stroke="#333" stroke-width="5" stroke-linejoin="round"/>`;
    }
    return `<svg viewBox="0 0 300 300" width="300" height="300">${s}</svg>`;
  }

  function barraSvg(n, pintadas, color) {
    const ancho = 420 / n;
    let s = "";
    for (let i = 0; i < n; i++)
      s += `<rect x="${(10 + i * ancho).toFixed(1)}" y="10" width="${ancho.toFixed(1)}" height="120" fill="${pintadas.includes(i) ? color : "#fff"}" stroke="#333" stroke-width="5"/>`;
    return `<svg viewBox="0 0 440 140" width="572" height="182" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  function fraccionesFigura(d) {
    // 1: pizza o barra en 2, 3 o 4 partes con 1 pintada. Botones fijos 1/2, 1/3, 1/4.
    // 2: en 2, 3, 4, 5, 6 u 8 partes, varias pintadas (3/4). 3 opciones;
    //    errores típicos: contar las partes sin pintar (1/4) o pintadas/sin pintar (3/1).
    // 3: «¿Cuánto es la mitad de 8?» (mitad, tercio o cuarto), con dibujos. 4 opciones.
    d = clamp(d);
    if (d === 3) {
      const n = pick([2, 3, 4]), cada = rand(1, n === 2 ? 10 : n === 3 ? 6 : 5), total = n * cada;
      const obj = pick(OBJ_FRAC);
      return { title: `¿Cuánto es ${NOMBRES_FRAC[n]} de ${total}?`, prompt: `1/${n} de ${total} = ?`,
               html: `<div style="font-size:44px;line-height:1.3;max-width:900px">${obj.repeat(total)}</div>` +
                     `<div style="font-size:64px;margin-top:12px">1/${n} de ${total} = ?</div>`,
               kind: "choice",
               options: optionsFrom(cada, [total, cada + 1, cada - 1, total - cada, 2 * cada, cada + n], 4, 1),
               answer: cada };
    }
    const n = d === 1 ? pick([2, 3, 4]) : pick([2, 3, 4, 5, 6, 8]);
    const k = d === 1 ? 1 : rand(1, n - 1);
    const html = pick([pizzaSvg, barraSvg])(n, sample([...Array(n).keys()], k), pick(COLORES));
    const ans = `${k}/${n}`;
    let options;
    if (d === 1) options = ["1/2", "1/3", "1/4"];
    else {
      const cands = [[n - k, n], [k, n - k], [k + 1, n], [k, n + 1], [k, n + 2]];
      const pool = [...new Set(cands.filter(([a, b]) => a >= 1 && a < b).map(([a, b]) => `${a}/${b}`))]
        .filter((p) => p !== ans);
      options = shuffle([ans, ...pool.slice(0, 2)]);
    }
    return { title: "¿Qué parte está pintada?", prompt: `${k} de ${n} partes`, html, kind: "choice",
             options, answer: ans };
  }

  // ---------- dinero ----------
  // Cambiar estos valores según las monedas y billetes del país (igual en modules/dinero.py).
  const SIMBOLO = "$";
  const MONEDAS_CHICAS = [1, 2, 5];
  const MONEDAS = [1, 2, 5, 10];
  const BILLETES = [20, 50];
  const PAGOS = [10, 20, 50];
  const TOPE_NIVEL_2 = 50;
  const COSAS_DINERO = ["🍦", "🧃", "🍭", "🧸", "📒", "🎨", "🪀", "🍫"];

  function dineroSvg(valores) {
    let s = "", x = 10;
    for (const v of [...valores].sort((a, b) => b - a)) {
      if (BILLETES.includes(v)) {
        s += `<rect x="${x}" y="15" width="150" height="80" rx="10" fill="#b2f2bb" stroke="#2f9e44" stroke-width="4"/>` +
             `<text x="${x + 75}" y="67" font-size="34" font-weight="bold" text-anchor="middle" font-family="Segoe UI" fill="#2b8a3e">${SIMBOLO}${v}</text>`;
        x += 164;
      } else {
        const dorada = v >= 5;
        s += `<circle cx="${x + 45}" cy="55" r="42" fill="${dorada ? "#ffd43b" : "#dee2e6"}" stroke="${dorada ? "#e0a800" : "#868e96"}" stroke-width="4"/>` +
             `<text x="${x + 45}" y="65" font-size="28" font-weight="bold" text-anchor="middle" font-family="Segoe UI" fill="#333">${SIMBOLO}${v}</text>`;
        x += 104;
      }
    }
    return `<svg viewBox="0 0 ${x} 110" width="${Math.floor(x * 1.2)}" height="132" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  function dinero(d) {
    // 1: 2 a 4 monedas chicas (1, 2, 5). 3 opciones; error típico: contar monedas en vez de sumar.
    // 2: 3 a 5 monedas y billetes, total hasta 50. 4 opciones.
    // 3: «Tienes $20 y compras algo de $13. ¿Cuánto te sobra?». Teclado numérico.
    d = clamp(d);
    if (d === 3) {
      const paga = pick(PAGOS), precio = rand(Math.floor(paga / 2) + 1, paga - 1);
      const texto = `Compras ${pick(COSAS_DINERO)} que cuesta ${SIMBOLO}${precio}. ¿Cuánto dinero te sobra?`;
      return { title: "¿Cuánto te sobra? 💰", prompt: `Tienes ${SIMBOLO}${paga}. ${texto}`,
               html: `<div style="font-size:38px">Tienes:</div>${dineroSvg([paga])}` +
                     `<div style="font-size:38px;line-height:1.45;max-width:900px;margin-top:8px">${texto}</div>`,
               kind: "number", answer: paga - precio };
    }
    let valores;
    if (d === 1) valores = Array.from({ length: rand(2, 4) }, () => pick(MONEDAS_CHICAS));
    else {
      do valores = Array.from({ length: rand(3, 5) }, () => pick([...MONEDAS, ...BILLETES]));
      while (valores.reduce((a, b) => a + b, 0) > TOPE_NIVEL_2);
    }
    const total = valores.reduce((a, b) => a + b, 0);
    const cands = [total + 1, total - 1, valores.length, total + 2, total - 2];
    if (d === 2) cands.push(total + 5, total - 5, total + 10, total - 10);
    return { title: "¿Cuánto dinero hay? 💰", prompt: valores.map((v) => SIMBOLO + v).join(" + "),
             html: dineroSvg(valores), kind: "choice",
             options: optionsFrom(total, cands, d === 1 ? 3 : 4, 1), answer: total };
  }

  // ---------- secuencias ----------
  const FIGURAS_SEC = ["🔴", "🔵", "🟡", "🟢", "🟣", "⭐", "🍎", "🐶"];

  function figurasSec(patron) {
    const letras = [...new Set(patron)].sort();
    const figs = sample(FIGURAS_SEC, letras.length + 1);   // una más para usar de distractor
    const mapa = Object.fromEntries(letras.map((l, i) => [l, figs[i]]));
    const total = rand(patron.length + 3, 2 * patron.length + 2);
    const serie = Array.from({ length: total + 1 }, (_, i) => mapa[patron[i % patron.length]]);
    return { title: "¿Qué sigue? 🤔", prompt: serie.slice(0, -1).join(" ") + " ❓", kind: "choice",
             options: shuffle(figs.slice(0, 3)), answer: serie[serie.length - 1] };
  }

  function secuencias(d) {
    // 1: de 1 en 1 o de 2 en 2 (3, 5, 7, ❓), o figuras AB (🔴🔵🔴🔵❓). 3 opciones.
    // 2: de 2, 5 o 10, o hacia atrás de 1 o 2; o figuras ABC, AAB, ABB. 3 opciones; error típico: sumar 1.
    // 3: de 3, 4, 5, 10 o 100, o hacia atrás de 2, 5 o 10; el que falta puede estar en el medio.
    //    Teclado numérico.
    d = clamp(d);
    if (d < 3 && Math.random() < 0.5) return figurasSec(d === 1 ? "AB" : pick(["ABC", "AAB", "ABB"]));
    let paso, inicio;
    if (d === 1) { paso = pick([1, 2]); inicio = rand(0, 10); }
    else if (d === 2) {
      paso = pick([2, 5, 10, -1, -2]);
      inicio = paso === 5 || paso === 10 ? paso * rand(0, 5) : paso === 2 ? rand(0, 10) : rand(10, 20);
    } else {
      paso = pick([3, 4, 5, 10, 100, -2, -5, -10]);
      if (paso === 3 || paso === 4) inicio = rand(0, 20);
      else if (paso === 5 || paso === 10) inicio = paso * rand(0, 10);
      else if (paso === 100) inicio = 100 * rand(1, 5);
      else inicio = -paso * rand(4, 10);
    }
    const largo = d < 3 ? 4 : 5;
    const nums = Array.from({ length: largo + 1 }, (_, i) => inicio + paso * i);
    if (d < 3) {
      const ans = nums[largo], visibles = nums.slice(0, largo), ultimo = visibles[largo - 1];
      const cands = [ans + 1, ans - 1, ultimo + (paso > 0 ? 1 : -1), ans + paso];
      return { title: "¿Qué número sigue?", prompt: visibles.join(", ") + ", ❓", kind: "choice",
               options: optionsFrom(ans, cands, 3), answer: ans };
    }
    const hueco = rand(1, largo - 1);
    return { title: hueco === largo - 1 ? "¿Qué número sigue?" : "¿Qué número falta?",
             prompt: nums.slice(0, largo).map((v, i) => (i === hueco ? "❓" : v)).join(", "),
             kind: "number", answer: nums[hueco] };
  }

  // ---------- recta_numerica ----------
  const RX0 = 40, RDX = 62, RY = 110;

  function rectaSvg(inicio, paso, flecha, conMedio) {
    let s = `<line x1="${RX0 - 25}" y1="${RY}" x2="${RX0 + 10 * RDX + 25}" y2="${RY}" stroke="#333" stroke-width="5" stroke-linecap="round"/>`;
    for (let j = 0; j <= 10; j++) {
      const x = RX0 + j * RDX, conNumero = j === 0 || j === 10 || (conMedio && j === 5), largo = conNumero ? 20 : 13;
      s += `<line x1="${x}" y1="${RY - largo}" x2="${x}" y2="${RY + largo}" stroke="#333" stroke-width="4"/>`;
      if (conNumero) s += `<text x="${x}" y="${RY + 55}" font-size="30" font-weight="bold" text-anchor="middle" font-family="Segoe UI" fill="#333">${inicio + j * paso}</text>`;
    }
    const x = RX0 + flecha * RDX;
    s += `<polygon points="${x - 16},${RY - 62} ${x + 16},${RY - 62} ${x},${RY - 22}" fill="#e03131"/>`;
    return `<svg viewBox="0 0 ${2 * RX0 + 10 * RDX} 180" width="840" height="216" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  function rectaNumerica(d) {
    // 1: de 0 a 10 de 1 en 1, con 0, 5 y 10 escritos. 3 opciones.
    // 2: desde 0, de 2, 5 o 10 en 10, con el medio escrito. 3 opciones; error típico: contar marcas de 1 en 1.
    // 3: empieza en otro número (o de 100 en 100) y solo los extremos escritos. 4 opciones.
    d = clamp(d);
    let inicio, paso;
    if (d === 1) { inicio = 0; paso = 1; }
    else if (d === 2) { inicio = 0; paso = pick([2, 5, 10]); }
    else { paso = pick([2, 5, 10, 100]); inicio = paso === 100 ? 0 : paso * rand(1, 10); }
    const conMedio = d < 3;
    const flecha = pick([1, 2, 3, 4, 5, 6, 7, 8, 9].filter((j) => !(conMedio && j === 5)));
    const ans = inicio + flecha * paso;
    const cands = [ans + paso, ans - paso, inicio + flecha, ans + 1, ans - 1];
    if (paso === 1) cands.push(ans + 2, ans - 2);
    return { title: "¿Qué número marca la flecha? 🔻", prompt: `Recta de ${inicio} a ${inicio + 10 * paso}`,
             html: rectaSvg(inicio, paso, flecha, conMedio), kind: "choice",
             options: optionsFrom(ans, cands, d === 3 ? 4 : 3), answer: ans };
  }

  // ---------- perimetro ----------
  const COLORES_PER = ["#74c0fc", "#ff8787", "#8ce99a", "#e599f7", "#ffc078"];
  const PCX = 220, PCY = 170;

  function figuraSvg(puntos, etiquetas, color) {
    const pts = puntos.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
    let s = `<polygon points="${pts}" fill="${color}" stroke="#333" stroke-width="6" stroke-linejoin="round"/>`;
    etiquetas.forEach((texto, i) => {
      if (!texto) return;
      const [x1, y1] = puntos[i], [x2, y2] = puntos[(i + 1) % puntos.length];
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, dx = mx - PCX, dy = my - PCY;
      const largo = Math.hypot(dx, dy) || 1;
      s += `<text x="${(mx + dx / largo * 42).toFixed(1)}" y="${(my + dy / largo * 34 + 10).toFixed(1)}" font-size="28" font-weight="bold" text-anchor="middle" font-family="Segoe UI" fill="#333">${texto}</text>`;
    });
    return `<svg viewBox="0 0 440 340" width="528" height="408" style="max-width:85vw;height:auto">${s}</svg>`;
  }

  function rectangulo(largo, ancho) {
    const w = 100 + 20 * largo, h = 60 + 16 * ancho, x0 = PCX - w / 2, y0 = PCY - h / 2;
    return [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]];
  }
  function cuadrado(lado) {
    const t = 120 + 15 * lado, x0 = PCX - t / 2, y0 = PCY - t / 2;
    return [[x0, y0], [x0 + t, y0], [x0 + t, y0 + t], [x0, y0 + t]];
  }
  const triangulo = () => [[PCX + rand(-50, 50), 50], [PCX + 140, 280], [PCX - 140, 280]];
  const regular = (n) => Array.from({ length: n }, (_, i) => [
    PCX + 115 * Math.cos(-Math.PI / 2 + 2 * Math.PI * i / n), PCY + 115 * Math.sin(-Math.PI / 2 + 2 * Math.PI * i / n)]);

  function perimetro(d) {
    // 1: rectángulo o triángulo con todos los lados escritos (1 a 5 cm). 3 opciones.
    // 2: triángulo, rectángulo o pentágono, todos los lados escritos (2 a 9 cm). 4 opciones;
    //    errores típicos: olvidar un lado o, en el rectángulo, multiplicar.
    // 3: rectángulo con solo dos lados escritos o cuadrado con uno solo. 4 opciones;
    //    errores típicos: sumar solo lo escrito, el área.
    d = clamp(d);
    let ayuda = "Suma todos los lados", puntos, etiquetas, ans, cands;
    if (d < 3) {
      const tipo = pick(d === 1 ? ["rect", "tri"] : ["rect", "tri", "penta"]);
      const [lo, hi] = d === 1 ? [1, 5] : [2, 9];
      let lados, area = null;
      if (tipo === "rect") {
        const largo = rand(Math.max(lo, 2), hi), ancho = rand(lo, largo);
        lados = [largo, ancho, largo, ancho]; puntos = rectangulo(largo, ancho); area = largo * ancho;
      } else if (tipo === "tri") { lados = Array.from({ length: 3 }, () => rand(lo, hi)); puntos = triangulo(); }
      else { lados = Array.from({ length: 5 }, () => rand(lo, hi)); puntos = regular(5); }
      etiquetas = lados.map((v) => `${v} cm`);
      ans = lados.reduce((a, b) => a + b, 0);
      cands = [ans + 1, ans - 1, ans + 2, ans - 2];
      if (d === 2) { cands.push(...lados.map((v) => ans - v)); if (area) cands.push(area); }
    } else if (Math.random() < 0.6) {
      const largo = rand(3, 10), ancho = rand(2, Math.min(8, largo - 1));
      puntos = rectangulo(largo, ancho); etiquetas = [`${largo} cm`, `${ancho} cm`, "", ""];
      ans = 2 * (largo + ancho);
      cands = [largo + ancho, largo * ancho, 2 * largo + ancho, largo + 2 * ancho, ans + 2];
      ayuda = "Los lados de enfrente miden lo mismo";
    } else {
      const lado = rand(2, 9);
      puntos = cuadrado(lado); etiquetas = [`${lado} cm`, "", "", ""];
      ans = 4 * lado;
      cands = [lado, 2 * lado, 3 * lado, lado * lado, ans + 1];
      ayuda = "Es un cuadrado: todos sus lados miden lo mismo";
    }
    return { title: "¿Cuánto mide todo el borde? 📏", prompt: etiquetas.map((e) => e || "?").join(" + "),
             html: figuraSvg(puntos, etiquetas, pick(COLORES_PER)) + `<div style="font-size:28px;color:#666">${ayuda}</div>`,
             kind: "choice", options: optionsFrom(ans, cands, d === 1 ? 3 : 4, 1), answer: ans };
  }

  // ---------- pictograma ----------
  const FRUTAS = ["🍎", "🍓", "🍊", "🍐", "🍒", "🍉"];   // todas en femenino: manzanas, fresas...

  function graficoHtml(frutas, dibujos, vale) {
    const filas = frutas.map((f, i) =>
      `<div style="display:flex;align-items:center;gap:14px;margin:6px 0"><span style="border-right:4px solid #b197fc;padding-right:14px">${f}</span><span style="letter-spacing:4px">${f.repeat(dibujos[i])}</span></div>`).join("");
    let html = `<div style="font-size:44px;line-height:1.2;text-align:left">${filas}</div>`;
    if (vale > 1) html += `<div style="font-size:28px;color:#666;margin-top:10px">Cada dibujo vale ${vale}</div>`;
    return html;
  }

  function pictograma(d) {
    // 1: 3 frutas (1 a 6). «¿Cuántas 🍎 hay?» o «¿De cuál fruta hay más?». 3 opciones.
    // 2: 4 frutas (1 a 8). Diferencia, total o «¿De cuál hay menos?». 3 o 4 opciones.
    // 3: 4 frutas y cada dibujo vale 2. Cuántas, diferencia o total. 4 opciones;
    //    error típico: contar dibujos sin multiplicar por 2.
    d = clamp(d);
    const n = d === 1 ? 3 : 4, top = d === 1 ? 6 : 8, vale = d === 3 ? 2 : 1;
    const frutas = sample(FRUTAS, n);
    const dibujos = sample(Array.from({ length: top }, (_, i) => i + 1), n);   // distintos: sin empates
    const valores = dibujos.map((x) => x * vale);
    const html = graficoHtml(frutas, dibujos, vale);
    const prompt = frutas.map((f, i) => `${f}×${valores[i]}`).join(" ");
    const pregunta = pick(d === 1 ? ["cuantas", "mas"] : d === 2 ? ["diferencia", "total", "menos"] : ["cuantas", "diferencia", "total"]);

    if (pregunta === "mas" || pregunta === "menos") {
      const objetivo = (pregunta === "mas" ? Math.max : Math.min)(...valores);
      return { title: `¿De cuál fruta hay ${pregunta === "mas" ? "más" : "menos"}? 📊`, prompt, html,
               kind: "choice", options: shuffle([...frutas]), answer: frutas[valores.indexOf(objetivo)] };
    }
    let ans, titulo, cands;
    if (pregunta === "cuantas") {
      const i = rand(0, n - 1);
      ans = valores[i];
      titulo = `¿Cuántas ${frutas[i]} hay? 📊`;
      cands = [ans + 1, ans - 1, ans + 2, dibujos[i], ans + vale, ans - vale];
    } else {
      let [i, j] = sample([...Array(n).keys()], 2);
      if (valores[i] < valores[j]) [i, j] = [j, i];
      const a = valores[i], b = valores[j];
      if (pregunta === "diferencia") {
        ans = a - b;
        titulo = `¿Cuántas ${frutas[i]} más que ${frutas[j]} hay? 📊`;
        cands = [a + b, ans + 1, ans - 1, a, b, dibujos[i] - dibujos[j]];
      } else {
        ans = a + b;
        titulo = `¿Cuántas ${frutas[i]} y ${frutas[j]} hay en total? 📊`;
        cands = [a - b, ans + 1, ans - 1, ans + 2, dibujos[i] + dibujos[j]];
      }
    }
    return { title: titulo, prompt, html, kind: "choice", options: optionsFrom(ans, cands, d < 3 ? 3 : 4, 1), answer: ans };
  }

  // ---------- par_impar ----------
  const OBJ_PAR = ["🍎", "⭐", "🍓", "🎈", "🍪", "🐟", "🐶", "🚗"];
  const conParidad = (lo, hi, par) => { let x; do x = rand(lo, hi); while ((x % 2 === 0) !== par); return x; };

  function parImpar(d) {
    // 1: 2 a 10 emojis en parejas; ¿par o impar? Botones Par / Impar.
    // 2: «¿Cuál número es par?» (o impar) entre 3 números de 10 a 99.
    // 3: igual con 4 números de 100 a 999; trampa: la decena tiene la paridad buscada pero la unidad no.
    d = clamp(d);
    if (d === 1) {
      const n = rand(2, 10), obj = pick(OBJ_PAR);
      let columnas = "";
      for (let i = 0; i < n; i += 2)
        columnas += `<span style="display:inline-flex;flex-direction:column;margin:0 8px;vertical-align:top">${`<span>${obj}</span>`.repeat(Math.min(2, n - i))}</span>`;
      return { title: "¿Es par o impar?", prompt: obj.repeat(n),
               html: `<div style="font-size:56px;line-height:1.15">${columnas}</div>` +
                     `<div style="font-size:26px;color:#666;margin-top:14px">Par: todos tienen pareja 👫 &nbsp;·&nbsp; Impar: sobra uno</div>`,
               kind: "choice", options: ["Par", "Impar"], answer: n % 2 === 0 ? "Par" : "Impar" };
    }
    const par = Math.random() < 0.5;
    let correcto;
    const otros = new Set();
    if (d === 2) {
      correcto = conParidad(10, 99, par);
      while (otros.size < 2) otros.add(conParidad(10, 99, !par));
    } else {
      correcto = 100 * rand(1, 9) + 10 * conParidad(0, 9, !par) + conParidad(0, 9, par);
      while (otros.size < 3) otros.add(100 * rand(1, 9) + 10 * conParidad(0, 9, par) + conParidad(0, 9, !par));
    }
    const options = shuffle([correcto, ...otros]);
    return { title: `¿Cuál número es ${par ? "par" : "impar"}?`, prompt: options.join("  "),
             html: `<div style="font-size:36px">Toca el número correcto 👇</div>`,
             kind: "choice", options, answer: correcto };
  }

  // ---------- lectura (problemas de texto) ----------
  const NOMBRES = ["Ana", "Juan", "Sofía", "Luis", "Mía", "Pedro", "Valeria", "Diego", "Emma", "Leo"];
  const COSAS = [
    { pl: "manzanas", f: true, e: "🍎", comida: true },
    { pl: "galletas", f: true, e: "🍪", comida: true },
    { pl: "fresas", f: true, e: "🍓", comida: true },
    { pl: "naranjas", f: true, e: "🍊", comida: true },
    { pl: "dulces", f: false, e: "🍬", comida: true },
    { pl: "globos", f: false, e: "🎈", comida: false },
    { pl: "lápices", f: false, e: "✏️", comida: false },
    { pl: "carritos", f: false, e: "🚗", comida: false },
  ];
  const RECIPIENTES = [["bolsas", "cada bolsa"], ["cajas", "cada caja"], ["platos", "cada plato"]];

  function lectura(d) {
    // 1: sumar o quitar con números del 2 al 10. Ej: "Ana tenía 8 manzanas y se comió 3".
    // 2: sumar/quitar hasta 20 y grupos pequeños (2-3 bolsas con 2-5 cosas).
    // 3: sumar/quitar con dos dígitos sin llevar y grupos de 2, 3, 5 o 10 (2-5 bolsas).
    // Siempre 3 opciones; un distractor es hacer la operación equivocada.
    d = clamp(d);
    const [n1, n2] = shuffle([...NOMBRES]);
    const c = pick(COSAS);
    const cuantos = c.f ? "¿Cuántas" : "¿Cuántos";
    const tipos = d === 1 ? ["sumar", "juntar", "quitar"] : ["sumar", "juntar", "quitar", "grupos"];
    const tipo = pick(tipos);
    let texto, ans, cands;

    if (tipo === "grupos") {
      const [rec, cada] = pick(RECIPIENTES);
      const g = d === 2 ? rand(2, 3) : rand(2, 5);
      const s = d === 2 ? rand(2, 5) : pick([2, 3, 5, 10]);
      ans = g * s;
      texto = `${n1} tiene ${g} ${rec}. En ${cada} hay ${s} ${c.pl}. ${cuantos} ${c.pl} tiene en total?`;
      cands = [g + s, ans + s, ans - s, ans + 1];
    } else {
      let a, b;
      if (d === 3) {
        const r = dosDigitos();
        if ((tipo === "quitar") !== (r.op === "−")) return lectura(d); // reintenta con la operación que toca
        a = r.a; b = r.b;
      } else if (tipo === "quitar") {
        a = d === 1 ? rand(4, 10) : rand(8, 20); b = rand(2, Math.min(a - 1, 9));
      } else {
        a = d === 1 ? rand(2, 5) : rand(2, 12); b = d === 1 ? rand(2, 5) : rand(2, 8);
      }
      if (tipo === "quitar") {
        const verbo = c.comida ? "se comió" : pick(["regaló", "perdió"]);
        ans = a - b;
        texto = `${n1} tenía ${a} ${c.pl} y ${verbo} ${b}. ${cuantos} le quedan?`;
        cands = [a + b, ans + 1, ans - 1, ans + 2];
      } else if (tipo === "sumar") {
        ans = a + b;
        texto = `${n1} tiene ${a} ${c.pl}. ${n2} le da ${b} más. ${cuantos} ${c.pl} tiene ahora?`;
        cands = [a - b, ans + 1, ans - 1, ans + 2];
      } else {
        ans = a + b;
        texto = `${n1} tiene ${a} ${c.pl} y ${n2} tiene ${b}. ${cuantos} tienen entre los dos?`;
        cands = [Math.abs(a - b), ans + 1, ans - 1, ans + 2];
      }
    }
    return {
      title: `📖 Lee y resuelve ${c.e}`,
      prompt: texto,
      html: `<div style="font-size:40px;line-height:1.45;max-width:900px;text-align:left">${texto}</div>`,
      options: optionsFrom(ans, cands, 3, 0),
      answer: ans,
    };
  }

  // ---------- progreso diario ----------
  // Aciertos del día: los primeros 3 en dificultad 1, los siguientes 5 en 2, el resto en 3.
  const STEPS = [3, 5];
  const today = () => new Date().toLocaleDateString("sv"); // AAAA-MM-DD local

  function levelFor(solved) {
    let level = 1, acc = 0;
    for (const s of STEPS) { acc += s; if (solved >= acc) level++; }
    return Math.min(level, 3);
  }

  async function loadProgress() {
    const { progreso } = await chrome.storage.local.get("progreso");
    if (!progreso || progreso.date !== today()) return { date: today(), solved: 0 };
    return progreso;
  }

  async function difficulty() {
    return levelFor((await loadProgress()).solved);
  }

  async function addSolved() {
    const p = await loadProgress();
    p.solved++;
    await chrome.storage.local.set({ progreso: p });
  }

  // ---------- después de un error: mismo módulo con teclado (copia de generate_keypad en modules/base.py) ----------
  // Módulos cuya respuesta se elige entre opciones aunque sea un número (admite_teclado = False en Python).
  compararNumeros.sinTeclado = true;   // la respuesta es un signo (<, = o >)
  parImpar.sinTeclado = true;          // niveles 2-3: «¿Cuál número es par?»

  // Un ejercicio de 'gen' para responder con el teclado numérico: solo si la respuesta es un número
  // de 0 a 999. Si en 20 intentos no sale uno así («<», «3/4»), devuelve null.
  function conTeclado(gen, d) {
    if (gen.sinTeclado) return null;
    for (let i = 0; i < 20; i++) {
      const ex = gen(d), a = String(ex.answer);
      if (/^\d+$/.test(a) && +a <= 999) {
        ex.kind = "number";
        delete ex.options;
        return ex;
      }
    }
    return null;
  }

  return {
    normales: [sumasEmoji, contarFiguras, multiplicarGrupos, medirRegla, contarLados, areaCuadricula,
               compararNumeros, leerNumero, incognitaEmoji],
    lectura: [lectura],
    // Programados pero sin usar todavía (solo se ven en previsualizar.html).
    preparados: [sumasLlevando, valorPosicional, tablasMultiplicar, repartir, fraccionesFigura, dinero,
                 secuencias, rectaNumerica, perimetro, pictograma, parImpar],
    difficulty, addSolved, levelFor, enPalabras, conTeclado,
  };
})();

if (typeof module !== "undefined") module.exports = YTG;
