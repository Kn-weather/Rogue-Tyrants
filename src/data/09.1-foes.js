// [SEC-09.1] MONSTERS & COMBAT · JS DATA · enemy roster defs
/* ── ENEMIES · template roster + D&D flavor ────────────────────────── */
/* RPT0.3: the world table now lives in settings/biomes.yaml — one band per
   depth of the Tyrants' pit (id, name, flavor, floor range, level art,
   light grading, weather, foe pool), emitted by the build as the BIOMES
   payload below. RPT0.4: the foe table now lives in settings/mobs.yaml —
   the five chassis (template name, sprite model, facing, the fly flag,
   category, and the hp/dmg curves as bare coefficients: hp is
   base + floor×f + phase×p, dmg is base + floor×f — the exact shipped
   formulas, re-composed here from data, never executed from YAML) and
   the six bands' roster tables (each band's foe display names/models,
   its Major/Zone boss pair and its elite champion, keyed by the
   biomes.yaml band id), emitted as the MOBS payload below. The build
   validates every sprite reference against the embedded pack, every
   facing, the 1:1 band match, and that every biome pool names a normal
   chassis (the Mimic arrives through the chest roll, never a pool).
   Behavior stays in code: the elite champion rides the orc chassis
   through balance.elites.*, the boss HP/scale/summon mechanics and the
   %20 milestones live in [SEC-09.3], and the Mimic's chest branch in
   [SEC-12] draws the chest family regardless of its sprite field. */
const BIOMES = {{biomes.bands.payload}};
const MOBS = {{mobs.table.payload}};
function biomeIndexOf(floor) {
  if (floor < 1) return -1;                    // the "no biome yet" sentinel
  for (let i = 0; i < BIOMES.length; i++) {
    const b = BIOMES[i];
    if (floor >= b.start && (b.end == null || floor <= b.end)) return i;
  }
  return BIOMES.length - 1;                     // beyond the last end: the open band holds
}
/* the chassis: stats re-composed from the mobs.yaml coefficients —
   FOES is the same table the code always read (hp(floor, phase0),
   dmg(floor), spd, atk, gold, tier), now keyed by the payload's ids in
   the payload's order. The fly flag rides the data (the bat hovers;
   elites never fly — [SEC-09.3] reads cf.fly). */
const FOES = {};
for (const _id of Object.keys(MOBS.chassis)) {
  const _m = MOBS.chassis[_id];
  FOES[_id] = {
    name: _m.name, fly: _m.fly,
    hp: (f, p) => _m.hp.base + _m.hp.floor * f + _m.hp.phase * p,
    dmg: (f) => _m.dmg.base + _m.dmg.floor * f,
    spd: _m.spd, atk: _m.atk, gold: _m.gold, tier: _m.tier,
  };
}
/* PT5: biome-specific foe mixes — each depth band fields its own roster and
   flavor-names the shared foe bodies, and every biome has its OWN boss pair.
   PT1.8: the mix is a full VISUAL roster too — the band's `sprites` map
   gives each chassis that biome's dedicated model (the tools/Character art
   library; chassis stats and floor gates are untouched — the plan's
   "preserve existing combat statistics"). RPT0.3: the POOLS are data
   (biomes.yaml — each entry reads its mix from the world table's payload).
   RPT0.4: the names/sprites presentation, the boss pairs and the elite
   champions are data too (mobs.yaml — index-aligned with BIOMES, the
   build refuses a mismatch). The Sunless Gate carries no `foes` overrides
   (the chassis keys), so the depths change face from floor 21. */
const BIOME_FOES = BIOMES.map((b, i) => {
  const _band = MOBS.bands[i] || {};
  const _names = {}, _sprites = {};
  for (const _k of Object.keys(_band.foes || {})) {
    _names[_k] = _band.foes[_k].name;
    _sprites[_k] = _band.foes[_k].sprite;
  }
  return { pool: b.mobPool, names: _names, sprites: _sprites };
});
/* PT1.8: every biome's milestone bosses are DEDICATED models (the plan's
   "do not substitute generic recolored bosses" — the old sepia/hue identity
   tints are gone). `majorArt` rides the mid-biome milestone (floor %20 == 10,
   scale 1.35), `zoneArt` the biome finale (floor %20 == 0, scale 1.75) AND
   the biome's everyday floor Tyrants (scale 1.0) — the zone model is the apex
   of the tyrant you fight all biome long. The Sunless Gate's zone boss keeps
   the Minotaur Chieftain art (`boss`), now dedicated to that biome. */
const BIOME_BOSSES = MOBS.bands.map((band) => ({
  major: band.boss.major, zone: band.boss.zone,
  majorArt: band.boss.majorArt, zoneArt: band.boss.zoneArt,
}));
/* PT1.8: the elite champions — one rare model per biome (the plan's "elite
   variants"), spawned from the wave's first foe slot (balance.elites.*).
   Elites ride the orc chassis (the standard top tier) through the declared
   multipliers; they count toward the phase and die like any hostile. */
const BIOME_ELITES = MOBS.bands.map((band) => ({ name: band.elite.name, art: band.elite.art }));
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
