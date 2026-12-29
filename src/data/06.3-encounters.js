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

/* ═══ RPT0.2: the Dungeon Master's narrative lives in
   settings/dm_interventions.yaml — the six encounters (title / story /
   choices with attribute, difficulty and outcome pairs), the favor and
   curse vocabularies, and the tavern's next-run buffs. The build parses
   and validates the file (ids, attributes, DCs, effect references — a
   missing buff or curse id fails the build) and embeds the validated
   data here as generated JSON payloads. The icons resolve at boot
   (the YAML names the game-icons id; gi() is the handler). YAML
   describes; JavaScript executes. */
const DM_SELECTION = { mode: '{{dm.selection.mode}}', cooldown: {{dm.selection.repeat_cooldown}} };
const giIcons = obj => { for (const k in obj) obj[k].icon = gi(obj[k].icon); return obj; };
const RUN_BUFFS = giIcons({{dm.buffs.payload}});
const CURSES = giIcons({{dm.curses.payload}});
/* R4 (F1): the tavern's next-run buffs — Meta.nextRunBuffs stores these
   IDS only; the town preview and the run start resolve the live definitions
   here, so editing a magnitude or duration reaches every pending buff
   (old saves carrying full buff objects are matched on id). */
const TOWN_BUFFS = giIcons({{dm.town_buffs.payload}});
const DM_INTERVENTIONS = {{dm.interventions.payload}};

/* ═══ RPT0.2: the story engine — which tale the DM tells next.
   mode 'random'          a uniform pick among the eligible encounters
   mode 'sequential'      the ids carry the order (dm_001…) — Meta.dmProgress
                          (the profile save) remembers how many the saga has
                          told, so the arc continues across delves
   mode 'weighted_random' each encounter's weight field sets its rarity
   Eligibility: an encounter's minFloor (default 1) must be met. A tale
   rests cooldown tells before it may return (never the same story twice
   in a row when the YAML leaves prevent_immediate_repeats on) — except
   when it is the only eligible tale. */
let _dmRecent = [];
function pickEncounter() {
  const floor = (Run && Run.floor) || 1;
  const cd = Math.max(0, Math.floor(+DM_SELECTION.cooldown || 0));
  const open = DM_INTERVENTIONS.filter(e => !e.minFloor || floor >= e.minFloor);
  const pool = open.filter(e => !_dmRecent.slice(-cd).includes(e.id));
  const use = pool.length ? pool : (open.length ? open : DM_INTERVENTIONS);
  let enc;
  if (DM_SELECTION.mode === 'sequential') {
    let n = Math.max(0, Math.floor(+Meta.dmProgress || 0));   /* tampered values clamp to 0 */
    for (let k = 0; k < DM_INTERVENTIONS.length; k++) {
      const c = DM_INTERVENTIONS[(n + k) % DM_INTERVENTIONS.length];
      if (!c.minFloor || floor >= c.minFloor) { enc = c; Meta.dmProgress = (n + k) + 1; break; }
    }
    if (!enc) enc = use[0];
  } else if (DM_SELECTION.mode === 'weighted_random') {
    enc = weighted(use.map(e => ({ w: e.weight || 1, x: e }))).x;
  } else {
    enc = pick(use);
  }
  _dmRecent.push(enc.id);
  if (_dmRecent.length > 16) _dmRecent = _dmRecent.slice(-16);
  return enc;
}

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

