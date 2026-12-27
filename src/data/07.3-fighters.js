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
const MARKET_TICK = {{balance.market.tick_s}};        // seconds between price ticks
const MARKET_BOUT = {{balance.market.bout_s}};       // seconds between bouts
/* R4 (F2): the six base prices live in settings (balance.market.base_prices).
   The market save stores RUNTIME STATE ONLY keyed by fighter id — names,
   volatility and base prices always re-sync from these definitions on load. */
const MARKET_BASE = {{balance.market.base_prices}};
const FDEF = {}; FIGHTERS.forEach(f => FDEF[f.id] = { name: f.name, vol: f.vol, base: MARKET_BASE[f.id] });

