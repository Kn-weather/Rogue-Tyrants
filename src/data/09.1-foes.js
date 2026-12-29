// [SEC-09.1] MONSTERS & COMBAT · JS DATA · enemy roster defs
/* ── ENEMIES · template roster + D&D flavor ────────────────────────── */
/* RPT0.3: the world table now lives in settings/biomes.yaml — one band per
   depth of the Tyrants' pit (id, name, flavor, floor range, level art,
   light grading, weather, foe pool), emitted by the build as the BIOMES
   payload. The one shared index below replaces the three hand-copied
   "(floor-1)/20" formulas this file and the renderer used to carry: the
   ranges are data now. The per-biome foe NAMES and sprite models, the
   boss pairs and the elite champions stay in this file until RPT0.4
   (mobs.yaml) — keep their lengths in step with biomes.yaml until then. */
const BIOMES = {{biomes.bands.payload}};
function biomeIndexOf(floor) {
  if (floor < 1) return -1;                    // the "no biome yet" sentinel
  for (let i = 0; i < BIOMES.length; i++) {
    const b = BIOMES[i];
    if (floor >= b.start && (b.end == null || floor <= b.end)) return i;
  }
  return BIOMES.length - 1;                     // beyond the last end: the open band holds
}
const FOES = {
  bat:      { name:'Abyssal Creep',   hp:(f,p)=> 9 + 3*f + 2*p, dmg:f=> 2 + f,      spd:90, atk:1.1, gold:1, tier:1 },
  skeleton: { name:'Shadow Phantom',  hp:(f,p)=>16 + 5*f + 3*p, dmg:f=> 4 + f,     spd:55, atk:1.9, gold:1, tier:1 },
  mushroom: { name:'Gothic Warbeast', hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 6 + f,     spd:34, atk:2.4, gold:2, tier:2 },
  orc:      { name:'Mutated Warbrute',hp:(f,p)=>38 + 11*f + 5*p,dmg:f=> 9 + 2*f,   spd:42, atk:2.1, gold:3, tier:2 },
  /* PT1.3 — the Mimic: the owner's "chest monster". It never rolls from the
     biome pools; it spawns from the wave's chest roll instead (a share of the
     1-in-26 chest spawns, balance chests.mimic_chance) and wears the chest's
     own art. It is a full hostile — walks, bites the raid line, counts toward
     phaseTarget — and its death pays the CHEST bounty (the hoard it swallowed,
     same math as hitChest), not the foe gold below. */
  mimic:    { name:'Mimic',           hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 5 + f,     spd:24, atk:2.0, gold:2, tier:2 },
};
/* PT5: biome-specific foe mixes — each depth band fields its own roster and
   flavor-names the shared foe bodies, and every biome has its OWN boss pair.
   PT1.8: the mix is now a full VISUAL roster too — `sprites` maps each chassis
   to that biome's dedicated model (the tools/Character art library; chassis
   stats and floor gates are untouched — the plan's "preserve existing
   combat statistics"). RPT0.3: the POOLS themselves are data now — each
   entry reads its mix from the biomes.yaml payload above (the plan's
   "encounter rules" per band); the names/sprites presentation follows in
   RPT0.4. The Sunless Gate keeps the original 3D bodies (no `sprites` map =
   the chassis keys), so the depths change face from floor 21. */
const BIOME_FOES = [
  { pool: BIOMES[0].mobPool, names:{} },
  { pool: BIOMES[1].mobPool,
    names:{ mushroom:'Sporeback Brute', skeleton:'Rotshambler', bat:'Sporebat' },
    sprites:{ mushroom:'myc', skeleton:'cadaver', bat:'sporebat' } },
  { pool: BIOMES[2].mobPool,
    names:{ bat:'Rime Watcher', skeleton:'Rime Phantom', orc:'Jotunn Brute' },
    sprites:{ bat:'rimeye', skeleton:'frosts', orc:'icegolem' } },
  { pool: BIOMES[3].mobPool,
    names:{ orc:'Forgeborn Brute', mushroom:'Cinder Imp', bat:'Ember Wisp' },
    sprites:{ orc:'balor', mushroom:'cimp', bat:'felem' } },
  { pool: BIOMES[4].mobPool,
    names:{ skeleton:'Void Echo', bat:'Null Wisp', orc:'Rift Warbrute' },
    sprites:{ skeleton:'wskull', bat:'nwisp', orc:'dspawn' } },
  { pool: BIOMES[5].mobPool,
    names:{ skeleton:'Bone Courtier', orc:'Abyss Warden', mushroom:'Deep Warbeast' },
    sprites:{ skeleton:'dbones', orc:'stroll', mushroom:'thound' } },
];
/* PT1.8: every biome's milestone bosses are DEDICATED models (the plan's
   "do not substitute generic recolored bosses" — the old sepia/hue identity
   tints are gone). `majorArt` rides the mid-biome milestone (floor %20 == 10,
   scale 1.35), `zoneArt` the biome finale (floor %20 == 0, scale 1.75) AND the
   biome's everyday floor Tyrants (scale 1.0) — the zone model is the apex of
   the tyrant you fight all biome long. The Sunless Gate's zone boss keeps the
   Minotaur Chieftain art (`boss`), now dedicated to that biome. */
const BIOME_BOSSES = [
  { major:'The Gate Warden',   zone:'Tyrant of the Sunless Gate', majorArt:'bmaj1', zoneArt:'boss' },
  { major:'The Spore Monarch', zone:'Fungal Colossus',            majorArt:'bmaj2', zoneArt:'bzone2' },
  { major:'The Rimeward',      zone:'Hoarfrost Tyrant',           majorArt:'bmaj3', zoneArt:'bzone3' },
  { major:'The Kiln Marshal',  zone:'Forge Tyrant',               majorArt:'bmaj4', zoneArt:'bzone4' },
  { major:'The Null Herald',   zone:'Void Tyrant',                majorArt:'bmaj5', zoneArt:'bzone5' },
  { major:'The First Tyrant',  zone:'Abyssal Sovereign',          majorArt:'bmaj6', zoneArt:'bzone6' },
];
/* PT1.8: the elite champions — one rare model per biome (the plan's "elite
   variants"), spawned from the wave's first foe slot (balance.elites.*).
   Elites ride the orc chassis (the standard top tier) through the declared
   multipliers; they count toward the phase and die like any hostile. */
const BIOME_ELITES = [
  { name:'Nightstalker',       art:'vamp' },
  { name:'Shrieker Matriarch', art:'shriek' },
  { name:'Hoarfrost Cyclops',  art:'cyclops' },
  { name:'Kiln Pyromancer',    art:'pyro' },
  { name:'Null Watcher',       art:'owatcher' },
  { name:'Abyssal Ettin',      art:'ettin' },
];
function eliteNameOf(floor) {
  const bi = Math.min(biomeIndexOf(floor), BIOME_ELITES.length - 1);
  return (BIOME_ELITES[Math.max(0, bi)] || {}).name || 'Elite';
}
function foeNameOf(type) {
  const bi = (typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.idx : 0;
  const bf = BIOME_FOES[Math.min(bi, BIOME_FOES.length - 1)] || {};
  return (bf.names && bf.names[type]) || (FOES[type] ? FOES[type].name : type);
}
function bossNameOf(floor) {
  const bi = Math.min(biomeIndexOf(floor), BIOME_BOSSES.length - 1);
  const bb = BIOME_BOSSES[Math.max(0, bi)] || {};
  return (floor % 20 === 0) ? (bb.zone || 'Zone Boss') : (floor % 20 === 10 ? (bb.major || 'Major Boss') : `Floor ${floor} Tyrant`);
};
// coin value tiers (template's coin-optimization: ≤8 coins per drop, richer sprites)
const COIN_TIERS = [
  { v:1,   spr:'gold_1' }, { v:15,  spr:'gold_2' }, { v:30,  spr:'gold_3' },
  { v:85,  spr:'gold_4' }, { v:200, spr:'gold_bag' },
];
function coinsFor(total, x, y) {
  const out = [];
  let left = Math.max(1, Math.round(total));
  while (left > 0 && out.length < 8) {
    let t = COIN_TIERS[0];
    for (const c of COIN_TIERS) if (c.v <= left && c.v > t.v) t = c;  // biggest coin that fits
    out.push({ tier:t, x:x + R(-8, 8), y:y + R(-6, 2), vx:R(-55, 30), vy:R(-190, -120), settled:false, t:0, dead:false });
    left -= t.v;
  }
  if (left > 0 && out.length) out[out.length - 1].carry = left;       // remainder rides the last coin
  return out;
}

