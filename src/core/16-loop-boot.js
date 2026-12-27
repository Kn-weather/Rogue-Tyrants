// [SEC-16] GAME LOOP, INPUT & BOOT · JS · run start, input, loop, boot
/* ═════════════════ MAIN · INPUT · BOOT ═════════════════ */

/* ── run start / resume ─────────────────────────────────────────── */
function startRun(snapshot) {
  UI.closeModal();
  UI.pauseRun(false);   /* PT2 fix: a delve entry must never inherit the
                            menu-peek pause — DESCEND inside a peek used to
                            start a second delve with frozen waves */
  document.getElementById('town').classList.remove('open', 'peek');
  document.getElementById('hud').style.display = '';
  document.getElementById('log-lines').innerHTML = '';
  newRun(snapshot ? { snapshot } : {});
  UI._snapshot = null;   /* PT3 fix: the parked snapshot is consumed here — left
                            alive, saveGame would resurrect the old delve from
                            UI._snapshot after this new run ends */
  if (!snapshot) {
    /* R4 (F1): resolve pending tavern buffs from the live definitions —
       the save carries ids only; old-format objects are matched on id */
    for (const b of Meta.nextRunBuffs) {
      const def = TOWN_BUFFS[typeof b === 'string' ? b : b.id] || (typeof b === 'object' && b ? b : null);
      if (def) Run.buffs.push({ ...def, until: now() + def.dur * 1000 });
    }
    Meta.nextRunBuffs = [];
    recalcRun();
    logLine(`${gi('swords')} <b>You descend into Floor 1.</b> Click the foes — roll the d20!`, 'text-sky-300');
  } else {
    logLine(`${gi('swords')} <b>The delve resumes at Floor ${Run.floor}.</b>`, 'text-sky-300');
  }
  AudioSys.music('music_ingame');
  UI.hud(); Coach.show(0);
  syncMenuBar(); layoutMenuBar();   /* PT3.1 fix: lay the bar out AFTER the run state
     is live — the old early call ran before Run/hud existed, so the menu bar
     stayed hidden for the entire run until a window resize fired the layout. */
  saveGame(true);
}

/* ── canvas input ───────────────────────────────────────────────── */
function canvasPoint(ev) {
  const rect = cv.getBoundingClientRect();
  const px = (ev.clientX - rect.left) / rect.width * {{layout.stage.w}};
  const py = (ev.clientY - rect.top) / rect.height * {{layout.stage.h}};
  return { x: px, y: py };
}
function targetAt(x, y) {   // golden d20 > chest > front-most foe under the cursor
  const r = Run;
  if (r.gd20 && Math.hypot(r.gd20.x - x, r.gd20.y - y) < 24) return { gd: true };
  if (r.chest && !r.chest.dead && Math.abs(x - r.chest.x) < 32 && y > r.chest.y - 60) return { chest: true };
  let best = null;
  for (const e of r.enemies) {
    if (e.dead) continue;
    const w = (e.scale || 1) * 36;
    if (Math.abs(x - e.x) < w && y > e.y - 86 * (e.scale || 1) && y < e.y + 4) {
      if (!best || e.x < best.x) best = e;
    }
  }
  if (best) return { foe: best };
  return null;
}
function handleTap(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  const t = targetAt(x, y);
  if (t && t.gd) { clickGD20(); return; }
  if (t && t.chest) { hitChest(); return; }
  const front = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
  if (t && t.foe) heroAttack(t.foe);
  else if (front) heroAttack(front);   // fallback: strike the front-most foe
}
/* PT5: charged attack — press & hold to charge, release to unleash.
   Quick taps (<240ms) stay plain attacks; charging widens the crit range and
   multiplies damage up to +200%. Works with mouse AND touch (press & hold). */
let _press = null;
const CHARGE_ARM_MS = {{balance.charge_attack.arm_ms}};   /* PT2 fix: hold this long before the wind-up pose
                                begins — the same quick-tap threshold pressEnd
                                uses, so quick clicks never flash the charge */
function pressStart(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  if (Run.hero.dead) return;
  const t = targetAt(x, y);
  if (t && (t.gd || t.chest)) { handleTap(x, y); return; }   // interactives fire instantly
  /* PT3: the charged attack starts on a 90s base cooldown (like every class
     ability), trimmed by the wielder's level, Battle Cadence / Quickened
     Sigils and ticking 2× under Battle Fervor. Taps still swing normally. */
  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }
  _press = { t0: now(), x, y, foe: (t && t.foe) || null, armed: false };
  Run.hero.charge = 0;   /* PT2: no pose until the hold arms below */
}
function pressEnd() {
  if (!Run || !_press) return;
  const held = now() - _press.t0, ch = Run.hero.charge;
  const foe = _press.foe && !_press.foe.dead ? _press.foe : null;
  _press = null;
  Run.hero.charging = false;   /* PT2: a release before the 240ms arm leaves
                                   charge at 0 — the quick-tap branch below
                                   attacks, exactly as before */
  if (Run.hero.dead || Run.endedBy || UI.modalOpen) { Run.hero.charge = 0; return; }
  if (held < {{balance.charge_attack.arm_ms}} || ch < {{balance.charge_attack.min_charge}}) {          // a quick tap = a plain attack
    const front = foe || Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
    if (front) heroAttack(front);
    Run.hero.charge = 0;
    return;
  }
  chargedAttack(foe || Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0], ch);
  Run.hero.charge = 0;
}
function chargedAttack(target, ch) {
  const r = Run;
  if (!target || target.dead || r.hero.dead) return;
  r.hero.chargeCd = heroChargeCd(); r.hero.anim = 'attack'; r.hero.animT = 8 / 26;   /* PT3: 90s economy + PT2 swipe from the raised pose */
  r.clickThrottle = 0.3;
  const roll = d20();
  const critBoost = Math.round(ch * {{balance.charge_attack.crit_range_bonus}});                     /* PT2 balance: full charge widens the crit range by 5 */
  const isCrit = roll >= r.calc.critT - critBoost;
  const dmg = Math.max(1, Math.round(
    r.calc.clickBase * r.calc.dmgMult * (0.9 + (roll - 1) * 0.033) * (1 + {{balance.charge_attack.dmg_bonus_max}} * Math.pow(ch, {{balance.charge_attack.dmg_exponent}})) * (isCrit ? r.calc.critDmgMult : 1)   /* PT2 balance: eased curve — partial charges pay more */
  ));
  dealDamage(target, dmg, isCrit, roll);
  r.hero.dpsWin += dmg;
  if (isCrit) { r.crits++; r.shake = 7; }
  else r.shake = Math.max(r.shake, 3);
  spark(target.x, target.y - 40, '{{theme.colors.gold_glow}}', isCrit ? 14 : 8);
  addFloat(WORLD.heroX, WORLD.groundY - 100, `${Math.round(ch * 100)}%`, '{{theme.colors.coin}}', false, 0.9, 11, 'lightning');
  logLine(`${gi('lightning')} <b>Charged strike${isCrit ? ' — CRITICAL!' : '!'}</b> (charge ${Math.round(ch * 100)}%)`, 'text-amber-300');
  AudioSys.play(isCrit ? 'gold' : 'swing', isCrit ? 1.1 : R(0.94, 1.08));
  r.combo++; r.comboT = r.calc.comboWindow; r.bestCombo = Math.max(r.bestCombo, r.combo);
  UI.hud();
}
cv.addEventListener('mousedown', ev => { const p = canvasPoint(ev); pressStart(p.x, p.y); });
window.addEventListener('mouseup', () => pressEnd());
cv.addEventListener('touchstart', ev => {
  ev.preventDefault();
  const t = ev.touches[0]; const p = canvasPoint(t); pressStart(p.x, p.y);
}, { passive: false });
window.addEventListener('touchend', () => pressEnd());
window.addEventListener('touchcancel', () => { if (Run) { Run.hero.charging = false; Run.hero.charge = 0; } _press = null; });
/* taps in the portrait letterbox bands still swing at the front-most foe */
const frameEl = document.getElementById('frame');
frameEl.addEventListener('pointerdown', ev => {
  if (ev.target !== frameEl || !Run || Run.endedBy || UI.modalOpen) return;
  const front = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
  if (front) heroAttack(front);
});
window.addEventListener('keydown', ev => {
  if (ev.code === 'Space' && Run && !UI.modalOpen) {
    ev.preventDefault();
    const front = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
    if (front) heroAttack(front);
  }
});

/* ── HUD buttons ────────────────────────────────────────────────── */
/* PT3: the sidebar retreat button is gone — the menu bar's Delve/Retreat
   slot owns retreat now (menuRetreat, arm-then-confirm like before). */
/* PT3: mute + quick settings moved to the menu bar (menuMute / buildMenuBar) */

/* ── town rail & body delegation ────────────────────────────────── */
document.querySelector('.tn-rail').addEventListener('click', e => {
  const t = e.target.closest('.tn-tab');
  if (t) { AudioSys.play('upgrade', 1.3); UI.renderTab(t.dataset.tab); }
});
document.getElementById('tn-body').addEventListener('click', e => {
  const q = sel => e.target.closest(sel);
  let el;
  if (q('#btn-descend')) {
    /* PT1.1 fix: DESCEND must never replace a live raid. Reached through a
       town peek's Delve tab it used to call startRun(null) — silently
       destroying the running delve, floor/gold/kills unbanked. A live raid
       always resumes (peek or no peek); only a run-less town starts a delve. */
    if (Run && !Run.endedBy) return menuPeekClose();
    return startRun(UI._snapshot || null);
  }
  if (q('#btn-howto')) return UI.howto();
  if ((el = q('#abandon-run'))) {
    UI._snapshot = null; Run = null; saveGame(true);
    UI.toast('Delve abandoned. The depths forget you.', 'info');
    UI.renderTab('descend'); return;
  }
  if ((el = q('[data-perk]'))) {
    const id = el.dataset.perk, p = PERKS.find(x => x.id === id);
    const rank = Meta.perks[id] || 0;
    if (rank >= p.ranks) return;
    const cost = Math.round(p.cost * Math.pow(1.6, rank));
    if (Meta.renown < cost) { UI.toast('Not enough Renown. Delve deeper, hero.', 'danger'); return; }
    Meta.renown -= cost; Meta.perks[id] = rank + 1;
    AudioSys.play('upgrade');
    UI.toast(`${p.icon} <b>${p.name}</b> — rank ${rank + 1}${p.ranks > 1 ? '/' + p.ranks : ''}!`, 'success');
    UI.townHeader(); UI.renderTab('forge'); saveGame(false); return;
  }
  if ((el = q('[data-vent]'))) {
    const id = el.dataset.vent, v = VENTURES.find(x => x.id === id);
    const lvl = Meta.ventures[id] || 0;
    const cost = ventureCost(v, lvl);
    if (Meta.wallet < cost) { UI.toast('The coffers are too light for that venture.', 'danger'); return; }
    Meta.wallet -= cost; Meta.ventures[id] = lvl + 1;
    AudioSys.play('gold');
    UI.toast(`${v.icon} <b>${v.name}</b> opens${lvl ? ' → Lv' + (lvl + 1) : ''}! +${v.rate} gold/s`, 'success');
    UI.townHeader(); UI.renderTab('ventures'); saveGame(false); return;
  }
});

/* ── main loop ──────────────────────────────────────────────────── */
let lastT = performance.now(), saveAcc = 0, hudAcc = 0, mktUiAcc = 0;
function frame(t) {
  requestAnimationFrame(frame);
  const dt = clamp((t - lastT) / 1000, 0, 0.1);
  lastT = t;
  if (Run) updateRun(dt);
  marketTick(dt);
  render(dt);
  if (AudioSys.ready && !AudioSys.current) AudioSys.music(Run ? 'music_ingame' : 'music_menu');
  hudAcc += dt;
  if (hudAcc > 0.1) {
    hudAcc = 0;
    if (Run) { UI.tickHud(); UI.raidTick(); }   // PT4: per-frame raid bars
    if (document.getElementById('town').classList.contains('open') && UI._lastTownTab === 'market') {
      const el = document.getElementById('mkt-bout-t');
      if (el) el.textContent = Math.max(0, Math.ceil((ensureMarket().nextBoutAt - now()) / 1000)) + 's';
    }
  }
  saveAcc += dt;
  if (saveAcc > 10) {
    saveAcc = 0;
    Meta.lastSeen = now();
    saveGame(true);
  }
}

/* ── boot ───────────────────────────────────────────────────────── */
let _loopOn = false;   /* PT1.1: the frame loop starts exactly once, ever — a
                          second boot() (test re-init, any future re-boot path)
                          must never stack a duplicate animation loop: a second
                          chain doubles the render+update work every frame while
                          the shared lastT keeps the game speed looking normal */
function boot() {
  const snapshot = loadGame();
  UI._snapshot = snapshot;
  // legacy import attempt (works when both games share an origin)
  const legacy = legacyImport();
  // offline earnings
  let wb = null, awayH = 0;
  if (Meta.lastSeen) {
    const el = (now() - Meta.lastSeen) / 1000;
    if (el > 300 && goldPerSec() > 0) {
      const capped = Math.min(el, offlineCapH() * 3600);
      wb = Math.floor(goldPerSec() * capped * offlineEff());
      awayH = Math.min(el / 3600, offlineCapH());
    }
  }
  // icons
  const gi = ASSETS.sprites.gold_icon;
  document.getElementById('gold-icon-img').src = gi;
  document.getElementById('gold-icon-img2').src = gi;
  cv.style.cursor = 'crosshair';
  loadSprites(() => { /* sprites hot */ });
  initRaidDrag();   // PT2: hold-and-drag party reordering
  // first gesture unlocks audio
  const unlock = () => { AudioSys.init(); window.removeEventListener('pointerdown', unlock); };
  window.addEventListener('pointerdown', unlock);
  buildMenuBar(); syncMenuBar(); layoutMenuBar();   /* PT3: the always-visible menu bar */
  UI.town();
  if (wb && wb > 0) setTimeout(() => UI.welcomeBack(wb, awayH), 400);
  else if (legacy) UI.toast(`${gi('castle')} Legacy hero detected — <b>+${fmt(legacy.renown)} Renown</b> and ${fmt(legacy.gold)} gold carried over!`, 'success');
  if (!_loopOn) { _loopOn = true; requestAnimationFrame(frame); }   /* PT1.1: once, ever */
}
window.addEventListener('beforeunload', () => { Meta.lastSeen = now(); saveGame(true); });
boot();

