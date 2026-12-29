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

/* ── PT1.6: the D&D attribute system ──────────────────────────────────
   Four true attributes — STR / DEX / CON / CHA — every one living 10-20.
   The PERSISTENT build lives in Meta.attrs ([SEC-11]); every delve seeds
   its run stats from it ([SEC-09.2]) and in-run boons (multiclass, titan)
   stack on top, exactly as before. The Dungeon Master meets the hero at
   the phase-9.5 boundary of every floor ([SEC-09.4] dmGate) and opens
   this sheet first whenever points are waiting ([SEC-06.4] attrsModal).
   Points: {{balance.attributes.initial_points}} at character creation, +1
   each time the hero FIRST reaches an even level (the high-water ladder
   below), and never more than {{balance.attributes.lifetime_cap}} granted
   in a lifetime — all four cannot be maxed (that needs 40). */
const ATTR_KEYS = ['STR', 'DEX', 'CON', 'CHA'];
function attrDefaults() {
  return { STR:10, DEX:10, CON:10, CHA:10, granted:0, nextMilestone:2, built:false };
}
/* the defensive clamp — every load path funnels through this, so an edited
   or foreign save can never smuggle a score past 20, a grant past the
   lifetime cap, or more spent than granted (excess points are walked off
   the scores in ATTR_KEYS order, never below 10) */
function clampAttrs(a) {
  const d = attrDefaults();
  for (const k of ATTR_KEYS) a[k] = clamp(Math.round(Number(a[k] != null ? a[k] : d[k])), 10, {{balance.attributes.max_score}});
  a.granted = clamp(Math.round(Number(a.granted) || 0), 0, {{balance.attributes.lifetime_cap}});
  let nm = Math.round(Number(a.nextMilestone) || 2);
  if (nm < 2 || nm % 2) nm = 2;
  a.nextMilestone = nm;
  a.built = !!a.built;
  let spent = ATTR_KEYS.reduce((s, k) => s + (a[k] - 10), 0);
  for (const k of ATTR_KEYS) {
    if (spent <= a.granted) break;
    const take = Math.min(spent - a.granted, a[k] - 10);
    a[k] -= take; spent -= take;
  }
  return a;
}
const attrSpent  = a => ATTR_KEYS.reduce((s, k) => s + (a[k] - 10), 0);
const attrPool   = () => Math.max(0, Meta.attrs.granted - attrSpent(Meta.attrs));
/* one level formula, one place — heroLevel() ([SEC-09.2]) delegates here */
function scoresLevel(st) {
  return 1 + Math.max(0, Math.floor((st.STR + st.DEX + st.CON + st.CHA - 40) / 4));
}
/* the high-water ladder: +1 point each time the hero FIRST reaches an even
   level (live level — the persistent build plus whatever boons are riding
   this run). Each even level pays exactly once, ever; the lifetime cap is
   the hard backstop. Returns the number granted this call. */
function checkAttrMilestones(liveLevel) {
  const a = Meta.attrs; let paid = 0, last = 0;
  while (liveLevel >= a.nextMilestone && a.granted < {{balance.attributes.lifetime_cap}}) {
    last = a.nextMilestone;
    a.granted += 1; a.nextMilestone += {{balance.attributes.milestone_levels}}; paid += 1;
  }
  if (paid > 0) {
    const msg = `${gi('sparkle')} <b>The {{characters.hero.name}} reaches Level ${last}</b> — ${paid} attribute point${paid > 1 ? 's' : ''} waiting at the Dungeon Master's next meeting.`;
    if (Run && !Run.endedBy) logLine(msg, 'text-amber-300');
    UI.toast(`${gi('sparkle')} Level ${last} — +${paid} attribute point${paid > 1 ? 's' : ''} at the next Dungeon Master meeting`, 'pris');
    saveGame(true);
  }
  return paid;
}

/* ── PT1.9: the inventory guards — satchel & trophies ─────────────────
   Two clamps and a key helper, the clampAttrs pattern applied to the new
   state: every load/resume/import path funnels through clampInv (a tampered
   snapshot can never smuggle counts past the carry cap or below zero) and
   clampTrophies (only the twelve real boss keys survive; foreign keys are
   dropped, never smuggled into the shelf). */
function clampInv(inv) {
  const o = inv || {};
  const cap = {{balance.inventory.stack_max}};
  const num = v => clamp(Math.round(Number(v) || 0), 0, cap);
  return { hp: num(o.hp), mp: num(o.mp) };
}
/* the twelve permanent trophy keys — {major|zone}_{biomeIndex}; the shelf
   in Records ([SEC-05.6]) renders exactly these, in this order */
function trophyKeyOf(kind, bi) { return `${kind}_${bi}`; }
const TROPHY_KINDS = ['major', 'zone'];
function clampTrophies(t) {
  const out = {}, src = t || {};
  for (const kind of TROPHY_KINDS) {
    for (let bi = 0; bi < (typeof BIOME_BOSSES !== 'undefined' ? BIOME_BOSSES.length : 6); bi++) {
      const k = trophyKeyOf(kind, bi);
      const v = Math.round(Number(src[k]) || 0);
      if (v > 0) out[k] = v;   /* a claim timestamp > 0 — anything else is noise */
    }
  }
  return out;
}

