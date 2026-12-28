// [SEC-15] RUN SERVICES · JS · market sim, combat log, coach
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


