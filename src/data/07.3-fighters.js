// [SEC-07.3] MARKET & ECONOMY · JS DATA · fighter market roster
/* ── FIGHTER MARKET (lite, from the Tavern & Tyrants pit) ──────────── */
const FIGHTERS = [
  { id:'bosun',   name:'Bosun "Barrel" Kegs',  vol:0.05 },
  { id:'mags',    name:'Magpie Mags',          vol:0.03 },
  { id:'sister',  name:'Sister Sabine',        vol:0.04 },
  { id:'gorm',    name:'Gorm the Unbowed',     vol:0.06 },
  { id:'petra',   name:'Petra Halfglass',      vol:0.035 },
  { id:'rattson', name:'"Kingpin" Rattson',    vol:0.08 },
];
const MARKET_TICK = 4;        // seconds between price ticks
const MARKET_BOUT = 42;       // seconds between bouts

