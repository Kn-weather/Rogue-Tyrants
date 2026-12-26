// [SEC-15] RUN SERVICES · JS · market sim, combat log, coach
/* ── market sim (ticks in town AND during runs) ─────────────────── */
function ensureMarket() {
  if (!Meta.market || !Meta.market.fighters) {
    const t = now();
    Meta.market = {
      fighters: FIGHTERS.map((f, i) => ({
        ...f, price: [140, 95, 110, 160, 85, 220][i], base: [140, 95, 110, 160, 85, 220][i],
        hist: [[140, 95, 110, 160, 85, 220][i]], wins: 0, losses: 0, streak: 0, owned: 0,
      })),
      nextBoutAt: t + MARKET_BOUT * 1000, tick: 0, log: ['Market opens. The pit bell rings.'],
    };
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
    const drift = (f.base - f.price) * 0.03;
    const noise = f.price * (rnd() - 0.5) * 2 * f.vol;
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
        const purse = Math.round(f.owned * f.price * 0.05);
        if (purse > 0) { Meta.wallet += purse; purseNote = ` · purse +${fmt(purse)} ${gi('coin')}`;
          Meta.stats.totalGold += purse; UI.townHeader(); }
      }
    }
    m.log.unshift(`<b>${winner.name}</b> beats ${loser.name}${purseNote}`);
    m.log = m.log.slice(0, 6);
    if (UI._lastTownTab === 'market') UI.renderTab('market');
    else if (Run && purseNote) logLine(`${gi('chart')} Market wire: <b>${winner.name}</b> beats ${loser.name}${purseNote}`, 'text-stone-400');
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


