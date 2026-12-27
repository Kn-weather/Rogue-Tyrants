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
function logLine(html, cls) {
  const box = document.getElementById('log-lines');
  if (!box) return;
  const d = document.createElement('div');
  d.className = 'log-line ' + (cls || 'text-stone-300');
  d.innerHTML = html;
  box.appendChild(d);
  while (box.children.length > 12) box.firstChild.remove();   /* PT3.1: the log tray is tall now — keep a longer fading history */
  [...box.children].forEach((c, i) => c.style.opacity = 0.45 + 0.55 * (i / Math.max(1, box.children.length - 1)));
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


