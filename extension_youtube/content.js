// Bloquea cada video de YouTube hasta resolver ejercicios.
//   Video nuevo (normal o largo) -> 3 ejercicios.
//   Short                        -> 1 ejercicio (no cuenta para subir de nivel).
//   10 minutos viendo el mismo video -> 1 problema de lectura (se repite cada 10 min).
(() => {
  const EJ_NORMAL = 3, EJ_SHORT = 1, EJ_LECTURA = 1;
  const EXTRA_TRAS_ERRORES = 2;              // errores seguidos que agregan un ejercicio más (0 = nunca)
  // Tras un error, el siguiente ejercicio es del mismo módulo y se responde con el teclado numérico
  // (una sola vez; igual que keypad_after_wrong de Roblox Guard). false = pasa a otro módulo.
  const TECLADO_TRAS_ERROR = true;
  const LECTURA_CADA_MS = 10 * 60 * 1000;   // tiempo de reproducción en el mismo video

  let lastId = null;        // último video que ya pidió ejercicios
  let currentType = null;   // "watch", "short" o null
  let watchedMs = 0;        // tiempo reproducido del video actual desde el último bloque
  let lastTick = Date.now();
  let locked = false;
  let token = 0;            // identifica el bloque vigente
  let block = null;         // { total, solved, pool, gen, ex, busy, cuenta, repetir, esRepeticion }
  let ui = null;

  // ---------- qué hay en la URL ----------
  function videoKey() {
    const u = new URL(location.href);
    const m = u.pathname.match(/^\/shorts\/([\w-]+)/);
    if (m) return { type: "short", id: "s:" + m[1] };
    if (u.pathname === "/watch" && u.searchParams.get("v")) {
      return { type: "watch", id: "w:" + u.searchParams.get("v") };
    }
    return null;
  }

  // ---------- navegación ----------
  function check() {
    const key = videoKey();
    if (!key) {                       // salió del video: se cancela el bloqueo pendiente
      if (locked) unlock(false);
      lastId = null;
      currentType = null;
      return;
    }
    if (key.id === lastId) return;
    lastId = key.id;
    currentType = key.type;
    watchedMs = 0;

    lock();
    if (key.type === "short") startBlock(EJ_SHORT, YTG.normales, ++token, false);
    else startBlock(EJ_NORMAL, YTG.normales, ++token);
  }

  // Cada medio segundo: revisa la URL y suma el tiempo que el video se está reproduciendo.
  function tick() {
    const now = Date.now(), dt = now - lastTick;
    lastTick = now;
    check();
    if (locked || currentType !== "watch") return;
    const v = document.querySelector("video.html5-main-video");
    if (v && !v.paused && !v.ended && dt < 5000) watchedMs += dt;
    if (watchedMs >= LECTURA_CADA_MS) {
      watchedMs = 0;
      lock();
      startBlock(EJ_LECTURA, YTG.lectura, ++token);
    }
  }

  // ---------- bloqueo del video y del teclado ----------
  function pauseAll() {
    document.querySelectorAll("video").forEach((v) => { if (!v.paused) v.pause(); });
  }
  let pauseTimer = null;

  function lock() {
    locked = true;
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    buildUI();
    ui.host.style.display = "block";
    pauseAll();
    clearInterval(pauseTimer);
    pauseTimer = setInterval(pauseAll, 250);
  }

  function unlock(resume) {
    locked = false;
    block = null;
    clearInterval(pauseTimer);
    if (ui) { ui.host.style.display = "none"; closeParent(); }
    if (resume) {
      const v = document.querySelector("video.html5-main-video") || document.querySelector("video");
      if (v) v.play().catch(() => {});
    }
  }

  document.addEventListener("play", (e) => { if (locked) e.target.pause(); }, true);

  for (const type of ["keydown", "keyup", "keypress"]) {
    window.addEventListener(type, (e) => {
      if (!locked) return;
      const inside = ui && e.composedPath().includes(ui.host);
      e.stopImmediatePropagation();          // YouTube no recibe atajos (espacio, k, flechas...)
      if (!inside) e.preventDefault();
    }, true);
  }

  // ---------- ejercicios ----------
  // cuenta = false: los aciertos no suben el nivel del día (Shorts).
  async function startBlock(total, pool, myToken, cuenta = true) {
    block = { total, solved: 0, errores: 0, pool, gen: null, ex: null, busy: false, token: myToken, cuenta,
              repetir: false, esRepeticion: false };
    await nextExercise();
  }

  async function nextExercise() {
    const b = block;
    if (!b) return;
    const d = await YTG.difficulty();
    if (b !== block) return;
    b.esRepeticion = b.repetir && !!b.gen;
    b.repetir = false;
    if (b.esRepeticion) {           // después de un error: mismo módulo, con teclado si se puede
      b.ex = YTG.conTeclado(b.gen, d) || b.gen(d);
    } else {
      const opciones = b.pool.filter((g) => g !== b.gen);
      b.gen = (opciones.length ? opciones : b.pool)[Math.floor(Math.random() * (opciones.length || b.pool.length))];
      b.ex = b.gen(d);
    }
    render();
  }

  async function submit(value) {
    const b = block;
    if (!b || b.busy) return;
    b.busy = true;
    if (String(value) === String(b.ex.answer)) {
      b.solved++;
      b.errores = 0;
      if (b.cuenta) await YTG.addSolved();
      stars(); confetti();
      if (b.solved >= b.total) {
        ui.$("#title").textContent = "¡Muy bien! ¡A ver el video! 🎬";
        await sleep(1500);
        if (b === block) unlock(true);
        return;
      }
      await sleep(900);
    } else {
      ui.$("#prompt").classList.add("shake");
      await sleep(600);
      b.errores++;
      b.repetir = TECLADO_TRAS_ERROR && !b.esRepeticion;
      if (EXTRA_TRAS_ERRORES && b.errores >= EXTRA_TRAS_ERRORES && b === block) {
        b.errores = 0;
        b.total++;                 // 2 errores seguidos: un ejercicio más
        stars();
        ui.$("#title").textContent = "¡Practiquemos uno más! 💪";
        await sleep(1500);
      } else if (b.repetir && b === block) {
        ui.$("#title").textContent = "¡Probemos otro parecido! ✏️";
        await sleep(1200);
      }
    }
    if (b !== block) return;
    b.busy = false;
    await nextExercise();          // con b.repetir: mismo módulo; si no, de otro módulo
  }

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  // ---------- interfaz (Shadow DOM para que YouTube no la afecte) ----------
  const CSS = `
    :host{all:initial}
    #wrap{position:fixed;inset:0;z-index:2147483647;display:flex;flex-direction:column;align-items:center;
      justify-content:center;font-family:"Segoe UI","Segoe UI Emoji",sans-serif;user-select:none;overflow:auto;
      background:linear-gradient(135deg,#ffd6e8,#d6e4ff,#d6ffe8)}
    h1{font-size:40px;margin:0 0 10px;color:#5b3cc4}
    #stars{font-size:40px;margin-bottom:10px;letter-spacing:6px;min-height:48px}
    #title{font-size:36px;margin:0 0 14px;color:#333;min-height:44px;text-align:center}
    #prompt{font-size:60px;line-height:1.35;max-width:90vw;text-align:center;background:#fff;color:#222;
      border-radius:32px;padding:24px 40px;box-shadow:0 8px 0 #c9b8ff}
    #options{display:flex;gap:28px;margin-top:34px;flex-wrap:wrap;justify-content:center}
    .opt{font-size:60px;min-width:140px;padding:14px 30px;border:none;border-radius:28px;background:#ffd23f;
      box-shadow:0 8px 0 #d9a800;cursor:pointer;font-family:inherit;color:#222}
    .opt:active{transform:translateY(6px);box-shadow:0 2px 0 #d9a800}
    #typed{font-size:56px;background:#fff;color:#222;border-radius:20px;padding:6px 40px;min-width:200px;text-align:center}
    #keypad{display:grid;grid-template-columns:repeat(3,100px);gap:12px}
    #keypad .opt{font-size:40px;min-width:0;padding:10px}
    .shake{animation:shake .45s}
    @keyframes shake{0%,100%{transform:translateX(0)}25%{transform:translateX(-18px)}75%{transform:translateX(18px)}}
    .conf{position:fixed;top:-8vh;font-size:44px;animation:fall 1.6s linear forwards;pointer-events:none}
    @keyframes fall{to{transform:translateY(112vh) rotate(360deg)}}
    #lockbtn{position:fixed;right:18px;bottom:18px;font-size:22px;opacity:.35;border:none;background:none;cursor:pointer}
    #parent{display:none;position:fixed;inset:0;background:#000a;align-items:center;justify-content:center}
    #parent.on{display:flex}
    .card{background:#fff;border-radius:20px;padding:30px;text-align:center;font-size:24px;color:#222}
    .card input{font-size:28px;width:140px;text-align:center;margin:10px 0}
    .card button{font-size:18px;margin:4px;padding:8px 14px}
  `;

  function buildUI() {
    if (ui) return;
    const host = document.createElement("div");
    host.style.display = "none";
    const root = host.attachShadow({ mode: "closed" });
    root.innerHTML = `<style>${CSS}</style>
      <div id="wrap">
        <h1>¡Primero un reto!</h1>
        <div id="stars"></div><div id="title"></div><div id="prompt"></div><div id="options"></div>
        <button id="lockbtn">🔒</button>
        <div id="parent"><div class="card">
          <div>Solo adultos</div><div id="pq"></div>
          <input id="pa" type="number">
          <div><button id="pskip">Omitir</button><button id="pcancel">Cancelar</button></div>
          <div id="pmsg"></div>
        </div></div>
      </div>`;
    const $ = (s) => root.querySelector(s);
    ui = { host, root, $, parentAnswer: null };
    $("#lockbtn").onclick = openParent;
    $("#pcancel").onclick = closeParent;
    $("#pskip").onclick = () => {
      if (Number($("#pa").value) === ui.parentAnswer) unlock(true);
      else $("#pmsg").textContent = "Incorrecto";
    };
    document.documentElement.appendChild(host);
  }

  function stars() {
    ui.$("#stars").textContent = "⭐".repeat(block.solved) + "⚪".repeat(block.total - block.solved);
  }

  function render() {
    const ex = block.ex, p = ui.$("#prompt");
    p.classList.remove("shake");
    ui.$("#title").textContent = ex.title || "";
    if (ex.html) p.innerHTML = ex.html; else p.textContent = ex.prompt;
    stars();
    const box = ui.$("#options");
    box.innerHTML = "";
    if (ex.kind === "number") { buildKeypad(box); return; }
    for (const o of ex.options) {
      const b = document.createElement("button");
      b.className = "opt"; b.textContent = o; b.onclick = () => submit(o);
      box.appendChild(b);
    }
  }

  // Teclado numérico en pantalla (ejercicios con kind "number"), máximo 3 cifras.
  function buildKeypad(box) {
    let typed = "";
    const disp = document.createElement("div");
    disp.id = "typed"; disp.textContent = "…";
    const pad = document.createElement("div");
    pad.id = "keypad";
    for (const k of [1, 2, 3, 4, 5, 6, 7, 8, 9, "⌫", 0, "✅"]) {
      const b = document.createElement("button");
      b.className = "opt"; b.textContent = k;
      b.onclick = () => {
        if (k === "⌫") typed = typed.slice(0, -1);
        else if (k === "✅") { if (typed) submit(typed); return; }
        else if (typed.length < 3) typed += k;
        disp.textContent = typed || "…";
      };
      pad.appendChild(b);
    }
    box.appendChild(disp);
    box.appendChild(pad);
  }

  function confetti() {
    for (let i = 0; i < 30; i++) {
      const s = document.createElement("div");
      s.className = "conf"; s.textContent = ["🎉", "⭐", "🎈", "✨"][i % 4];
      s.style.left = Math.random() * 100 + "vw";
      s.style.animationDelay = Math.random() * 0.4 + "s";
      ui.$("#wrap").appendChild(s);
      setTimeout(() => s.remove(), 2200);
    }
  }

  function openParent() {
    const a = 11 + Math.floor(Math.random() * 9), b = 6 + Math.floor(Math.random() * 4);
    ui.parentAnswer = a * b;
    ui.$("#pq").textContent = `${a} × ${b} = ?`;
    ui.$("#pa").value = ""; ui.$("#pmsg").textContent = "";
    ui.$("#parent").classList.add("on");
  }

  function closeParent() { if (ui) ui.$("#parent").classList.remove("on"); }

  // ---------- arranque ----------
  document.addEventListener("yt-navigate-finish", check);
  setInterval(tick, 500);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", check);
  else check();
})();
