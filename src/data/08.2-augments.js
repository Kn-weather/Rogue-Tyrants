// [SEC-08.2] UPGRADES & BOONS · JS DATA · eldritch augment defs
/* ── AUGMENTS (draft 1-of-3 after each Tyrant) ─────────────────────── */
/* RPT0.1: the 21 boon definitions (names, tiers, descriptions) live in
   settings/enhancements.yaml — the ids are the permanent save keys and
   the effect handlers stay in code, keyed by these ids. The draft-tier
   ramp and pool logic below are gameplay formulas and stay here. */
const AUGMENTS = [
  // IRON
  { id:'dual',     tier:"{{boons.dual.tier}}",     name:"{{boons.dual.name}}",     desc:"{{boons.dual.desc}}" },
  { id:'tongue',   tier:"{{boons.tongue.tier}}",   name:"{{boons.tongue.name}}",   desc:"{{boons.tongue.desc}}" },
  { id:'steady',   tier:"{{boons.steady.tier}}",   name:"{{boons.steady.name}}",   desc:"{{boons.steady.desc}}" },
  { id:'savage',   tier:"{{boons.savage.tier}}",   name:"{{boons.savage.name}}",   desc:"{{boons.savage.desc}}" },
  { id:'pierce',   tier:"{{boons.pierce.tier}}",   name:"{{boons.pierce.name}}",   desc:"{{boons.pierce.desc}}" },
  { id:'keen',     tier:"{{boons.keen.tier}}",     name:"{{boons.keen.name}}",     desc:"{{boons.keen.desc}}" },
  { id:'tempo',    tier:"{{boons.tempo.tier}}",    name:"{{boons.tempo.name}}",    desc:"{{boons.tempo.desc}}" },
  // GOLD
  { id:'luck',     tier:"{{boons.luck.tier}}",     name:"{{boons.luck.name}}",     desc:"{{boons.luck.desc}}" },
  { id:'loaded',   tier:"{{boons.loaded.tier}}",   name:"{{boons.loaded.name}}",   desc:"{{boons.loaded.desc}}" },
  { id:'fireball', tier:"{{boons.fireball.tier}}", name:"{{boons.fireball.name}}", desc:"{{boons.fireball.desc}}" },
  { id:'vamp',     tier:"{{boons.vamp.tier}}",     name:"{{boons.vamp.name}}",     desc:"{{boons.vamp.desc}}" },
  { id:'economy',  tier:"{{boons.economy.tier}}",  name:"{{boons.economy.name}}",  desc:"{{boons.economy.desc}}" },
  { id:'heartsurg',tier:"{{boons.heartsurg.tier}}",name:"{{boons.heartsurg.name}}", desc:"{{boons.heartsurg.desc}}" },
  { id:'quickened',tier:"{{boons.quickened.tier}}",name:"{{boons.quickened.name}}", desc:"{{boons.quickened.desc}}" },
  { id:'necro',    tier:"{{boons.necro.tier}}",    name:"{{boons.necro.name}}",    desc:"{{boons.necro.desc}}" },
  { id:'titan',    tier:"{{boons.titan.tier}}",    name:"{{boons.titan.name}}",    desc:"{{boons.titan.desc}}" },
  // PRISMATIC
  { id:'archfiend',tier:"{{boons.archfiend.tier}}",name:"{{boons.archfiend.name}}", desc:"{{boons.archfiend.desc}}" },
  { id:'deck',     tier:"{{boons.deck.tier}}",     name:"{{boons.deck.name}}",     desc:"{{boons.deck.desc}}" },
  { id:'chrono',   tier:"{{boons.chrono.tier}}",   name:"{{boons.chrono.name}}",   desc:"{{boons.chrono.desc}}" },
  { id:'resolve',  tier:"{{boons.resolve.tier}}",  name:"{{boons.resolve.name}}",  desc:"{{boons.resolve.desc}}" },
  { id:'multiclass',tier:"{{boons.multiclass.tier}}",name:"{{boons.multiclass.name}}", desc:"{{boons.multiclass.desc}}" },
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

