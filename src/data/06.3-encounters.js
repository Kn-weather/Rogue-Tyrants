// [SEC-06.3] MINIGAMES & DICE · JS DATA · DM encounters, die art, gd20
/* ── DM ENCOUNTERS (in-run d20 events) ─────────────────────────────── */
/* ═══ PT3.1: the golden icosahedron die art — T&T v26.12.22-W-7 reference ═══
   The shared SVG <defs> (face gradients, hex clip, grain filter, glint) are
   mounted at the end of <body>. D20_ART drops the three outcome variants
   (gold / emerald / red) into every modal .d20big AFTER the number span —
   die.firstChild.textContent keeps working, and .crit/.fail swap the faces. */
const D20_ART = '<span class="die-art die-gold">' + '<svg viewBox="-4 -4 108 108" aria-hidden="true" focusable="false"><polygon points="50,0 6.7,25 6.7,75" fill="url(#cd-g-l)"/><polygon points="50,0 93.3,25 93.3,75" fill="url(#cd-g-r)"/><polygon points="6.7,25 6.7,75 50,100" fill="url(#cd-g-lo)"/><polygon points="93.3,25 93.3,75 50,100" fill="url(#cd-g-lo)"/><polygon points="6.7,75 93.3,75 50,100" fill="url(#cd-g-b)"/><polygon points="50,0 93.3,75 6.7,75" fill="url(#cd-g-f)"/><path d="M50 0 L6.7 75 M50 0 L93.3 75 M6.7 75 H93.3 M50 100 L6.7 25 M50 100 L93.3 25" fill="none" stroke="{{theme.colors.die_base}}" stroke-opacity=".62" stroke-width="1.1" stroke-linejoin="round"/><polygon points="50,11 83,68 17,68" fill="rgba(40,10,0,.3)" stroke="rgba(255,240,200,.28)" stroke-width=".8" stroke-linejoin="round"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="#fff" filter="url(#cd-grain)" clip-path="url(#cd-hex)" opacity=".2"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="none" stroke="{{theme.colors.die_edge}}" stroke-width="2" stroke-linejoin="round"/><path d="M50 0 L93.3 25 L93.3 75 M50 0 L6.7 25" fill="none" stroke="{{theme.colors.ivory}}" stroke-opacity=".6" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/><polygon class="ce-glint" points="50,5 64,32 36,32" fill="url(#cd-gl)"/></svg>' + '</span>' +
  '<span class="die-art die-emerald">' + '<svg viewBox="-4 -4 108 108" aria-hidden="true" focusable="false"><polygon points="50,0 6.7,25 6.7,75" fill="url(#cd-e-l)"/><polygon points="50,0 93.3,25 93.3,75" fill="url(#cd-e-r)"/><polygon points="6.7,25 6.7,75 50,100" fill="url(#cd-e-lo)"/><polygon points="93.3,25 93.3,75 50,100" fill="url(#cd-e-lo)"/><polygon points="6.7,75 93.3,75 50,100" fill="url(#cd-e-b)"/><polygon points="50,0 93.3,75 6.7,75" fill="url(#cd-e-f)"/><path d="M50 0 L6.7 75 M50 0 L93.3 75 M6.7 75 H93.3 M50 100 L6.7 25 M50 100 L93.3 25" fill="none" stroke="{{theme.colors.verdant_dark}}" stroke-opacity=".62" stroke-width="1.1" stroke-linejoin="round"/><polygon points="50,11 83,68 17,68" fill="rgba(40,10,0,.3)" stroke="rgba(255,240,200,.28)" stroke-width=".8" stroke-linejoin="round"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="#fff" filter="url(#cd-grain)" clip-path="url(#cd-hex)" opacity=".2"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="none" stroke="#064e3b" stroke-width="2" stroke-linejoin="round"/><path d="M50 0 L93.3 25 L93.3 75 M50 0 L6.7 25" fill="none" stroke="{{theme.colors.ivory}}" stroke-opacity=".6" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/><polygon class="ce-glint" points="50,5 64,32 36,32" fill="url(#cd-gl)"/></svg>' + '</span>' +
  '<span class="die-art die-red">' + '<svg viewBox="-4 -4 108 108" aria-hidden="true" focusable="false"><polygon points="50,0 6.7,25 6.7,75" fill="url(#cd-r-l)"/><polygon points="50,0 93.3,25 93.3,75" fill="url(#cd-r-r)"/><polygon points="6.7,25 6.7,75 50,100" fill="url(#cd-r-lo)"/><polygon points="93.3,25 93.3,75 50,100" fill="url(#cd-r-lo)"/><polygon points="6.7,75 93.3,75 50,100" fill="url(#cd-r-b)"/><polygon points="50,0 93.3,75 6.7,75" fill="url(#cd-r-f)"/><path d="M50 0 L6.7 75 M50 0 L93.3 75 M6.7 75 H93.3 M50 100 L6.7 25 M50 100 L93.3 25" fill="none" stroke="{{theme.colors.wound_ink}}" stroke-opacity=".62" stroke-width="1.1" stroke-linejoin="round"/><polygon points="50,11 83,68 17,68" fill="rgba(40,10,0,.3)" stroke="rgba(255,240,200,.28)" stroke-width=".8" stroke-linejoin="round"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="#fff" filter="url(#cd-grain)" clip-path="url(#cd-hex)" opacity=".2"/><polygon points="50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25" fill="none" stroke="#3b0707" stroke-width="2" stroke-linejoin="round"/><path d="M50 0 L93.3 25 L93.3 75 M50 0 L6.7 25" fill="none" stroke="{{theme.colors.ivory}}" stroke-opacity=".6" stroke-width=".9" stroke-linecap="round" stroke-linejoin="round"/><polygon class="ce-glint" points="50,5 64,32 36,32" fill="url(#cd-gl)"/></svg>' + '</span>';

const ENCOUNTERS = [
  { title:'The Sleeping Beholder\'s Vault', text:'A beholder slumbers atop a heap of coins. Its central eye twitches…',
    a:{ label:'Sneak past its lashes', stat:'DEX', dc:13, win:{gold:12}, lose:{curse:'wary'} },
    b:{ label:'Bash the vault lock',   stat:'STR', dc:14, win:{heal:15},  lose:{dmg:8} } },
  { title:'Obelisk of Five Winds', text:'A humming obelisk of elemental rune-work bars the corridor.',
    a:{ label:'Read the runes',        stat:'CHA', dc:12, win:{buff:'insight'}, lose:{curse:'wary'} },   /* PT1.6: was INTISH ("Lore") — now a true attribute; the roll math is unchanged (it always read CHA) */
    b:{ label:'Tough it out',          stat:'CON', dc:12, win:{gold:8, heal:10}, lose:{dmg:6} } },
  { title:'Crossroads Ambush', text:'Bandits spring from the shadows — but their leader hesitates.',
    a:{ label:'Talk your way past',    stat:'CHA', dc:13, win:{gold:15}, lose:{dmg:7} },
    b:{ label:'Fight through',         stat:'STR', dc:13, win:{buff:'surge'}, lose:{dmg:9} } },
  { title:'Bottled Tempest Djinn', text:'A corked bottle glows with a storm. The djinn inside offers a bargain.',
    a:{ label:'Uncork the bargain',    stat:'CHA', dc:14, win:{buff:'fervor'}, lose:{curse:'sapped'} },
    b:{ label:'Juggle the bottle',     stat:'DEX', dc:12, win:{gold:10, heal:8}, lose:{dmg:6} } },
  { title:'The Weeping Statue', text:'A statue of a forgotten queen weeps glowing tears.',
    a:{ label:'Cup the tears',         stat:'CON', dc:12, win:{heal:22}, lose:{curse:'sapped'} },
    b:{ label:'Pry loose her gems',    stat:'STR', dc:15, win:{gold:20}, lose:{curse:'wary'} } },
  { title:'A Merchant\'s Ghost', text:'The ghost of a dead merchant offers his ledger.',
    a:{ label:'Study the ledger',      stat:'CHA', dc:13, win:{gold:14}, lose:{dmg:5} },   /* PT1.6: was INTISH ("Lore") — true attribute, unchanged math */
    b:{ label:'Buy his silence',       stat:'CHA', dc:12, win:{buff:'insight'}, lose:{gold:-8} } },
];
const RUN_BUFFS = {
  surge:   { name:'Action Surge',   icon:gi('lightning'), desc:'+35% click damage',  dmgMult:1.35, dur:25 },
  insight: { name:'Runic Insight',  icon:gi('crystal'),   desc:'+1 crit range',      critPlus:1,   dur:30 },
  fervor:  { name:'Battle Fervor',  icon:gi('stopwatch'), desc:'ability cooldowns tick 2× faster', cdSpeed:{{balance.cooldowns.battle_fervor_speed}}, dur:45 },
};
/* R4 (F1): the tavern's next-run buffs — Meta.nextRunBuffs stores these
   IDS only; the town preview and the run start resolve the live definitions
   here, so editing a magnitude or duration reaches every pending buff
   (old saves carrying full buff objects are matched on id). */
const TOWN_BUFFS = {
  frenzy: { id:'frenzy', name:'Slots Frenzy', icon:gi('flame'), desc:'+50% click damage', dmgMult:1.5, dur:120 },
  lucky:  { id:'lucky',  name:'Keeper\'s Respect', icon:gi('clover'), desc:'+1 crit range', critPlus:1, dur:180 },
  hymn:   { id:'hymn',   name:'Battle Hymn', icon:gi('banjo'), desc:'+35% ally attack speed', allySpeed:1.35, dur:150 },
  fervor: { id:'fervor', name:'Battle Fervor', icon:gi('stopwatch'), desc:'ability cooldowns tick 2× faster', cdSpeed:{{balance.cooldowns.battle_fervor_speed}}, dur:150 },
};
const CURSES = {
  wary:   { name:'Wary Foes',   icon:gi('angry'), desc:'foes hit +20% harder', foeDmg:1.2, dur:45 },
  sapped: { name:'Sapped',      icon:gi('brokenheart'), desc:'−20% click damage', dmgMult:0.8, dur:45 },
};

/* ── GOLDEN d20 WANDERER (template homage) ─────────────────────────── */
/* RPT0.1: the five wanderer buffs (names, icons, descriptions, effect
   magnitudes, durations, drop weights) live in settings/enhancements.yaml
   — the ids are the registered effect keys the combat engine reads
   (dmgMult / allCrit / allyMult / goldMult / heal); the pick stays a
   weighted roll in code. */
const GD20_BUFFS = [
  { id:'frenzy', name:"{{golden_d20.frenzy.name}}", icon:gi('{{golden_d20.frenzy.icon}}'), desc:"{{golden_d20.frenzy.desc}}", dmgMult:{{golden_d20.frenzy.dmg_mult}}, dur:{{golden_d20.frenzy.dur}}, w:{{golden_d20.frenzy.weight}} },
  { id:'storm',  name:"{{golden_d20.storm.name}}",  icon:gi('{{golden_d20.storm.icon}}'),  desc:"{{golden_d20.storm.desc}}",  allCrit:{{golden_d20.storm.all_crit}}, dur:{{golden_d20.storm.dur}}, w:{{golden_d20.storm.weight}} },
  { id:'rally',  name:"{{golden_d20.rally.name}}",  icon:gi('{{golden_d20.rally.icon}}'),  desc:"{{golden_d20.rally.desc}}",  allyMult:{{golden_d20.rally.ally_mult}}, dur:{{golden_d20.rally.dur}}, w:{{golden_d20.rally.weight}} },
  { id:'fever',  name:"{{golden_d20.fever.name}}",  icon:gi('{{golden_d20.fever.icon}}'),  desc:"{{golden_d20.fever.desc}}",  goldMult:{{golden_d20.fever.gold_mult}}, dur:{{golden_d20.fever.dur}}, w:{{golden_d20.fever.weight}} },
  { id:'burst',  name:"{{golden_d20.burst.name}}",  icon:gi('{{golden_d20.burst.icon}}'),  desc:"{{golden_d20.burst.desc}}",  heal:{{golden_d20.burst.heal}}, dur:{{golden_d20.burst.dur}}, w:{{golden_d20.burst.weight}} },
];

