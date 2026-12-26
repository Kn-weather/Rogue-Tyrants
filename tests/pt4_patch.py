#!/usr/bin/env python3
"""
pt4_patch.py — deterministic builder for v26.12.23-PT4.

Chain: clean PT3 build (index.html) -> this script -> PT4 index.html.

PT4 merges the raid-party design into the PT3 build:

  1. RAID PARTY — 7 formation slots (slot 1 = front line / tank position).
     Every fielded member gets: position arrows (move toward/away from the tank
     slot), a mana bar + numbers, an HP bar + numbers, level, and a live
     DPS (or HPS for the Cleric) readout. The top-left HUD bar is now the
     whole party's combined HP. Foes engage the front-most LIVING member,
     fight them down, then step over fallen/empty slots. Fallen members
     revive at half health on the next floor.
  2. AUGMENT STACKING — boons may be re-drafted; effects compound
     (multiplicative for damage/gold/speed boons, additive for the rest)
     and the pill row collapses stacks into one chip with a xN count.
  3. ZONE BOSS — every 20th floor's Tyrant is the Zone Boss (x1.75 HP,
     +damage, bigger frame, its own banner). Slaying it fires the
     "ZONE CLEARED" fanfare before the delve moves into the new depth.
  4. DECORATION FIX — torches/candles are fixtures of the original Sunless
     Gate art only; later biomes no longer render the old zone's candles.

Every edit below is asserted to match exactly once. Run:
    python3 pt4_patch.py [src_index.html] [dst_index.html]
"""
import sys, pathlib

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index.html'

data = pathlib.Path(SRC).read_text(encoding='utf-8')
orig_len = len(data)
EDITS = 0


def rep(old, new, what):
    global data, EDITS
    n = data.count(old)
    assert n == 1, '[%s] expected exactly 1 match, found %d' % (what, n)
    data = data.replace(old, new)
    EDITS += 1


def region(start, end, new, what):
    """Replace data[start .. end) — start marker inclusive, end marker exclusive."""
    global data, EDITS
    assert data.count(start) == 1, '[%s] start marker not unique' % what
    i = data.index(start)
    j = data.index(end, i)
    data = data[:i] + new + data[j:]
    EDITS += 1


# ─────────────────────────── version strings ───────────────────────────
rep('<!-- v26.12.23-PT3 ·', '<!-- v26.12.23-PT4 ·', 'html comment version')
rep('   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.23-PT3',
    '   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.23-PT4', 'source banner')
rep("  version: 'v26.12.23-PT3',", "  version: 'v26.12.23-PT4',", 'GAME.version')

# ─────────────────────────── CSS: raid rail cards ───────────────────────────
rep('  .ally-cd{height:4px;background:#1c1409;border-radius:2px;overflow:hidden;margin-top:3px;}',
    '''  .ally-cd{height:4px;background:#1c1409;border-radius:2px;overflow:hidden;margin-top:3px;}
  /* PT4 — raid rail cards (compact: 7 cards must fit beside the battlefield) */
  .raid-card{width:152px;padding:3px 6px 4px;border-radius:.5rem;background:linear-gradient(180deg,#1e1710c9,#130e08c9);
    border:1px solid #c9a13b26;font-size:9.5px;line-height:1.15;}
  .raid-card.locked{opacity:.38;filter:grayscale(.9);}
  .raid-card.dead{border-color:#7f1d1d66;}
  .raid-head{display:flex;align-items:center;gap:3px;}
  .raid-mv{width:14px;height:14px;line-height:12px;text-align:center;border-radius:4px;cursor:pointer;user-select:none;
    pointer-events:auto;background:#2b2114;border:1px solid #c9a13b44;color:#f0d68a;font-size:9px;}
  .raid-mv:hover{background:#3a2f1c;filter:brightness(1.25);}
  .raid-mv.off{opacity:.22;cursor:default;}
  .raid-hp{height:6px;border-radius:2px;background:#160d08;border:1px solid #8a722055;overflow:hidden;margin-top:2px;}
  .raid-hp>div{height:100%;background:linear-gradient(180deg,#f8a197,#a02521);transform-origin:left;}
  .raid-mp{height:4px;border-radius:2px;background:#0d1420;border:1px solid #38bdf844;overflow:hidden;margin-top:1px;}
  .raid-mp>div{height:100%;background:linear-gradient(90deg,#2563eb,#7dd3fc);transform-origin:left;}
  .raid-nums{font-family:'JetBrains Mono',monospace;font-size:8.5px;display:flex;justify-content:space-between;color:#d6cfae;}
  .raid-stat{font-family:'JetBrains Mono',monospace;font-size:8.5px;color:#a3e635;display:block;}
  .raid-stat.heal{color:#7ef0c0;}
  .raid-slot{font-family:'JetBrains Mono',monospace;font-size:8px;color:#c9a13b;}
  .raid-dead-tag{color:#f87171;font-weight:700;font-size:9px;margin-top:2px;}
  .aug-chip .aug-x{font-family:'JetBrains Mono',monospace;color:#f0d68a;font-weight:700;}
  @media (max-height:560px){   /* short landscape windows: compress the rail */
    .raid-card{padding:2px 5px 3px;font-size:8.5px;}
    .raid-mv{width:11px;height:11px;line-height:10px;font-size:8px;}
    .raid-hp{height:5px;margin-top:1px;} .raid-mp{height:3px;}
    .raid-nums,.raid-stat{font-size:7.5px;}
  }''',
    'raid card css')

# raid rail: click-through (only the arrows catch pointers, the battlefield stays clickable)
rep('<div style="position:absolute;right:1.6%;bottom:2.4%;" class="flex flex-col gap-1.5" id="ally-rail"></div>',
    '<div style="position:absolute;right:1.6%;bottom:2.4%;pointer-events:none;" class="flex flex-col gap-1" id="ally-rail"></div>',
    'rail click-through')

# retreat/sound panel stacks above the log box (left column) — the taller
# 7-card raid rail now owns the whole right column at any window size
rep('<div class="hud-bar" style="position:absolute;right:1.6%;top:24%;padding:5px;display:flex;flex-direction:column;gap:4px;align-items:stretch;">',
    '<div class="hud-bar" style="position:absolute;left:1.6%;bottom:calc(2.2% + 92px);padding:5px;display:flex;flex-direction:column;gap:4px;align-items:stretch;">',
    'retreat panel reposition')

# zone-cleared banner
rep('''  .banner-biome .bb-sub{font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:#c9a13b;
    margin-top:4px;text-shadow:0 1px 3px #000;white-space:nowrap;}''',
    '''  .banner-biome .bb-sub{font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:#c9a13b;
    margin-top:4px;text-shadow:0 1px 3px #000;white-space:nowrap;}
  .banner-zone{position:absolute;top:21%;left:50%;transform:translateX(-50%);z-index:17;text-align:center;pointer-events:none;
    font-family:'Cinzel',serif;font-weight:900;letter-spacing:.26em;color:#f0d68a;font-size:26px;
    text-shadow:0 0 30px #d4a942, 0 2px 6px #000;animation:zonein 3.4s ease-out forwards;white-space:nowrap;}
  .banner-zone .bz-sub{display:block;font-size:10px;letter-spacing:.3em;text-transform:uppercase;color:#c9a13b;margin-top:6px;
    font-family:'Inter',sans-serif;font-weight:600;text-shadow:0 1px 3px #000;}
  @keyframes zonein{0%{opacity:0;transform:translateX(-50%) scale(1.5);}14%{opacity:1;transform:translateX(-50%) scale(1);}
    78%{opacity:1;}100%{opacity:0;}}''',
    'zone banner css')

# portrait media query
rep('    .ally-card{width:104px;}', '    .ally-card{width:104px;}\n    .raid-card{width:128px;}', 'portrait raid width')

# ─────────────────────────── raid constants (after WORLD) ───────────────────────────
rep('const WORLD = { groundY: 216, enemyY: 202, bossY: 195, chestY: 188, heroX: 128, spawnX: 660 };',
    '''const WORLD = { groundY: 216, enemyY: 202, bossY: 195, chestY: 188, heroX: 128, spawnX: 660 };

/* ── RAID PARTY (PT4) ──────────────────────────────────────────────
   7 formation slots. Slot 1 is the front line — "the tank position".
   Foes engage the front-most living member, fight them down, then step
   over fallen / empty slots to the next member. Slot 7 is the backline.
   Default order: 1 pet · 2 knight · 3 hero · 4 archer · 5 mage · 6 engineer · 7 healer. */
const SLOT_X = { 7:16, 6:46, 5:78, 4:106, 3:132, 2:176, 1:228 };     // canvas x per slot (back → front)
const RAID_DEFAULT = { necro:1, king:2, hero:3, archer:4, mage:5, engineer:6, cleric:7 };
const RAID_MEMBERS = {
  hero:     { name:'Hero',      icon:'⚔️', anim:'player', yOff:8, role:'dps'  },
  necro:    { name:'Pet',       icon:'👻', anim:'pet',    yOff:0, role:'dps'  },
  king:     { name:'Knight',    icon:'🛡️', anim:'king',   yOff:0, role:'tank' },
  archer:   { name:'Sentinel',  icon:'❄️', anim:'archer', yOff:0, role:'dps'  },
  mage:     { name:'Seraph',    icon:'🪄', anim:'mage',   yOff:0, role:'dps'  },
  engineer: { name:'Grenadier', icon:'💣', anim:'engi',   yOff:0, role:'dps'  },
  cleric:   { name:'Cleric',    icon:'✨', anim:'bard',   yOff:0, role:'heal' },
};
const RAID_MANA = {   // regen per second / attack cost — tuned so cadence ≈ PT3
  hero:     { regen:22, cost:5  },
  necro:    { regen:11, cost:18 },
  king:     { regen:13, cost:30 },
  archer:   { regen:11, cost:15 },
  mage:     { regen:10, cost:22 },
  engineer: { regen:9,  cost:30 },
  cleric:   { regen:8,  cost:40 },
};
function raidActive(k) { return k === 'hero' ? true : (Run && Run.allies[k] ? Run.allies[k].lvl > 0 : false); }
function raidM(k) { return k === 'hero' ? Run.hero : Run.allies[k]; }
function raidMemberAtSlot(s) { for (const k in Run.raid.slots) if (Run.raid.slots[k] === s) return k; return null; }
function raidAlive(k) { return raidActive(k) && !raidM(k).dead; }
function raidOrder() { const out = []; for (let s = 1; s <= 7; s++) { const k = raidMemberAtSlot(s); if (k && raidAlive(k)) out.push(k); } return out; }
function raidFront() { return raidOrder()[0] || null; }
function raidSlotX(k) { return SLOT_X[Run.raid.slots[k]] || 128; }
function raidTotalHp() { let hp = 0, max = 0; for (const k in RAID_MEMBERS) { if (!raidActive(k)) continue; const m = raidM(k); hp += Math.max(0, m.hp); max += m.max; } return { hp, max: max || 1 }; }
function allyMaxHp(k, lvl, floor) {
  if (k === 'king') return Math.round(70 + 30 * (lvl - 1) + 12 * (floor - 1));   // the tank
  if (k === 'necro') return Math.round(26 + 10 * (floor - 1));                   // the pet
  return Math.round(40 + 20 * (lvl - 1) + 8 * (floor - 1));                      // the rest
}
function raidTally(k, v) { const m = raidM(k); if (!m.log) m.log = []; m.log.push({ t: now(), v }); if (m.log.length > 40) m.log.splice(0, 20); }
function raidDps(k) { const m = raidM(k); if (!m.log || !m.log.length) return 0; const cut = now() - 5000; let s = 0; for (const e of m.log) if (e.t >= cut) s += e.v; return s / 5; }
function moveRaidMember(k, dir) {   // dir -1 = toward the tank slot, +1 = fall back
  const r = Run; if (!r || r.endedBy || !r.raid) return;
  const s = r.raid.slots[k], ns = s + dir;
  if (ns < 1 || ns > 7) return;
  const occ = raidMemberAtSlot(ns);
  if (occ && occ !== k) r.raid.slots[occ] = s;    // swap with whoever holds the slot
  r.raid.slots[k] = ns;
  applyRaidLayout();
  AudioSys.play('upgrade', 1.6);
  logLine(`🛗 <b>${RAID_MEMBERS[k].name}</b> ${dir < 0 ? 'steps up' : 'falls back'} to slot ${ns}${ns === 1 ? ' — the tank position!' : ''}.`, 'text-stone-300');
  UI.hud();
}
function applyRaidLayout() { WORLD.heroX = raidSlotX('hero'); }
function initRaidMembers(revive) {
  /* (re)compute ally HP pools — on run start, hires, level-ups and floor
     advances. revive=true stands fallen members back up (fresh hires full,
     survivors half). revive=false (snapshot restore) keeps the honest state. */
  const r = Run;
  for (const k of ['necro', 'king', 'archer', 'mage', 'engineer', 'cleric']) {
    const m = r.allies[k];
    const wasMax = m.max || 0;
    m.max = m.lvl > 0 ? allyMaxHp(k, m.lvl, r.floor) : 0;
    if (m.lvl <= 0) { m.hp = 0; m.dead = true; }
    else if (revive) {
      if (wasMax === 0) { m.dead = false; m.hp = m.max; }
      else if (m.dead || m.hp <= 0) { m.dead = false; m.hp = Math.round(m.max * 0.5); }
      else m.hp = Math.min(m.max, m.hp + Math.max(0, m.max - wasMax));
    } else { m.hp = clamp(m.hp || 0, 0, m.max); m.dead = m.hp <= 0; }
    if (m.mana === undefined || m.mana === null) m.mana = 30;
    if (!m.log) m.log = [];
  }
  if (r.hero.mana === undefined || r.hero.mana === null) r.hero.mana = 40;
  if (!r.hero.log) r.hero.log = [];
}''',
    'world + raid constants')

# ─────────────────────────── newRun: member state ───────────────────────────
rep('''    hero: { hp:0, max:0, shield:0, stunUntil:0, anim:'idle', animT:0, hurtT:0 },
    allies: { archer:{lvl:0,cd:0}, king:{lvl:0,cd:0}, cleric:{lvl:0,cd:0}, mage:{lvl:0,cd:0}, engineer:{lvl:0,cd:0}, necro:{lvl:0,cd:0} },''',
    '''    hero: { hp:0, max:0, shield:0, stunUntil:0, anim:'idle', animT:0, hurtT:0, mana:40, dead:false, log:[] },
    allies: { archer:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]}, king:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]}, cleric:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]}, mage:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]}, engineer:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]}, necro:{lvl:0,cd:0,animT:0,hp:0,max:0,mana:0,dead:true,hurtT:0,log:[]} },
    raid: { slots: Object.assign({}, RAID_DEFAULT) },   // PT4: 7-slot formation (1 = front/tank)''',
    'newRun member state')

rep('''  Run = r;
  if (opts && opts.snapshot) applySnapshot(opts.snapshot);
  else {
    if (Meta.perks.owner) { r.shop.blade = 1; r.gold += 60; }
    recalcRun(); r.hero.hp = r.hero.max;
  }''',
    '''  Run = r;
  if (opts && opts.snapshot) applySnapshot(opts.snapshot);
  else {
    if (Meta.perks.owner) { r.shop.blade = 1; r.gold += 60; }
    recalcRun(); r.hero.hp = r.hero.max;
    initRaidMembers(true);
  }
  applyRaidLayout();''',
    'newRun raid init')

# ─────────────────────────── recalcRun: stacking boons ───────────────────────────
rep('''function recalcRun() {
  const r = Run, P = Meta.perks, has = id => r.augments.includes(id);''',
    '''function recalcRun() {
  const r = Run, P = Meta.perks, has = id => r.augments.includes(id);
  const st = id => r.augments.filter(x => x === id).length;   // PT4: stacked boon count''',
    'recalcRun stack helper')

rep("  c.dmgMult    = (P.hardened ? 1.15 : 1) * (has('dual') ? 1.25 : 1) * buffMult('dmgMult');",
    "  c.dmgMult    = (P.hardened ? 1.15 : 1) * Math.pow(1.25, st('dual')) * buffMult('dmgMult');",
    'stack dual')
rep('''  c.critT      = clamp(20 - statMod(r.stats.DEX) - (P.overclock ? 1 : 0) - (has('loaded') ? 1 : 0)
                       - r.buffs.reduce((s, b) => s + (b.critPlus || 0), 0), 15, 20);''',
    '''  c.critT      = clamp(20 - statMod(r.stats.DEX) - (P.overclock ? 1 : 0) - st('loaded')
                       - r.buffs.reduce((s, b) => s + (b.critPlus || 0), 0), 15, 20);''',
    'stack loaded')
rep("  c.critMult   = 5 + (P.ascendant ? 1 : 0) + (has('archfiend') ? 3 : 0);",
    "  c.critMult   = 5 + (P.ascendant ? 1 : 0) + 3 * st('archfiend');",
    'stack archfiend')
rep("  c.critDmgMult= c.critMult * (has('savage') ? 1.2 : 1);",
    "  c.critDmgMult= c.critMult * (1 + 0.2 * st('savage'));",
    'stack savage')
rep("  c.fumbleIgnore = (P.lucky ? 0.5 : 0) + (has('luck') ? 0.5 : 0);",
    "  c.fumbleIgnore = (P.lucky ? 0.5 : 0) + 0.5 * st('luck');",
    'stack luck')
rep("  c.comboWindow = has('steady') ? 3 : 1.5;",
    "  c.comboWindow = st('steady') ? 3 : 1.5;",
    'stack steady')
rep("  c.goldMult    = (has('tongue') ? 1.2 : 1) * buffMult('goldMult');",
    "  c.goldMult    = Math.pow(1.2, st('tongue')) * buffMult('goldMult');",
    'stack tongue')
rep("  c.allyDmg     = (P.commander ? 1.25 : 1) * (has('pierce') ? 1.25 : 1) * buffMult('allyMult');",
    "  c.allyDmg     = (P.commander ? 1.25 : 1) * Math.pow(1.25, st('pierce')) * buffMult('allyMult');",
    'stack pierce')
rep("  c.allySpeed   = (1 + 0.25 * (P.quickdraw || 0)) * (has('economy') ? 1.5 : 1) * buffMult('allySpeed');",
    "  c.allySpeed   = (1 + 0.25 * (P.quickdraw || 0)) * Math.pow(1.5, st('economy')) * buffMult('allySpeed');",
    'stack economy')
rep("  c.merchantMult= (has('chrono') ? 0.75 : 1);",
    "  c.merchantMult= Math.max(0.25, Math.pow(0.75, st('chrono')));",
    'stack chrono')
rep("  c.maxHp       = 50 + (r.shop.guard || 0) * 15 + statMod(r.stats.CON) * 5 + (has('resolve') ? 60 : 0);",
    "  c.maxHp       = 50 + (r.shop.guard || 0) * 15 + statMod(r.stats.CON) * 5 + 60 * st('resolve');",
    'stack resolve')
rep("  c.clericMult  = has('heartsurg') ? 2 : 1;",
    "  c.clericMult  = 1 + st('heartsurg');",
    'stack heartsurg')

# ─────────────────────────── snapshot persistence ───────────────────────────
rep('''    hp:Math.max(1, r.hero.hp), startedAt:r.startedAt, nextBuffQueue:r.nextBuffQueue,
  };''',
    '''    hp:Math.max(1, r.hero.hp), startedAt:r.startedAt, nextBuffQueue:r.nextBuffQueue,
    raid:{ slots:(r.raid ? Object.assign({}, r.raid.slots) : Object.assign({}, RAID_DEFAULT)),
           allyHp:{ archer:r.allies.archer.hp||0, king:r.allies.king.hp||0, cleric:r.allies.cleric.hp||0, mage:r.allies.mage.hp||0, engineer:r.allies.engineer.hp||0, necro:r.allies.necro.hp||0 } },
  };''',
    'serializeRun raid')

rep('''  r.hero.hp = s.hp; recalcRun();
}''',
    '''  r.hero.hp = s.hp; recalcRun();
  if (s.raid && s.raid.slots) {   // PT4: formation + wounded allies persist in snapshots
    const sl = s.raid.slots, vals = Object.values(sl);
    if (vals.length === 7 && vals.every(v => v >= 1 && v <= 7) && new Set(vals).size === 7)
      r.raid.slots = Object.assign({}, sl);
    if (s.raid.allyHp) for (const k in s.raid.allyHp) if (r.allies[k]) r.allies[k].hp = s.raid.allyHp[k] || 0;
  }
  initRaidMembers(false);
  applyRaidLayout();
}''',
    'applySnapshot raid')

# ─────────────────────────── zone boss: beginPhase / spawnBoss ───────────────────────────
rep('''  if (isBoss) {
    comp = [{ type:'boss' }];
    UI.bossBanner(r.floor);
    AudioSys.play('boss_roar', 0.9);
  } else {''',
    '''  if (isBoss) {
    comp = [{ type:'boss' }];
    const zone = r.floor % 20 === 0;   // PT4: every 20th floor ends in the Zone Boss
    UI.bossBanner(r.floor, zone);
    AudioSys.play('boss_roar', zone ? 1 : 0.9);
  } else {''',
    'beginPhase zone boss')

rep("  logLine(isBoss ? `☠️ <b>Floor ${r.floor} Tyrant approaches…</b>` : `Wave of foes shuffles in…`, 'text-red-300');",
    '''  logLine(isBoss ? (r.floor % 20 === 0
      ? `☠️ <b>The ZONE BOSS of ${Bg.cur().name} awakens!</b>`
      : `☠️ <b>Floor ${r.floor} Tyrant approaches…</b>`) : `Wave of foes shuffles in…`, 'text-red-300');''',
    'beginPhase zone log')

rep('''  const hp = Math.round((130 + 55 * (r.floor - 1)) * (1 + 0.12 * (r.floor - 1)));
  r.enemies.push({
    type:'boss', x: WORLD.spawnX, y: WORLD.bossY, hp, max: hp,
    state:'walk', animT:0, hurtT:0, tele:0, dead:false, deathT:0, fly:false,
    summonT: 8, enraged: false, scale: 1.0,   /* PT3: boss art embedded at final size */
  });''',
    '''  const zone = r.floor % 20 === 0;   // PT4: the 20th-floor Tyrant is the Zone Boss
  const hp = Math.round((130 + 55 * (r.floor - 1)) * (1 + 0.12 * (r.floor - 1)) * (zone ? 1.75 : 1));
  r.enemies.push({
    type:'boss', x: WORLD.spawnX, y: WORLD.bossY, hp, max: hp,
    state:'walk', animT:0, hurtT:0, tele:0, dead:false, deathT:0, fly:false,
    summonT: 8, enraged: false, scale: zone ? 1.12 : 1.0, zone,   /* PT3: boss art embedded at final size */
  });''',
    'spawnBoss zone')

# ─────────────────────────── killEnemy: zone cleared ───────────────────────────
rep('''  if (e.type === 'boss') {
    r.bossKills++;
    AudioSys.play('boss_die');
    const total = Math.round((15 + 12 * r.floor) * r.calc.goldMult);
    spawnCoinsBurst(total, e.x, e.y - 20, true);
    logLine(`👑 <b>The Floor ${r.floor} Tyrant falls!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
    floorCleared();
    return;
  }''',
    '''  if (e.type === 'boss') {
    r.bossKills++;
    AudioSys.play('boss_die');
    const zone = !!e.zone;
    const total = Math.round((15 + 12 * r.floor) * (zone ? 2.5 : 1) * r.calc.goldMult);
    spawnCoinsBurst(total, e.x, e.y - 20, true);
    if (zone) {
      UI.zoneCleared(Bg.cur());   // PT4: the zone is cleared before the new depth opens
      logLine(`👑 <b>THE ZONE BOSS FALLS — ${Bg.cur().name.toUpperCase()} IS CLEARED!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
    } else {
      logLine(`👑 <b>The Floor ${r.floor} Tyrant falls!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
    }
    floorCleared();
    return;
  }''',
    'killEnemy zone')

# ─────────────────────────── heroAttack: mana + tally + stacking crits ───────────────────────────
rep('  if (r.hero.stunUntil > t || r.clickThrottle > 0 || !target || target.dead) return;',
    '  if (r.hero.stunUntil > t || r.clickThrottle > 0 || !target || target.dead || r.hero.dead) return;',
    'heroAttack guard')

rep('''  dealDamage(target, dmg, isCrit, roll);
  if (isCrit) {
    r.crits++; Run.shake = 6;
    if (r.augments.includes('fireball')) {
      for (const e of r.enemies) if (e !== target && !e.dead)
        dealDamage(e, Math.max(1, Math.round(dmg * 0.5)), false, null, true);
    }
    if (r.augments.includes('vamp')) healHero(Math.round(r.hero.max * 0.05));
  }''',
    '''  dealDamage(target, dmg, isCrit, roll);
  raidTally('hero', dmg);
  r.hero.mana = Math.max(0, (r.hero.mana || 0) - RAID_MANA.hero.cost);
  if (isCrit) {
    r.crits++; Run.shake = 6;
    if (r.augments.includes('fireball')) {
      const splash = Math.min(1, 0.5 * r.augments.filter(x => x === 'fireball').length);   // PT4: stacks
      for (const e of r.enemies) if (e !== target && !e.dead) {
        const sd = Math.max(1, Math.round(dmg * splash));
        dealDamage(e, sd, false, null, true);
        raidTally('hero', sd);
      }
    }
    if (r.augments.includes('vamp')) healHero(Math.round(r.hero.max * 0.05 * r.augments.filter(x => x === 'vamp').length));
  }''',
    'heroAttack crit stacks')

# ─────────────────────────── raid damage/heal plumbing ───────────────────────────
rep('''  UI.hud();
}

/* ── coins (template physics: bounce, settle, magnet) ─────────── */''',
    '''  UI.hud();
}

/* ── raid members: damage & healing (PT4) ─────────────────────── */
function damageMember(k, d) {
  const r = Run; if (!r || r.endedBy) return;
  if (k === 'hero') { damageHero(d); return; }
  const m = r.allies[k];
  if (!m || m.lvl <= 0 || m.dead) return;
  const dmg = Math.max(1, Math.round(d * r.calc.foeDmg));
  m.hp -= dmg; m.hurtT = 0.25;
  addFloat(raidSlotX(k) + R(-4, 8), WORLD.groundY - 76, `-${dmg}`, '#f87171', false, 0.8, 11);
  r.shake = Math.min(6, 2 + dmg / 6);
  AudioSys.play('swing', 0.45);
  UI.hurtFlash();
  if (m.hp <= 0) {
    m.hp = 0; m.dead = true;
    logLine(`☠️ <b>${RAID_MEMBERS[k].name} falls!</b> The line buckles…`, 'text-red-400');
    AudioSys.play('die_skeleton', 0.8);
  }
  UI.hud();
}
function healMember(k, amount) {
  const r = Run; if (!r) return 0;
  if (k === 'hero') { const before = r.hero.hp; healHero(amount); return Math.max(0, r.hero.hp - before); }
  const m = r.allies[k];
  if (!m || m.lvl <= 0 || m.dead || m.hp >= m.max) return 0;
  const amt = Math.min(m.max - m.hp, Math.round(amount));
  m.hp += amt;
  addFloat(raidSlotX(k), WORLD.groundY - 82, `+${amt}`, '#4ade80', false, 0.8, 10);
  UI.hud();
  return amt;
}
function lowestHpMember() {
  let best = null, bp = 0.999;   // nobody at full health wants the heal
  for (const k in RAID_MEMBERS) {
    if (!raidAlive(k)) continue;
    const m = raidM(k);
    const p = m.hp / (m.max || 1);
    if (p < bp) { bp = p; best = k; }
  }
  return best;
}
function fullPartyHeal() {
  for (const k in RAID_MEMBERS) {
    if (!raidActive(k)) continue;
    if (k === 'hero') { healHero(9999); continue; }
    const m = raidM(k);
    if (m.lvl > 0 && !m.dead) m.hp = m.max;
  }
  UI.hud();
}

/* ── coins (template physics: bounce, settle, magnet) ─────────── */''',
    'raid damage/heal functions')

# ─────────────────────────── updateAllies: full raid rewrite ───────────────────────────
region('function updateAllies(dt) {',
       '/* ── enemy AI ──────────────────────────────────────────────────── */',
       '''function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  /* PT4 — every fielded member's clock ticks: mana regen, attack anims, hurt
     flash (the hero's own animT/hurtT are ticked in updateRun). */
  for (const k in RAID_MEMBERS) {
    const m = raidM(k);
    if (!raidActive(k)) continue;
    if (k !== 'hero') { m.animT += dt; if (m.hurtT > 0) m.hurtT -= dt; }
    m.mana = clamp((m.mana || 0) + RAID_MANA[k].regen * dt, 0, 100);
  }
  const cast = (k) => {   // alive + enough mana; spends the cost on success
    if (!raidAlive(k)) return false;
    const m = raidM(k), mn = RAID_MANA[k];
    if ((m.mana || 0) < mn.cost) return false;
    m.mana -= mn.cost;
    return true;
  };
  // Sentinel — ice shard every 1.4s
  if (a.archer.lvl > 0 && front) {
    a.archer.cd -= dt * c.allySpeed;
    if (a.archer.cd <= 0 && cast('archer')) {
      a.archer.cd = 1.4; a.archer.animT = 0;
      const dmg = Math.max(1, Math.round((6 + 3 * (a.archer.lvl - 1)) * c.allyDmg));
      r.arrows.push({ x: raidSlotX('archer'), y: WORLD.groundY - 44, tx: front, dmg, speed: 330, spr: 'shard', by: 'archer' });
      AudioSys.play('archer');
    }
  }
  // Knight — slam when a foe is in range of his slot
  if (a.king.lvl > 0) {
    const kx = raidSlotX('king') + 44;
    const near = r.enemies.filter(e => !e.dead && Math.abs(e.x - kx) < 95);
    a.king.cd -= dt * c.allySpeed;
    if (near.length && a.king.cd <= 0 && cast('king')) {
      a.king.cd = 2.6; a.king.animT = 0;
      const dmg = Math.max(2, Math.round((14 + 8 * (a.king.lvl - 1)) * c.allyDmg));
      r.shake = Math.max(r.shake, 4);
      shockwave(raidSlotX('king'), WORLD.groundY - 8);
      AudioSys.play('king');
      for (const e of near) { dealDamage(e, dmg, false, null); raidTally('king', dmg); }
      logLine(`🛡️ The Oathbound Knight slams — ${near.length} foe${near.length > 1 ? 's' : ''} stagger!`, 'text-stone-300');
    }
  }
  // Cleric — heals the most wounded living member every 5s
  if (a.cleric.lvl > 0) {
    a.cleric.cd -= dt;
    if (a.cleric.cd <= 0) {
      const tgt = lowestHpMember();
      if (tgt && cast('cleric')) {
        a.cleric.cd = 5; a.cleric.animT = 0;
        const amt = Math.round((8 + 2 * (a.cleric.lvl - 1)) * c.clericMult + r.floor);
        const done = healMember(tgt, amt);
        if (done > 0) { raidTally('cleric', done); healOrb(raidSlotX(tgt), WORLD.groundY - 40); }
      } else if (!tgt) a.cleric.cd = 1;   // nobody hurt — look again in a second, keep the mana
    }
  }
  // Seraph — arcane bolt every 2.2s (splashes nearby foes)
  if (a.mage.lvl > 0 && front) {
    a.mage.cd -= dt * c.allySpeed;
    if (a.mage.cd <= 0 && cast('mage')) {
      a.mage.cd = 2.2; a.mage.animT = 0;
      const dmg = Math.max(2, Math.round((10 + 5 * (a.mage.lvl - 1)) * c.allyDmg));
      r.arrows.push({ x: raidSlotX('mage'), y: WORLD.groundY - 52, tx: front, dmg, speed: 400, spr: 'bolt', by: 'mage' });
      AudioSys.play('mage', R(0.95, 1.08));
    }
  }
  // Grenadier — lobbed bomb every 3.5s (area blast)
  if (a.engineer.lvl > 0 && front) {
    a.engineer.cd -= dt * c.allySpeed;
    if (a.engineer.cd <= 0 && cast('engineer')) {
      a.engineer.cd = 3.5; a.engineer.animT = 0;
      const dmg = Math.max(3, Math.round((12 + 6 * (a.engineer.lvl - 1)) * c.allyDmg));
      const bx = raidSlotX('engineer');
      r.bombs.push({ x: bx, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: bx, fromY: WORLD.groundY - 54, lastX: 560, by: 'engineer' });
      AudioSys.play('engi', 0.92);
    }
  }
  // Necromancy pet — swings at the front rank
  if (a.necro.lvl > 0 && front && front.x < raidSlotX('necro') + 240) {
    a.necro.cd -= dt * c.allySpeed;
    if (a.necro.cd <= 0 && cast('necro')) {
      a.necro.cd = 1.8; a.necro.animT = 0;
      const dmg = Math.max(1, Math.round(6 * c.allyDmg));
      dealDamage(front, dmg, false, null);
      raidTally('necro', dmg);
      spark(front.x, front.y - 26, '#a3e635', 4);
    }
  }
  // arrows fly
  for (const ar of r.arrows) {
    if (ar.done) continue;
    const tgt = ar.tx;
    if (!tgt || tgt.dead) { ar.done = true; continue; }
    const dx = tgt.x - 12 - ar.x, dy = (tgt.y - 34) - ar.y;
    const dist = Math.hypot(dx, dy) || 1;
    const step = ar.speed * dt;
    if (dist < step + 8) {
      ar.done = true; dealDamage(tgt, ar.dmg, false, null);
      if (ar.by) raidTally(ar.by, ar.dmg);
      addFloat(tgt.x, tgt.y - 70, String(ar.dmg), '#93c5fd', false, 0.6, 9);
      if (ar.spr === 'bolt') {   // sanguine splash
        spark(tgt.x, tgt.y - 30, '#fb7185', 8);
        for (const e of r.enemies) {
          if (e === tgt || e.dead) continue;
          if (Math.abs(e.x - tgt.x) < 52) {
            const sd = Math.max(1, Math.round(ar.dmg * 0.5));
            dealDamage(e, sd, false, null);
            if (ar.by) raidTally(ar.by, sd);
          }
        }
      }
    } else { ar.x += dx / dist * step; ar.y += dy / dist * step; ar.ang = Math.atan2(dy, dx); }
  }
  r.arrows = r.arrows.filter(a2 => !a2.done);
  // bombs arc toward the front rank, then detonate
  for (const bm of r.bombs) {
    if (bm.done) continue;
    const tgt = bm.tx;
    bm.t += dt;
    const p = clamp(bm.t / bm.dur, 0, 1);
    const tx = (tgt && !tgt.dead) ? tgt.x : bm.lastX;
    if (tgt && !tgt.dead) bm.lastX = tgt.x;
    bm.x = bm.fromX + (tx - bm.fromX) * p;
    bm.y = (bm.fromY - 14) + ((WORLD.groundY - 8) - (bm.fromY - 14)) * p - Math.sin(p * Math.PI) * 66;
    if (p >= 1 || (tgt && tgt.dead && p > 0.55)) {
      bm.done = true;
      const ix = bm.x, iy = WORLD.groundY - 10;
      r.shake = Math.max(r.shake, 5);
      shockwave(ix, iy);
      spark(ix, iy - 20, '#fbbf24', 10);
      AudioSys.play('engi', R(0.85, 0.95));
      const hit = r.enemies.filter(e => !e.dead && Math.abs(e.x - ix) < 64);
      for (const e of hit) { dealDamage(e, bm.dmg, false, null); if (bm.by) raidTally(bm.by, bm.dmg); }
      logLine(`💣 The Gothic Grenadier's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');
    }
  }
  r.bombs = r.bombs.filter(b2 => !b2.done);
}

''',
       'updateAllies raid rewrite')

# ─────────────────────────── updateEnemies: slot-order aggro ───────────────────────────
region('function updateEnemies(dt) {',
       '/* ── chest (click to break, template homage) ───────────────────── */',
       '''function updateEnemies(dt) {
  const r = Run;
  for (const e of r.enemies) {
    e.animT += dt;
    if (e.hurtT > 0) e.hurtT -= dt;
    if (e.dead) { e.deathT += dt; continue; }
    if (e.fly) e.wob += dt * 3;
    /* PT4 raid aggro — foes engage the front-most LIVING party member (slot 1
       first), fight that member down, then step over the fallen / empty slots.
       Re-ordering the raid instantly re-aims every foe — that's the tank game. */
    const tgt = raidFront();
    const stopX = tgt ? raidSlotX(tgt) + 42 : 180;
    if (e.state === 'attack' && e.x > stopX + 6) { e.state = 'walk'; e.tele = 0; }   // target fell — advance
    if (e.state === 'walk') {
      const spd = FOES[e.type] ? FOES[e.type].spd : 26;
      e.x -= (e.type === 'boss' ? 20 : spd) * dt;
      if (e.x <= stopX) { e.x = stopX; e.state = 'attack'; e.tele = 0; }
    } else if (e.state === 'attack') {
      const f = FOES[e.type];
      const rate = (e.type === 'boss' ? (e.enraged ? 1.2 : 2.0) : (f ? f.atk : 2)) ;
      e.tele += dt;
      if (e.type === 'boss' && r.floor >= 3) {
        e.summonT -= dt;
        if (e.summonT <= 0) {
          e.summonT = 8;
          for (let i = 0; i < 2; i++) { spawnEnemy('bat'); Run.enemies[Run.enemies.length - 1].x = e.x + 30 + i * 20; }
          logLine(`👁️ The Tyrant shrieks — abyssal creeps pour from the dark!`, 'text-red-300');
          r.phaseTarget += 0; // bats don't gate the phase; they die eventually or you leave
        }
      }
      if (e.type === 'boss' && !e.enraged && e.hp < e.max * 0.3) {
        e.enraged = true; logLine(`😡 <b>The Tyrant ENRAGES!</b>`, 'text-red-400'); r.shake = 8;
      }
      if (e.tele >= rate) {
        e.tele = 0; e.lungeT = 0.18;
        const dmg = e.type === 'boss' ? (e.zone ? 20 + 5 * r.floor : 14 + 3 * r.floor) : (f ? f.dmg(r.floor) : 4);
        if (tgt) damageMember(tgt, dmg);
        else damageHero(dmg);
      }
    }
    if (e.lungeT > 0) { e.lungeT -= dt; }
  }
  r.enemies = r.enemies.filter(e => !e.dead || e.deathT < 0.85);
}

''',
       'updateEnemies raid aggro')

# ─────────────────────────── render: party + decoration fix ───────────────────────────
rep('''    /* — allies & hero — */
    drawAllies();
    drawHero();''',
    '''    /* — the raid party (PT4: slot formation, backline painted first) — */
    drawParty();''',
    'render party call')

rep('''  /* — torches & candles (flames re-lit per biome) — */
  const b = Bg.cur();
  for (const t of TORCHES) { const f = frameOf('flame', bgT); if (f) ctx.drawImage(f, t.x, t.y); }
  for (const c of CANDLES) { const f = frameOf('candle', bgT); if (f) ctx.drawImage(f, c.x, c.y); }''',
    '''  /* — torches & candles: fixtures of the original Sunless Gate art only.
     PT4 fix: the hand-built band art carries its own lighting, so the old
     zone's candles no longer render in later biomes. — */
  const b = Bg.cur();
  if (Bg.idx === 0) {
    for (const t of TORCHES) { const f = frameOf('flame', bgT); if (f) ctx.drawImage(f, t.x, t.y); }
    for (const c of CANDLES) { const f = frameOf('candle', bgT); if (f) ctx.drawImage(f, c.x, c.y); }
  }''',
    'render candles gate')

rep('''  ctx.globalCompositeOperation = 'lighter';
  for (const t of TORCHES) glow(t.x + 20, t.y + 40, 80 + Math.sin(bgT * 7 + t.x) * 8, (b && b.torch) || 'rgba(255,150,50,0.16)');
  for (const c of CANDLES) glow(c.x + 3, c.y + 8, 44 + Math.sin(bgT * 5 + c.x) * 5, (b && b.candle) || 'rgba(255,190,90,0.13)');''',
    '''  ctx.globalCompositeOperation = 'lighter';
  if (Bg.idx === 0) {
    for (const t of TORCHES) glow(t.x + 20, t.y + 40, 80 + Math.sin(bgT * 7 + t.x) * 8, (b && b.torch) || 'rgba(255,150,50,0.16)');
    for (const c of CANDLES) glow(c.x + 3, c.y + 8, 44 + Math.sin(bgT * 5 + c.x) * 5, (b && b.candle) || 'rgba(255,190,90,0.13)');
  }''',
    'render glow gate')

# ─────────────────────────── drawHero + drawAllies → drawParty ───────────────────────────
region('function drawHero() {',
       'function drawGD20(g) {',
       '''/* PT4 — the raid party: all seven members draw at their slot positions.
   Back slots paint first so overlaps read as depth; the hero keeps its PT3
   heel-pad offset; fallen members fade out under a grayscale shroud. */
const ALLY_ATK = { archer: 0.4, cleric: 0.4, mage: 0.35, engineer: 0.5, king: 0.5, necro: 0.5 };
function drawParty() {
  const r = Run; if (!r) return;
  for (let s = 7; s >= 1; s--) {
    const k = raidMemberAtSlot(s);
    if (!k || !raidActive(k)) continue;
    const m = raidM(k);
    const x = SLOT_X[s];
    const down = !!m.dead;
    ctx.save();
    if (down) { ctx.globalAlpha = 0.34; ctx.filter = 'grayscale(1) brightness(0.75)'; }
    if (k === 'hero') {
      const stunned = r.hero.stunUntil > now();
      const anim = r.hero.anim === 'attack' ? 'player_attack' : 'player_idle';
      const img = frameOf(anim, r.hero.animT) || SPR.player_idle_1;
      if (!down) {
        if (r.hero.hurtT > 0) ctx.filter = 'brightness(2.2) saturate(0.5)';
        if (stunned) ctx.filter = 'saturate(0.2) brightness(0.8)';
      }
      if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height - 8);   /* PT3: heel pad in the hero art */
      ctx.filter = 'none';
      if (stunned && !down) hintPulse(x, WORLD.groundY - 102, '💫');
      if (r.hero.anim === 'attack' && r.hero.animT < 0.3) {
        const p = r.hero.animT / 0.3;
        ctx.strokeStyle = '#ffffff'; ctx.globalAlpha = (down ? 0.34 : 1) * (1 - p); ctx.lineWidth = 3;
        ctx.beginPath();
        const cx = x + 12, cy = WORLD.groundY - 34;
        ctx.arc(cx, cy, 26, -1.2 + p * 2.4, 0.4 + p * 2.4);
        ctx.stroke();
      }
    } else {
      const attacking = (m.animT || 0) < (ALLY_ATK[k] || 0.45);
      const base = RAID_MEMBERS[k].anim + (attacking ? '_attack' : '_idle');
      const img = frameOf(base, attacking ? m.animT : bgT) || SPR[RAID_MEMBERS[k].anim + '_idle_1'];
      if (!down && m.hurtT > 0) ctx.filter = 'brightness(2.2) saturate(0.5)';
      if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
      ctx.filter = 'none';
    }
    if (down) hintPulse(x, WORLD.groundY - 96, '💀');
    ctx.restore();
  }
}

''',
       'drawParty rewrite')

# ─────────────────────────── drawBossBar: zone label ───────────────────────────
rep("  ctx.fillText(`TYRANT OF FLOOR ${Run.floor}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`, x + w / 2, y + h + 9);",
    "  ctx.fillText(`${b.zone ? 'ZONE BOSS · ' + Bg.cur().name.toUpperCase() : 'TYRANT OF FLOOR ' + Run.floor}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`, x + w / 2, y + h + 9);",
    'boss bar zone label')

# ─────────────────────────── UI.hud: total HP + stacked chips ───────────────────────────
rep('''    const hpPct = clamp(r.hero.hp / r.hero.max, 0, 1);
    document.getElementById('hp-fill').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-ghost').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-text').textContent = `${Math.ceil(r.hero.hp)}/${r.hero.max}`;''',
    '''    /* PT4 — the top bar is the whole raid party's combined HP */
    const tot = raidTotalHp();
    const hpPct = clamp(tot.hp / tot.max, 0, 1);
    document.getElementById('hp-fill').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-ghost').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-text').textContent = `${Math.ceil(tot.hp)}/${tot.max}`;''',
    'hud total party hp')

rep("    document.getElementById('floor-tag').textContent = `FLOOR ${r.floor} · PHASE ${Math.min(r.phase, 10)}/10`;",
    "    document.getElementById('floor-tag').textContent = `FLOOR ${r.floor} · PHASE ${Math.min(r.phase, 10)}/10${(r.phase >= 10 && r.floor % 20 === 0) ? ' · ZONE BOSS' : ''}`;",
    'hud floor tag zone')

rep('''    // aug chips
    const ar = document.getElementById('aug-row');
    ar.innerHTML = r.augments.map(id => {
      const a = augById(id);
      return `<span class="aug-chip aug-${a.tier === 'pris' ? 'pris' : a.tier}" title="${a.desc}">${a.name}</span>`;
    }).join('');''',
    '''    // aug chips — PT4: stacked copies collapse into one pill with a ×N count
    const ar = document.getElementById('aug-row');
    const counts = {};
    for (const id of r.augments) counts[id] = (counts[id] || 0) + 1;
    ar.innerHTML = Object.keys(counts).map(id => {
      const a = augById(id), n = counts[id];
      return `<span class="aug-chip aug-${a.tier === 'pris' ? 'pris' : a.tier}" title="${a.desc}${n > 1 ? ` — stacked ×${n}` : ''}">${a.name}${n > 1 ? ` <span class="aug-x">×${n}</span>` : ''}</span>`;
    }).join('');''',
    'hud stacked aug chips')

# ─────────────────────────── UI.allies: raid rail cards ───────────────────────────
region('  allies() {',
       '  tickHud() {',
       '''  allies() {
    const r = Run; if (!r || !r.raid) return;
    /* PT4 raid rail — slot 1 (front line) at the top. ▲ steps toward the tank
       position, ▼ falls back. HP + MP bars with numbers, level, live DPS/HPS. */
    let html = '';
    for (let s = 1; s <= 7; s++) {
      const k = raidMemberAtSlot(s);
      if (!k) continue;
      const D = RAID_MEMBERS[k];
      if (!raidActive(k)) {
        html += `<div class="raid-card locked">${D.icon} ${D.name}<div style="color:#71717a">— not hired —</div></div>`;
        continue;
      }
      const m = raidM(k);
      const hpP = clamp(m.hp / (m.max || 1), 0, 1);
      const mpP = clamp((m.mana || 0) / 100, 0, 1);
      const lvl = k === 'hero' ? (1 + (r.shop.blade || 0)) : (k === 'necro' ? 1 : r.allies[k].lvl);
      const out = raidDps(k);
      const statTxt = D.role === 'heal'
        ? `<span class="raid-stat heal">✚ ${fmt(out)} HPS</span>`
        : `<span class="raid-stat">⚔ ${fmt(out)} DPS</span>`;
      const mv = (dir, ch, off) => `<span class="raid-mv ${off ? 'off' : ''}" data-mv="${k}:${dir}" title="${dir < 0 ? 'step toward the tank position' : 'fall back'}">${ch}</span>`;
      html += `<div class="raid-card ${m.dead ? 'dead' : ''}">
        <div class="raid-head">${mv(-1, '▲', s === 1)}${mv(1, '▼', s === 7)}<span class="raid-slot">#${s}</span>${D.icon} <b>${D.name}</b> <span class="font-mono2 text-sky-300" style="font-size:8.5px;">Lv${lvl}</span></div>
        ${m.dead ? `<div class="raid-dead-tag">☠ FALLEN — revives next floor</div>` : `
        <div class="raid-hp"><div style="transform:scaleX(${hpP})"></div></div>
        <div class="raid-mp"><div style="transform:scaleX(${mpP})"></div></div>
        <div class="raid-nums"><span>HP ${Math.ceil(Math.max(0, m.hp))}/${m.max || 1}</span><span>MP ${Math.round(m.mana || 0)}/100</span></div>
        ${statTxt}`}
      </div>`;
    }
    document.getElementById('ally-rail').innerHTML = html;
  },

''',
       'ui allies raid rail')

# ─────────────────────────── boss banner + zone cleared banner ───────────────────────────
rep('''  bossBanner(floor) {
    const b = document.createElement('div');
    b.className = 'banner-boss';
    b.textContent = `— THE TYRANT OF FLOOR ${floor} —`;
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), 2700);
  },''',
    '''  bossBanner(floor, zone) {
    const b = document.createElement('div');
    b.className = 'banner-boss';
    if (zone) {
      b.style.color = '#f0d68a';
      b.style.textShadow = '0 0 24px #d4a942, 0 2px 4px #000';
      b.textContent = `— ZONE BOSS · ${((typeof Bg !== 'undefined' && Bg.cur().name) || '').toUpperCase()} —`;
    } else {
      b.textContent = `— THE TYRANT OF FLOOR ${floor} —`;
    }
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), 2700);
  },
  zoneCleared(biome) {
    const b = document.createElement('div');
    b.className = 'banner-zone';
    b.innerHTML = `— ZONE CLEARED —<span class="bz-sub">${((biome && biome.name) || '').toUpperCase()} conquered · the next depth awaits</span>`;
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), 3400);
  },''',
    'boss + zone banners')

# ─────────────────────────── merchant: hires field at full HP ───────────────────────────
rep('''      if (s.ally) {
        r.allies[s.ally].lvl++;
        r.shop[id] = (r.shop[id] || 0) + 1;
        logLine(`${s.icon} <b>${s.name}</b> ${r.allies[s.ally].lvl === 1 ? 'joins your party!' : 'levels up!'}`, 'text-sky-300');''',
    '''      if (s.ally) {
        r.allies[s.ally].lvl++;
        r.shop[id] = (r.shop[id] || 0) + 1;
        initRaidMembers();   // PT4: new blood joins the formation at full health (revives at half)
        logLine(`${s.icon} <b>${s.name}</b> ${r.allies[s.ally].lvl === 1 ? 'joins your party!' : 'levels up!'}`, 'text-sky-300');''',
    'merchant hire raid init')

# ─────────────────────────── descend: revive + zone flavor ───────────────────────────
rep('''    document.getElementById('mkt-descend').onclick = () => {
      r.floor++; r.phase = 1; r.phaseKills = 0; r.enemies = []; r.queue = [];
      Bg.enter(r.floor);   // biome band change → banner + re-lit depths
      // coins keep flying & magnet to the hero on the next floor
      if (r.augments.includes('heartsurg')) r.hero.shield += 10;
      if (r.augments.includes('deck')) { r.gold += 45 * r.floor; addFloat(WORLD.heroX, WORLD.groundY - 90, `+${45 * r.floor} gold`, 'var(--gold-soft)', false, 1, 10); }
      r.snapshotOk = true;
      saveGame(true);
      this.closeModal(); this.hud();
      beginPhase();
      logLine(`⬇️ <b>You descend to Floor ${r.floor}.</b>`, 'text-sky-300');
    };''',
    '''    document.getElementById('mkt-descend').onclick = () => {
      const zoneDone = r.floor % 20 === 0;
      r.floor++; r.phase = 1; r.phaseKills = 0; r.enemies = []; r.queue = [];
      Bg.enter(r.floor);   // biome band change → banner + re-lit depths
      initRaidMembers(true);   // PT4: fallen members stand back up at half health; max HP scales with depth
      // coins keep flying & magnet to the hero on the next floor
      if (r.augments.includes('heartsurg')) r.hero.shield += 10 * r.augments.filter(x => x === 'heartsurg').length;
      if (r.augments.includes('deck')) { const bag = 45 * r.floor * r.augments.filter(x => x === 'deck').length; r.gold += bag; addFloat(WORLD.heroX, WORLD.groundY - 90, `+${bag} gold`, 'var(--gold-soft)', false, 1, 10); }
      r.snapshotOk = true;
      saveGame(true);
      this.closeModal(); this.hud();
      beginPhase();
      logLine(zoneDone ? `⬇️ <b>You leave the cleared zone behind — Floor ${r.floor}, a new depth.</b>` : `⬇️ <b>You descend to Floor ${r.floor}.</b>`, 'text-sky-300');
    };''',
    'descend revive')

# ─────────────────────────── draft: stacking offers ───────────────────────────
rep('''function rollDraft(exclude) {
  const w = draftTierWeights(Run.floor);
  const pool = AUGMENTS.filter(a => !(exclude || []).includes(a.id));''',
    '''function rollDraft(exclude) {
  const w = draftTierWeights(Run.floor);
  /* PT4 — boons stack: owned picks can be drafted again (effects compound),
     except Necromancy (one pet is plenty). */
  const hard = (exclude || []).concat(Run.augments.includes('necro') ? ['necro'] : []);
  const pool = AUGMENTS.filter(a => !hard.includes(a.id));''',
    'rollDraft stacking')

rep('    const offered = rerolled || rollDraft(r.augments);',
    "    const offered = rerolled || rollDraft(r.augments.includes('necro') ? ['necro'] : []);",
    'draft call')

rep('              <div class="text-[11px] text-stone-300 mt-2 leading-snug">${a.desc}</div>',
    '''              <div class="text-[11px] text-stone-300 mt-2 leading-snug">${a.desc}</div>
              ${r.augments.filter(x => x === a.id).length ? `<div class="text-[10px] text-amber-300 mt-1 font-mono2">OWNED ×${r.augments.filter(x => x === a.id).length} — STACKS</div>` : ''}''',
    'draft card owned hint')

rep("      if (a.id === 'necro') r.allies.necro.lvl = 1;",
    "      if (a.id === 'necro') { r.allies.necro.lvl = 1; initRaidMembers(true); }",
    'draft necro init')

# ─────────────────────────── misc stack conversions ───────────────────────────
rep('  if (b.heal) { healHero(9999); }',
    '  if (b.heal) { healHero(9999); fullPartyHeal(); }',
    'gd20 full party heal')

rep('  const keen = Run.augments.includes(\'keen\') ? 2 : 0;',
    "  const keen = 2 * Run.augments.filter(x => x === 'keen').length;",
    'dm keen stack')

# ─────────────────────────── rail arrow wiring ───────────────────────────
rep('''document.getElementById('btn-sound').onclick = () => {
  const s = Meta.settings;
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; document.getElementById('btn-sound').textContent = '🔇'; }
  else { s.master = s._lastMaster || 1; document.getElementById('btn-sound').textContent = '🔊'; }
  AudioSys.applyVolumes();
};''',
    '''document.getElementById('btn-sound').onclick = () => {
  const s = Meta.settings;
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; document.getElementById('btn-sound').textContent = '🔇'; }
  else { s.master = s._lastMaster || 1; document.getElementById('btn-sound').textContent = '🔊'; }
  AudioSys.applyVolumes();
};
/* PT4 — raid rail: ▲/▼ move a member between slots (all foe aggro re-aims) */
document.getElementById('ally-rail').addEventListener('pointerdown', e => {
  const el = e.target.closest('[data-mv]');
  if (!el || el.classList.contains('off')) return;
  if (!Run || Run.endedBy || UI.modalOpen) return;
  const parts = el.dataset.mv.split(':');
  moveRaidMember(parts[0], +parts[1]);
});''',
    'rail arrow wiring')

# ─────────────────────────── how-to text ───────────────────────────
rep('          <li>After each Tyrant: take an <b>Eldritch Boon</b> (1 of 3), then shop the <b>Dungeon Merchant</b>.</li>',
    '          <li>After each Tyrant: take an <b>Eldritch Boon</b> (1 of 3) — re-drafted boons <b>stack</b> — then shop the <b>Dungeon Merchant</b>.</li>',
    'howto boons')
rep('          <li>Hire allies: the <b>Sentinel</b> spears, the <b>Cleric</b> heals, the <b>Seraph</b> blasts, the <b>Grenadier</b> bombs, and the <b>Knight</b> slams everything near him.</li>',
    '''          <li>Hire allies: the <b>Sentinel</b> spears, the <b>Cleric</b> heals, the <b>Seraph</b> blasts, the <b>Grenadier</b> bombs, and the <b>Knight</b> slams everything near him.</li>
          <li><b>Raid formation:</b> the party holds 7 slots — slot 1 is the <b>tank position</b> up front. Foes fight the front-most living member, then step over the fallen. Use the <b>▲ ▼ arrows</b> on each card to reposition mid-fight; every card shows mana, HP, level and live DPS. Fallen members revive at half health each floor.</li>
          <li>Every 20th floor ends in a <b>ZONE BOSS</b> — slay it to clear the zone and open the next depth.</li>''',
    'howto raid lines')

# ─────────────────────────── write ───────────────────────────
out = pathlib.Path(DST)
out.write_text(data, encoding='utf-8')
print('pt4_patch: %d edits applied — %d -> %d bytes' % (EDITS, orig_len, len(data)))

for token in ['drawParty', 'raidFront', 'initRaidMembers', 'ZONE CLEARED', 'v26.12.23-PT4',
              'moveRaidMember', 'damageMember', 'raidTotalHp', 'banner-zone', 'data-mv']:
    assert token in data, 'missing token: ' + token
assert 'function drawHero() {' not in data, 'old drawHero still present'
assert 'function drawAllies() {' not in data, 'old drawAllies still present'
assert data.count('drawParty()') >= 2, 'drawParty call sites missing'
print('pt4_patch: sanity checks OK')
