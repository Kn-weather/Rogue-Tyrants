<!-- [SEC-14] GAME CORE & UTILITIES · JS · GAME, fmt, rng, combat math -->
/* ═══════════════════════════════════════════════════════════════════════
   CRITICAL ELEMENTS: ROGUE TYRANTS · {{VERSION}}
   A run-based roguelite clicker — the Critical Elements lineage rebuilt on
   the Idle Clicker Template (by Vegetato) presentation + balance DNA.
   Structure: CORE (this) → RUN → RENDER → UI/TOWN → MAIN
   ═══════════════════════════════════════════════════════════════════════ */
'use strict';

/* ── version / identity ─────────────────────────────────────────────── */
const GAME = {
  name: 'Critical Elements: Rogue Tyrants',
  version: '{{VERSION}}',
  backupKey: 'critical_elements_rogue_v1_backup',   // PT1: pre-import safety copy
  saveKey: 'critical_elements_rogue_v1',
  legacyKey: 'critical_elements_save_v1',       // Tavern & Tyrants
  templateCredit: 'Idle Clicker Template by Vegetato (vegetato.itch.io)',
};
/* ── PT1 test API (window.RT) ────────────────────────────────────────────
   Test controls for dice and time — Update Planning v26.12.26-PT1, Phase 1.
   Inert unless a test calls it; gameplay never reads RT state directly.   */
const RT = {
  dice: {
    queue(...vals) { __d20Queue.push(...vals.flat()); return __d20Queue.length; },
    clear() { __d20Queue.length = 0; },
  },
  time: {
    travel(ms) { const base = __nowFn.fn(); __nowFn.fn = () => base + ms; return __nowFn.fn(); },
    freeze() { const t = __nowFn.fn(); __nowFn.fn = () => t; return t; },
    restore() { __nowFn.fn = () => Date.now(); return __nowFn.fn(); },
  },
  rng: {
    fixed(x) { __rngFn.fn = () => x; },           // constant in [0,1)
    sequence(xs) { let i = 0; __rngFn.fn = () => xs[i++ % xs.length]; },
    restore() { __rngFn.fn = Math.random; },
  },
  /* PT1.3: passive-framework probe — the regression suite registers a
     synthetic passive to prove the registry's contract (condition gate,
     internal cooldown, owner gate) without shipping a test-only entry.
     Gameplay never reads RT; PASSIVES lives in [SEC-09.2]. */
  passives: {
    register(def) { PASSIVES[def.id] = def; return def.id; },
    unregister(id) { delete PASSIVES[id]; return true; },
    list() { return Object.keys(PASSIVES); },
  },
  reset() { this.dice.clear(); this.time.restore(); this.rng.restore(); },
};
window.RT = RT;   // harness hook — no gameplay code touches this

/* ── number formatting ──────────────────────────────────────────────── */
function fmt(n) {
  n = Math.floor(n);
  if (Math.abs(n) < 1000) return String(n);
  const U = ['K','M','B','T','Qa','Qi','Sx','Sp'];
  let u = -1;
  while (Math.abs(n) >= 1000 && u < U.length - 1) { n /= 1000; u++; }
  return (Math.abs(n) >= 100 ? Math.floor(n) : Math.round(n * 10) / 10) + U[u];
}
function fmtSigned(n){ return (n >= 0 ? '+' : '') + fmt(n); }
function pct(x){ return Math.round(x * 100) + '%'; }

/* ── rng / pick ─────────────────────────────────────────────────────── */
/* PT1 test hooks: __rngFn/__nowFn are swappable indirections so tests can
   force dice sequences and advance time (cooldowns, buffs, offline gold).
   Default behavior is unchanged: Math.random and real Date.now. The d20
   queue (RT.dice) lets a test script exact rolls — crits, fumbles, DM events. */
const __rngFn = { fn: Math.random };
const __nowFn = { fn: () => Date.now() };
const __d20Queue = [];                    // forced rolls, consumed by d20()
const rnd = () => __rngFn.fn();
const R = (a, b) => a + rnd() * (b - a);
const RI = (a, b) => Math.floor(a + rnd() * (b - a + 1));
const d20 = () => __d20Queue.length ? __d20Queue.shift() : RI(1, 20);
const pick = arr => arr[RI(0, arr.length - 1)];
function weighted(items) { // [{w, ...}]
  let tot = 0; for (const it of items) tot += it.w;
  let r = rnd() * tot;
  for (const it of items) { r -= it.w; if (r <= 0) return it; }
  return items[items.length - 1];
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const now = () => __nowFn.fn();

/* ── combat math (D&D style) ────────────────────────────────────────── */
const statMod = score => Math.floor((score - 10) / 2);

