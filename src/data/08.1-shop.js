// [SEC-08.1] UPGRADES & GEAR · JS DATA · merchant upgrade defs
/* ── MERCHANT upgrades · template DNA: cost ×1.4 per level ─────────── */
/* RPT0.1: the upgrade cards (names, icons, base costs, per-level effect
   text) live in settings/enhancements.yaml — the ally hires keep their
   roster identity in settings/characters.yaml (R3) and take only their
   per-level text from the merchant group. The price curve, the CHA
   discount and the "(now +N)" level formulas stay here in code: YAML
   describes, JavaScript executes. */
const shopDesc = (per, step) => lv => `${per}  (now +${lv * step})`;
const SHOP = {
  blade:   { name:"{{merchant.blade.name}}", icon:gi('{{merchant.blade.icon}}'), base:{{merchant.blade.base}}, per:"{{merchant.blade.per}}", desc:shopDesc("{{merchant.blade.per}}", 1) },
  bounty:  { name:"{{merchant.bounty.name}}", icon:gi('{{merchant.bounty.icon}}'), base:{{merchant.bounty.base}}, per:"{{merchant.bounty.per}}", desc:shopDesc("{{merchant.bounty.per}}", 2) },
  guard:   { name:"{{merchant.guard.name}}", icon:gi('{{merchant.guard.icon}}'), base:{{merchant.guard.base}}, per:"{{merchant.guard.per}}", desc:shopDesc("{{merchant.guard.per}}", 15) },
  archer:    { name:'{{characters.archer.name}}', icon:gi('{{characters.archer.icon}}'), base:{{characters.archer.shop_base}}, unlock:{{characters.archer.shop_unlock}}, per:"{{merchant.archer.per}}", ally:'archer' },
  cleric:    { name:'{{characters.cleric.name}}',       icon:gi('{{characters.cleric.icon}}'),  base:{{characters.cleric.shop_base}}, unlock:{{characters.cleric.shop_unlock}}, per:"{{merchant.cleric.per}}",      ally:'cleric' },
  mage:      { name:'{{characters.mage.name}}',   icon:gi('{{characters.mage.icon}}'),     base:{{characters.mage.shop_base}}, unlock:{{characters.mage.shop_unlock}}, per:"{{merchant.mage.per}}",  ally:'mage' },
  engineer:  { name:'{{characters.engineer.name}}',     icon:gi('{{characters.engineer.icon}}'),     base:{{characters.engineer.shop_base}}, unlock:{{characters.engineer.shop_unlock}}, per:"{{merchant.engineer.per}}",     ally:'engineer' },
  king:      { name:'{{characters.king.name}}',     icon:gi('{{characters.king.icon}}'),   base:{{characters.king.shop_base}}, unlock:{{characters.king.shop_unlock}}, per:"{{merchant.king.per}}",   ally:'king' },
};
function shopCost(id, run) {
  const s = SHOP[id];
  const lv = run.shop[id] || 0;
  if (s.ally && lv === 0) return Math.round(s.unlock * shopPriceMult(run));
  return Math.round(s.base * Math.pow({{balance.shop.cost_curve}}, Math.max(0, lv - (s.ally ? 1 : 0))) * shopPriceMult(run));
}
const shopPriceMult = run => Math.max({{balance.shop.cha_cap}}, 1 - statMod(run.stats.CHA) * {{balance.shop.cha_discount}});

