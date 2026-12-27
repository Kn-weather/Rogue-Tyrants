// [SEC-05.3] TOWN & GUILD · JS DATA · renown perks, ventures data
/* ── RENOWN PERKS (meta, from the Tavern & Tyrants tree) ───────────── */
const PERKS = [
  { id:'quickdraw', name:'Quickdraw Strike',    icon:gi('fencing'), cost:2,  ranks:3, desc:'+25% ally attack speed per rank' },
  { id:'owner',     name:'Tavern Owner',        icon:gi('beer'), cost:3,  ranks:1, desc:'Every run starts with +60 gold & 1 free Blade level' },
  { id:'hardened',  name:'Battle Hardened',     icon:gi('muscle'), cost:5,  ranks:1, desc:'+15% all damage, permanently' },
  { id:'magnet',    name:'Golden Magnet',       icon:gi('magnet'), cost:3,  ranks:2, desc:'Golden d20 spawns 25% faster per rank' },
  { id:'overclock', name:'Overclocked d20',     icon:gi('stopwatch'), cost:6,  ranks:1, desc:'+1 crit range; every 10th click is a guaranteed crit' },
  { id:'lucky',     name:'Lucky Soul',          icon:gi('clover'), cost:8,  ranks:1, desc:'50% chance to ignore combat fumbles' },
  { id:'commander', name:'Veteran Commander',   icon:gi('medal'), cost:8,  ranks:1, desc:'+25% ally damage, permanently' },
  { id:'ascendant', name:'Critical Ascendant',  icon:gi('sparkle'), cost:12, ranks:1, desc:'+1× critical multiplier' },
  { id:'vault',     name:'Vault of the High Roller', icon:gi('bank'), cost:10, ranks:1, desc:'Fallen runs keep 100% of leftover gold (instead of 40%)' },
  { id:'mastery',   name:'Renown Mastery',      icon:gi('trophy'), cost:15, ranks:1, desc:'+50% Renown from every run' },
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

