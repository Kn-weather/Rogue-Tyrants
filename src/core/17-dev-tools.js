// [SEC-17] DEV TOOLS · JS · dev log, perf overlay, graceful data
/* v26.12.31-DEV-PT0.1 — the dev update. Three pieces, all runtime-safe:
   (1) DEVLOG — the game's own log (version / info / warning / error), ring-
   buffered for the in-game dev console under Options; page errors and
   unhandled rejections land here too, so a fault in the depths is a
   readable line instead of a frozen tab. (2) DEV — the perf overlay (an
   FPS + memory graph: slightly transparent, draggable anywhere, it lives
   over the delve and every menu page until toggled off — its position
   persists) and DEV.step, the frame() guard that keeps the loop alive
   through a throwing update or render. (3) graceful data lookups — the
   build's schema gate still refuses bad settings at BUILD time (nothing
   ships broken); this is the runtime net under hand-edited or future
   data: a missing id, clip or stat degrades to a logged fallback instead
   of an exception mid-wave — an unknown pool id spawns the bat chassis,
   a missing clip draws the first family's frames, a bad stat clamps to 1.
   Warnings are throttled per key: a broken roster says itself ONCE, not
   once per frame. */
const DEVLOG = (() => {
  const MAX = 500;                     // roughly a full session's diagnostic tail
  const buf = [];
  const boot = performance.now();
  const stamp = () => ((performance.now() - boot) / 1000).toFixed(1);
  function push(level, msg) {
    const c = (level === 'version' || level === 'info') ? 'log' : level === 'warning' ? 'warn' : 'error';
    try { console[c]('[DEV:' + level + ']', msg); } catch (e) {}
    buf.push({ level: level, msg: String(msg), t: stamp(), at: new Date().toISOString() });
    if (buf.length > MAX) buf.shift();
    if (typeof DevUI !== 'undefined' && DevUI.live) DevUI.renderLog();
    return msg;
  }
  return {
    version: m => push('version', m),
    info:    m => push('info', m),
    warn:    m => push('warning', m),
    error:   m => push('error', m),
    all:   () => buf.slice(),
    clear: () => { buf.length = 0; },
  };
})();

/* ── graceful data lookups (ids, fields, values) ────────────────────── */
const _devWarned = {};
function devWarnOnce(key, msg) {
  if (_devWarned[key]) return;
  _devWarned[key] = true;
  DEVLOG.warn(msg);
}
/* the spawn table lookup — an unknown chassis id degrades to the bat,
   the shallowest body in the pool, so a typo'd roster still fields a
   wave (and says so in the console) instead of throwing on spawn. */
function foeChassisOf(id) {
  const c = (typeof FOES !== 'undefined') && FOES[id];
  if (c) return c;
  devWarnOnce('foe:' + id, `unknown foe id '${id}' — spawning the bat chassis instead (check settings/mobs.yaml)`);
  return (typeof FOES !== 'undefined') ? (FOES.bat || Object.values(FOES)[0]) : null;
}
/* a missing clip falls back to the catalog's first family — the foe still
   animates (some frames), the log names the gap. */
function devAnimFallback(animName) {
  devWarnOnce('anim:' + animName, `no clip '${animName}' in settings/sprites.yaml — drawing the first family's frames instead`);
  return Object.values(ANIMS)[0] || ['bat_idle', 1, 1, 1];
}
/* a stat that computed to NaN/Infinity (a bad coefficient, a broken ref)
   clamps to 1 — the foe stays killable, never a NaN-hp immortal. */
function devStat(v, what) {
  if (isFinite(v)) return v;
  devWarnOnce('stat:' + what, `stat '${what}' is not a finite number (${v}) — clamped to 1`);
  return 1;
}

/* ── DEV: the frame guard + the perf overlay ───────────────────────── */
const DEV = (() => {
  /* frame(): run a stage inside the net — an exception lands in the log
     once per message and the loop keeps its next beat (rAF is already
     scheduled when frame() runs, so the game never freezes on one fault;
     the guard turns a console-only crash into a logged, survivable one). */
  const step = (label, fn) => {
    try { return fn(); }
    catch (e) {
      const msg = label + ': ' + ((e && e.message) ? e.message : e);
      devWarnOnce('frame:' + msg, msg);
      DEVLOG.error(msg);
      return undefined;
    }
  };

  /* the perf overlay — a translucent, draggable FPS + memory graph that
     floats over everything (fixed, top layer) and survives every screen
     change until toggled off; its drop position is remembered. */
  let el = null, ctx = null, on = false, raf = 0, last = 0;
  const hist = new Array(120).fill(0);
  const W = 150, H = 62;
  const pos = { x: 12, y: 12 };
  try { const saved = JSON.parse(localStorage.getItem('rt_dev_perf_pos') || 'null'); if (saved && isFinite(saved.x)) Object.assign(pos, saved); } catch (e) {}
  function ensure() {
    if (el) return;
    el = document.createElement('canvas');
    el.id = 'dev-perf-overlay';   /* distinct from the Options button id: getElementById must find the canvas, not the button */
    el.width = W * 2; el.height = H * 2;
    el.style.cssText = `position:fixed;left:${pos.x}px;top:${pos.y}px;width:${W}px;height:${H}px;`
      + 'z-index:99999;opacity:.82;background:rgba(12,10,8,.6);border:1px solid rgba({{theme.colors.gold_deep|rgb}},.55);'
      + 'border-radius:8px;touch-action:none;cursor:grab;';
    document.body.appendChild(el);
    ctx = el.getContext('2d');
    ctx.scale(2, 2);
    let drag = null;
    el.addEventListener('pointerdown', ev => {
      drag = { x: ev.clientX - pos.x, y: ev.clientY - pos.y };
      el.setPointerCapture(ev.pointerId);
      el.style.cursor = 'grabbing';
    });
    el.addEventListener('pointermove', ev => {
      if (!drag) return;
      pos.x = Math.max(0, Math.min(window.innerWidth - W, ev.clientX - drag.x));
      pos.y = Math.max(0, Math.min(window.innerHeight - H, ev.clientY - drag.y));
      el.style.left = pos.x + 'px'; el.style.top = pos.y + 'px';
    });
    const drop = () => {
      if (!drag) return;
      drag = null;
      el.style.cursor = 'grab';
      try { localStorage.setItem('rt_dev_perf_pos', JSON.stringify(pos)); } catch (e) {}
    };
    el.addEventListener('pointerup', drop);
    el.addEventListener('pointercancel', drop);
  }
  function draw(fps, mem) {
    ctx.clearRect(0, 0, W, H);
    /* the rolling frame-time bars: green ≥ 45 fps, amber ≥ 25, red below
       — a glance tells the story of the last two seconds. */
    const bw = (W - 8) / hist.length;
    for (let i = 0; i < hist.length; i++) {
      const dt = hist[i];
      if (!dt) continue;
      const h = Math.min(1, dt / 50);
      ctx.fillStyle = (1000 / dt >= 45) ? '{{theme.colors.heal}}' : (1000 / dt >= 25 ? '{{theme.colors.ember}}' : '{{theme.colors.blood}}');
      ctx.globalAlpha = 0.75;
      ctx.fillRect(4 + i * bw, H - 16 - h * (H - 26), Math.max(1, bw - 0.5), h * (H - 26));
    }
    ctx.globalAlpha = 1;
    ctx.fillStyle = '{{theme.colors.gold_soft}}';
    ctx.font = 'bold 9px monospace';
    ctx.fillText(`FPS ${Math.round(fps)}`, 5, 11);
    if (mem) ctx.fillText(`HEAP ${mem}`, 52, 11);
    else ctx.fillText('HEAP n/a', 52, 11);   /* Safari hides performance.memory — the graph still tells the frame story */
    ctx.font = '8px monospace';
    ctx.fillStyle = '{{theme.colors.parchment}}';
    ctx.fillText('DEV · drag me · Options to hide', 5, H - 5);
  }
  function loop() {
    if (!on) return;
    raf = requestAnimationFrame(loop);
    const t = performance.now();
    const dt = t - last; last = t;
    hist.push(dt); if (hist.length > 120) hist.shift();
    let mem = '';
    if (performance.memory) mem = (performance.memory.usedJSHeapSize / 1048576).toFixed(1) + ' MB';
    draw(1000 / (dt || 16.7), mem);
  }
  function start() {
    ensure(); on = true; el.style.display = ''; last = performance.now(); loop();
    DEVLOG.info('perf overlay on — drag it anywhere; it stays over delve and menus until toggled off.');
  }
  function stop() {
    on = false; cancelAnimationFrame(raf);
    if (el) el.style.display = 'none';
    DEVLOG.info('perf overlay off.');
  }
  window.addEventListener('error', ev => {
    if (ev && ev.message) DEVLOG.error('page: ' + ev.message + (ev.filename ? ' (' + String(ev.filename).split('/').pop() + ':' + ev.lineno + ')' : ''));
  });
  window.addEventListener('unhandledrejection', ev => DEVLOG.error('promise: ' + ((ev.reason && ev.reason.message) ? ev.reason.message : ev.reason)));
  return { step: step, perfOn: () => on, perfToggle: () => on ? stop() : start() };
})();
