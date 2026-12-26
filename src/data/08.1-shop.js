// [SEC-08.1] UPGRADES & GEAR · JS DATA · merchant upgrade defs
/* ── MERCHANT upgrades · template DNA: cost ×1.4 per level ─────────── */
const SHOP = {
  blade:   { name:'Blade Training',      icon:gi('swords'), base:12,  desc:lv=>`+1 click damage  (now +${lv})` },
  bounty:  { name:'Bounty Contracts',    icon:gi('scroll'), base:15,  desc:lv=>`+2 gold per kill  (now +${lv*2})` },
  guard:   { name:'Guard Stance',        icon:gi('shield'), base:20,  desc:lv=>`+15 max HP, heal 15  (now +${lv*15})` },
  archer:    { name:'Silverstorm Sentinel', icon:gi('snowflake'), base:60,  unlock:30, per:'+3 shard damage', ally:'archer' },
  cleric:    { name:'Crimson Cleric',       icon:gi('sparkle'),  base:130, unlock:25, per:'+2 healing',      ally:'cleric' },
  mage:      { name:'Oathbreaker Seraph',   icon:gi('wand'),     base:170, unlock:45, per:'+5 bolt damage',  ally:'mage' },
  engineer:  { name:'Gothic Grenadier',     icon:gi('bomb'),     base:200, unlock:55, per:'+6 bomb damage',  ally:'engineer' },
  king:      { name:'Oathbound Knight',     icon:gi('shield'),   base:240, unlock:70, per:'+8 slam damage',  ally:'king' },
};
function shopCost(id, run) {
  const s = SHOP[id];
  const lv = run.shop[id] || 0;
  if (s.ally && lv === 0) return Math.round(s.unlock * shopPriceMult(run));
  return Math.round(s.base * Math.pow(1.4, Math.max(0, lv - (s.ally ? 1 : 0))) * shopPriceMult(run));
}
const shopPriceMult = run => Math.max(0.55, 1 - statMod(run.stats.CHA) * 0.04);

