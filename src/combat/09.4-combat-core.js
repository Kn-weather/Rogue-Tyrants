// [SEC-09.4] MONSTERS & COMBAT · CORE JS · click core, damage, coins, allies, AI, run end
/* ── click attack (the clicker core) ───────────────────────────── */
function heroAttack(target) {
  const r = Run, t = now();
  if (r.hero.dead || r.hero.stunUntil > t || r.clickThrottle > 0 || !target || target.dead) return;
  r.clickThrottle = 0.25;
  r.clickCount++;
  r.hero.anim = 'attack'; r.hero.animT = 0;
  const roll = d20();
  const every10 = Meta.perks.overclock && r.clickCount % 10 === 0;
  const allCrit = r.buffs.some(b => b.allCrit);
  const isCrit = every10 || allCrit || roll >= r.calc.critT;
  const isFumble = roll === 1 && !isCrit && rnd() >= r.calc.fumbleIgnore;
  const sm = statMod;

  if (isFumble) {
    r.fumbles++; r.combo = 0;
    r.hero.stunUntil = t + Math.max(0.3, 0.9 - statMod(r.stats.CON) * 0.06) * 1000;
    r.floats.push({ x: WORLD.heroX, y: WORLD.groundY - 60, text:'FUMBLE!', color:'{{theme.colors.damage}}', crit:false, life:0.9, vy:-30 });
    addFloat(target.x, target.y - 66, 'd20(1)', '{{theme.colors.wound}}', false, 0.7, 8);
    logLine(`${gi('d20')} <b>Natural 1</b> — weapon tangled! Stunned.`, 'text-red-400');
    AudioSys.play('swing', 0.6);
    UI.hud();
    return;
  }
  const dmg = Math.max(1, Math.round(
    r.calc.clickBase * r.calc.dmgMult * (0.9 + (roll - 1) * 0.033) * (isCrit ? r.calc.critDmgMult : 1)
  ));
  dealDamage(target, dmg, isCrit, roll);
  r.hero.dpsWin += dmg;                       // PT4: rolling hero DPS window
  if (isCrit) {
    r.crits++; Run.shake = 6;
    if (r.calc.fireballN > 0 && r.hero.mana >= 15) {     // mana-fuelled splash (stacks per copy)
      r.hero.mana -= 15;
      for (const e of r.enemies) if (e !== target && !e.dead) {
        const sd = Math.max(1, Math.round(dmg * 0.5 * r.calc.fireballN));
        dealDamage(e, sd, false, null, true);
        r.hero.dpsWin += sd;
      }
    }
    if (r.calc.vampN > 0 && r.hero.mana >= 12) {
      r.hero.mana -= 12;
      healHero(Math.round(r.hero.max * 0.05 * r.calc.vampN));
    }
  }
  // combo
  r.combo++; r.comboT = r.calc.comboWindow;
  r.bestCombo = Math.max(r.bestCombo, r.combo);
  AudioSys.play('swing', R(0.94, 1.08));
  UI.hud();
}

function dealDamage(e, dmg, isCrit, roll, silent) {
  if (e.dead) return;
  e.hp -= dmg; e.hurtT = 0.1;
  if (roll !== null && roll !== undefined && !silent)
    addFloat(e.x + R(-6, 6), e.y - 64, isCrit ? `${dmg}!` : String(dmg),
      isCrit ? '{{theme.colors.coin}}' : '{{theme.colors.white}}', isCrit, 0.8, isCrit ? 13 : 10);
  spark(e.x, e.y - 30, isCrit ? '{{theme.colors.coin}}' : '#e7e5e4', isCrit ? 10 : 5);
  if (e.hp <= 0) killEnemy(e);
}

function killEnemy(e) {
  const r = Run;
  e.dead = true; e.deathT = 0; e.state = 'die';
  r.kills++;
  if (e.type === 'boss') {
    r.bossKills++;
    AudioSys.play('boss_die');
    const total = Math.round((15 + 12 * r.floor) * r.calc.goldMult * (e.zone ? 2 : (e.major ? 1.5 : 1)));
    spawnCoinsBurst(total, e.x, e.y - 20, true);
    if (e.zone) {   // PT4: zone boss down → ZONE CLEARED before the new level map
      logLine(`${gi('crown')} <b>${(e.bname || 'THE ZONE BOSS').toUpperCase()} FALLS — ${Bg.cur().name} is cleared!</b> +${fmt(total)} gold.`, 'text-amber-300');
      UI.zoneClearedBanner();
      floorCleared(2400);
      awardAchv('zone_slayer');   /* PT1.10: any biome's Zone Boss */
      if (Bg.biomeOf(r.floor) === 0) awardAchv('first_biome');   /* PT1.10: the first biome cleared */
    } else if (e.major) {   // PT5: mid-zone Major Boss bounty
      logLine(`${gi('swords')} <b>${(e.bname || 'THE MAJOR BOSS').toUpperCase()} falls!</b> +${fmt(total)} gold scattered.`, 'text-orange-300');
      floorCleared(1700);
      awardAchv('major_slayer');   /* PT1.10: any biome's Major Boss */
    } else {
      logLine(`${gi('crown')} <b>The Floor ${r.floor} Tyrant falls!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
      floorCleared(1300);
    }
    /* PT1.10: the first boss of any kind — Major, Zone or everyday Tyrant —
       is the first Tyrant felled (placed after the fall line so the saga
       reads in order; the dead-guard above makes each kill pay exactly once) */
    awardAchv('first_tyrant');
    /* PT1.9: the milestone victories award TROPHIES — persistent collectibles,
       exactly once per boss, banked to the profile the moment the kill lands —
       and every boss may drop POTIONS into the raid satchel (run-scoped
       consumables). Both ride dealDamage's dead-guard above: a second lethal
       hit on the same corpse is a no-op, so each kill pays exactly once. */
    if (e.zone || e.major) awardTrophy(e);
    dropPotion(e);
    return;
  }
  /* PT1.3: the Mimic pays the CHEST bounty — the hoard it swallowed, the
     same math a cracked chest pays (chestBounty below) — granted exactly
     once (dealDamage's dead-guard makes the second lethal hit a no-op). */
  if (e.type === 'mimic') {
    const total = chestBounty();
    spawnCoinsBurst(total, e.x, e.y - 14, true);
    logLine(`${gi('present')} <b>The Mimic bursts open</b> — its hoard spills! +${fmt(total)} gold.`, 'text-amber-300');
    if (rnd() < 0.25) healHero(Math.round(r.hero.max * 0.25));
    AudioSys.play('chest');
    r.phaseKills++;
    if (r.phaseKills >= r.phaseTarget && r.phase < 10 && !r.phaseTransition) nextPhase();
    return;
  }
  AudioSys.play('die_' + e.type);
  const f = FOES[e.type];
  /* PT1.8: the elite champion pays through the declared gold multiplier */
  const total = Math.max(1, Math.round((f.gold + 2 * (r.floor - 1)) * r.calc.goldMult * (e.elite ? {{balance.elites.gold_mult}} : 1) + (r.shop.bounty || 0) * f.tier));
  spawnCoinsBurst(total, e.x, e.y - 14, false);
  r.phaseKills++;
  if (r.phaseKills >= r.phaseTarget && r.phase < 10 && !r.phaseTransition) nextPhase();
}

/* ── PT1.3 Part A: the targeting ladder ───────────────────────────
   The plan's required priority for every automatic attacker:
     1. living hostile enemies (the ordinary foes)
     2. hostile Mimics (the chest monsters — hostiles, not rewards)
     3. reward chests — only when ordinary combat is complete
   frontHostile() serves tiers 1→2 (the front-most ordinary foe wins; a
   Mimic is targeted only when no ordinary foe stands), eligibleChest()
   is tier 3. The Grenadier, the companion, the auto-bolt shooters and
   the chest-eligible specials all read these two — one edit, every
   surface. The hero's own clicks stay positional (front-most hostile
   under the cursor, which includes Mimics — they are enemies). */
function hostileFoes(r) { return r.enemies.filter(e => !e.dead && e.type !== 'mimic'); }
function frontHostile(r) {
  const foes = hostileFoes(r);
  if (foes.length) return foes.sort((a, b) => a.x - b.x)[0];
  const mims = r.enemies.filter(e => !e.dead && e.type === 'mimic');
  return mims.length ? mims.sort((a, b) => a.x - b.x)[0] : null;
}
function eligibleChest(r) { return (r.chest && !r.chest.dead && !r.chest.breaking) ? r.chest : null; }
/* the chest bounty — one formula, one place: a cracked chest and a slain
   Mimic pay the same hoard (the Mimic swallowed it) */
function chestBounty() { return Math.round((10 + 10 * Run.floor) * 2.2 * Run.calc.goldMult); }

/* ═══ PT1.9: THE LIGHTWEIGHT INVENTORY — potions & trophies ═══
   The plan's four categories: Consumables (health/mana potions — run-scoped,
   dropped by bosses, drunk mid-delve from the raid HUD dock) and Collectibles
   (Major/Zone Boss trophies — persistent, awarded exactly once for the
   designated victories, shelf in Records). No equipment, no crafting, no
   trading, no rarity tiers, no durability, no loot tables — those stay in
   the deferred-expansion list. Every number is a balance.inventory.* setting. */
const POTION_DEFS = {
  hp: { id:'hp', icon:'potionhp', name:'Health Potion', stat:'HP',
        frac:{{balance.inventory.potion_hp_frac}},
        tip: () => `Health Potion — restores ${Math.round({{balance.inventory.potion_hp_frac}} * 100)}% of max HP to every living raid member (the fallen stay fallen). Bosses drop these; carry up to {{balance.inventory.stack_max}} per delve.` },
  mp: { id:'mp', icon:'potionmp', name:'Mana Potion', stat:'mana',
        frac:{{balance.inventory.potion_mp_frac}},
        tip: () => `Mana Potion — restores ${Math.round({{balance.inventory.potion_mp_frac}} * 100)}% of max mana to every living raid member. Bosses drop these; carry up to {{balance.inventory.stack_max}} per delve.` },
};
/* a drop lands in the satchel — capped, announced, exactly +n (never past the cap) */
function givePotion(kind, n) {
  const r = Run; if (!r || r.endedBy) return;
  const def = POTION_DEFS[kind]; if (!def || !(n > 0)) return;
  const cap = {{balance.inventory.stack_max}};
  const have = r.inv[kind] || 0;
  if (have >= cap) {   /* the satchel is full — the drop is declined, aloud */
    logLine(`${gi(def.icon)} A <b>${def.name}</b> shatters on the stones — the satchel holds no more (${cap}/${cap}).`, 'text-stone-400');
    UI.toast(`${gi(def.icon)} Satchel full — the ${def.name} is lost.`, 'info');
    return;
  }
  const take = Math.min(n, cap - have);
  r.inv[kind] = have + take;
  logLine(`${gi(def.icon)} <b>${def.name}</b> clinks into the satchel (${r.inv[kind]}/${cap}).`, 'text-amber-300', def.tip());
  UI.toast(`${gi(def.icon)} ${def.name} +${take} (${r.inv[kind]}/${cap})`, 'success');
  AudioSys.play('gold', 0.9);
  UI.syncPotionDock(true);
}
/* the boss-death drop roll — Zone Bosses pay both flasks guaranteed, the
   Major Boss pays one random flask guaranteed, the everyday floor Tyrant
   rolls for one random flask */
function dropPotion(e) {
  if (e.zone) {
    givePotion('hp', {{balance.inventory.zone_drop_hp}});
    givePotion('mp', {{balance.inventory.zone_drop_mp}});
    return;
  }
  const chance = e.major ? {{balance.inventory.major_drop_chance}} : {{balance.inventory.tyrant_drop_chance}};
  if (rnd() < chance) givePotion(rnd() < 0.5 ? 'hp' : 'mp', 1);
}
/* the milestone trophy — persistent, exactly once per boss, timestamped,
   banked immediately (the profile save carries it across runs) */
function awardTrophy(e) {
  const r = Run; if (!r || r.endedBy) return;
  const key = trophyKeyOf(e.zone ? 'zone' : 'major', Bg.biomeOf(r.floor));
  if (Meta.trophies[key]) return;   /* already claimed — a re-victory never pays twice */
  Meta.trophies[key] = now();
  const bi = Bg.biomeOf(r.floor);
  const name = e.zone ? BIOME_BOSSES[bi].zone : BIOME_BOSSES[bi].major;
  logLine(`${gi('trophy')} <b>Trophy claimed: ${name}</b> — ${Bg.cur().name} will remember this kill. (Records → Trophy Shelf)`, 'text-amber-300',
          `Trophy — ${name}, the ${e.zone ? 'Zone Boss' : 'Major Boss'} of ${Bg.cur().name}. Claimed ${new Date(Meta.trophies[key]).toISOString().slice(0, 10)}. One per boss, forever.`);
  UI.toast(`${gi('trophy')} Trophy claimed — ${name}`, 'pris');
  AudioSys.play('upgrade', 1.2);
  saveGame(true);
  awardAchv('first_trophy');   /* PT1.10: the first claim on the shelf (after the trophy line, in reading order) */
}
/* drink from the satchel — one flask restores its resource for EVERY living
   raid member (hero, allies and companion alike); the fallen stay fallen.
   A use that would restore nothing is refused (nothing consumed) so a stray
   tap can never waste the raid's last flask. */
function usePotion(kind) {
  const r = Run; if (!r || r.endedBy) return;
  const def = POTION_DEFS[kind]; if (!def) return;
  if ((r.inv[kind] || 0) <= 0) { UI.toast(`${gi(def.icon)} No ${def.name}s in the satchel.`, 'info'); return; }
  const living = memberList().filter(m => !m.dead && m.hp > 0 && !(m.hero && r.hero.dead));
  if (kind === 'hp' && !living.some(m => m.hp < m.max)) { UI.toast(`${gi(def.icon)} The raid is already at full health.`, 'info'); return; }
  if (kind === 'mp' && !living.some(m => (m.mana || 0) < (m.manaMax || 1))) { UI.toast(`${gi(def.icon)} Every bar is already full.`, 'info'); return; }
  r.inv[kind]--;
  let gained = 0, touched = 0;
  for (const m of living) {
    if (kind === 'hp') {
      const healed = healMember(m, Math.round(m.max * def.frac));
      if (healed > 0) { gained += healed; touched++; }
    } else {
      const before = m.mana || 0;
      m.mana = Math.min(m.manaMax || 60, before + Math.round((m.manaMax || 60) * def.frac));
      const got = m.mana - before;
      if (got > 0) {
        gained += got; touched++;
        const x = (m.slot != null && SLOT_X[m.slot] != null) ? SLOT_X[m.slot] : {{layout.world.hero_x_default}};
        addFloat(x, WORLD.groundY - 84, `+${got}`, '{{theme.colors.mana}}', false, 0.8, 10);
      }
    }
  }
  logLine(`${gi(def.icon)} <b>${def.name}</b> — the raid drinks deep: +${fmt(gained)} ${def.stat} across ${touched} member${touched === 1 ? '' : 's'} (${r.inv[kind]} left).`,
          kind === 'hp' ? 'text-emerald-300' : 'text-sky-300', def.tip());
  UI.toast(`${gi(def.icon)} +${fmt(gained)} ${def.stat} across the raid`, 'success');
  AudioSys.play('chest', 0.9);
  UI.hud();
  UI.syncPotionDock(true);
}

function nextPhase() {
  Run.phase++;
  Run.phaseTransition = true;
  /* PT2 fix: LIVE chests are no longer swept at the phase turn — the
     Grenadier/pet auto-crack (PT5) and the player's own clicks keep their
     chance to open them. The anti-softlock in updateRun already waits for
     chest.dead before advancing a chest-only field. */
  setTimeout(() => { if (Run) { Run.phaseTransition = false; dmGate(); } }, 650);
}
/* ═══ PT1.6 phase 9.5: the Dungeon Master's boundary ═══
   The plan moves DM interventions off the old 46 s timer and onto the
   seam between phase 9 and the floor's Tyrant — not a combat wave, a
   boundary the raid must pass. Phase 9 completes → combat pauses → the
   DM appears → (first meeting ever, or unspent attribute points: the
   allocation sheet opens first, [SEC-06.4] attrsModal) → the d20 skill
   check → the outcome resolves → phase 10's boss encounter begins. */
function dmGate() {
  if (!Run || Run.endedBy) return;
  if (Run.phase !== 10) { beginPhase(); return; }   /* every boundary but the last is a plain wave */
  const enc = pickEncounter();                      /* RPT0.2: the story engine's pick ([SEC-06.3]) */
  const proceed = () => UI.dmEvent(enc, beginPhase);
  if (!Meta.attrs.built || attrPool() > 0) UI.attrsModal(proceed);
  else proceed();
}
function floorCleared(delay) {
  const r = Run;
  r.phase = 11;
  /* PT5 raid-failure rule: clearing the floor is not enough — the Hero must be
     standing, or a living Cleric must be on hand to raise them at the next floor. */
  if (r.hero.dead) {
    const cleric = r.allies.cleric;
    const saved = cleric && cleric.lvl > 0 && !cleric.dead && cleric.hp > 0;
    if (!saved) {
      logLine(`${gi('skull')} <b>The floor falls silent… but the {{characters.hero.name}} is dead and no {{characters.cleric.role}} stands to raise them.</b> The raid is lost.`, 'text-red-400');
      setTimeout(() => { if (Run) runEnd('death'); }, (delay || 1300) + 700);
      return;
    }
    logLine(`${gi('heal')} <b>Floor ${r.floor} cleared.</b> The {{characters.cleric.role}} kneels by the fallen {{characters.hero.name}} — they will rise at the next floor.`, 'text-fuchsia-300');
  } else {
    logLine(`${gi('swords')} <b>Floor ${r.floor} cleared!</b> An Eldritch Boon awaits…`, 'text-fuchsia-300');
  }
  setTimeout(() => {
    if (!Run) return;
    collectCoins();   // bank any coins still bouncing before the draft pauses the world
    UI.draft();
  }, delay || 1300);
}
/* instantly bank every coin still in the world (used when modals pause the fight) */
function collectCoins() {
  const r = Run; if (!r) return;
  let gained = 0;
  for (const c of r.coins) { if (!c.dead) gained += c.tier.v + (c.carry || 0); }
  if (gained > 0) { r.gold += gained; r.coins = []; UI.goldPulse(); UI.hud(); }
}

/* ── hero damage / death ───────────────────────────────────────── */
function damageHero(d) {
  const r = Run;
  let dmg = Math.max(1, Math.round(d * r.calc.foeDmg));
  if (r.hero.shield > 0) {
    const absorbed = Math.min(r.hero.shield, dmg);
    r.hero.shield -= absorbed; dmg -= absorbed;
    addFloat(WORLD.heroX + 20, WORLD.groundY - 80, `${absorbed}`, '{{theme.colors.mana}}', false, 0.7, 9, 'shield');
  }
  if (dmg > 0) {
    r.hero.hp -= dmg; r.hero.hurtT = 0.25; r.shake = Math.min(8, 3 + dmg / 4);
    addFloat(WORLD.heroX + R(-4, 8), WORLD.groundY - 78, `-${dmg}`, '{{theme.colors.damage}}', false, 0.8, 11);
    AudioSys.play('swing', 0.5);
    UI.hurtFlash();
  }
  UI.hud();
  if (r.hero.hp <= 0 && !r.hero.dead) {   // PT5: the Hero falls — but the raid may yet carry on
    r.hero.hp = 0; r.hero.dead = true; chargeCancel();   /* PT1.2: a dead hero cancels any live hold — no pose on a corpse, nothing stuck */
    const cleric = r.allies.cleric;
    const saved = cleric && cleric.lvl > 0 && !cleric.dead && cleric.hp > 0;
    logLine(saved
      ? `${gi('skull')} <b>THE {{characters.hero.name|upper}} FALLS!</b> The line must hold — a living {{characters.cleric.role}} can raise them at the next floor.`
      : `${gi('skull')} <b>THE {{characters.hero.name|upper}} FALLS!</b> With no living {{characters.cleric.role}}, this delve is lost…`, 'text-red-400');
    UI.toast(`${gi('skull')} The {{characters.hero.name}} has fallen${saved ? ' — protect the {{characters.cleric.role}}!' : '!'}`, 'danger');
    AudioSys.play('boss_die', 0.85);
    r.shake = 10;
  }
}
function healHero(amount) {
  const r = Run;
  if (r.hero.dead || r.hero.hp >= r.hero.max) return;   // PT5: the fallen stay fallen until the Cleric raises them
  r.hero.hp = Math.min(r.hero.max, r.hero.hp + amount);
  addFloat(WORLD.heroX, WORLD.groundY - 84, `+${amount}`, '{{theme.colors.heal}}', false, 0.8, 10);
  UI.hud();
}

/* ── coins (template physics: bounce, settle, magnet) ─────────── */
function spawnCoinsBurst(total, x, y, big) {
  const r = Run;
  const coins = coinsFor(total, x, y);
  for (const c of coins) { if (big) { c.vy -= R(60, 140); c.vx = R(-30, 60); } r.coins.push(c); }
}
function updateCoins(dt) {
  const r = Run, gy = WORLD.enemyY - 4;   /* PT2: coins rest ON the lit floor line with the actors — no more sinking under it */
  for (const c of r.coins) {
    if (c.dead) continue;
    c.t += dt;
    if (!c.settled) {
      c.vy += 620 * dt; c.x += c.vx * dt; c.y += c.vy * dt;
      if (c.y >= gy) { c.y = gy; c.vy = -Math.abs(c.vy) * 0.45; c.vx *= 0.7;
        if (Math.abs(c.vy) < 40) { c.settled = true; c.magnetT = 0.55; } }
      if (c.x < 8) { c.x = 8; c.vx = Math.abs(c.vx) * 0.6; }
    } else if (c.magnetT > 0) {
      c.magnetT -= dt;
    } else {
      const dx = WORLD.heroX - c.x, dy = (WORLD.groundY - 30) - c.y;
      const dist = Math.hypot(dx, dy) || 1;
      const sp = Math.min(520, 180 + (1.2 - Math.min(1.2, c.magnetAge || 0)) * 0) + 240;
      c.magnetAge = (c.magnetAge || 0) + dt;
      const speed = 240 + 520 * Math.min(1, c.magnetAge);
      c.x += dx / dist * speed * dt; c.y += dy / dist * speed * dt;
      if (dist < 16) {
        c.dead = true;
        const v = c.tier.v * (c.carry ? 1 + c.carry : 1);
        r.gold += v; UI.goldPulse();
        AudioSys.play('gold', R(0.9, 1.15));
        spark(WORLD.heroX, WORLD.groundY - 40, '{{theme.colors.gold_glow}}', 4);
        UI.hud();
      }
    }
  }
  r.coins = r.coins.filter(c => !c.dead);
}

/* ── allies ────────────────────────────────────────────────────── */
function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = frontHostile(r);   /* PT1.3: the targeting ladder — ordinary foes before Mimics; every auto-attacker below reads it */
  const chest = eligibleChest(r);  /* tier 3 — a chest is auto-attacked only when ordinary combat is complete */
  const ok = k => a[k].lvl > 0 && !a[k].dead;   // hired & standing
  // every ally's animation clock ticks with the fight (the PT2 freeze, fixed)
  for (const k of ALLY_KEYS) a[k].animT += dt;
  // PT5: special-ability cooldowns + pet timers · PT2: Battle Fervor winds the raid's clocks (2× ticks)
  const cdSpeed = r.buffs.reduce((m, b) => m * (b.cdSpeed || 1), 1);
  for (const k of ALLY_KEYS) if ((a[k].spCd || 0) > 0) a[k].spCd = Math.max(0, a[k].spCd - dt * cdSpeed);
  if ((a.necro.summonCd || 0) > 0) a.necro.summonCd = Math.max(0, a.necro.summonCd - dt);
  if ((r.raid.petSwapCd || 0) > 0) r.raid.petSwapCd = Math.max(0, r.raid.petSwapCd - dt);
  // Sentinel — ice shard every 1.4s ({{characters.archer.attack_mana}} mana)
  if (ok('archer') && front) {
    a.archer.cd -= dt * c.allySpeed;
    if (a.archer.cd <= 0 && a.archer.mana >= ALLY_MANA_COST.archer) {
      a.archer.cd = 1.4; a.archer.animT = 0; a.archer.mana -= ALLY_MANA_COST.archer;
      const dmg = Math.max(1, Math.round((6 + 3 * (a.archer.lvl - 1)) * c.allyDmg));
      r.arrows.push({ x: slotXOf('archer') || 72, y: WORLD.groundY - 44, tx: front, dmg, speed: 330, src: 'archer', spr: 'shard' });
      AudioSys.play('archer');
    }
  }
  // Knight — slam when a foe is in range ({{characters.king.attack_mana}} mana)
  if (ok('king')) {
    let kx = slotXOf('king'); if (kx == null) kx = 200;
    const near = r.enemies.filter(e => !e.dead && Math.abs(e.x - kx) < 95);
    a.king.cd -= dt * c.allySpeed;
    if (near.length && a.king.cd <= 0 && a.king.mana >= ALLY_MANA_COST.king) {
      a.king.cd = 2.6; a.king.animT = 0; a.king.mana -= ALLY_MANA_COST.king;
      const dmg = Math.max(2, Math.round((14 + 8 * (a.king.lvl - 1)) * c.allyDmg));
      r.shake = Math.max(r.shake, 4);
      shockwave(kx, WORLD.groundY - 8);
      AudioSys.play('king');
      for (const e of near) { dealDamage(e, dmg, false, null); a.king.dpsWin += dmg; }
      logLine(`${gi('shield')} The {{characters.king.name}} slams — ${near.length} foe${near.length > 1 ? 's' : ''} stagger!`, 'text-stone-300');
    }
  }
  // Cleric — mends the most wounded member every 5s ({{characters.cleric.attack_mana}} mana).
  // PT5: while the resurrection mana-debt lasts (mana below 100% after raising
  // the fallen), the Cleric will NOT heal — triage waits for a full mana bar.
  if (ok('cleric')) {
    a.cleric.cd -= dt;
    if (a.cleric.cd <= 0 && a.cleric.mana >= ALLY_MANA_COST.cleric && !a.cleric.resLock) {
      const wounded = memberList().filter(m => !m.dead && m.hp < m.max).sort((x, y) => x.hp / x.max - y.hp / y.max)[0];
      if (wounded) {
        a.cleric.cd = 5; a.cleric.animT = 0; a.cleric.mana -= ALLY_MANA_COST.cleric;
        const healed = healMember(wounded, Math.round((8 + 2 * (a.cleric.lvl - 1)) * c.clericMult + r.floor));
        a.cleric.hpsWin += healed;
        healOrb(slotXOf('cleric') || 28, WORLD.groundY - 40);
      }
    }
  }
  // Archmage — arcane bolt every 2.2s, splashes nearby foes (14 mana; PT1.7
  // efficiency pass — was 16, the one unit whose base spend (7.27/s) outran
  // the 7/s regen; 14 puts her at +0.64/s net, and the scaled regen keeps
  // her positive at every haste level)
  if (ok('mage') && front) {
    a.mage.cd -= dt * c.allySpeed;
    if (a.mage.cd <= 0 && a.mage.mana >= ALLY_MANA_COST.mage) {
      a.mage.cd = 2.2; a.mage.animT = 0; a.mage.mana -= ALLY_MANA_COST.mage;
      const dmg = Math.max(2, Math.round((10 + 5 * (a.mage.lvl - 1)) * c.allyDmg));
      r.arrows.push({ x: slotXOf('mage') || 98, y: WORLD.groundY - 52, tx: front, dmg, speed: 400, spr: 'bolt', src: 'mage' });
      AudioSys.play('mage', R(0.95, 1.08));
    }
  }
  // Gothic Grenadier — lobbed bomb every 3.5s, area blast ({{characters.engineer.attack_mana}} mana).
  // PT5: with no foes left, the Grenadier bombs chests open automatically.
  if (ok('engineer') && (front || chest)) {
    a.engineer.cd -= dt * c.allySpeed;
    if (a.engineer.cd <= 0 && a.engineer.mana >= ALLY_MANA_COST.engineer) {
      a.engineer.cd = 3.5; a.engineer.animT = 0; a.engineer.mana -= ALLY_MANA_COST.engineer;
      const dmg = Math.max(3, Math.round((12 + 6 * (a.engineer.lvl - 1)) * c.allyDmg));
      const ex = slotXOf('engineer') || 40;
      r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front || chest, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', txChest: !front && !!chest, radius: 64 });
      AudioSys.play('engi', 0.92);
    }
  }
  // Companion pet — swings at the front line with its own per-type stats.
  // PT5: with the field clear of foes, the pet turns on chests too.
  if (ok('necro')) {
    const d = petDef();
    const tgt = (front && front.x < 480) ? front : (front ? null : chest);
    if (tgt) {
      a.necro.cd -= dt * c.allySpeed;
      if (a.necro.cd <= 0 && a.necro.mana >= d.mana) {
        a.necro.cd = d.atkCd; a.necro.mana -= d.mana; a.necro.animT = 0; a.necro.lungeT = 0.25;
        const dmg = Math.max(1, Math.round((d.dmgB + d.dmgP * (a.necro.lvl - 1)) * c.allyDmg));
        if (tgt === chest) { hitChest(); spark(chest.x, chest.y - 26, '{{theme.colors.combo}}', 5); }
        else { dealDamage(tgt, dmg, false, null); a.necro.dpsWin += dmg; spark(tgt.x, tgt.y - 26, '{{theme.colors.combo}}', 5); }
      }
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
      if (ar.src && r.allies[ar.src]) r.allies[ar.src].dpsWin += ar.dmg;   // PT4: DPS attribution
      addFloat(tgt.x, tgt.y - 70, String(ar.dmg), '#93c5fd', false, 0.6, 9);
      if (ar.spr === 'bolt') {   // sanguine splash
        spark(tgt.x, tgt.y - 30, '{{theme.colors.rose}}', 8);
        for (const e of r.enemies) {
          if (e === tgt || e.dead) continue;
          if (Math.abs(e.x - tgt.x) < 52) {
            const sd = Math.max(1, Math.round(ar.dmg * 0.5));
            dealDamage(e, sd, false, null);
            if (ar.src && r.allies[ar.src]) r.allies[ar.src].dpsWin += sd;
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
      spark(ix, iy - 20, '{{theme.colors.coin}}', 10);
      AudioSys.play('engi', R(0.85, 0.95));
      const rad = bm.radius || 64;
      const hit = r.enemies.filter(e => !e.dead && Math.abs(e.x - ix) < rad);
      for (const e of hit) { dealDamage(e, bm.dmg, false, null); if (bm.src && r.allies[bm.src]) r.allies[bm.src].dpsWin += bm.dmg; }
      if (bm.txChest && r.chest && !r.chest.dead) { hitChest(); hitChest(); }   // PT5: bombs crack chests open
        logLine(`${gi('bomb')} The {{characters.engineer.name}}'s bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');
    }
  }
  r.bombs = r.bombs.filter(b2 => !b2.done);
}

/* ── enemy AI ──────────────────────────────────────────────────── */
function updateEnemies(dt) {
  const r = Run;
  /* PT4: foes march to the FRONT occupied raid slot, stop 44px right of its member,
     fight them until they fall, then walk on to the next occupied slot (slot 1 → 7). */
  const tgt = raidFrontMember();
  const stopX = tgt ? tgt.stopX : 180;
  for (const e of r.enemies) {
    e.animT += dt;
    if (e.hurtT > 0) e.hurtT -= dt;
    if (e.dead) { e.deathT += dt; continue; }
    if (e.fly) e.wob += dt * 3;
    if (e.state === 'walk') {
      const spd = FOES[e.type] ? FOES[e.type].spd : 26;
      e.x -= (e.type === 'boss' ? 20 : spd) * dt;
      if (e.x <= stopX) { e.x = stopX; e.state = 'attack'; e.tele = 0; e.targetM = tgt ? tgt.m : null; }
    } else if (e.state === 'attack') {
      if (!tgt || e.x > stopX + 0.5) { e.state = 'walk'; e.tele = 0; }   // slot holder fell → advance
      else {
      e.targetM = tgt.m;
      const f = FOES[e.type];
      const rate = (e.type === 'boss' ? (e.enraged ? 1.2 : 2.0) : (f ? f.atk : 2)) ;
      e.tele += dt;
      if (e.type === 'boss' && r.floor >= 3) {
        e.summonT -= dt;
        if (e.summonT <= 0) {
          e.summonT = 8;
          for (let i = 0; i < 2; i++) { spawnEnemy('bat'); Run.enemies[Run.enemies.length - 1].x = e.x + 30 + i * 20; }
          logLine(`${gi('eye')} The Tyrant shrieks — ${foeNameOf('bat')}s pour from the dark!`, 'text-red-300');
          r.phaseTarget += 0; // bats don't gate the phase; they die eventually or you leave
        }
      }
      if (e.type === 'boss' && !e.enraged && e.hp < e.max * 0.3) {
        e.enraged = true; logLine(`${gi('angry')} <b>The Tyrant ENRAGES!</b>`, 'text-red-400'); r.shake = 8;
      }
      if (e.tele >= rate) {
        e.tele = 0; e.lungeT = 0.18;
        /* PT1.8: the elite champion hits harder through the declared multiplier */
        const dmg = e.type === 'boss' ? 14 + 3 * r.floor : (f ? f.dmg(r.floor) * (e.elite ? {{balance.elites.dmg_mult}} : 1) : 4);
        damageMember(e.targetM, Math.max(1, Math.round(dmg)));   // PT4: the foe fights whoever holds this slot
      }
      }
    }
    if (e.lungeT > 0) { e.lungeT -= dt; }
  }
  r.enemies = r.enemies.filter(e => !e.dead || e.deathT < 0.85);
}

/* ── chest (click to break, template homage) ───────────────────── */
function hitChest() {
  const ch = Run.chest;
  if (!ch || ch.dead) return;   /* the reward is granted exactly once — every later hit is a no-op */
  ch.hp--; ch.hurtT = 0.12;
  spark(ch.x, ch.y - 24, '{{theme.colors.gold_glow}}', 6);
  if (ch.hp <= 0) {
    ch.dead = true; ch.breaking = 0.4;
    AudioSys.play('chest');
    const total = chestBounty();   /* PT1.3: the shared hoard formula — a chest and a slain Mimic pay the same */
    spawnCoinsBurst(total, ch.x, ch.y - 10, true);
    logLine(`${gi('present')} <b>Treasure chest!</b> +${fmt(total)} gold bursts out.`, 'text-amber-300');
    if (rnd() < 0.25) healHero(Math.round(Run.hero.max * 0.25));
  } else AudioSys.play('swing', 1.2);
}

/* ── golden d20 wanderer ───────────────────────────────────────── */
function updateGD20(dt) {
  const r = Run, t = now();
  if (r.gd20) {
    r.gd20.x += r.gd20.vx * dt; r.gd20.y = r.gd20.y0 + Math.sin(t / 460 + r.gd20.ph) * 14;
    r.gd20.life -= dt;
    if (r.gd20.x < -30 || r.gd20.x > 670 || r.gd20.life <= 0) r.gd20 = null;
  } else if (t >= r.gd20Next && r.phase < 10 && r.enemies.some(e => !e.dead)) {
    const mult = 1 + 0.25 * (Meta.perks.magnet || 0);
    const dir = rnd() < 0.5 ? 1 : -1;
    r.gd20 = { x: dir > 0 ? -20 : 660, y0: R(56, 118), y: 80, vx: dir * R(52, 70), ph: R(0, 6.28), life: 9.5 };
    r.gd20Next = t + R(60000, 90000) / mult;
    logLine(`${gi('sparkle')} A <b>golden d20</b> drifts across the dark…`, 'text-amber-200');
  }
}
function clickGD20() {
  const r = Run;
  const b = weighted(GD20_BUFFS);
  r.gd20 = null;
  if (b.heal) {
    healHero(9999);
    logLine(`${gi('heal')} <b>${b.name}</b> — ${b.desc}.`, 'text-emerald-300', `${b.name} — ${b.desc} · from the golden d20`);
  } else {
    r.buffs.push({ id:b.id, name:b.name, icon:b.icon, desc:b.desc, ...b, until: now() + b.dur * 1000 });
    recalcRun();
    logBuffApplied(b, 'the golden d20');   /* PT1.5: the canonical applied entry — name, effect, duration, source */
  }
  UI.toast(`${gi('sparkle')} ${b.name} — ${b.desc}`, 'pris');
  AudioSys.play('gold', 1.25);
  UI.hud();
}

/* ── DM encounters ─────────────────────────────────────────────── */
/* PT1.6: the old maybeDMEvent() timer is GONE — the DM no longer ambles
   in every 46 s during phases 1-9. He stands at the phase 9.5 boundary
   (dmGate above), once per floor, before the Tyrant. dmResolve keeps
   its contract: roll + attribute modifier + keen, vs the choice's DC. */
function dmResolve(enc, which) {
  const ch = enc.choices.find(c => c.id === which);   /* RPT0.2: choices carry ids — a scenario may offer any number */
  /* PT1.6: 'INTISH' ("Lore") is gone — every encounter choice now names a
     true attribute and reads the true modifier from the live run stats
     (the persistent build + this run's boons). */
  const statLabel = ch.attribute;
  const statVal = statMod(Run.stats[ch.attribute]);
  const keen = 2 * augCount('keen');   // PT4: Keen Mind stacks
  const roll = d20();
  const total = roll + statVal + keen;
  const win = total >= ch.difficulty || roll === 20;
  const out = { roll, statVal, keen, total, dc: ch.difficulty, win, statLabel,
                text: win ? (ch.success && ch.success.text) : (ch.failure && ch.failure.text) };
  const w = ch.success || {}, l = ch.failure || {};
  if (win) {
    if (w.gold) { const g = Math.round(w.gold * (1 + Run.floor * 0.6)); Run.gold += g; addFloat(WORLD.heroX, WORLD.groundY - 90, `+${g} gold`, '{{theme.colors.gold_glow}}', false, 1, 10); }
    if (w.heal) healHero(Math.round(w.heal * (1 + Run.floor * 0.15)));
    if (w.buff) { const bd = RUN_BUFFS[w.buff]; const ob = { id:w.buff, ...bd, until: now() + bd.dur * 1000 }; Run.buffs.push(ob); recalcRun(); logBuffApplied(ob, "the Dungeon Master's favor"); }
  } else {
    if (l.dmg) damageHero(Math.round(l.dmg * (1 + Run.floor * 0.2)));
    if (l.gold) Run.gold = Math.max(0, Run.gold + l.gold);
    if (l.curse) { const cu = CURSES[l.curse]; const ob = { id:l.curse, ...cu, until: now() + cu.dur * 1000 }; Run.buffs.push(ob); recalcRun(); logBuffApplied(ob, "the Dungeon Master's curse"); }
  }
  UI.hud();
  return out;
}

/* ── run end ───────────────────────────────────────────────────── */
function runEnd(reason) {
  const r = Run;
  if (!r || r.endedBy) return;
  r.endedBy = reason;
  r.snapshotOk = false;
  checkAttrMilestones(heroLevel(r));   /* PT1.6: the run's final, boon-boosted level pays any even levels not yet banked */
  AudioSys.play(reason === 'death' ? 'boss_die' : 'upgrade', 0.8);
  AudioSys.music('music_menu');
  const floors = r.floor - (reason === 'death' ? 1 : 0);
  const renownGain = Math.round((3 + 2 * Math.max(0, r.floor - 1) + r.bossKills) * (Meta.perks.mastery ? 1 + {{balance.renown.mastery_bonus}} : 1));
  const keepPct = reason === 'retreat' || Meta.perks.vault ? 1 : 0.4;
  const walletGain = Math.round(r.gold * keepPct + 25 * Math.max(0, r.floor - 1));
  Meta.renown += renownGain; Meta.wallet += walletGain;
  Meta.stats.totalRuns++; Meta.stats.totalKills += r.kills; Meta.stats.totalCrits += r.crits;
  Meta.stats.totalFumbles += r.fumbles; Meta.stats.totalGold += r.gold;
  Meta.stats.totalRenown += renownGain;
  Meta.stats.bestFloor = Math.max(Meta.stats.bestFloor, r.floor);
  Meta.history.unshift({ floor:r.floor, kills:r.kills, renown:renownGain, gold:walletGain, endedBy:reason, at:now() });
  Meta.history = Meta.history.slice(0, 14);
  const reward = { renownGain, walletGain, keepPct };
  saveGame(true);
  setTimeout(() => UI.runEnd(reason, reward), reason === 'death' ? 900 : 100);
}

/* ── master update ─────────────────────────────────────────────── */
function updateRun(dt) {
  const r = Run;
  if (!r || UI.modalOpen || r.endedBy || UI._paused) return;   /* PT3: menu-peek pauses the raid */
  r.clickThrottle = Math.max(0, r.clickThrottle - dt);
  // combo decay
  if (r.combo > 0) {
    r.comboT -= dt;
    if (r.comboT <= 0) { r.combo = 0; }
  }
  // hero anim
  r.hero.animT += dt;
  if (r.hero.anim === 'attack' && r.hero.animT > 0.55) { r.hero.anim = 'idle'; r.hero.animT = 0; }
  if (r.hero.hurtT > 0) r.hero.hurtT -= dt;
  // PT5: charged attack — hold to charge, release to strike. PT1.2: the
  // explicit state machine ticks here — pressed arms into charging at the
  // threshold, charging fills to full, and any interruption cancels cleanly.
  if (_press && !r.hero.charging && r.hero.chargeState === 'pressed'
      && now() - _press.t0 >= CHARGE_ARM_MS
      && r.hero.chargeCd <= 0 && r.hero.stunUntil <= now() && !r.hero.dead) {
    r.hero.charging = true; r.hero.charge = 0; r.hero.chargeState = 'charging';   /* PT1.2: the wind-up arms
        only past the threshold — 100/200/450 ms holds never pose */
  }
  if (r.hero.charging) {
    if (r.hero.stunUntil > now() || r.hero.dead) { chargeCancel(); }
    else {
      r.hero.charge = Math.min(1, r.hero.charge + dt / {{balance.charge_attack.windup_s}});
      if (r.hero.charge >= 1 && r.hero.chargeState !== 'full') {   /* PT1.2: the clear full-charge cue — fires exactly once per hold */
        r.hero.chargeState = 'full';
        addFloat(WORLD.heroX, WORLD.groundY - 110, 'FULL CHARGE', '{{theme.colors.gold_glow}}', false, 0.9, 12, 'lightning');
        AudioSys.play('gold', 1.0);
      }
    }
  }
  r.hero.chargeCd = Math.max(0, r.hero.chargeCd - dt * heroChargeCdSpeed());   /* PT3: 90s economy — Battle Fervor ticks it 2× */
  // PT4: party mana regen + rolling 5s DPS/HPS windows
  // PT1.7: both regen rates are settings (balance.mana) — and the ALLY rate
  // scales with the live attack-speed multiplier: spend rises with haste
  // (attack cds tick c.allySpeed faster), so recovery rises with it too —
  // a hasted unit fights AND breathes faster. Base speed = 1 = the shipped
  // rate, so the untouched game is byte-identical in behavior.
  r.hero.mana = Math.min(r.hero.manaMax, r.hero.mana + {{balance.mana.hero_regen}} * dt);
  const winDecay = Math.exp(-dt / 5);
  r.hero.dpsWin = (r.hero.dpsWin || 0) * winDecay;
  r.hero.hpsWin = (r.hero.hpsWin || 0) * winDecay;
  for (const k of ALLY_KEYS) {
    const m = r.allies[k];
    if (m.lvl <= 0 || m.dead) continue;
    m.mana = Math.min(m.manaMax || 60, (m.mana || 0) + {{balance.mana.ally_regen}} * (r.calc.allySpeed || 1) * dt);
    m.dpsWin = (m.dpsWin || 0) * winDecay;
    m.hpsWin = (m.hpsWin || 0) * winDecay;
    if (m.hurtT > 0) m.hurtT -= dt;
    if (m.lungeT > 0) m.lungeT -= dt;
    /* PT1.3: the resLock release moved into the passive framework — the
       cleric_triage passive in [SEC-09.2] (same condition, same effect, same
       frame; now every passive reads through one reusable registry). */
  }
  updatePassives(dt);   /* PT1.3 Part B: condition-based auto-abilities tick before the units act */
  // spawns
  for (const q of r.queue) {
    q.delay -= dt;
    if (q.delay <= 0) {
      if (q.type === 'chest') spawnChest();
      else if (q.type === 'boss') spawnBoss();
      else spawnEnemy(q.type, q.elite);   /* PT1.8: the elite flag rides the wave entry */
      q.delay = Infinity;
    }
  }
  r.queue = r.queue.filter(q => q.delay !== Infinity);
  // chest anim
  if (r.chest) {
    if (r.chest.hurtT > 0) r.chest.hurtT -= dt;
    if (r.chest.breaking > 0) { r.chest.breaking -= dt; if (r.chest.breaking <= 0) r.chest = null; }
  }
  updateEnemies(dt);
  updateAllies(dt);
  // PT5: if the Hero AND every ally have fallen, nobody can clear the floor — end now
  if (r.hero.dead && !r.endedBy && !ALLY_KEYS.some(k => r.allies[k].lvl > 0 && !r.allies[k].dead && r.allies[k].hp > 0)) {
    runEnd('death');
    return;
  }
  updateCoins(dt);
  updateGD20(dt);
  // PT1.6: the DM no longer wanders in on a timer — he waits at dmGate(),
  // on the seam between phase 9 and the floor's Tyrant.
  // anti-softlock: if a wave leaves nothing to fight (chest-only waves, split-bat
  // edge cases), clear the field after a short beat so the delve always advances
  if (r.queue.length === 0 && !r.enemies.some(e => !e.dead) && (!r.chest || r.chest.dead)) {
    r.fieldClearT = (r.fieldClearT || 0) + dt;
    if (r.fieldClearT > 1.0 && r.phase < 10 && !r.phaseTransition) { r.fieldClearT = 0; nextPhase(); }
  } else {
    r.fieldClearT = 0;
  }
  // buffs expiry — PT1.5: every expiry now speaks (the plan's expiration
  // notification): name + effect, one canonical entry per fallen buff
  const t = now();
  const expired = r.buffs.filter(b => b.until <= t);
  if (expired.length) {
    r.buffs = r.buffs.filter(b => b.until > t);
    recalcRun(); UI.hud();
    for (const b of expired) logBuffExpired(b);
  }
  // camera shake decay
  if (r.shake > 0) r.shake = Math.max(0, r.shake - dt * 14);
  // floats & particles
  for (const f of r.floats) { f.life -= dt; f.y += f.vy * dt; }
  r.floats = r.floats.filter(f => f.life > 0);
  for (const p of r.parts) { p.life -= dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 220 * dt; }
  r.parts = r.parts.filter(p => p.life > 0);
}

/* ── FX helpers ────────────────────────────────────────────────── */
function addFloat(x, y, text, color, crit, life, size, icon) {   // PT2: optional game-icon floats
  Run.floats.push({ x, y, text, color, crit, life, vy: crit ? -46 : -34, size: size || 10, t: 0, icon: icon || null });
}
function spark(x, y, color, n) {
  for (let i = 0; i < n; i++)
    Run.parts.push({ x, y, vx: R(-70, 70), vy: R(-120, -20), life: R(0.25, 0.55), color, r: R(1, 2.4) });
}
function shockwave(x, y) {
  Run.parts.push({ x, y, ring:true, life:0.4, r:8, maxr:86, color:'{{theme.colors.coin}}' });
}
function healOrb(x, y) {
  for (let i = 0; i < 5; i++)
    Run.parts.push({ x: x + R(-6, 6), y: y + R(-6, 6), healOrb:true, vx: R(20, 60), vy: R(-40, -10), life: R(0.5, 0.9), color:'{{theme.colors.heal}}', r: R(1.5, 3) });
}


