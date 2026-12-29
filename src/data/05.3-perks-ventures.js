// [SEC-05.3] TOWN & GUILD · JS DATA · renown perks, ventures data
/* ── RENOWN PERKS (meta, from the Tavern & Tyrants tree) ───────────── */
/* RPT0.1: the ten perk cards (names, icons, renown costs, rank counts,
   descriptions) live in settings/enhancements.yaml — the ids are the
   permanent Meta.perks save keys and the perk effects stay in code,
   keyed by these ids. The ×1.6 rank curve is a gameplay formula and
   stays in [SEC-16]. */
const PERKS = [
  { id:'quickdraw', name:"{{forge.quickdraw.name}}", icon:gi('{{forge.quickdraw.icon}}'), cost:{{forge.quickdraw.cost}}, ranks:{{forge.quickdraw.ranks}}, desc:"{{forge.quickdraw.desc}}" },
  { id:'owner',     name:"{{forge.owner.name}}",     icon:gi('{{forge.owner.icon}}'),     cost:{{forge.owner.cost}},     ranks:{{forge.owner.ranks}},     desc:"{{forge.owner.desc}}" },
  { id:'hardened',  name:"{{forge.hardened.name}}",  icon:gi('{{forge.hardened.icon}}'),  cost:{{forge.hardened.cost}},  ranks:{{forge.hardened.ranks}},  desc:"{{forge.hardened.desc}}" },
  { id:'magnet',    name:"{{forge.magnet.name}}",    icon:gi('{{forge.magnet.icon}}'),    cost:{{forge.magnet.cost}},    ranks:{{forge.magnet.ranks}},    desc:"{{forge.magnet.desc}}" },
  { id:'overclock', name:"{{forge.overclock.name}}", icon:gi('{{forge.overclock.icon}}'), cost:{{forge.overclock.cost}}, ranks:{{forge.overclock.ranks}}, desc:"{{forge.overclock.desc}}" },
  { id:'lucky',     name:"{{forge.lucky.name}}",     icon:gi('{{forge.lucky.icon}}'),     cost:{{forge.lucky.cost}},     ranks:{{forge.lucky.ranks}},     desc:"{{forge.lucky.desc}}" },
  { id:'commander', name:"{{forge.commander.name}}", icon:gi('{{forge.commander.icon}}'), cost:{{forge.commander.cost}}, ranks:{{forge.commander.ranks}}, desc:"{{forge.commander.desc}}" },
  { id:'ascendant', name:"{{forge.ascendant.name}}", icon:gi('{{forge.ascendant.icon}}'), cost:{{forge.ascendant.cost}}, ranks:{{forge.ascendant.ranks}}, desc:"{{forge.ascendant.desc}}" },
  { id:'vault',     name:"{{forge.vault.name}}",     icon:gi('{{forge.vault.icon}}'),     cost:{{forge.vault.cost}},     ranks:{{forge.vault.ranks}},     desc:"{{forge.vault.desc}}" },
  { id:'mastery',   name:"{{forge.mastery.name}}",   icon:gi('{{forge.mastery.icon}}'),   cost:{{forge.mastery.cost}},   ranks:{{forge.mastery.ranks}},   desc:"{{forge.mastery.desc}}" },
];

/* ── GUILD VENTURES (offline gold income) ──────────────────────────── */
const VENTURES = [
  { id:'taproom', name:'Taproom',            icon:gi('beer'), base:100,   rate:0.5,  desc:'Ale keeps flowing, coin keeps coming.' },
  { id:'slots',   name:'Rigged Slots',       icon:gi('slot'), base:400,   rate:1.2,  desc:'The house always wins.' },
  { id:'cards',   name:'Marked Cards',       icon:gi('jester'), base:1200,  rate:2.5,  desc:'The dealer winks. You profit.' },
  { id:'dice',    name:'Loaded Dice',        icon:gi('d20'), base:3000,  rate:5,    desc:'Sevens on demand.' },
  { id:'fights',  name:'Fixed Fights',       icon:gi('boxing'), base:7000,  rate:10,   desc:'The underdog takes a dive.' },
  { id:'alley',   name:'Back Alley Dealings',icon:gi('herb'), base:15000, rate:20,   desc:'Dreamleaf and moondust, off the books.' },
];
function ventureCost(v, lvl) { return Math.round(v.base * Math.pow({{balance.ventures.cost_curve}}, lvl)); }
const tavernLevel = () => VENTURES.reduce((s, v) => s + (Meta.ventures[v.id] || 0), 0);
const offlineCapH = () => {{balance.offline.cap_base_h}} + 2 * tavernLevel();
const offlineEff = () => Math.min({{balance.offline.eff_cap}}, {{balance.offline.eff_base}} + 0.04 * tavernLevel());
const goldPerSec = () => VENTURES.reduce((s, v) => s + (Meta.ventures[v.id] || 0) * v.rate, 0) * legendMult();
const legendMult = () => 1 + {{balance.renown.legend_per_run}} * (Meta.stats.totalRuns || 0);

