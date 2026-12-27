// [SEC-08.1] UPGRADES & GEAR · JS DATA · merchant upgrade defs
/* ── MERCHANT upgrades · template DNA: cost ×1.4 per level ─────────── */
const SHOP = {
  blade:   { name:'Blade Training',      icon:gi('swords'), base:12,  desc:lv=>`+1 click damage  (now +${lv})` },
  bounty:  { name:'Bounty Contracts',    icon:gi('scroll'), base:15,  desc:lv=>`+2 gold per kill  (now +${lv*2})` },
  guard:   { name:'Guard Stance',        icon:gi('shield'), base:20,  desc:lv=>`+15 max HP, heal 15  (now +${lv*15})` },
  archer:    { name:'{{characters.archer.name}}', icon:gi('{{characters.archer.icon}}'), base:{{characters.archer.shop_base}},  unlock:{{characters.archer.shop_unlock}}, per:'+3 shard damage', ally:'archer' },
  cleric:    { name:'{{characters.cleric.name}}',       icon:gi('{{characters.cleric.icon}}'),  base:{{characters.cleric.shop_base}}, unlock:{{characters.cleric.shop_unlock}}, per:'+2 healing',      ally:'cleric' },
  mage:      { name:'{{characters.mage.name}}',   icon:gi('{{characters.mage.icon}}'),     base:{{characters.mage.shop_base}}, unlock:{{characters.mage.shop_unlock}}, per:'+5 bolt damage',  ally:'mage' },
  engineer:  { name:'{{characters.engineer.name}}',     icon:gi('{{characters.engineer.icon}}'),     base:{{characters.engineer.shop_base}}, unlock:{{characters.engineer.shop_unlock}}, per:'+6 bomb damage',  ally:'engineer' },
  king:      { name:'{{characters.king.name}}',     icon:gi('{{characters.king.icon}}'),   base:{{characters.king.shop_base}}, unlock:{{characters.king.shop_unlock}}, per:'+8 slam damage',  ally:'king' },
};
function shopCost(id, run) {
  const s = SHOP[id];
  const lv = run.shop[id] || 0;
  if (s.ally && lv === 0) return Math.round(s.unlock * shopPriceMult(run));
  return Math.round(s.base * Math.pow({{balance.shop.cost_curve}}, Math.max(0, lv - (s.ally ? 1 : 0))) * shopPriceMult(run));
}
const shopPriceMult = run => Math.max({{balance.shop.cha_cap}}, 1 - statMod(run.stats.CHA) * {{balance.shop.cha_discount}});

