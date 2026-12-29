// [SEC-15] RUN SERVICES · JS · market sim, combat log, coach, achievements
/* ── market sim (ticks in town AND during runs) ─────────────────── */
function mkMarketState(id) {   // R4 (F2): runtime state only — defs resolve through FDEF
  return { id, price: MARKET_BASE[id], hist: [MARKET_BASE[id]], wins: 0, losses: 0, streak: 0, owned: 0 };
}
function ensureMarket() {
  const t = now();
  if (!Meta.market || !Meta.market.fighters) {
    Meta.market = {
      fighters: FIGHTERS.map(f => mkMarketState(f.id)),
      nextBoutAt: t + MARKET_BOUT * 1000, tick: 0, log: ['Market opens. The pit bell rings.'],
    };
  } else {
    /* R4 (F2): old saves carry the whole roster baked in — re-sync names,
       volatility and base prices from the definitions; keep the runtime
       state (price, history, wins, losses, streak, owned) keyed by id. */
    const saved = {};
    for (const f of Meta.market.fighters) saved[f.id] = f;
    Meta.market.fighters = FIGHTERS.map(f => {
      const s = saved[f.id];
      if (!s) return mkMarketState(f.id);
      return { id: f.id,
               price: (typeof s.price === 'number' && s.price > 0) ? s.price : MARKET_BASE[f.id],
               hist: (Array.isArray(s.hist) && s.hist.length) ? s.hist : [MARKET_BASE[f.id]],
               wins: s.wins || 0, losses: s.losses || 0, streak: s.streak || 0, owned: s.owned || 0 };
    });
  }
  return Meta.market;
}
let marketAcc = 0;
function marketTick(dt) {
  const m = ensureMarket();
  marketAcc += dt;
  if (marketAcc < MARKET_TICK) return;
  marketAcc = 0;
  for (const f of m.fighters) {
    const drift = (FDEF[f.id].base - f.price) * {{balance.market.drift}};
    const noise = f.price * (rnd() - 0.5) * 2 * FDEF[f.id].vol;
    f.price = Math.max(4, Math.round(f.price + noise + drift));
    f.hist.push(f.price); if (f.hist.length > 40) f.hist.shift();
  }
  if (now() >= m.nextBoutAt) {
    m.nextBoutAt = now() + MARKET_BOUT * 1000;
    const a = RI(0, m.fighters.length - 1);
    let b = RI(0, m.fighters.length - 1); while (b === a) b = RI(0, m.fighters.length - 1);
    const fa = m.fighters[a], fb = m.fighters[b];
    const rollA = d20() + fa.streak, rollB = d20() + fb.streak;
    const winner = rollA === rollB ? (rnd() < 0.5 ? fa : fb) : (rollA > rollB ? fa : fb);
    const loser = winner === fa ? fb : fa;
    winner.wins++; winner.streak++; loser.losses++; loser.streak = 0;
    winner.price = Math.round(winner.price * (1 + R(0.04, 0.09)));
    loser.price = Math.max(4, Math.round(loser.price * (1 - R(0.03, 0.06))));
    let purseNote = '';
    for (const f of [winner]) {
      if (f.owned > 0) {
        const purse = Math.round(f.owned * f.price * {{balance.market.purse_rate}});
        if (purse > 0) { Meta.wallet += purse; purseNote = ` · purse +${fmt(purse)} ${gi('coin')}`;
          Meta.stats.totalGold += purse; UI.townHeader(); }
      }
    }
    m.log.unshift(`<b>${FDEF[winner.id].name}</b> beats ${FDEF[loser.id].name}${purseNote}`);
    m.log = m.log.slice(0, 6);
    if (UI._lastTownTab === 'market') UI.renderTab('market');
    else if (Run && purseNote) logLine(`${gi('chart')} Market wire: <b>${FDEF[winner.id].name}</b> beats ${FDEF[loser.id].name}${purseNote}`, 'text-stone-400');
  }
}

/* ── combat log ─────────────────────────────────────────────────── */
/* PT1.5: the log speaks in canonical entries. Every buff and boon event
   flows through logBuffApplied / logBuffExpired / logBoon, so name,
   effect, duration and source read identically no matter which surface
   granted the effect. logLine itself gained three things: a run-clock
   timestamp (readable ordering — m:ss since the delve began), a
   consecutive-duplicate merge (the same entry twice in a row becomes one
   line with a ×N badge — no spam), and a data-tip hook so every entry
   answers a tap with its full description (the shared tooltip engine
   lives in [SEC-03.5]; the native title attribute never fires on touch).
   The hook attribute is data-LOGTIP — data-tip already belongs to the
   menu bar's hover hints and must not be hijacked. */
function logStamp() {
  if (!Run || !Run.startedAt) return '';
  const s = Math.max(0, Math.round((now() - Run.startedAt) / 1000));
  return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
}
function logLine(html, cls, tip) {
  const box = document.getElementById('log-lines');
  if (!box) return;
  const stamp = logStamp();
  const key = (cls || '') + '|' + html.replace(/<[^>]*>/g, '');
  const last = box.lastElementChild;
  if (last && last.dataset.k === key) {   /* PT1.5: consecutive duplicate — merge, count, refresh the stamp */
    const n = (parseInt(last.dataset.n, 10) || 1) + 1;
    last.dataset.n = String(n);
    const x = last.querySelector('.log-x');
    if (x) { x.textContent = '×' + n; x.style.display = 'inline'; }
    const ts = last.querySelector('.log-ts');
    if (ts && stamp) ts.textContent = stamp;
    return;
  }
  const d = document.createElement('div');
  d.className = 'log-line ' + (cls || 'text-stone-300');
  if (tip) d.dataset.logtip = tip;
  d.dataset.k = key; d.dataset.n = '1';
  d.innerHTML = (stamp ? `<span class="log-ts">${stamp}</span>` : '') + html + '<span class="log-x"></span>';
  box.appendChild(d);
  while (box.children.length > 12) box.firstChild.remove();   /* PT3.1: the log tray is tall now — keep a longer fading history */
  [...box.children].forEach((c, i) => c.style.opacity = 0.45 + 0.55 * (i / Math.max(1, box.children.length - 1)));
}
/* PT1.5: the canonical applied entry — name, effect, duration, source
   (the plan's required fields, one helper for every granting surface). */
function logBuffApplied(b, source) {
  if (!b) return;
  const dur = b.dur != null ? b.dur : (b.until ? Math.max(0, Math.round((b.until - now()) / 1000)) : null);
  const bad = typeof CURSES !== 'undefined' && !!CURSES[b.id];
  const src = source ? ` · ${source}` : '';
  logLine(`${b.icon || gi('sparkle')} <b>${b.name}</b> — ${b.desc}${dur ? ` (${dur}s)` : ''}${src}.`,
          bad ? 'text-red-300' : 'text-emerald-300',
          `${b.name} — ${b.desc}${dur ? ` · lasts ${dur}s` : ''}${source ? ` · from ${source}` : ''}`);
}
/* PT1.5: the canonical expiry entry — the plan's "expiration notification". */
function logBuffExpired(b) {
  if (!b) return;
  logLine(`${b.icon || gi('sparkle')} <b>${b.name}</b> wears off (${b.desc}).`,
          'text-stone-400',
          `${b.name} — ${b.desc} · expired`);
}
/* PT1.5: the canonical boon entry — name, effect, stack count. */
function logBoon(a, n) {
  if (!a) return;
  const desc = String(a.desc).replace(/\.\s*$/, '');   /* boon descs end in a period — one period, not two */
  const stacks = (n || 1) > 1 ? ` · stacks ×${n}` : '';
  logLine(`${gi('sparkle')} <b>Boon taken: ${a.name}</b> — ${desc}${stacks}.`,
          'text-fuchsia-300',
          `${a.name} (${a.tier}) — ${desc}${(n || 1) > 1 ? ` · stacked ×${n}` : ''}`);
}

/* ═══ PT1.10: THE ACHIEVEMENT SYSTEM ═══
   The plan's eight launch achievements — permanent ids, name, description,
   unlock condition (the hooks below), unlock timestamp (Meta.achievements,
   the Meta.trophies construction), persistent save state and a combat-log
   notification. Everything lives together here in the services module (the
   LAST JS section before boot): ACHIEVEMENTS is the ordered table the
   Records shelf renders, awardAchv the exactly-once unlock engine the combat
   hooks call, retroAchvScan the boot/import pass that pays past deeds from
   banked evidence (trophies, best floor, delve history — never a guess), and
   clampAchievements the load-path guard in the clampTrophies family. */
const ACHIEVEMENTS = [
  { id:'first_tyrant',     icon:'swordclash', name:'The First Tyrant Falls',
    desc:'Fell your first Tyrant — any floor\u2019s phase-10 lord.' },
  { id:'first_biome',      icon:'flag',       name:'The Sunless Gate Cleared',
    desc:'Clear the first biome — slay its Zone Boss at Floor 20.' },
  { id:'major_slayer',     icon:'crown',      name:'Major Boss Felled',
    desc:'Slay any biome\u2019s Major Boss — the mid-zone milestone.' },
  { id:'zone_slayer',      icon:'dragon',     name:'Zone Boss Felled',
    desc:'Slay any biome\u2019s Zone Boss — the floor-20 finale.' },
  { id:'full_party',       icon:'shield',     name:'A Full Company',
    desc:'Field the complete raid — all five allies and a companion.' },
  { id:'hero_resurrected', icon:'heal',       name:'Death Denied',
    desc:'Have a living Cleric raise the fallen Hero at the next floor.' },
  { id:'floor_50',         icon:'down',       name:'Fifty Floors Down',
    desc:'Descend to Floor 50 of the Tyrants\u2019 depths.' },
  { id:'first_trophy',     icon:'trophy',     name:'Trophy Hunter',
    desc:'Claim your first boss trophy — the shelf lives in Records.' },
];
const ACH_BY_ID = {};
for (const _a of ACHIEVEMENTS) ACH_BY_ID[_a.id] = _a;
/* the load-path clamp — only the eight real ids survive, each with a
   positive unlock timestamp; foreign or edited keys never reach the shelf
   (the clampTrophies pattern, [SEC-14]) */
function clampAchievements(t) {
  const out = {}, src = t || {};
  for (const a of ACHIEVEMENTS) {
    const v = Math.round(Number(src[a.id]) || 0);
    if (v > 0) out[a.id] = v;   /* an unlock timestamp > 0 — anything else is noise */
  }
  return out;
}
/* the pure unlock — exactly once, ever: a re-event never re-awards, so a
   reload (or a second delve against the same boss) can never repeat it */
function unlockAchv(id) {
  const a = ACH_BY_ID[id]; if (!a) return false;
  if (!Meta.achievements) Meta.achievements = {};
  if (Meta.achievements[id]) return false;
  Meta.achievements[id] = now();
  return true;
}
/* the live unlock — log line + toast + fanfare + immediate bank, the
   awardTrophy construction (the timestamp rides the profile save) */
function awardAchv(id) {
  if (!unlockAchv(id)) return false;
  const a = ACH_BY_ID[id];
  logLine(`${gi(a.icon)} <b>Achievement unlocked: ${a.name}</b> — ${a.desc} <span class="text-stone-500">(Records → Achievements)</span>`, 'text-amber-200',
          `${a.name} — ${a.desc} · Unlocked ${new Date(Meta.achievements[id]).toISOString().slice(0, 10)}. One per achievement, forever.`);
  UI.toast(`${gi(a.icon)} Achievement — <b>${a.name}</b>`, 'pris');
  AudioSys.play('upgrade', 1.3);
  saveGame(true);
  return true;
}
/* the complete-raid check — every ally fielded (the five classes hired at
   the merchant) AND a companion answering (the necro slot): checked at
   every hire, every summon and every run start/resume */
function checkFullParty() {
  const r = Run; if (!r || r.endedBy) return false;
  return ALLY_KEYS.every(k => r.allies[k] && r.allies[k].lvl > 0) ? awardAchv('full_party') : false;
}
/* the retroactive evidence scan — run at boot, import and backup-restore.
   Banked evidence only, never a guess: trophies prove the boss deeds and
   the first trophy, bestFloor proves Floor 50, a delve-history floor ≥ 2
   proves the floor-1 Tyrant fell. full_party and hero_resurrected are live
   moments by design (no banked proof exists) — they unlock when next earned.
   One consolidated toast; because the unlocks persist, reloading never
   repeats it. */
function retroAchvScan() {
  if (typeof Meta === 'undefined' || !Meta) return 0;
  const tr = Meta.trophies || {};
  const tkeys = Object.keys(tr);
  const hist = Array.isArray(Meta.history) ? Meta.history : [];
  let n = 0;
  const bump = id => { if (unlockAchv(id)) n++; };
  if (tkeys.length) bump('first_trophy');
  if (tkeys.some(k => k.indexOf('major_') === 0)) bump('major_slayer');
  if (tkeys.some(k => k.indexOf('zone_') === 0)) bump('zone_slayer');
  if (tr[trophyKeyOf('zone', 0)]) bump('first_biome');
  if (tkeys.length || hist.some(h => h && (h.floor || 0) >= 2)) bump('first_tyrant');
  if (((Meta.stats && Meta.stats.bestFloor) || 0) >= 50) bump('floor_50');
  if (n > 0) {
    saveGame(true);
    UI.toast(`${gi('medal')} <b>${n} achievement${n > 1 ? 's' : ''} unlocked</b> — past deeds remembered. See Records.`, 'pris');
  }
  return n;
}

/* ── tutorial coach ─────────────────────────────────────────────── */
const COACH_STEPS = [
  { title:`${gi('swords')} Roll the d20`, text:'Click the monsters to attack. Every click rolls a d20 — higher rolls hit harder.' },
  { title:`${gi('d20')} Nat 20 & Nat 1`, text:'A natural 20 crits for ×5 damage. A natural 1 fumbles: brief stun, combo lost.' },
  { title:`${gi('pickhammer')} The Merchant`, text:'Gold coins fly to you as foes fall. Between floors, spend them on blades, allies, armor — and companions.' },
  { title:`${gi('sparkle')} Eldritch Boons`, text:'Each Tyrant you slay offers a boon draft. Pick 1 of 3 — they stack deep. New boons trim ability cooldowns.' },
  { title:`${gi('skull')} Death is a beginning`, text:'When you fall, Renown and part of your gold persist. The Guild Tavern grows stronger.' },
];
const Coach = {
  show(n) {
    if (!Meta.settings.tutorial || n >= COACH_STEPS.length) return;
    if ((Meta.settings.tutorialStep || 0) > n) return;
    Meta.settings.tutorialStep = n + 1;
    const s = COACH_STEPS[n];
    const root = document.getElementById('coach-root');
    root.innerHTML = `<div class="coach">
      <div class="font-display text-[13px] text-amber-200">${s.title} <span class="text-[9px] text-stone-500">· ${n + 1}/${COACH_STEPS.length}</span></div>
      <div class="text-[11.5px] text-stone-300 mt-1">${s.text}</div>
      <div class="text-right mt-2"><button class="btn btn-xs" id="coach-ok">Got it</button></div>
    </div>`;
    document.getElementById('coach-ok').onclick = () => { root.innerHTML = ''; };
    setTimeout(() => { root.innerHTML = ''; }, 9000);
  },
  advance(n) { if (Meta.settings.tutorial && (Meta.settings.tutorialStep || 0) <= n) this.show(n); },
};


