// [SEC-08.2] UPGRADES & BOONS · JS DATA · eldritch augment defs
/* ── AUGMENTS (draft 1-of-3 after each Tyrant) ─────────────────────── */
const AUGMENTS = [
  // IRON
  { id:'dual',     tier:'iron', name:'Dual Wielder',        desc:'A blade in each hand. +25% click damage.' },
  { id:'tongue',   tier:'iron', name:'Silver Tongue',       desc:'+20% gold from all kills.' },
  { id:'steady',   tier:'iron', name:'Steady Hands',        desc:'Combo window doubled (3s).' },
  { id:'savage',   tier:'iron', name:'Savage Attacker',     desc:'+20% critical hit damage.' },
  { id:'pierce',   tier:'iron', name:'Elemental Piercer',   desc:'Allies deal +25% damage.' },
  { id:'keen',     tier:'iron', name:'Keen Mind',           desc:'+2 to every d20 save & check.' },
  { id:'tempo',    tier:'iron', name:'Battle Cadence',   desc:'Class ability cooldowns −15% (stacks).' },
  // GOLD
  { id:'luck',     tier:'gold', name:'Halfling Luck',       desc:'50% chance to ignore fumbles.' },
  { id:'loaded',   tier:'gold', name:'Loaded d20',          desc:'Critical range widened by 1.' },
  { id:'fireball', tier:'gold', name:'Crit Fireball',       desc:'Crits splash 50% damage to all foes.' },
  { id:'vamp',     tier:'gold', name:'Vampiric Essence',    desc:'Crits heal 5% of your max HP.' },
  { id:'economy',  tier:'gold', name:'Action Economy',      desc:'Allies attack 50% faster.' },
  { id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'{{characters.cleric.role}} healing +100%, +10 shield each floor.' },
  { id:'quickened',tier:'gold', name:'Quickened Sigils',    desc:'Class ability cooldowns −25% (stacks).' },
  { id:'necro',    tier:'gold', name:'Necromancy 101',      desc:'Wakes the {{pets.phantom.name}} — buy it at the Dungeon Merchant (needs {{characters.hero.name}} L4). Its power grows with every copy drafted.' },
  { id:'titan',    tier:'gold', name:'Titan\'s Might',      desc:'+4 STR (clicks hit harder).' },
  // PRISMATIC
  { id:'archfiend',tier:'pris', name:'Pact of the Archfiend',desc:'Critical multiplier +3×.' },
  { id:'deck',     tier:'pris', name:'Deck of Many Things',  desc:'A gold bag (45×floor) drops each floor.' },
  { id:'chrono',   tier:'pris', name:'Chronomancer',         desc:'Merchant prices −25%.' },
  { id:'resolve',  tier:'pris', name:'Champion\'s Resolve',  desc:'+60 max HP and a full heal.' },
  { id:'multiclass',tier:'pris',name:'Multiclass Madness',   desc:'+2 STR, DEX, CON and CHA.' },
];
const augById = id => AUGMENTS.find(a => a.id === id);
function draftTierWeights(floor) { // ramps toward gold/prismatic with depth
  const p = clamp((floor - 1) / 14, 0, 1);
  return { iron: 70 - 30 * p, gold: 25 + 20 * p, pris: 5 + 12 * p };
}
function rollDraft(exclude) {
  const w = draftTierWeights(Run.floor);
  const pool = AUGMENTS.filter(a => !(exclude || []).includes(a.id));
  const safe = pool.length >= 3 ? pool : AUGMENTS.filter(a => a.id === 'resolve' || true);
  const chosen = [];
  const tiers = ['iron','gold','pris'];
  return [0, 1, 2].map(() => {
    const t = weighted(tiers.map(x => ({ w: w[x], x }))).x;
    let cands = safe.filter(a => a.tier === t && !chosen.includes(a.id));
    if (!cands.length) cands = safe.filter(a => !chosen.includes(a.id));
    if (!cands.length) cands = safe;
    const a = pick(cands);
    chosen.push(a.id);
    return a;
  });
}

