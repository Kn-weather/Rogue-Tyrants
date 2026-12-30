// [SEC-09.3] MONSTERS & COMBAT · SPAWNING JS · phases, waves, boss spawns
/* ── phases & spawning ─────────────────────────────────────────── */
function beginPhase() {
  const r = Run;
  r.phaseKills = 0; r.snapshotOk = (r.phase === 1);   // floor starts are safe resume points
  const isBoss = r.phase === 10;
  let comp = [];
  if (isBoss) {
    comp = [{ type: 'boss' }];
    const zone = r.floor % 20 === 0;          // PT4: the wave-20 boss is the Zone Boss
    const major = r.floor % 20 === 10;        // PT5: the mid-zone milestone is the Major Boss
    UI.bossBanner(r.floor, zone, major);
    if (zone) logLine(`${gi('skull')} <b>THE ZONE BOSS of ${Bg.cur().name} awakens — slay it to clear the zone!</b>`, 'text-amber-300');
    else if (major) logLine(`${gi('swords')} <b>THE MAJOR BOSS of ${Bg.cur().name} blocks the way down!</b>`, 'text-orange-300');
    AudioSys.play('boss_roar', zone ? 1 : 0.9);
  } else {
    const n = 1 + Math.min(2, Math.floor((r.phase + r.floor) / 7));
    /* PT5: each biome fields its own foe mix — the depths change roster with face.
       The old floor gates (mushrooms ≥2, orcs ≥3) still soften the early floors. */
    const bi = Bg.biomeOf(r.floor);
    let pool = (BIOME_FOES[bi] && BIOME_FOES[bi].pool) || ['skeleton', 'bat'];
    pool = pool.filter(t => (t === 'orc' ? r.floor >= 3 : (t === 'mushroom' ? r.floor >= 2 : true)));
    if (r.floor >= 5) pool = pool.concat(pool.slice(0, 2));
    for (let i = 0; i < n; i++) {
      // template's chest roll: 1 in 26 spawns is a treasure chest.
      // PT1.3: that roll now resolves chest-or-Mimic — the "chest monster"
      // share is a balance setting (chests.mimic_share); the Mimic joins the
      // wave as a full hostile (it counts toward phaseTarget below), while the
      // plain chest stays a reward object that never gates the phase.
      if (RI(1, 26) === 1 && i === 0) comp.push({ type: (rnd() < {{balance.chests.mimic_share}}) ? 'mimic' : 'chest' });
      else {
        const t = pick(pool);
        /* PT1.8: the elite roll — the first true foe of a wave may rise as
           the biome's champion. Gated like the pools are: phase 2 on (a
           floor's opening wave is always clean) AND floor 5 up — the early
           floors soften the roster on purpose (mushrooms ≥ 2, orcs ≥ 3), and
           a champion is orc-chassised, so it waits until the wave itself
           grows (floor 5). Elites ride the orc chassis through the declared
           multipliers (balance.elites.*) and count toward phaseTarget. */
        if (i === 0 && r.phase >= 2 && r.floor >= 5 && rnd() < {{balance.elites.spawn_chance}})
          comp.push({ type: t, elite: true });
        else comp.push({ type: t });
      }
    }
  }
  r.phaseTarget = comp.filter(c => c.type !== 'chest').length || 1;
  r.queue = comp.map((c, i) => ({ ...c, delay: i * 0.9 + 0.35 }));
  logLine(isBoss ? `${gi('skull')} <b>Floor ${r.floor} Tyrant approaches…</b>` : `Wave of foes shuffles in…`, 'text-red-300');
}

function spawnEnemy(type, elite) {
  const r = Run;
  /* PT1.8: elites ride the orc chassis (the standard top tier) through the
     declared multipliers; their art is the biome's champion model. */
  const chassis = elite ? 'orc' : type;
  const cf = foeChassisOf(chassis);          /* [SEC-17] an unknown id degrades to the bat, logged once */
  const bi = Bg.biomeOf(r.floor);
  const bmap = (BIOME_FOES[bi] && BIOME_FOES[bi].sprites) || {};
  const hp = devStat(Math.round(cf.hp(r.floor, r.phase - 1) * (elite ? {{balance.elites.hp_mult}} : 1)), 'hp:' + chassis);
  r.enemies.push({
    type: chassis, x: WORLD.spawnX, y: WORLD.enemyY, hp, max: hp,
    state: 'walk', animT: R(0, 1), hurtT: 0, tele: 0, dead: false, deathT: 0,
    fly: cf.fly && !elite, wob: R(0, 6.28),
    sprite: elite ? ((BIOME_ELITES[bi] || {}).art || 'orc') : (bmap[type] || type),
    elite: !!elite,
  });
  /* RPT0.4: the hover flag rides the chassis data (mobs.yaml's fly field —
     the bat wobbles over the ground, every elite marches; identical to the
     shipped type === 'bat' check because the bat is the only flying body). */
  /* PT1.3: the Mimic announces itself — a chest that walks is the tell. */
  if (type === 'mimic')
    logLine(`${gi('present')} Something lurches in with the wave — a <b>chest with teeth</b>…`, 'text-orange-300');
  /* PT1.8: the champion announces itself — gold-trim bar, fx-colored aura. */
  if (elite)
    logLine(`${gi('crown')} An elite prowls this wave — <b>${eliteNameOf(r.floor)}</b>!`, 'text-amber-200');
}

function spawnBoss() {
  const r = Run;
  const zone = r.floor % 20 === 0;            // PT4: zone-final boss — bigger, meaner, double gold
  const major = r.floor % 20 === 10;          // PT5: mid-zone Major Boss — a distinct menace
  const bb = BIOME_BOSSES[Bg.biomeOf(r.floor)] || {};
  const hp = Math.round((130 + 55 * (r.floor - 1)) * (1 + 0.12 * (r.floor - 1)) * (zone ? 1.75 : (major ? 1.4 : 1)));
  r.enemies.push({
    type:'boss', x: WORLD.spawnX, y: WORLD.bossY, hp, max: hp,
    state:'walk', animT:0, hurtT:0, tele:0, dead:false, deathT:0, fly:false,
    summonT: major ? 6 : 8, enraged: false,
    scale: zone ? 1.75 : (major ? 1.35 : 1.0),   /* PT3: boss art is embedded at final size */
    zone, major, bname: bossNameOf(r.floor),
    /* PT1.8: dedicated per-biome models — the milestone identity tints are
       gone; everyday Tyrants wear the biome's zone model at scale 1.0. */
    sprite: major ? (bb.majorArt || 'boss') : (bb.zoneArt || 'boss'),
  });
}

function spawnChest() {
  Run.chest = { x: 560, y: WORLD.chestY, hp: 3, hurtT: 0, breaking: 0, dead: false };
}

