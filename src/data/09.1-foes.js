// [SEC-09.1] MONSTERS & COMBAT · JS DATA · enemy roster defs
/* ── ENEMIES · template roster + D&D flavor ────────────────────────── */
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
   flavor-names the shared foe bodies, and every biome has its OWN boss pair. */
const BIOME_FOES = [
  { pool:['skeleton','bat','skeleton','orc','mushroom'], names:{} },
  { pool:['mushroom','mushroom','skeleton','bat'],       names:{ mushroom:'Sporeback Brute', skeleton:'Rotshambler', bat:'Sporebat' } },
  { pool:['bat','skeleton','orc','bat'],                 names:{ bat:'Frost Bat', skeleton:'Rime Phantom', orc:'Jotunn Brute' } },
  { pool:['orc','mushroom','bat','orc'],                 names:{ orc:'Forgeborn Brute', mushroom:'Cinder Warbeast', bat:'Ember Wisp' } },
  { pool:['skeleton','bat','orc','skeleton'],            names:{ skeleton:'Void Echo', bat:'Null Wisp', orc:'Rift Warbrute' } },
  { pool:['skeleton','skeleton','orc','mushroom'],       names:{ skeleton:'Bone Courtier', orc:'Abyss Warden', mushroom:'Deep Warbeast' } },
];
const BIOME_BOSSES = [
  { major:'The Gate Warden',   zone:'Tyrant of the Sunless Gate' },
  { major:'The Spore Monarch', zone:'Fungal Colossus' },
  { major:'The Rimeward',      zone:'Hoarfrost Tyrant' },
  { major:'The Kiln Marshal',  zone:'Forge Tyrant' },
  { major:'The Null Herald',   zone:'Void Tyrant' },
  { major:'The First Tyrant',  zone:'Abyssal Sovereign' },
];
function foeNameOf(type) {
  const bi = (typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.idx : 0;
  const bf = BIOME_FOES[Math.min(bi, BIOME_FOES.length - 1)] || {};
  return (bf.names && bf.names[type]) || (FOES[type] ? FOES[type].name : type);
}
function bossNameOf(floor) {
  const bi = Math.min(Math.floor((floor - 1) / 20), BIOME_BOSSES.length - 1);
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

