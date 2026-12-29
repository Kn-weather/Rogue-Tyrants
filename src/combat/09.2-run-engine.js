// [SEC-09.2] MONSTERS & COMBAT · RUN ENGINE JS · run state, ZONES, raid, pets
/* ═════════════════ RUN ENGINE ═══════════════ */

/* ground lines: the level art's standing line is y≈196 (the lit floor edge).
   Sprites carry their own bottom margin (hero content-bottom 44/64, foes 58/64),
   so each actor type anchors at a different y to land its feet on that line.
   Values match the template's own spawn Ys (enemies 138, boss 123, chest 132). */
/* ═══ PT3 ZONES — measured screen boundaries (640×360 stage, per the update plan) ═══
   Measured from the six level band arts (level, level_band1..5) — every biome
   shares the same floor seam; ceilings differ slightly.
   · floor line (lit edge)      y = 192   — the Raid HUD zone starts below it
   · top of floor (walking top) y = 202   — foes/bosses stand here (enemyY)
   · walking ground depth       y = 202–216 (groundY — feet in the band art)
   · under-floor band           y = 201–360 (the dark ledge — Raid HUD zone)
   · bottom of ceiling          y = 64 (Sunless Gate) / 48 (bands 1–5)
   · roof (top of ceiling)      y = 0 — the Raid info frame zone (0–48)
   · Raid Arena zone            y = 64/48 – 192 (walls, windows, combat)
   Zones (page CSS, PT3.2): Raid info frame = ABOVE the roof line — both cards
   dock to the top edge inside the black roof band (top:0.6%, bottoms < y 48,
   above the top of their PT3.1 wall spot at y≈65); Raid Arena = ceiling→floor
   (the boss/zone banners ride the wall at top:20%, toasts at top:24%);
   Raid HUD = the full under-floor band (top:62% ≈ stage y 223 → the stage
   bottom) — the party formation tray fills it; Menu Bar = the left
   background screen (outside the 16:9 stage). */
const ZONES = { floorLine: {{layout.zones.floor_line}}, groundTop: {{layout.zones.ground_top}}, groundY: {{layout.zones.ground_y}}, ceiling: {{layout.zones.ceiling}}, roof: {{layout.zones.roof}} };
const WORLD = { groundY: {{layout.zones.ground_y}}, enemyY: {{layout.world.enemy_y}}, bossY: {{layout.world.boss_y}}, chestY: {{layout.world.chest_y}}, heroX: {{layout.world.hero_x_default}}, spawnX: {{layout.world.spawn_x}} };   /* PT5: boss feet join the foes on the lit floor edge (bossY was 195 — he floated) */

function newRun(opts) {
  const r = {
    floor: 1, phase: 1,
    gold: 0, kills: 0, crits: 0, fumbles: 0, bossKills: 0, bestCombo: 0,
    combo: 0, comboT: 0, clickCount: 0, clickThrottle: 0,
    shop: {}, augments: [],
    /* PT1.6: every delve seeds from the persistent D&D build — the Dungeon
       Master's allocation carries across runs; in-run boons stack on top. */
    stats: { STR:Meta.attrs.STR, DEX:Meta.attrs.DEX, CON:Meta.attrs.CON, CHA:Meta.attrs.CHA },
    hero: { hp:0, max:0, shield:0, stunUntil:0, anim:'idle', animT:0, hurtT:0, mana:0, manaMax:{{balance.hero.mana_base}}, dpsWin:0, hpsWin:0,
            dead:false, charging:false, charge:0, chargeCd:0, chargeState:'idle' },   /* PT1.2: the charge state machine — idle/pressed/charging/full (transient, never serialized) */
    allies: {
      king:     { id:'king',     lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
      necro:    { id:'necro',    lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
      archer:   { id:'archer',   lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
      mage:     { id:'mage',     lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
      engineer: { id:'engineer', lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
      cleric:   { id:'cleric',   lvl:0, cd:0, hp:0, max:0, mana:0, manaMax:0, dead:false, hurtT:0, dpsWin:0, hpsWin:0 },
    },
    /* PT4: raid party slot order — slot 1 (index 0) is the FRONT line.
       Defaults: 1 pet · 2 knight · 3 hero · 4 archer · 5 mage · 6 engineer · 7 healer. */
    raid: { order: [null, null, 'hero', null, null, null, null], petType: null, petSwapCd: 0, petsUnlocked: {} },   /* PT2: companions are bought, not granted */
    enemies: [], queue: [], coins: [], arrows: [], bombs: [], parts: [], floats: [],
    chest: null, gd20: null, gd20Next: now() + {{balance.golden_d20.first_spawn_s}} * 1000,
    buffs: [],
    /* PT1.9: the raid satchel — run-scoped consumables (health/mana potions).
       Bosses drop them mid-delve; unused flasks are lost when the delve ends
       (the roguelite stake — only trophies bank forever). Serialized with the
       floor-boundary snapshot; clampInv() ([SEC-14]) guards every resume. */
    inv: { hp: 0, mp: 0 },
    bossBar: null, shake: 0, snapshotOk: true, startedAt: now(), endedBy: null,
    phaseKills: 0, phaseTarget: 0, nextBuffQueue: (opts && opts.nextBuffs) || [],
  };
  Run = r;
  if (opts && opts.snapshot) applySnapshot(opts.snapshot);
  else {
    if (Meta.perks.owner) { r.shop.blade = 1; r.gold += 60; }
    recalcRun(); r.hero.hp = r.hero.max;
  }
  recalcRun(); r.hero.hp = Math.min(r.hero.hp || r.hero.max, r.hero.max);
  if (!(opts && opts.snapshot)) r.hero.mana = r.hero.manaMax;   // fresh runs start full; snapshots keep saved mana
  syncHeroX();
  /* PT2: no free starter companion — pets are unlocked at the Dungeon Merchant */
  Bg.enter(r.floor, true);   // biome init (silent — banners fire on band changes)
  checkFullParty();   /* PT1.10: a resumed delve may already field the full company
                          (fresh runs are a no-op — nobody is hired yet) */
  beginPhase();
  return r;
}

/* derived multipliers from perks + augments + buffs */
function recalcRun() {
  /* PT4: boons stack — every calc below scales with the number of copies owned */
  const r = Run, P = Meta.perks, cnt = id => r.augments.reduce((s, x) => s + (x === id ? 1 : 0), 0);
  const buffMult = (key) => r.buffs.reduce((m, b) => m * (b[key] || 1), 1);
  const c = r.calc = {};
  c.clickBase  = {{balance.hero.base_click_dmg}} + (r.shop.blade || 0) + statMod(r.stats.STR);
  c.dmgMult    = (P.hardened ? 1.15 : 1) * (1 + 0.25 * cnt('dual')) * buffMult('dmgMult');
  c.critT      = clamp({{balance.crit.range_max}} - statMod(r.stats.DEX) - (P.overclock ? 1 : 0) - cnt('loaded')
                       - r.buffs.reduce((s, b) => s + (b.critPlus || 0), 0), {{balance.crit.range_min}}, {{balance.crit.range_max}});
  c.critMult   = {{balance.crit.base_mult}} + (P.ascendant ? 1 : 0) + 3 * cnt('archfiend');
  c.critDmgMult= c.critMult * (1 + 0.2 * cnt('savage'));
  c.fumbleIgnore = (P.lucky ? 0.5 : 0) + 0.5 * cnt('luck');
  if (c.fumbleIgnore > 0.9) c.fumbleIgnore = 0.9;
  const steadyN = cnt('steady');
  c.comboWindow = steadyN ? Math.min(6, 3 * steadyN) : {{balance.combat.combo_window_s}};
  c.goldMult    = (1 + 0.2 * cnt('tongue')) * buffMult('goldMult');
  c.allyDmg     = (P.commander ? 1.25 : 1) * (1 + 0.25 * cnt('pierce')) * buffMult('allyMult');
  c.allySpeed   = (1 + 0.25 * (P.quickdraw || 0)) * (1 + 0.5 * cnt('economy')) * buffMult('allySpeed');
  c.merchantMult= Math.max(0.25, 1 - 0.25 * cnt('chrono'));
  c.maxHp       = {{balance.hero.base_hp}} + (r.shop.guard || 0) * 15 + statMod(r.stats.CON) * 5 + 60 * cnt('resolve');
  c.clericMult  = 1 + cnt('heartsurg');
  c.fireballN   = cnt('fireball');   // crit splash (hero mana: 15 per proc)
  c.vampN       = cnt('vamp');       // crit lifesteal (hero mana: 12 per proc)
  c.foeDmg      = buffMult('foeDmg');
  const prevMax = r.hero.max || c.maxHp;
  if (c.maxHp !== prevMax) { r.hero.hp += (c.maxHp - prevMax); }
  r.hero.max = c.maxHp;
  r.hero.hp = clamp(r.hero.hp, 0, c.maxHp);
  r.hero.manaMax = {{balance.hero.mana_base}} + 10 * heroLevel(r);
  r.hero.mana = clamp((r.hero.mana === undefined ? r.hero.manaMax : r.hero.mana), 0, r.hero.manaMax);
}
function heroLevel(r) {
  return scoresLevel(r.stats);   /* PT1.6: one formula, one place — [SEC-14] */
}

/* ═══ PT4 RAID PARTY — 7 slots, slot 1 is the front line ═══
   Slot map (member centre X on the 640×360 stage, front→back):
   1:x256 · 2:x218 · 3:x180 · 4:x142 · 5:x104 · 6:x66 · 7:x28
   Foes stop 44px right of a slot's member, fight them, then move on
   to the next occupied slot (skipping empty ones) toward slot 7. */
const SLOT_X = {{layout.raid_slots.x}};   /* PT2: 42px spacing — party members stop clipping through each other */
const ALLY_KEYS = ['king', 'necro', 'archer', 'mage', 'engineer', 'cleric'];
const DEF_SLOT  = {{layout.raid_slots.defaults}};
const RAID_ROLES = {
  hero:     { icon:gi('{{characters.hero.icon}}'), name:'{{characters.hero.name}}' },
  necro:    { icon:gi('{{characters.necro.icon}}'), name:'{{characters.necro.role}}' },
  king:     { icon:gi('{{characters.king.icon}}'), name:'{{characters.king.role}}' },
  archer:   { icon:gi('{{characters.archer.icon}}'), name:'{{characters.archer.role}}' },
  mage:     { icon:gi('{{characters.mage.icon}}'), name:'{{characters.mage.role}}' },
  engineer: { icon:gi('{{characters.engineer.icon}}'), name:'{{characters.engineer.role}}' },
  cleric:   { icon:gi('{{characters.cleric.icon}}'), name:'{{characters.cleric.role}}' },
};
/* ═══ PT2 PETS — bought at the Dungeon Merchant, one active companion per raid ═══
   The companion slot holds ONE pet at a time. Swapping is a LIVING-pet
   operation; reviving a defeated pet is a separate, cooldown-gated re-summon.
   Pets do NOT auto-revive between floors. */
const PETS = {
  /* PT2 balance pass + unlock progression: companions are no longer granted —
     each is bought at the Dungeon Merchant behind its own requirement. */
  wolf:    { id:'wolf',    name:'{{pets.wolf.name}}',      icon:gi('wolf'),   spr:'{{pets.wolf.sprite}}',  owner:'hero',
             hpB:{{pets.wolf.hp}},  hpP:{{pets.wolf.hp_per_level}}, dmgB:{{pets.wolf.dmg}}, dmgP:{{pets.wolf.dmg_per_level}}, atkCd:{{pets.wolf.atk_cd}}, mana:8,  tag:'offense · fast single-target bites',
             cost:{{pets.wolf.cost}}, reqTxt:'{{pets.wolf.requires}}' },
  golem:   { id:'golem',   name:'{{pets.golem.name}}',    icon:gi('golem'), spr:'{{pets.golem.sprite}}', owner:'engineer',
             hpB:{{pets.golem.hp}}, hpP:{{pets.golem.hp_per_level}}, dmgB:{{pets.golem.dmg}},  dmgP:{{pets.golem.dmg_per_level}}, atkCd:{{pets.golem.atk_cd}}, mana:6,  tag:'defense · soaks the front line',
             cost:{{pets.golem.cost}}, reqTxt:'{{pets.golem.requires}}' },
  phantom: { id:'phantom', name:'{{pets.phantom.name}}', icon:gi('ghost'), spr:'{{pets.phantom.sprite}}',   owner:null,
             hpB:{{pets.phantom.hp}},  hpP:{{pets.phantom.hp_per_level}}, dmgB:{{pets.phantom.dmg}},  dmgP:{{pets.phantom.dmg_per_level}}, atkCd:{{pets.phantom.atk_cd}}, mana:10, tag:'spectre · steady pressure',
             cost:{{pets.phantom.cost}}, reqTxt:'{{pets.phantom.requires}}' },
};
function petReqMet(type) {   // PT2: each companion waits for its own milestone
  const r = Run; if (!r) return false;
  if (type === 'wolf')    return heroLevel(r) >= 2;
  if (type === 'golem')   return r.allies.engineer.lvl >= 3;
  if (type === 'phantom') return heroLevel(r) >= 4 && augCount('necro') >= 1;
  return false;
}
const SPECIALS = {
  /* PT2 cooldown overhaul: every class ability sits on a 90s base cooldown,
     trimmed by the wielder's level (−2.5%/level, cap −25%), the Battle
     Cadence & Quickened Sigils boons, and the Battle Fervor buff (ticks 2×). */
  king:     { name:'{{specials.king.name}}',    icon:gi('shield'),    cd:{{balance.cooldowns.base}}, mana:{{specials.king.mana}}, desc:'−50% party damage taken for 6s' },
  archer:   { name:'{{specials.archer.name}}',     icon:gi('bow'),       cd:{{balance.cooldowns.base}}, mana:{{specials.archer.mana}}, desc:'a volley strikes every foe on the field' },
  cleric:   { name:'{{specials.cleric.name}}',      icon:gi('heal'),      cd:{{balance.cooldowns.base}}, mana:{{specials.cleric.mana}}, desc:'heals the whole party at once' },
  mage:     { name:'{{specials.mage.name}}',    icon:gi('explosion'), cd:{{balance.cooldowns.base}}, mana:{{specials.mage.mana}}, desc:'a crimson detonation on the front rank' },
  engineer: { name:'{{specials.engineer.name}}',   icon:gi('bomb'),      cd:{{balance.cooldowns.base}}, mana:{{specials.engineer.mana}}, desc:'a double-strength bomb, wide blast' },
  necro:    { name:'{{specials.necro.name}}',icon:gi('paw'),       cd:{{balance.cooldowns.base}}, mana:{{specials.necro.mana}}, desc:'the pet unleashes a frenzied strike (re-summons when fallen)' },
};
function abilityCd(id, m) {   // PT2: the effective cooldown after every reduction
  const lvl = (m && m.lvl) || 1;
  const lvlCut = Math.min({{balance.cooldowns.level_cut_cap}}, {{balance.cooldowns.level_cut}} * Math.max(0, lvl - 1));
  const cd = SPECIALS[id].cd * (1 - lvlCut) * Math.pow({{balance.cooldowns.battle_cadence_mult}}, augCount('tempo')) * Math.pow({{balance.cooldowns.quickened_mult}}, augCount('quickened'));
  return Math.max({{balance.cooldowns.floor}}, Math.round(cd));
}
/* PT3: the Hero's charged attack joins the 90s cooldown economy — base 90s,
   −2.5%/level (cap −25%), Battle Cadence −15%/stack, Quickened Sigils −25%/stack,
   never below 12s; Battle Fervor makes it tick 2× faster. */
function heroChargeCd() {
  const lvl = (Run && Run.hero && heroLevel(Run)) || 1;
  const lvlCut = Math.min({{balance.cooldowns.level_cut_cap}}, {{balance.cooldowns.level_cut}} * Math.max(0, lvl - 1));
  const cd = {{balance.cooldowns.base}} * (1 - lvlCut) * Math.pow({{balance.cooldowns.battle_cadence_mult}}, augCount('tempo')) * Math.pow({{balance.cooldowns.quickened_mult}}, augCount('quickened'));
  return Math.max({{balance.cooldowns.floor}}, Math.round(cd));
}
function heroChargeCdSpeed() {
  const r = Run; if (!r) return 1;
  return r.buffs.reduce((m, b) => m * (b.cdSpeed || 1), 1);
}
/* ── PT1.3 Part B: the passive-ability framework ────────────────────
   ACTIVE abilities — the six class specials above (SPECIALS) and the hero's
   charged strike — are player-triggered, sit on an explicit cooldown
   (abilityCd/heroChargeCd) and land tactical effects: buttons in the party
   HUD, mana paid on cast. PASSIVE abilities are their mirror image:
     · automatically triggered — no button, no key, no mana bar
     · condition-based — a `when(run)` predicate, evaluated every combat tick
     · optional internal cooldown — `icd` seconds between fires (0 = ungated)
   A passive is ONE registry entry below: { id, owner, when, fire, icd }.
     owner: 'hero' | an ALLY_KEYS member | null (the raid itself) — the
            passive only ticks while its owner stands (hired & not dead).
     when(r): the trigger condition.      fire(r): the effect.
   The class-passive EXPANSION is deferred by the plan (its own design and
   balancing milestone) — this framework is the reusable surface it plugs
   into; the migrated entry below proves it end-to-end on live behavior. */
const PASSIVES = {
  /* The Cleric's oath triage — PT1.3: migrated verbatim from the updateRun
     ally loop (same condition, same effect, same frame). While the
     resurrection mana-debt lasts (mana below 100% after raising the fallen),
     the Cleric will not heal; the lock releases the moment the bar is full. */
  cleric_triage: {
    name: "The Cleric's Oath", owner: 'cleric', icd: 0,
    when(r) { const c = r.allies.cleric; return !!(c.resLock && c.mana >= c.manaMax); },
    fire(r) {
      const c = r.allies.cleric; c.resLock = false;
      logLine(`${gi('heal')} The {{characters.cleric.role}}'s mana is whole again — healing resumes.`, 'text-emerald-300');
    },
  },
};
function passiveOwnerDown(p) {   // the owner gate: a passive never ticks for the fallen or unhired
  if (!Run) return true;
  if (!p.owner) return false;
  if (p.owner === 'hero') return Run.hero.dead;
  const m = Run.allies[p.owner];
  return !m || m.lvl <= 0 || m.dead;
}
function updatePassives(dt) {   // called from updateRun — ticks every frame, before the units act
  if (!Run || Run.endedBy) return;
  for (const p of Object.values(PASSIVES)) {
    if ((p._cd || 0) > 0) { p._cd -= dt; continue; }
    if (passiveOwnerDown(p)) continue;
    if (p.when(Run)) { p.fire(Run); p._cd = p.icd || 0; }
  }
}
function petDef() { return PETS[(Run && Run.raid && Run.raid.petType)] || PETS.wolf; }
function petLvlOf() {
  const t = Run.raid.petType;
  if (t === 'golem') return Math.max(1, Run.allies.engineer.lvl);
  if (t === 'phantom') return Math.max(1, augCount('necro'));
  return Math.max(1, heroLevel(Run));
}
function petsAvailable() {   // PT2: unlocked (bought at the merchant) & owner standing → summonable
  const r = Run, out = [];
  const u = r.raid.petsUnlocked || {};
  if (u.wolf && r.hero.hp > 0 && !r.hero.dead) out.push('wolf');
  const eng = r.allies.engineer;
  if (u.golem && eng.lvl > 0 && !eng.dead && eng.hp > 0) out.push('golem');
  if (u.phantom && augCount('necro') > 0) out.push('phantom');
  return out;
}
function summonPet(type, silent) {
  const r = Run; if (!r || !type || !PETS[type]) return false;
  const m = r.allies.necro;
  if (!r.raid.petsUnlocked || !r.raid.petsUnlocked[type]) return false;   // PT2: purchased companions only
  r.raid.petType = type;
  m.lvl = petLvlOf();
  const d = PETS[type];
  m.max = d.hpB + d.hpP * (m.lvl - 1) + 4 * r.floor;
  m.hp = m.max; m.dead = false;
  m.manaMax = 60 + 20 * m.lvl; m.mana = m.manaMax;
  m.cd = 0; if (!m.spCd) m.spCd = 0;
  assignSlot('necro');
  if (!silent) {
    logLine(`${d.icon} <b>${d.name}</b> answers the call — ${d.tag}.`, 'text-lime-300');
    AudioSys.play('upgrade', 1.25);
  }
  if (typeof UI !== 'undefined' && UI.raid) UI.raid();
  checkFullParty();   /* PT1.10: a companion answering can complete the company */
  return true;
}
function swapPet(dir) {   // cycle available pets; LIVING pet only (never bypasses death)
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const m = r.allies.necro;
  if (m.lvl <= 0) return;
  if (m.dead) { UI.toast('The companion has fallen — re-summon it first.', 'danger'); return; }
  if (r.raid.petSwapCd > 0) { UI.toast('The companion slot needs a moment (' + Math.ceil(r.raid.petSwapCd) + 's).', 'info'); return; }
  const av = petsAvailable(); if (av.length < 2) return;
  const i = av.indexOf(r.raid.petType);
  const next = av[(i + dir + av.length) % av.length];
  summonPet(next);
  r.raid.petSwapCd = {{balance.pets.swap_cd_s}};
}
function resummonPet() {   // revive the defeated companion (separate from swapping)
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const m = r.allies.necro;
  if (m.lvl <= 0 || !m.dead) return;
  if ((m.summonCd || 0) > 0) { UI.toast('The whistle is still echoing (' + Math.ceil(m.summonCd) + 's).', 'info'); return; }
  summonPet(r.raid.petType);
  m.summonCd = {{balance.pets.resummon_cd_s}};
  logLine(`${gi('paw')} <b>${petDef().name}</b> is called back from the beyond!`, 'text-lime-300');
  AudioSys.play('upgrade', 1.15);
}
function triggerSpecial(id) {
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  if (id === 'necro' && r.allies.necro.dead) { resummonPet(); UI.raid(); return; }   // the pet's button doubles as its re-summon
  const m = (id === 'hero') ? r.hero : r.allies[id];
  const sp = SPECIALS[id];
  if (!m || !sp || m.dead || (m.spCd || 0) > 0) return;
  if (id !== 'necro' && m.lvl <= 0) return;
  if ((m.mana || 0) < sp.mana) { UI.toast(`${sp.name} — not enough mana.`, 'info'); return; }
  const c = r.calc;
  const front = frontHostile(r);   /* PT1.3: the targeting ladder — ordinary foes before Mimics; a plain chest is not a foe */
  const noTarget = () => { m.mana += sp.mana; m.spCd = 0; UI.toast('No foes in sight.', 'info'); return; };
  m.mana -= sp.mana; m.spCd = abilityCd(id, m);   // PT2: 90s base, trimmed by level & cooldown boons
  if (id === 'king') {            // Shield Wall: the party takes half damage for 6s
    const wall = { id:'wall', name:'{{specials.king.name}}', icon:gi('shield'), desc:'party takes −50% damage', foeDmg:0.5, until: now() + 6000 };
    r.buffs.push(wall);
    recalcRun();
    logBuffApplied(wall, `the {{characters.king.role}}'s oath`);   /* PT1.5: the canonical applied entry (name, effect, duration, source) replaces the ad-hoc line */
    r.shake = 5;
  } else if (id === 'archer') {   // Arrow Rain: every foe on the field
    if (!front) return noTarget();
    let hits = 0;
    for (const e of r.enemies) if (!e.dead) {
      const dmg = Math.max(2, Math.round((9 + 4 * (m.lvl - 1)) * 1.5 * c.allyDmg));
      dealDamage(e, dmg, false, null); m.dpsWin += dmg; hits++;
      spark(e.x, e.y - 40, '#bae6fd', 8);
    }
    logLine(`${gi('bow')} <b>{{specials.archer.name|upper}}!</b> ${hits} foe${hits === 1 ? '' : 's'} raked by silver shards.`, 'text-sky-300');
    r.shake = 4; AudioSys.play('archer', 0.8);
  } else if (id === 'cleric') {   // Mass Mend: the whole party
    let healed = 0;
    for (const mm of memberList()) if (!mm.dead && mm.hp < mm.max) healed += healMember(mm, Math.round((10 + 3 * (m.lvl - 1)) * c.clericMult + 2 * r.floor));
    m.hpsWin += healed;
    healOrb(slotXOf('cleric') || 28, WORLD.groundY - 40);
    logLine(`${gi('heal')} <b>{{specials.cleric.name|upper}}!</b> The party is stitched back together (+${healed}).`, 'text-emerald-300');
    AudioSys.play('gold', 1.05);
  } else if (id === 'mage') {     // Arcane Nova: detonation on the front rank
    if (!front) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2.5 * c.allyDmg));
    shockwave(front.x, WORLD.groundY - 12);
    spark(front.x, front.y - 40, '{{theme.colors.rose}}', 14);
    let hits = 0;
    for (const e of r.enemies) if (!e.dead && Math.abs(e.x - front.x) < 110) { dealDamage(e, dmg, false, null); m.dpsWin += dmg; hits++; }
    r.shake = 7; AudioSys.play('mage', 0.75);
    logLine(`${gi('explosion')} <b>{{specials.mage.name|upper}}!</b> ${hits} foe${hits === 1 ? '' : 's'} caught in crimson fire.`, 'text-fuchsia-300');
  } else if (id === 'engineer') { // Cluster Bomb: double charge, wide blast
    /* PT2 fix: with the field clear of foes a lone chest is a valid target —
       the Grenadier bombs it open instead of refusing ('No foes in sight').
       PT1.3: `front` is now the targeting ladder — a Mimic on the field is a
       hostile, so the bomb takes it (tier 2) before any chest (tier 3). */
    const chestOnly = !front && eligibleChest(r);
    if (!front && !chestOnly) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2 * c.allyDmg));
    const ex = slotXOf('engineer') || 40;
    r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front || chestOnly, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', txChest: !front && !!chestOnly, radius: 100 });
    AudioSys.play('engi', 0.88);
    logLine(`${gi('bomb')} <b>{{specials.engineer.name|upper}}!</b> A double charge arcs toward the horde.`, 'text-amber-300');
  } else if (id === 'necro') {    // Companion Surge: frenzied strike
    const tgt = front || eligibleChest(r);   /* PT1.3: ladder — Mimic before chest */
    if (!tgt) return noTarget();
    const d = petDef();
    const dmg = Math.max(2, Math.round((d.dmgB + d.dmgP * (m.lvl - 1)) * 3 * c.allyDmg));
    m.animT = 0; m.lungeT = 0.3;
    if (tgt === r.chest) { hitChest(); spark(tgt.x, tgt.y - 26, '{{theme.colors.combo}}', 10); }
    else { dealDamage(tgt, dmg, false, null); m.dpsWin += dmg; spark(tgt.x, tgt.y - 30, '{{theme.colors.combo}}', 10); }
    logLine(`${gi('paw')} <b>${d.name.toUpperCase()} SURGE!</b> A frenzied strike lands.`, 'text-lime-300');
    AudioSys.play('swing', 1.2);
  }
  UI.raid(); UI.hud();
}
const ALLY_BASE_HP  = { king: {{characters.king.base_hp}}, necro: 45, archer: {{characters.archer.base_hp}}, mage: {{characters.mage.base_hp}}, engineer: {{characters.engineer.base_hp}}, cleric: {{characters.cleric.base_hp}} };
const ALLY_HP_PER   = { king: {{characters.king.hp_per_level}},  necro: 12, archer: {{characters.archer.hp_per_level}}, mage: {{characters.mage.hp_per_level}}, engineer: {{characters.engineer.hp_per_level}}, cleric: {{characters.cleric.hp_per_level}} };
const ALLY_MANA_COST = { archer: {{characters.archer.attack_mana}}, mage: {{characters.mage.attack_mana}}, engineer: {{characters.engineer.attack_mana}}, king: {{characters.king.attack_mana}}, cleric: {{characters.cleric.attack_mana}}, necro: 10 };
function syncHeroX() { WORLD.heroX = SLOT_X[Run.raid.order.indexOf('hero')] || {{layout.world.hero_x_default}}; }
function slotXOf(id) { const i = Run.raid.order.indexOf(id); return (i < 0) ? null : SLOT_X[i]; }
function augCount(id) { return Run ? Run.augments.reduce((s, x) => s + (x === id ? 1 : 0), 0) : 0; }
function initAllyCombat(k, lvl) {
  const m = Run.allies[k];
  const fresh = !m.max;                      // first time standing up (hp starts at 0 in newRun)
  if (k === 'necro') {                       // PT5: companions carry their own per-type stats
    const d = PETS[Run.raid.petType] || PETS.wolf;
    m.max = d.hpB + d.hpP * (lvl - 1) + 4 * Run.floor;
    if (fresh || m.hp === undefined || m.hp <= 0 || m.hp > m.max) m.hp = m.max;
    m.dead = false;
    m.manaMax = 60 + 20 * lvl;
    if (m.mana === undefined || m.mana > m.manaMax) m.mana = m.manaMax;
    if (!m.dpsWin) m.dpsWin = 0;
    if (!m.hpsWin) m.hpsWin = 0;
    return;
  }
  m.max = ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (lvl - 1) + 6 * Run.floor;
  if (m.dead || fresh || m.hp === undefined || m.hp <= 0 || m.hp > m.max) m.hp = m.max;
  m.dead = false;
  m.manaMax = 60 + 20 * lvl;
  if (m.mana === undefined || m.mana > m.manaMax) m.mana = m.manaMax;
  if (!m.spCd) m.spCd = 0;
  if (!m.dpsWin) m.dpsWin = 0;
  if (!m.hpsWin) m.hpsWin = 0;
}
function assignSlot(id) {
  const o = Run.raid.order;
  if (o.includes(id)) return o.indexOf(id);
  let s = (DEF_SLOT[id] !== undefined) ? DEF_SLOT[id] : 6;
  if (o[s] == null) { o[s] = id; return s; }
  for (let d = 1; d < 7; d++) for (const t of [s + d, s - d]) {
    if (t >= 0 && t < 7 && o[t] == null) { o[t] = id; return t; }
  }
  return -1; // full party (hero + 6 allies = 7) — never happens
}
function memberList() {  // hero + hired allies, .slot synced to the current order
  const r = Run, out = [];
  const hm = r.hero; hm.id = 'hero'; hm.hero = true; hm.slot = r.raid.order.indexOf('hero');
  out.push(hm);
  for (const k of ALLY_KEYS) { const m = r.allies[k]; m.id = k; if (m.lvl > 0) { m.slot = r.raid.order.indexOf(k); out.push(m); } }
  return out;
}
function raidFrontMember() {  // frontmost occupied slot with a living member
  const r = Run, o = r.raid.order;
  for (let s = 0; s < 7; s++) {
    const id = o[s]; if (!id) continue;
    if (id === 'hero') { if (r.hero.hp > 0) return { m: r.hero, id, stopX: SLOT_X[s] + {{layout.raid_slots.foe_stop_offset}} }; continue; }
    const m = r.allies[id];
    if (m && m.lvl > 0 && !m.dead && m.hp > 0) return { m, id, stopX: SLOT_X[s] + {{layout.raid_slots.foe_stop_offset}} };
  }
  return null;
}
function moveMember(id, dir) {  // dir -1 = toward slot 1 (front), +1 = toward slot 7 (back)
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const o = r.raid.order;
  const s = o.indexOf(id); if (s < 0) return;
  const t = s + dir; if (t < 0 || t > 6) return;
  const other = o[t];
  o[t] = id; o[s] = other || null;
  syncHeroX();
  UI.raid(); UI.hud();
  logLine(`${RAID_ROLES[id].icon} <b>${RAID_ROLES[id].name}</b> moves to raid slot ${t + 1}${other ? ` — swaps with ${RAID_ROLES[other].name}` : ''}.`, 'text-stone-300');
  AudioSys.play('upgrade', 1.35);
}
function moveMemberTo(id, toSlot) {   // PT2: drag & drop — swap into an occupied slot, glide into an empty one
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const o = r.raid.order;
  const from = o.indexOf(id); if (from < 0 || toSlot < 0 || toSlot > 6 || toSlot === from) return;
  const other = o[toSlot];
  o[toSlot] = id;
  o[from] = other || null;
  syncHeroX();
  UI.raid(); UI.hud();
  logLine(`${RAID_ROLES[id].icon} <b>${RAID_ROLES[id].name}</b> takes raid slot ${toSlot + 1}${other ? ` — swaps with ${RAID_ROLES[other].name}` : ''}.`, 'text-stone-300');
  AudioSys.play('upgrade', 1.35);
}
/* PT2: click-hold-drag reordering on the party rail (pointer events; a 220ms
   hold arms the drag, a quick flick is ignored so taps stay harmless). */
function initRaidDrag() {
  const rail = document.getElementById('party-hud');
  if (!rail || rail._dragInit) return;
  rail._dragInit = true;
  let drag = null;
  rail.addEventListener('pointerdown', ev => {
    const card = ev.target.closest('.ph-card[data-rc]');
    if (!card || !Run || Run.endedBy || UI.modalOpen) return;
    if (ev.target.closest('.pa-btn, .ph-ab, .ph-swap')) return;   // the buttons keep their clicks
    drag = { id: card.dataset.rc, card, t0: now(), x0: ev.clientX, y0: ev.clientY, held: false, pt: ev.pointerId, over: null };
    try { card.setPointerCapture(ev.pointerId); } catch (e) {}
    ev.preventDefault();
  });
  rail.addEventListener('pointermove', ev => {
    if (!drag || ev.pointerId !== drag.pt) return;
    const dx = ev.clientX - drag.x0, dy = ev.clientY - drag.y0;
    if (!drag.held) {
      if (now() - drag.t0 < 220) { if (Math.hypot(dx, dy) > 14) drag = null; return; }   // a quick flick, not a hold
      drag.held = true;
      drag.card.classList.add('dragging');
    }
    drag.card.style.transform = `translate(${dx}px, ${dy}px)`;
    const over = document.elementsFromPoint(ev.clientX, ev.clientY)
      .map(el => el.closest ? el.closest('.ph-card') : null)
      .find((el, i, arr) => el && el !== drag.card && arr.indexOf(el) === i);
    rail.querySelectorAll('.droptarget').forEach(el => el.classList.remove('droptarget'));
    if (over) over.classList.add('droptarget');
    drag.over = over || null;
  });
  const finish = ev => {
    if (!drag || (ev && ev.pointerId !== drag.pt)) return;
    const d = drag; drag = null;
    d.card.classList.remove('dragging');
    d.card.style.transform = '';
    rail.querySelectorAll('.droptarget').forEach(el => el.classList.remove('droptarget'));
    if (d.held && d.over) {
      const to = parseInt(d.over.dataset.slot, 10);
      if (!isNaN(to)) moveMemberTo(d.id, to);
    }
  };
  rail.addEventListener('pointerup', finish);
  rail.addEventListener('pointercancel', finish);
}

function reviveParty() {
  /* PT5 floor transition — the living bind wounds; the fallen STAY fallen.
     Resurrection belongs to the Cleric alone: at the start of the next floor a
     living Cleric raises every fallen party member for 100% of their mana, and
     cannot heal again until the mana bar climbs back to full. Pets are never
     raised this way — a defeated companion must be re-summoned at its slot. */
  const r = Run;
  for (const k of ALLY_KEYS) {
    const m = r.allies[k]; if (m.lvl <= 0) continue;
    m.max = (k === 'necro')
      ? ((PETS[r.raid.petType] || PETS.wolf).hpB + (PETS[r.raid.petType] || PETS.wolf).hpP * (m.lvl - 1) + 4 * r.floor)
      : (ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (m.lvl - 1) + 6 * r.floor);
    if (!m.dead) m.hp = Math.min(m.max, m.hp + Math.round(m.max * 0.5));
    m.manaMax = 60 + 20 * m.lvl;
    m.mana = Math.min(m.manaMax, m.mana || 0);   // mana persists across floors (no free refill)
  }
  const cl = r.allies.cleric;
  if (cl && cl.lvl > 0 && !cl.dead && cl.hp > 0) {
    const fallen = [];
    if (r.hero.dead) fallen.push('hero');
    for (const k of ALLY_KEYS) if (k !== 'cleric' && k !== 'necro' && r.allies[k].lvl > 0 && r.allies[k].dead) fallen.push(k);
    if (fallen.length) {
      for (const f of fallen) {
        if (f === 'hero') { r.hero.dead = false; r.hero.hp = r.hero.max; }
        else { r.allies[f].dead = false; r.allies[f].hp = r.allies[f].max; }
      }
      cl.mana = 0; cl.resLock = true;   // 100% mana spent; no healing until the bar is full again
      logLine(`${gi('heal')} <b>The {{characters.cleric.name}} RAISES THE FALLEN</b> — ${fallen.map(id => RAID_ROLES[id].name).join(', ')} stand again! The {{characters.cleric.role}}'s mana is fully spent.`, 'text-fuchsia-300');
      UI.toast(`${gi('heal')} The {{characters.cleric.role}} resurrects ${fallen.length > 1 ? 'the fallen' : RAID_ROLES[fallen[0]].name} — mana drained!`, 'pris');
      AudioSys.play('upgrade', 1.1);
      /* PT1.10: the Cleric's signature deed — the Hero raised from death */
      if (fallen.indexOf('hero') >= 0) awardAchv('hero_resurrected');
    }
  }
}
function damageMember(m, d) {  // foes hit whoever holds the slot they stopped at
  const r = Run; if (!m || m.dead || r.endedBy) return;
  if (m.hero) { damageHero(d); return; }
  const dmg = Math.max(1, Math.round(d * r.calc.foeDmg));
  const x = (m.slot != null && SLOT_X[m.slot] != null) ? SLOT_X[m.slot] : {{layout.world.hero_x_default}};
  m.hp -= dmg; m.hurtT = 0.25;
  r.shake = Math.min(8, 2 + dmg / 6);
  addFloat(x + R(-4, 8), WORLD.groundY - 78, `-${dmg}`, '{{theme.colors.damage}}', false, 0.8, 11);
  spark(x, WORLD.groundY - 34, '{{theme.colors.wound}}', 3);
  AudioSys.play('swing', 0.5);
  if (m.hp <= 0) {
    m.hp = 0; m.dead = true;
    logLine(`${gi('skull')} <b>${RAID_ROLES[m.id].name} falls guarding slot ${m.slot + 1}!</b> The line must hold…`, 'text-red-300');
    UI.toast(`${RAID_ROLES[m.id].icon} ${RAID_ROLES[m.id].name} has fallen!`, 'danger');
  }
  UI.hud();
}
function healMember(m, amt) {
  if (!m || m.dead || m.hp >= m.max) return 0;
  if (m.hero) { const before = m.hp; healHero(amt); return m.hp - before; }
  const healed = Math.min(amt, m.max - m.hp);
  m.hp += healed;
  const x = (m.slot != null && SLOT_X[m.slot] != null) ? SLOT_X[m.slot] : {{layout.world.hero_x_default}};
  addFloat(x, WORLD.groundY - 84, `+${healed}`, '{{theme.colors.heal}}', false, 0.8, 10);
  UI.hud();
  return healed;
}

function applySnapshot(s) {
  const r = Run;
  r.floor = s.floor; r.phase = 1; r.gold = s.gold;
  r.shop = s.shop || {}; r.augments = s.augments || [];
  r.stats = Object.assign({ STR:10, DEX:10, CON:10, CHA:10 }, s.stats);
  /* PT1.6: a delve parked before an allocation resumes with everything
     granted since — boon gains ride inside s.stats; the allocation delta
     is Meta.attrs minus the attrBase frozen at snapshot time. Pre-PT1.6
     snapshots carry no attrBase and take no delta (no build existed). */
  if (s.attrBase) {
    for (const k of ATTR_KEYS) r.stats[k] += Meta.attrs[k] - s.attrBase[k];
  }
  r.kills = s.kills || 0; r.crits = s.crits || 0; r.fumbles = s.fumbles || 0;
  r.bossKills = s.bossKills || 0; r.bestCombo = s.bestCombo || 0;
  for (const a of ['archer','king','cleric','mage','engineer']) r.allies[a].lvl = (s.allies && s.allies[a]) || 0;
  // PT5: companion slot — saved pet type; legacy Necromancy runs keep their phantom
  r.raid.petType = s.petType || (augCount('necro') ? 'phantom' : null);
  r.allies.necro.lvl = s.petType ? 1 : augCount('necro');
  // PT2: companion unlocks persist; older snapshots keep whatever pet they had fielded
  r.raid.petsUnlocked = Object.assign({}, s.petsUnlocked || {});
  if (s.petType && r.allies.necro.lvl > 0) r.raid.petsUnlocked[s.petType] = true;
  // PT4: raid layout + per-ally combat state
  const so = s.raidOrder;
  r.raid.order = (Array.isArray(so) && so.length === 7 && so.indexOf('hero') >= 0) ? so.slice() : [null, null, 'hero', null, null, null, null];
  for (const k of ALLY_KEYS) {
    const m = r.allies[k];
    if (m.lvl > 0) {
      initAllyCombat(k, m.lvl);
      assignSlot(k);
      const st = s.allyState && s.allyState[k];
      if (st) {
        m.hp = clamp((st.hp === undefined) ? m.max : st.hp, 0, m.max);
        m.mana = clamp((st.mana === undefined) ? m.manaMax : st.mana, 0, m.manaMax);
        m.dead = !!st.dead;
      }
    } else { m.dead = false; m.hp = 0; }
  }
  r.hero.hp = s.hp;
  r.hero.mana = (s.heroMana === undefined) ? 9999 : s.heroMana;   // clamped by recalcRun
  /* PT1.9: the satchel rides the snapshot — a parked delve resumes with the
     flasks it banked at the floor boundary (old-format snapshots predate the
     satchel and adopt an empty one; tampered counts clamp to 0..stack_max). */
  r.inv = clampInv(s.inv);
  recalcRun();
  syncHeroX();
}
function serializeRun() {
  const r = Run;
  const allyState = {};
  for (const k of ALLY_KEYS) { const m = r.allies[k]; if (m.lvl > 0) allyState[k] = { hp: Math.max(0, m.hp), mana: m.mana || 0, dead: !!m.dead }; }
  return {
    floor:r.floor, gold:r.gold, shop:r.shop, augments:r.augments, stats:r.stats,
    attrBase: { STR:Meta.attrs.STR, DEX:Meta.attrs.DEX, CON:Meta.attrs.CON, CHA:Meta.attrs.CHA },   /* PT1.6: the build at snapshot time — resume re-applies any later allocation */
    kills:r.kills, crits:r.crits, fumbles:r.fumbles, bossKills:r.bossKills, bestCombo:r.bestCombo,
    allies:{ archer:r.allies.archer.lvl, king:r.allies.king.lvl, cleric:r.allies.cleric.lvl, mage:r.allies.mage.lvl, engineer:r.allies.engineer.lvl },
    raidOrder: r.raid.order.slice(), allyState, heroMana: r.hero.mana || 0, petType: r.raid.petType || null,
    petsUnlocked: Object.assign({}, r.raid.petsUnlocked || {}),
    inv: { hp: r.inv.hp, mp: r.inv.mp },   /* PT1.9: the satchel — potions persist with the floor-boundary snapshot */
    hp:Math.max(1, r.hero.hp), startedAt:r.startedAt, nextBuffQueue:r.nextBuffQueue,
  };
}

