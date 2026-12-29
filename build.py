#!/usr/bin/env python3
"""build.py — the one-command builder for Critical Elements: Rogue Tyrants.

Restructure R1 of the v26.12.27-PT-R# plan (Update Planning, 6:46 AM 12/26):
the game now lives as source files under src/ and this script combines them
into the single self-contained index.html. R2 adds the settings layer: the
repeated fonts and colors live in settings/theme.yaml and the tokens below
resolve from it at build time. R5 closes the restructure with the settings
TYPE SCHEMA — every balance.yaml / layout.yaml setting is declared in
BAL_TYPES / LAYOUT_TYPES with the shape its value must have, and a value
that is missing, misspelled or the wrong type fails the build with the file
and setting name (AI_GUIDE.md, the one-page task -> file map, ships with it).
R6 (the closeout) adds the repo map pair: the docs ToC copy gained a sibling
— tools/Docs/Repo Tree Table Of Contents.txt, the repository-level table of
contents — regenerated from the REPO_TREE registry below by --tree-txt and
refusing to write when the registry and the real tree disagree (declare-first,
the same rule as the settings schema; the release gate checks the pair).

RPT0.1 (Reconstruction Part 2 of the v26.12.29-RPT0 plan) adds the
fifth settings file, settings/enhancements.yaml: the eldritch boons, the
golden d20 buffs, the Forge of Renown perks and the Dungeon Merchant
upgrades — names, icons, descriptions, tiers, costs, durations, drop
weights and effect magnitudes — resolved by the same token grammar
({{boons.dual.name}}, {{golden_d20.frenzy.dmg_mult}},
{{forge.quickdraw.cost}}, {{merchant.blade.base}}). The ids are the
permanent save keys and are declared in build.py's ENH_IDS; fields are
declared in ENH_STR_FIELDS / ENH_NUM_FIELDS; a boon tier must be one of
the three draft tiers; every golden-d20 buff declares at least one
registered effect field; and a single quote inside a value writes the
quote twice ('Titan''s').

  * One command creates one index.html. The files are concatenated in their
    ORIGINAL section order (the MANIFEST below) — never alphabetical, never
    re-ordered: CSS cascade order and JS load order are load-bearing.
  * The fixed-width TABLE OF CONTENTS ([SEC-00], lines 2-56 of the built
    file) is REGENERATED on every build with exact, verified line ranges,
    exactly as the PT3.3 dev update specified.
  * The version stamp comes from version.txt (repo root). The token
    {{VERSION}} inside a source file is replaced with it — bump version.txt,
    run the build, and every stamped surface updates together.
  * Theme tokens (R2) resolve from settings/theme.yaml:
      {{theme.colors.gold}}          '#d4a942'  (the value as written)
      {{theme.colors.gold@55}}       '#d4a94255' (same color + alpha)
      {{theme.colors.gold_deep|rgb}} '138,114,32' (for rgba(...))
      {{theme.fonts.mono}}           'JetBrains Mono'
      {{theme.fonts.mono|url}}       'JetBrains+Mono' (Google-Fonts link)
    The PWA manifest's theme_color / background_color are regenerated from
    ink / page_bg (the build round-trips the base64 JSON and refuses to
    touch it if it cannot reproduce it byte-for-byte).
  * Character tokens (R3) resolve from settings/characters.yaml the same
    way — display names, role labels, icons, per-ally stats and hire
    costs, the class specials' names and mana, and the pets' sprites,
    stats, costs and unlock strings:
      {{characters.king.name}}       'Oathbound Knight'   (merchant cards)
      {{characters.king.role}}       'Knight'             (raid HUD labels)
      {{characters.king.base_hp}}    110                  (the stat tables)
      {{specials.king.name|upper}}   'SHIELD WALL'        (log headlines)
      {{pets.wolf.requires}}         'Hero Level 2'  — {references} inside a
    value resolve against the settings themselves ({characters.hero.name}
    etc.), so a rename flows into every requirement string. IDs are the
    permanent save keys; behavior stays in code.
  * Balance + layout tokens (R4) resolve from settings/balance.yaml and
    settings/layout.yaml — the shared numbers and the stage plan:
      {{balance.cooldowns.base}}     90        (every ability cooldown)
      {{balance.shop.cost_curve}}    1.4       (the merchant price curve)
      {{balance.market.base_prices}} '{ bosun: 140, ... }'  (F2)
      {{layout.stage.w}}             640       (the canvas coordinate space)
      {{layout.zones.floor_line}}    192       (the PT3 screen plan)
      {{layout.raid_slots.x}}        '[266, 224, ...]'     (slot 1 to 7)
      {{layout.hud.banners_top}}     '20%'     (the CSS anchors)
    Numbers substitute as written; quoted strings substitute verbatim
    (array / object literals like ceiling or raid_slots.x are quoted
    strings). A quoted value that is a pure number is refused — numbers
    go bare.
  * The build FAILS LOUDLY, naming the file and the problem, if a section
    file is missing, its [SEC-xx] banner does not match the manifest, a
    token is left unresolved or misspelled, a theme setting is missing,
    wrongly formatted, or dead (referenced by no token), a characters.yaml
    setting is missing, misspelled, wrongly typed, dead or circular
    (references chasing their own tail), a balance.yaml / layout.yaml
    group is unknown or missing, a setting is not declared in the
    BAL_TYPES / LAYOUT_TYPES schema, a value is quoted when it should be a
    bare number (or vice versa) or has the wrong shape for its declared
    type (a percent where a number belongs, a malformed array / object
    literal), or a regenerated ToC range does not match the real banner
    line positions.

AI-EDITOR STANDING DIRECTIVE: index.html is GENERATED. Never edit it by
hand — edit the source files under src/ (and version.txt / settings), then
run this build. Editing index.html directly throws your work away: the next
build overwrites it.

Usage:
  python build.py                # build index.html from src/ + version.txt
  python build.py --check        # build with extra verbose verification
  python build.py --verify REF   # assemble in memory and byte-compare vs REF
                                 #   (never writes; exit 2 + diff on mismatch)
  python build.py --toc-txt PATH # after building, also refresh the docs ToC
                                 #   text copy at PATH (tools/Docs/...)
  python build.py --tree-txt PATH # after building, also refresh the docs REPO
                                 #   TREE ToC copy at PATH (tools/Docs/...)
  python build.py --out PATH     # write the build somewhere else
"""
import base64
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

DOCTYPE = '<!DOCTYPE html>'
TOC_HEIGHT = 55          # the ToC block occupies L2-L56 — fixed height (PT3.3 rule)
VERSION_TOKEN = '{{VERSION}}'
# PTn, the restructure series PT-Rn, and the Reconstruction Part 2 series
# RPTn(.m) (the v26.12.29-RPT0 plan: phases RPT0.1 … RPT0.6)
VER_RX = re.compile(r'v\d{2}\.\d{2}\.\d{2}-(?:PT(?:-R)?|RPT)\d+(?:\.\d+)?')

# ── Settings layer (R2+R3+R4): theme + characters + balance + layout ─────
THEME_FILE = 'settings/theme.yaml'
THEME_GROUPS = ('colors', 'fonts')
HEX_SETTING_RX = re.compile(r'^#[0-9a-f]{6}$')       # lowercase #rrggbb only
FONT_SETTING_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '\-]*$")
GROUP_RX = re.compile(r'^([a-z_]+):\s*(?:#.*)?$')
SETTING_RX = re.compile(r"^  ([a-z0-9_]+):\s*'([^']*)'\s*(?:#.*)?$")

# characters.yaml: three groups, each id → field → value. The ids are the
# permanent save keys (serializeRun / PETS / SPECIALS) — the parser refuses
# anything else. Fields are free to grow (promote a value from code by
# adding the field + a token), but every field name must be declared in
# CHAR_STR_FIELDS or CHAR_NUM_FIELDS here so typos fail loudly.
CHARACTERS_FILE = 'settings/characters.yaml'
CHAR_GROUPS = ('characters', 'specials', 'pets')
CHAR_IDS = {
    'characters': ('hero', 'king', 'archer', 'mage', 'engineer', 'cleric', 'necro'),
    'specials':   ('king', 'archer', 'cleric', 'mage', 'engineer', 'necro'),
    'pets':       ('wolf', 'golem', 'phantom'),
}
CHAR_STR_FIELDS = frozenset((
    'name', 'role', 'icon', 'sprite', 'requires',       # identity & unlock text
))
CHAR_NUM_FIELDS = frozenset((
    'base_hp', 'hp_per_level', 'attack_mana',           # ally stats
    'shop_base', 'shop_unlock',                         # hire / level pricing
    'mana',                                             # special mana cost
    'cost', 'hp', 'hp_per_level', 'dmg', 'dmg_per_level', 'atk_cd',   # pets
))
NUM_RX = re.compile(r'^-?[0-9]+(?:\.[0-9]+)?$')
CGROUP_RX = re.compile(r'^([a-z_]+):\s*(?:#.*)?$')      # group line, col 0
CID_RX    = re.compile(r'^  ([a-z_]+):\s*(?:#.*)?$')    # id line, 2 spaces
CFIELD_RX = re.compile(r"^    ([a-z0-9_]+):\s*(?:'([^']*)'|(-?[0-9]+(?:\.[0-9]+)?))\s*(?:#.*)?$")

# balance.yaml + layout.yaml (R4): two-level files — group -> name -> value
# (quoted string or bare number, two-space indent). The groups are declared
# here so a misspelled or missing group header fails loudly; names inside a
# group are free (a typo'd name dangles its token and dies as dead weight).
BAL_FILE = 'settings/balance.yaml'
BAL_GROUPS = ('cooldowns', 'charge_attack', 'shop', 'hero', 'crit', 'combat',
              'pets', 'golden_d20', 'attributes', 'chests', 'mana', 'elites',
              'inventory', 'offline', 'renown', 'market', 'ventures')
LAYOUT_FILE = 'settings/layout.yaml'
LAYOUT_GROUPS = ('stage', 'zones', 'world', 'raid_slots', 'hud')
BGROUP_RX   = re.compile(r'^([a-z0-9_]+):\s*(?:#.*)?$')   # group line, col 0
BSETTING_RX = re.compile(r"^  ([a-z0-9_]+):\s*(?:'([^']*)'|(-?[0-9]+(?:\.[0-9]+)?))\s*(?:#.*)?$")

# R5: the settings TYPE SCHEMA. Every balance.yaml / layout.yaml setting is
# declared here with the shape its value must have, so a value that is
# missing, misspelled or the wrong type fails the build with the file and
# setting name (the plan's R5 rule — the same pattern as
# CHAR_STR_FIELDS / CHAR_NUM_FIELDS for characters.yaml). Adding a setting
# means declaring it here FIRST, then writing it in the settings file and
# referencing it from src/. Declared types:
#   num    a bare number (integer or decimal, optional minus)
#   pct    a quoted CSS length: 'NN%'            (the HUD anchors)
#   array  a quoted numeric JS array literal: '[266, 224, ...]'
#   object a quoted JS object literal, numeric values: '{ bosun: 140, ... }'
#   text   any other non-empty quoted string (none today)
BAL_TYPES = {
    # cooldowns [SEC-09.2]
    'cooldowns.base': 'num', 'cooldowns.level_cut': 'num',
    'cooldowns.level_cut_cap': 'num', 'cooldowns.battle_cadence_mult': 'num',
    'cooldowns.quickened_mult': 'num', 'cooldowns.floor': 'num',
    'cooldowns.battle_fervor_speed': 'num',
    # charge attack [SEC-16] + [SEC-09.4]
    'charge_attack.arm_ms': 'num', 'charge_attack.windup_s': 'num',
    'charge_attack.min_charge': 'num', 'charge_attack.dmg_exponent': 'num',
    'charge_attack.dmg_bonus_max': 'num', 'charge_attack.crit_range_bonus': 'num',
    # merchant curve [SEC-08.1]
    'shop.cost_curve': 'num', 'shop.cha_discount': 'num', 'shop.cha_cap': 'num',
    # hero + crit stats, combo window [SEC-09.2]
    'hero.base_hp': 'num', 'hero.base_click_dmg': 'num', 'hero.mana_base': 'num',
    'crit.base_mult': 'num', 'crit.range_min': 'num', 'crit.range_max': 'num',
    'combat.combo_window_s': 'num',
    # pet swap / re-summon [SEC-09.2]
    'pets.swap_cd_s': 'num', 'pets.resummon_cd_s': 'num',
    # first timers [SEC-09.2]
    'golden_d20.first_spawn_s': 'num',
    # the D&D attribute system (PT1.6) [SEC-14] + [SEC-06.4] + [SEC-11]
    'attributes.max_score': 'num', 'attributes.initial_points': 'num',
    'attributes.milestone_levels': 'num', 'attributes.lifetime_cap': 'num',
    # chests / Mimics (PT1.3) [SEC-09.3] + [SEC-09.4]
    'chests.mimic_share': 'num',
    # the mana economy (PT1.7) [SEC-09.4] — hero regen, ally regen (the ally
    # rate scales with the live attack-speed multiplier in [SEC-09.4])
    'mana.hero_regen': 'num', 'mana.ally_regen': 'num',
    # the elite champions (PT1.8) [SEC-09.3] + [SEC-09.4] — the per-biome
    # elite variants ride the orc chassis through these multipliers
    'elites.spawn_chance': 'num', 'elites.hp_mult': 'num',
    'elites.dmg_mult': 'num', 'elites.gold_mult': 'num',
    # the lightweight inventory (PT1.9) [SEC-09.4] + [SEC-03.5] + [SEC-05.6] —
    # potions (run-scoped consumables) and boss trophies (persistent collectibles)
    'inventory.potion_hp_frac': 'num', 'inventory.potion_mp_frac': 'num',
    'inventory.stack_max': 'num', 'inventory.tyrant_drop_chance': 'num',
    'inventory.major_drop_chance': 'num', 'inventory.zone_drop_hp': 'num',
    'inventory.zone_drop_mp': 'num',
    # offline + renown [SEC-05.3]
    'offline.cap_base_h': 'num', 'offline.eff_base': 'num', 'offline.eff_cap': 'num',
    'renown.legend_per_run': 'num', 'renown.mastery_bonus': 'num',
    # market (F2 base prices keyed by fighter id) [SEC-07.3] + [SEC-15]
    'market.tick_s': 'num', 'market.bout_s': 'num', 'market.purse_rate': 'num',
    'market.drift': 'num', 'market.base_prices': 'object',
    # ventures [SEC-05.3]
    'ventures.cost_curve': 'num',
}
LAYOUT_TYPES = {
    # canvas coordinate space [SEC-03.4], [SEC-12], [SEC-16]
    'stage.w': 'num', 'stage.h': 'num',
    # ZONES screen plan [SEC-09.2]
    'zones.floor_line': 'num', 'zones.ground_top': 'num', 'zones.ground_y': 'num',
    'zones.ceiling': 'array', 'zones.roof': 'num',
    # WORLD actor anchors [SEC-09.2]
    'world.enemy_y': 'num', 'world.boss_y': 'num', 'world.chest_y': 'num',
    'world.spawn_x': 'num', 'world.hero_x_default': 'num',
    # raid slot map [SEC-09.2]
    'raid_slots.x': 'array', 'raid_slots.foe_stop_offset': 'num',
    'raid_slots.defaults': 'object',
    # HUD CSS anchors [SEC-03.x], [SEC-02.2], [SEC-05.1], [SEC-05.2]
    'hud.info_cards_top': 'pct', 'hud.party_tray_top': 'pct',
    'hud.banners_top': 'pct', 'hud.toasts_top': 'pct',
    'hud.menu_bar_width_px': 'num', 'hud.menu_bar_min_margin_px': 'num',
    'hud.combat_log_px': 'num',
}
TYPE_SHAPES = {                       # quoted-value shapes (num needs none —
    'pct':    re.compile(r'^-?[0-9]+(?:\.[0-9]+)?%$'),            # the parser
    'array':  re.compile(r'^\[\s*-?[0-9]+(?:\.[0-9]+)?'          # already typed
                         r'(?:\s*,\s*-?[0-9]+(?:\.[0-9]+)?)*\s*\]$'),  # it)
    'object': re.compile(r'^\{\s*[a-z_][a-z0-9_]*\s*:\s*-?[0-9]+(?:\.[0-9]+)?'
                         r'(?:\s*,\s*[a-z_][a-z0-9_]*\s*:\s*-?[0-9]+(?:\.[0-9]+)?)*\s*\}$'),
}
TYPE_EXAMPLES = {'num': '90', 'pct': "'20%'", 'array': "'[266, 224, 182]'",
                 'object': "'{ bosun: 140, mags: 95 }'", 'text': "'plain text'"}

# One token grammar for every settings file — 3 dotted segments:
#   theme.<group>.<name>   (theme.yaml: colors/…, fonts/…)
#   <group>.<id>.<field>   (characters.yaml: characters/specials/pets)
#   balance.<group>.<name> (balance.yaml)  ·  layout.<group>.<name> (layout.yaml)
#   <group>.<id>.<field>   (enhancements.yaml: boons/golden_d20/forge/merchant)
# Modifiers: @aa (hex colors only), |rgb (hex colors), |url (fonts),
# |upper (character text — log headlines). RPT0.1: roots may carry digits
# (the golden_d20 group) — inner segments always could.
TOKEN_RX = re.compile(r'\{\{([a-z0-9_]+(?:\.[a-z0-9_]+){2})'       # path
                      r'(?:@([0-9a-fA-F]{2})|\|(rgb|url|upper))?\}\}')   # @aa | mod
REF_RX = re.compile(r'\{([a-z0-9_]+(?:\.[a-z0-9_]+){2})\}')        # {ref} in values
MANIFEST_DATA_RX = re.compile(r'(data:application/manifest\+json;base64,)([A-Za-z0-9+/=]+)')

# ── ToC frame lines (byte-exact, verified against the v26.12.26-PT3 build) ──
TOC_TOP    = '<!-- ' + '═' * 93
TOC_TITLE  = '     CRITICAL ELEMENTS: ROGUE TYRANTS · {ver} · TABLE OF CONTENTS'
TOC_PROSE = [
    '     Every section opens with a one-line [SEC-XX] banner comment written in the',
    '     syntax of its own block: CSS blocks use slash-star comments, HTML markup',
    '     uses angle-bracket comments, JavaScript uses double-slash comments. Each',
    '     range below INCLUDES its banner line and runs to the line just above the',
    '     next banner (L1 above this block is the DOCTYPE). Decimal sub-tags tie the',
    '     CSS, markup and JS parts of one feature together; line numbers are',
    '     verified line-for-line. The repo tree: tools/Docs/"Repo Tree Table Of Contents.txt".',
]
TOC_SEP    = '     ' + '═' * 93
TOC_HEADER = '     LINES        TAG         SECTION                               WHAT LIVES HERE'
TOC_BOTTOM = '     ' + '═' * 93 + ' -->'

# ── The 43 ToC rows: [SEC-00] (this map) + the 42 code sections, in build order.
#    (tag, SECTION column, WHAT LIVES HERE column) — original text, kept verbatim.
TOC_ROWS = [
    ('00',    'TABLE OF CONTENTS · THIS MAP', 'the navigation block you are reading'),
    ('01',    'DOCUMENT HEAD & IDENTITY · MARKUP', 'html, head, meta, PWA manifest, fonts, icons'),
    ('02.1',  'THEME & BASE STYLES · CSS', 'style open, root vars, stage, frame, canvas'),
    ('03.1',  'HUD & LAYOUT · CSS', 'HP/gold/combo cards, pips, banners, party frame'),
    ('04.1',  'SHARED UI & MODALS · CSS', 'buttons, modals, cards, slots, dice, toasts'),
    ('05.1',  'TOWN & GUILD · CSS', 'town overlay, rail tabs, PT5 sidebar'),
    ('03.2',  'HUD & LAYOUT · PT5 TRAY CSS', 'info card dock, party tray, log tray (PT3.2)'),
    ('07.1',  'MARKET & ECONOMY · CSS', 'market ledger polish (PT5)'),
    ('06.1',  'MINIGAMES & GAMBLING · CSS', 'three-card dragon deck styling (PT5)'),
    ('03.3',  'HUD & LAYOUT · PT2 OVERRIDE CSS', 'icon sizing, party HUD, boon dock (PT2)'),
    ('07.2',  'MARKET & ECONOMY · PT2 RESKIN CSS', 'market reskin, companion unlock cards (PT2)'),
    ('02.2',  'THEME & RESPONSIVE TIERS · CSS', 'portrait + Android tiers, style/head close'),
    ('03.4',  'HUD & LAYOUT · MARKUP', 'stage, menu bar, frame, HUD cards, trays'),
    ('05.2',  'TOWN & GUILD · MARKUP', 'town overlay, modal root, toast root'),
    ('13',    'EMBEDDED ASSETS · DATA', 'ASSETS base64 sprite + audio pack (one line)'),
    ('14',    'GAME CORE & UTILITIES · JS', 'source banner, GAME, fmt, rng, combat math'),
    ('04.3',  'ICONS · SHARED UI JS', 'game-icons SVG registry + gi() helper'),
    ('08.1',  'UPGRADES & GEAR · JS DATA', 'merchant upgrade definitions'),
    ('09.1',  'MONSTERS & COMBAT · JS DATA', 'enemy roster, tiers, boss flavor'),
    ('08.2',  'UPGRADES & BOONS · JS DATA', 'eldritch augment definitions'),
    ('06.3',  'MINIGAMES & DICE · JS DATA', 'DM encounters, die art, d20 wanderer buffs'),
    ('05.3',  'TOWN & GUILD · JS DATA', 'renown perks, guild ventures'),
    ('07.3',  'MARKET & ECONOMY · JS DATA', 'fighter market roster'),
    ('10',    'AUDIO ENGINE · JS', 'WebAudio synth, SFX + music playback'),
    ('11',    'SAVE / LOAD · JS', 'localStorage saves, snapshots, export/import'),
    ('09.2',  'MONSTERS & COMBAT · RUN ENGINE JS', 'run state, ZONES, raid slots, pets, recalc'),
    ('09.3',  'MONSTERS & COMBAT · SPAWNING JS', 'phases, waves, floor flow, boss spawns'),
    ('09.4',  'MONSTERS & COMBAT · CORE JS', 'clicks, damage, coins, allies, AI, d20, run end'),
    ('12',    'RENDERER & BIOMES · JS', 'canvas draw, sprites, biome bands'),
    ('03.5',  'HUD & LAYOUT · JS', 'menu bar, HUD render, party tray, toasts, log'),
    ('04.2',  'SHARED UI & MODALS · JS', 'modal veil/card core helpers'),
    ('08.3',  'UPGRADES & BOONS · JS DRAFT MODAL', 'post-boss augment draft (1-of-3)'),
    ('07.4',  'MARKET & GEAR SHOP · JS', 'between-floor merchant shop'),
    ('06.4',  'MINIGAMES & DICE · JS DM MODAL', 'DM intervention modal + d20 roll'),
    ('09.5',  'MONSTERS & COMBAT · JS RUN END', 'run end, death and victory screens'),
    ('05.4',  'TOWN & GUILD · JS TOWN UI', 'town shell, rail tabs, header'),
    ('06.2',  'MINIGAMES & GAMBLING · JS TAVERN', 'tavern dice duel + three-card dragon'),
    ('07.5',  'MARKET & ECONOMY · JS MARKET TAB', 'fighter market tab and ledger'),
    ('05.5',  'TOWN & GUILD · JS VENTURES', 'guild ventures tab, offline income'),
    ('05.6',  'TOWN & GUILD · JS RECORDS/SETTINGS', 'records, settings, welcome back'),
    ('15',    'RUN SERVICES · JS', 'market sim ticks, combat log, coach, achievements'),
    ('16',    'GAME LOOP, INPUT & BOOT · JS', 'run start, input, buttons, main loop, boot'),
    ('06.5',  'MINIGAMES & DICE · SVG DEFS & TAIL', 'golden dice SVG defs, body/html close'),
]

# ── The build manifest: 42 sections, ORIGINAL FILE ORDER.
#    (sec, source path, wrapper lines injected right after the banner line,
#     wrapper lines appended after the section's last line)
#    Wrappers keep every .css file free of <style> tags and every .js file
#    free of <script> tags — the build owns the document skeleton.
MANIFEST = [
    ('01',   'src/page/01-head.html',            [], []),
    ('02.1', 'src/styles/02.1-theme-base.css',   ['<style>'], []),
    ('03.1', 'src/styles/03.1-hud.css',          [], []),
    ('04.1', 'src/styles/04.1-shared-ui.css',    [], []),
    ('05.1', 'src/styles/05.1-town.css',         [], []),
    ('03.2', 'src/styles/03.2-hud-tray.css',     [], []),
    ('07.1', 'src/styles/07.1-market.css',       [], []),
    ('06.1', 'src/styles/06.1-minigames.css',    [], []),
    ('03.3', 'src/styles/03.3-hud-overrides.css', [], []),
    ('07.2', 'src/styles/07.2-market-reskin.css', [], []),
    ('02.2', 'src/styles/02.2-responsive.css',   [], ['</style>', '</head>']),
    ('03.4', 'src/page/03.4-hud-markup.html',    ['<body>'], []),
    ('05.2', 'src/page/05.2-town-markup.html',   [], []),
    ('13',   'src/assets/13-assets.js',          ['<script>'], ['</script>']),
    ('14',   'src/core/14-core.js',              ['<script>'], []),
    ('04.3', 'src/ui/04.3-icons.js',             [], []),
    ('08.1', 'src/data/08.1-shop.js',            [], []),
    ('09.1', 'src/data/09.1-foes.js',            [], []),
    ('08.2', 'src/data/08.2-augments.js',        [], []),
    ('06.3', 'src/data/06.3-encounters.js',      [], []),
    ('05.3', 'src/data/05.3-perks-ventures.js',  [], []),
    ('07.3', 'src/data/07.3-fighters.js',        [], []),
    ('10',   'src/core/10-audio.js',             [], []),
    ('11',   'src/core/11-saveload.js',          [], []),
    ('09.2', 'src/combat/09.2-run-engine.js',    [], []),
    ('09.3', 'src/combat/09.3-spawning.js',      [], []),
    ('09.4', 'src/combat/09.4-combat-core.js',   [], []),
    ('12',   'src/render/12-renderer.js',        [], []),
    ('03.5', 'src/ui/03.5-hud.js',               [], []),
    ('04.2', 'src/ui/04.2-modals.js',            [], []),
    ('08.3', 'src/ui/08.3-draft-modal.js',       [], []),
    ('07.4', 'src/ui/07.4-merchant.js',          [], []),
    ('06.4', 'src/ui/06.4-dm-modal.js',          [], []),
    ('09.5', 'src/combat/09.5-run-end.js',       [], []),
    ('05.4', 'src/town/05.4-town-shell.js',      [], []),
    ('06.2', 'src/town/06.2-tavern.js',          [], []),
    ('07.5', 'src/town/07.5-market-tab.js',      [], []),
    ('05.5', 'src/town/05.5-ventures.js',        [], []),
    ('05.6', 'src/town/05.6-records-settings.js', [], []),
    ('15',   'src/core/15-run-services.js',      [], []),
    ('16',   'src/core/16-loop-boot.js',         [], ['</script>']),
    ('06.5', 'src/page/06.5-svg-defs-tail.html', [], []),
]

BANNER_RX = re.compile(r'^\s*(?:<!--|/\*|//)\s*\[SEC-([0-9]+(?:\.[0-9]+)?)\]')


class BuildError(Exception):
    pass


def fail(path, msg):
    raise BuildError(f'{path}: {msg}')


# The combined settings tree (theme.yaml + characters.yaml), published by
# load_settings() and walked by token_value(). Empty until the first load.
SETTINGS = {}


def load_version():
    vpath = os.path.join(HERE, 'version.txt')
    if not os.path.isfile(vpath):
        fail('version.txt', 'missing — the version stamp lives here and nowhere else')
    ver = open(vpath, encoding='utf-8').read().strip()
    if not VER_RX.fullmatch(ver):
        fail('version.txt', f'{ver!r} is not a valid vYY.MM.DD-PTn / vYY.MM.DD-PT-Rn stamp')
    return ver


def load_theme():
    """Parse settings/theme.yaml — the strict block-YAML subset the plan's
    format uses (two-space nesting, single-quoted values, # comments).
    R4 extends the settings family with balance.yaml / layout.yaml."""
    path = os.path.join(HERE, THEME_FILE)
    if not os.path.isfile(path):
        fail(THEME_FILE, 'missing — the theme tokens under src/ cannot resolve without it')
    theme, group = {}, None
    for n, raw in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if not raw.startswith((' ', '\t')):
            m = GROUP_RX.match(raw)
            if not m or m.group(1) not in THEME_GROUPS:
                fail(THEME_FILE, f'line {n}: expected "colors:" or "fonts:" '
                                 f'(the four-file settings plan lands in R3/R4), got {raw.strip()!r}')
            group = m.group(1)
            theme[group] = {}
            continue
        if group is None:
            fail(THEME_FILE, f'line {n}: setting before any "colors:" / "fonts:" group')
        m = SETTING_RX.match(raw)
        if not m:
            fail(THEME_FILE, f'line {n}: expected "  name: \'value\'" with a single-quoted '
                             f'value and two-space indent, got {raw.strip()!r}')
        name, val = m.group(1), m.group(2)
        if name in theme[group]:
            fail(THEME_FILE, f'line {n}: duplicate setting {group}.{name}')
        if group == 'colors' and not HEX_SETTING_RX.fullmatch(val):
            fail(THEME_FILE, f'{group}.{name}: {val!r} is not a lowercase six-digit hex '
                             f'color (#rrggbb) — alpha belongs in the @aa token modifier')
        if group == 'fonts' and not FONT_SETTING_RX.fullmatch(val):
            fail(THEME_FILE, f'{group}.{name}: {val!r} is not a plain font family name')
        theme[group][name] = val
    for g in THEME_GROUPS:
        if not theme.get(g):
            fail(THEME_FILE, f'no {g}: group found')
    return theme


def load_characters():
    """Parse settings/characters.yaml — the strict 3-level block-YAML subset
    the plan's format example uses (group / id / field at two-space steps,
    single-quoted strings or bare numbers, # comments). Returns
    {'characters': {...}, 'specials': {...}, 'pets': {...}} with every value
    stored as (kind, raw): kind is 'str' or 'num', raw is the value exactly
    as written (so numbers substitute byte-exactly). Fails loudly with the
    file, line and setting name on anything unknown, misplaced or mistyped."""
    path = os.path.join(HERE, CHARACTERS_FILE)
    if not os.path.isfile(path):
        fail(CHARACTERS_FILE, 'missing — the character tokens under src/ cannot resolve without it')
    data, group, cid = {}, None, None
    for n, raw in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if raw.startswith('      ') or raw.startswith('\t'):
            fail(CHARACTERS_FILE, f'line {n}: unexpected deep indent {raw.strip()!r} — fields sit at exactly four spaces')
        if not raw.startswith(' '):
            m = CGROUP_RX.match(raw)
            if not m or m.group(1) not in CHAR_GROUPS:
                fail(CHARACTERS_FILE, f'line {n}: expected one of the groups '
                                     f'{", ".join(CHAR_GROUPS)}:, got {raw.strip()!r}')
            if m.group(1) in data:
                fail(CHARACTERS_FILE, f'line {n}: group {m.group(1)} appears twice')
            group, cid = m.group(1), None
            data[group] = {}
            continue
        if raw.startswith('    '):
            m = CFIELD_RX.match(raw)
            if not m:
                fail(CHARACTERS_FILE, f'line {n}: expected "    field: \'value\'" or "    field: number" '
                                     f'at four spaces, got {raw.strip()!r}')
            if cid is None:
                fail(CHARACTERS_FILE, f'line {n}: field before any id under {group}:')
            fname, sval, nval = m.group(1), m.group(2), m.group(3)
            if fname in data[group][cid]:
                fail(CHARACTERS_FILE, f'line {n}: duplicate field {group}.{cid}.{fname}')
            if fname not in CHAR_STR_FIELDS and fname not in CHAR_NUM_FIELDS:
                hint = 'string' if fname.endswith(('name', 'role', 'icon', 'sprite', 'requires')) else 'number'
                fail(CHARACTERS_FILE, f'line {n}: {group}.{cid}.{fname} is not a known field — misspelled, '
                                     f'or promoting a new setting? Declare it in build.py '
                                     f'(CHAR_STR_FIELDS/CHAR_NUM_FIELDS) as a {hint} field first')
            if sval is not None and fname not in CHAR_STR_FIELDS:
                fail(CHARACTERS_FILE, f'{group}.{cid}.{fname}: {sval!r} is quoted text, but this field is a number')
            if nval is not None and fname not in CHAR_NUM_FIELDS:
                fail(CHARACTERS_FILE, f'{group}.{cid}.{fname}: {nval!r} is a bare number, but this field is text — quote it')
            data[group][cid][fname] = ('str', sval) if sval is not None else ('num', nval)
            continue
        m = CID_RX.match(raw)
        if not m:
            fail(CHARACTERS_FILE, f'line {n}: expected "  id:" at two spaces, got {raw.strip()!r}')
        iid = m.group(1)
        if group is None:
            fail(CHARACTERS_FILE, f'line {n}: id before any group header')
        if iid not in CHAR_IDS[group]:
            fail(CHARACTERS_FILE, f'line {n}: {iid!r} is not a {group} id — the ids are the permanent '
                                 f'save keys {CHAR_IDS[group]} and never change')
        if iid in data[group]:
            fail(CHARACTERS_FILE, f'line {n}: {group}.{iid} appears twice')
        cid = iid
        data[group][cid] = {}
    for g in CHAR_GROUPS:
        if g not in data:
            fail(CHARACTERS_FILE, f'no {g}: group found')
        for iid in CHAR_IDS[g]:
            if not data[g].get(iid):
                fail(CHARACTERS_FILE, f'{g}.{iid} has no fields — every roster id must be present')
    return data


def load_two_level(fname, groups, types, types_name):
    """Parse settings/balance.yaml or settings/layout.yaml — the strict
    two-level block-YAML subset (group at column 0, name at two spaces,
    single-quoted strings or bare numbers, # comments). Returns
    {group: {name: (kind, raw)}} with raw exactly as written (numbers
    substitute byte-exactly). R5: every setting must be DECLARED in the
    `types` schema (build.py's BAL_TYPES / LAYOUT_TYPES) with the shape its
    value must have — a setting that is missing, misspelled or the wrong
    type fails with the file, line and setting name."""
    path = os.path.join(HERE, fname)
    if not os.path.isfile(path):
        fail(fname, 'missing — the balance/layout tokens under src/ cannot resolve without it')
    if sorted({k.split('.')[0] for k in types} - set(groups)):
        raise BuildError(f'{types_name} declares groups the file does not know: '
                         f'{sorted({k.split(".")[0] for k in types} - set(groups))} — fix build.py')
    for g in groups:
        if not any(k.startswith(g + '.') for k in types):
            raise BuildError(f'{types_name} declares no settings for group {g!r} — fix build.py')
    data, group = {}, None
    for n, raw in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if raw.startswith(('    ', '\t')) and not raw.startswith('  '):
            fail(fname, f'line {n}: unexpected indent {raw.strip()!r} — settings sit at two spaces, groups at column 0')
        if not raw.startswith(' '):
            m = BGROUP_RX.match(raw)
            if not m or m.group(1) not in groups:
                fail(fname, f'line {n}: expected one of the groups {", ".join(groups)}:, got {raw.strip()!r}')
            if m.group(1) in data:
                fail(fname, f'line {n}: group {m.group(1)} appears twice')
            group = m.group(1)
            data[group] = {}
            continue
        if group is None:
            fail(fname, f'line {n}: setting before any group header')
        m = BSETTING_RX.match(raw)
        if not m:
            fail(fname, f'line {n}: expected "  name: \'value\'" or "  name: number" '
                         f'at two spaces, got {raw.strip()!r}')
        name, sval, nval = m.group(1), m.group(2), m.group(3)
        if name in data[group]:
            fail(fname, f'line {n}: duplicate setting {group}.{name}')
        # R5: the type schema — declared first, then shaped.
        key = f'{group}.{name}'
        if key not in types:
            fail(fname, f'line {n}: {key} is not declared in {types_name} — misspelled, '
                         f'or promoting a new setting? Declare it in build.py '
                         f'({types_name}) with its type first '
                         f'(num / pct / array / object / text)')
        want = types[key]
        if want == 'num' and sval is not None:
            fail(fname, f'line {n}: {key}: {sval!r} is quoted text, but this setting '
                         f'is a bare number — write it bare, e.g. {name}: {TYPE_EXAMPLES["num"]}')
        if want != 'num' and nval is not None:
            fail(fname, f'line {n}: {key}: {nval} is a bare number, but this setting '
                         f'is a quoted {want} — e.g. {name}: {TYPE_EXAMPLES[want]}')
        if sval is not None and want in TYPE_SHAPES and not TYPE_SHAPES[want].fullmatch(sval):
            fail(fname, f'line {n}: {key}: {sval!r} is not a valid {want} value — expected '
                         f'the shape {TYPE_EXAMPLES[want]}')
        if sval is not None and NUM_RX.fullmatch(sval):
            fail(fname, f'{group}.{name}: {sval!r} is a number in quotes — '
                         f'numbers go bare (drop the quotes)')
        if sval is not None and not sval:
            fail(fname, f'{group}.{name}: empty string value')
        data[group][name] = ('str', sval) if sval is not None else ('num', nval)
    for g in groups:
        if not data.get(g):
            fail(fname, f'no {g}: group found — every declared group must be present')
    missing = [k for k in types
               if k.split('.')[0] in data and k not in {f'{g}.{n}' for g, ns in data.items() for n in ns}]
    if missing:
        fail(fname, f'{", ".join(missing)} declared in build.py\'s {types_name} but missing '
                     f'from the file — restore the setting or update {types_name}')
    return data


def load_balance():
    """settings/balance.yaml → {group: {name: (kind, raw)}}, every setting
    declared and type-checked against BAL_TYPES (R5)."""
    return load_two_level(BAL_FILE, BAL_GROUPS, BAL_TYPES, 'BAL_TYPES')


def load_layout():
    """settings/layout.yaml → {group: {name: (kind, raw)}}, every setting
    declared and type-checked against LAYOUT_TYPES (R5)."""
    return load_two_level(LAYOUT_FILE, LAYOUT_GROUPS, LAYOUT_TYPES, 'LAYOUT_TYPES')


# enhancements.yaml (RPT0.1, the v26.12.29-RPT0 plan): four groups, each
# id → field → value — the same 3-level shape as characters.yaml, so the
# same token grammar applies ({{boons.dual.name}} etc.). The ids are the
# PERMANENT SAVE KEYS (Run.augments entries, the applied golden-d20 buff
# ids, Meta.perks keys, run.shop levels) — the parser refuses anything
# else. Fields are free to grow, but every field name must be declared in
# ENH_STR_FIELDS or ENH_NUM_FIELDS here so typos fail loudly; a value
# with a single quote in it writes the quote twice ('Titan''s Might') —
# the standard YAML escape, unescaped on load.
ENH_FILE = 'settings/enhancements.yaml'
ENH_GROUPS = ('boons', 'golden_d20', 'forge', 'merchant')
ENH_IDS = {
    'boons': ('dual', 'tongue', 'steady', 'savage', 'pierce', 'keen', 'tempo',
              'luck', 'loaded', 'fireball', 'vamp', 'economy', 'heartsurg',
              'quickened', 'necro', 'titan', 'archfiend', 'deck', 'chrono',
              'resolve', 'multiclass'),
    'golden_d20': ('frenzy', 'storm', 'rally', 'fever', 'burst'),
    'forge': ('quickdraw', 'owner', 'hardened', 'magnet', 'overclock', 'lucky',
              'commander', 'ascendant', 'vault', 'mastery'),
    'merchant': ('blade', 'bounty', 'guard', 'archer', 'cleric', 'mage',
                 'engineer', 'king'),
}
ENH_STR_FIELDS = frozenset((
    'name', 'icon', 'desc', 'tier', 'per',            # identity & flavor text
))
ENH_NUM_FIELDS = frozenset((
    'dmg_mult', 'all_crit', 'ally_mult', 'gold_mult',  # golden-d20 effects
    'heal', 'dur', 'weight',                           # …and duration/weight
    'base',                                             # merchant base price
    'cost', 'ranks',                                    # forge renown price
))                                                     # + rank pips
ENH_TIERS = frozenset(('iron', 'gold', 'pris'))       # the draft-tier whitelist
ENH_EFFECT_FIELDS = frozenset(('dmg_mult', 'all_crit', 'ally_mult',
                               'gold_mult', 'heal'))   # >= 1 per gd20 buff
ENH_REQUIRED = {                 # every id in the group carries these fields
    'boons': ('name', 'tier', 'desc'),
    'golden_d20': ('name', 'icon', 'desc', 'dur', 'weight'),
    'forge': ('name', 'icon', 'cost', 'ranks', 'desc'),
    'merchant': ('per',),        # + name/icon/base on the stat upgrades
}
# the merchant's three stat upgrades carry the full card here; the five
# ally hires keep their roster identity (name/icon/base/unlock) in
# characters.yaml (R3) and take only their per-level text here
ENH_MERCHANT_FULL = frozenset(('blade', 'bounty', 'guard'))
EFIELD_RX = re.compile(r"^    ([a-z0-9_]+):\s*(?:'((?:[^']|'')*)'|(-?[0-9]+(?:\.[0-9]+)?))\s*(?:#.*)?$")
EGROUP_RX = re.compile(r'^([a-z0-9_]+):\s*(?:#.*)?$')  # group line, col 0
EID_RX = re.compile(r'^  ([a-z0-9_]+):\s*(?:#.*)?$')   # id line, 2 spaces


def load_enhancements():
    """Parse settings/enhancements.yaml — the strict 3-level block-YAML
    subset the characters loader uses (group / id / field at two-space
    steps, single-quoted strings or bare numbers, # comments), plus the
    RPT0.1 safeguards: a doubled single quote inside a value is one quote
    ('Titan''s'), a boon tier must be one of the three draft tiers, every
    id carries its family's required fields, and every golden-d20 buff
    declares at least one registered effect field. Returns
    {'boons': {...}, 'golden_d20': {...}, 'forge': {...}, 'merchant': {...}}
    with every value stored as (kind, raw); fails loudly with the file,
    line and setting name on anything unknown, misplaced or mistyped."""
    path = os.path.join(HERE, ENH_FILE)
    if not os.path.isfile(path):
        fail(ENH_FILE, 'missing — the enhancement tokens under src/ cannot resolve without it')
    data, group, cid = {}, None, None
    for n, raw in enumerate(open(path, encoding='utf-8').read().split('\n'), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if raw.startswith('      ') or raw.startswith('\t'):
            fail(ENH_FILE, f'line {n}: unexpected deep indent {raw.strip()!r} — fields sit at exactly four spaces')
        if not raw.startswith(' '):
            m = EGROUP_RX.match(raw)
            if not m or m.group(1) not in ENH_GROUPS:
                fail(ENH_FILE, f'line {n}: expected one of the groups '
                                 f'{", ".join(ENH_GROUPS)}:, got {raw.strip()!r}')
            if m.group(1) in data:
                fail(ENH_FILE, f'line {n}: group {m.group(1)} appears twice')
            group, cid = m.group(1), None
            data[group] = {}
            continue
        if raw.startswith('    '):
            m = EFIELD_RX.match(raw)
            if not m:
                fail(ENH_FILE, f'line {n}: expected "    field: \'value\'" or "    field: number" '
                                 f'at four spaces, got {raw.strip()!r}')
            if cid is None:
                fail(ENH_FILE, f'line {n}: field before any id under {group}:')
            fname, sval, nval = m.group(1), m.group(2), m.group(3)
            if fname in data[group][cid]:
                fail(ENH_FILE, f'line {n}: duplicate field {group}.{cid}.{fname}')
            if fname not in ENH_STR_FIELDS and fname not in ENH_NUM_FIELDS:
                hint = 'string' if fname in ('name', 'icon', 'desc', 'tier', 'per') else 'number'
                fail(ENH_FILE, f'line {n}: {group}.{cid}.{fname} is not a known field — misspelled, '
                                 f'or promoting a new setting? Declare it in build.py '
                                 f'(ENH_STR_FIELDS/ENH_NUM_FIELDS) as a {hint} field first')
            if sval is not None and fname not in ENH_STR_FIELDS:
                fail(ENH_FILE, f'{group}.{cid}.{fname}: {sval!r} is quoted text, but this field is a number')
            if nval is not None and fname not in ENH_NUM_FIELDS:
                fail(ENH_FILE, f'{group}.{cid}.{fname}: {nval!r} is a bare number, but this field is text — quote it')
            if sval is not None:
                sval = sval.replace("''", "'")       # the YAML '' escape
                if fname == 'tier' and sval not in ENH_TIERS:
                    fail(ENH_FILE, f'{group}.{cid}.{fname}: {sval!r} is not one of the three draft '
                                   f'tiers {sorted(ENH_TIERS)} — the draft pools and card ribbons '
                                   f'read exactly these')
                if not sval:
                    fail(ENH_FILE, f'{group}.{cid}.{fname}: empty string value')
                data[group][cid][fname] = ('str', sval)
            else:
                data[group][cid][fname] = ('num', nval)
            continue
        m = EID_RX.match(raw)
        if not m:
            fail(ENH_FILE, f'line {n}: expected "  id:" at two spaces, got {raw.strip()!r}')
        iid = m.group(1)
        if group is None:
            fail(ENH_FILE, f'line {n}: id before any group header')
        if iid not in ENH_IDS[group]:
            fail(ENH_FILE, f'line {n}: {iid!r} is not a {group} id — the ids are the permanent '
                                 f'save keys {ENH_IDS[group]} and never change')
        if iid in data[group]:
            fail(ENH_FILE, f'line {n}: {group}.{iid} appears twice')
        cid = iid
        data[group][cid] = {}
    for g in ENH_GROUPS:
        if g not in data:
            fail(ENH_FILE, f'no {g}: group found')
        for iid in ENH_IDS[g]:
            if not data[g].get(iid):
                fail(ENH_FILE, f'{g}.{iid} has no fields — every id must be present '
                                 f'(the ids are the permanent save keys)')
            required = ENH_REQUIRED[g]
            if g == 'merchant' and iid in ENH_MERCHANT_FULL:
                required = ('name', 'icon', 'base', 'per')
            missing = [f for f in required if f not in data[g][iid]]
            if missing:
                fail(ENH_FILE, f'{g}.{iid} is missing its required field(s) '
                                 f'{", ".join(missing)} — every {g} id carries '
                                 f'{", ".join(required)}')
            if g == 'golden_d20' and not (ENH_EFFECT_FIELDS & set(data[g][iid])):
                fail(ENH_FILE, f'golden_d20.{iid} declares no effect field — a buff needs at '
                                 f'least one of {sorted(ENH_EFFECT_FIELDS)} (the registered '
                                 f'effect ids the combat engine reads)')
    return data


def load_settings():
    """theme.yaml + characters.yaml + balance.yaml + layout.yaml +
    enhancements.yaml → the combined settings tree the token resolver
    walks: {'theme': {colors/fonts}, 'characters': …, 'specials': …,
    'pets': …, 'balance': …, 'layout': …, 'boons': …, 'golden_d20': …,
    'forge': …, 'merchant': …}. theme leaves are plain strings (their
    group carries the kind); every other leaf is a (kind, raw) tuple.
    Also publishes the tree as the module-global SETTINGS that
    token_value() resolves against (patch/release_check.py's settings
    gates use the same entry point)."""
    global SETTINGS
    SETTINGS = {'theme': load_theme(), **load_characters(),
                'balance': load_balance(), 'layout': load_layout(),
                **load_enhancements()}
    return SETTINGS


def token_value(path, alpha=None, mod=None, used=None, where='', stack=None):
    """Resolve one setting path (+ optional @aa / |rgb / |url / |upper
    modifier) against SETTINGS. `used` collects every path touched (tokens
    and {refs} alike feed the dead-setting check); `stack` guards against
    circular references. Fails with the location and setting name."""
    segs = tuple(path.split('.'))
    if len(segs) != 3:
        fail(where or 'settings', f'{path} is not a settings path — tokens take file.group.name / group.id.field')
    if segs[0] not in SETTINGS:
        fail(where or 'settings', f'{path} starts with {segs[0]!r} — the settings files are '
                                       f'theme (theme.yaml), {", ".join(CHAR_GROUPS)} (characters.yaml), '
                                       f'balance (balance.yaml) and layout (layout.yaml)')
    node = SETTINGS
    for s in segs:
        if not isinstance(node, dict) or s not in node:
            fail(where or 'settings', f'{path} is not defined in the settings files — '
                                           f'misspelled, or the setting was removed?')
        node = node[s]
    leaf = node
    if isinstance(leaf, tuple):
        kind, raw = leaf
    elif segs[0] == 'theme' and segs[1] == 'colors':
        kind, raw = 'color', leaf
    elif segs[0] == 'theme' and segs[1] == 'fonts':
        kind, raw = 'font', leaf
    else:
        fail(where or 'settings', f'{path} does not point at a setting value')
    if used is not None:
        used.add(segs)

    def resolve_refs(text):
        """{characters.hero.name} inside a value resolves against SETTINGS."""
        def repl(m):
            ref = m.group(1)
            if stack and ref in stack:
                fail(where or 'settings', f'{path} → {ref} → … circular reference '
                                               f'({" → ".join(list(stack) + [ref])})')
            return token_value(ref, used=used, where=where,
                               stack=(stack or set()) | {path})
        return REF_RX.sub(repl, text)

    if kind == 'num':
        if alpha or mod:
            fail(where or 'settings', f'{path}: numbers take no @aa / |modifier '
                                           f'(got {"@" + alpha if alpha else "|" + mod})')
        return raw
    if alpha:
        if kind != 'color':
            fail(where or 'settings', f'{path}: @{alpha} is a color modifier — only theme.colors.* take it')
        return raw + alpha.lower()
    if mod == 'rgb':
        if kind != 'color':
            fail(where or 'settings', f'{path}: |rgb is a color modifier — only theme.colors.* take it')
        return '%d,%d,%d' % (int(raw[1:3], 16), int(raw[3:5], 16), int(raw[5:7], 16))
    if mod == 'url':
        if kind != 'font':
            fail(where or 'settings', f'{path}: |url is a font modifier — only theme.fonts.* take it')
        return raw.replace(' ', '+')
    if mod == 'upper':
        if kind not in ('str',):
            fail(where or 'settings', f'{path}: |upper is a text modifier — character names/labels only')
        return resolve_refs(raw).upper()
    if kind == 'str':
        return resolve_refs(raw)
    return raw


def resolve_tokens(ln, path, n, used):
    """Resolve every {{...}} settings token on one line; unknown paths fail
    with the file, line and setting name (the plan's rule)."""
    def repl(m):
        p, alpha, mod = m.group(1), m.group(2), m.group(3)
        return token_value(p, alpha=alpha, mod=mod, used=used, where=f'{path}: line {n}')
    return TOKEN_RX.sub(repl, ln)


def regenerate_manifest(lines, path, settings):
    """Rewrite the PWA manifest's theme_color / background_color from
    theme.yaml (ink / page_bg). No-op for files without a manifest link; a
    hard fail if the base64 JSON cannot be reproduced byte-for-byte first."""
    hits = [i for i, l in enumerate(lines) if 'rel="manifest"' in l and 'base64,' in l]
    if not hits:
        return lines
    if len(hits) > 1:
        fail(path, 'more than one PWA manifest link')
    i = hits[0]
    m = MANIFEST_DATA_RX.search(lines[i])
    if not m:
        fail(path, 'the manifest link carries no base64 JSON payload')
    b64 = m.group(2)
    try:
        obj = json.loads(base64.b64decode(b64).decode('utf-8'))
    except Exception as e:
        fail(path, f'the PWA manifest is not valid base64 JSON ({e})')

    def enc(o):
        return base64.b64encode(json.dumps(o, separators=(',', ':'),
                                           ensure_ascii=True).encode('utf-8')).decode('ascii')

    if enc(obj) != b64:
        fail(path, 'the PWA manifest does not round-trip through the JSON encoder '
                   '— refusing to rewrite it; update its colors by hand and report this')
    for key, setting in (('theme_color', 'ink'), ('background_color', 'page_bg')):
        if key not in obj:
            fail(path, f'the PWA manifest has no {key} key')
        if setting not in settings['theme']['colors']:
            fail(THEME_FILE, f'colors.{setting} missing — the PWA manifest {key} is built from it')
        obj[key] = settings['theme']['colors'][setting]
    lines[i] = lines[i][:m.start(2)] + enc(obj) + lines[i][m.end(2):]
    return lines


def read_section(sec, path, after_banner, append, ver, settings, used):
    """Read one source file, validate it, stamp the version, resolve the
    settings tokens (theme + characters), inject wrappers, and re-stamp
    the PWA manifest colors."""
    full = os.path.join(HERE, path)
    if not os.path.isfile(full):
        fail(path, 'source file missing')
    raw = open(full, encoding='utf-8').read()
    if not raw.endswith('\n'):
        fail(path, 'file must end with a newline')
    lines = raw.split('\n')[:-1]
    if not lines:
        fail(path, 'file is empty')
    if f'[SEC-{sec}]' not in lines[0]:
        fail(path, f'first line must be the [SEC-{sec}] banner comment')
    stamped = []
    for n, ln in enumerate(lines, 1):
        if VERSION_TOKEN in ln:
            ln = ln.replace(VERSION_TOKEN, ver)
        if '{{' in ln:      # every token opens with {{ (a lone }} is CSS keyframes)
            ln = resolve_tokens(ln, path, n, used)
            if VERSION_TOKEN in ln or '{{' in ln:
                fail(path, f'line {n}: unresolved token after version + settings stamping')
        stamped.append(ln)
    stamped = regenerate_manifest(stamped, path, settings)
    return [stamped[0]] + list(after_banner) + stamped[1:] + list(append)


def assemble(ver, settings, used):
    """Assemble the full file. Returns (lines, {sec: (start,end)})."""
    if [m[0] for m in MANIFEST] != [t for t, _, _ in TOC_ROWS if t != '00']:
        raise BuildError('MANIFEST and TOC_ROWS disagree on section order — fix build.py')
    body, pos, cursor = [], {}, 2 + TOC_HEIGHT   # L1 DOCTYPE, L2-L56 ToC, body from L57
    for sec, path, after_banner, append in MANIFEST:
        chunk = read_section(sec, path, after_banner, append, ver, settings, used)
        start = cursor
        end = cursor + len(chunk) - 1
        pos[sec] = (start, end)
        body.extend(chunk)
        cursor = end + 1
    toc = render_toc(ver, pos)
    lines = [DOCTYPE] + toc + body
    return lines, pos


def render_toc(ver, pos):
    rows = [('     L%04d-L%04d  [SEC-%s]' % (2, 1 + TOC_HEIGHT, '00')).ljust(30)
            + TOC_ROWS[0][1].ljust(38) + TOC_ROWS[0][2]]
    for tag, name, summary in TOC_ROWS[1:]:
        s, e = pos[tag]
        if len(name) > 36:
            raise BuildError(f'ToC name too long for the fixed columns: {name!r}')
        rows.append(('     L%04d-L%04d  [SEC-%s]' % (s, e, tag)).ljust(30)
                    + name.ljust(38) + summary)
    toc = ([TOC_TOP, TOC_TITLE.format(ver=ver)] + TOC_PROSE
           + [TOC_SEP, TOC_HEADER] + rows + [TOC_BOTTOM])
    if len(toc) != TOC_HEIGHT:
        raise BuildError(f'ToC block is {len(toc)} lines, must be exactly {TOC_HEIGHT}')
    return toc


def verify_banners(lines, pos):
    """Every [SEC-xx] banner comment must sit exactly at its table range start."""
    found = {}
    for i, ln in enumerate(lines, 1):
        m = BANNER_RX.match(ln)
        if m:
            if m.group(1) in found:
                raise BuildError(f'duplicate [SEC-{m.group(1)}] banner at L{i}')
            found[m.group(1)] = i
    if set(found) != set(pos):
        missing = sorted(set(pos) - set(found))
        extra = sorted(set(found) - set(pos))
        raise BuildError(f'banner set mismatch — missing {missing}, unexpected {extra}')
    bad = [f'[SEC-{t}] at L{found[t]}, table says L{pos[t][0]}'
           for t in pos if found[t] != pos[t][0]]
    if bad:
        raise BuildError('ToC range out of sync with real banners: ' + '; '.join(bad))
    return found


# ── R6: the repo tree map (tools/Docs/Repo Tree Table Of Contents.txt) ────
# The repository-level table of contents — the PAIR of the built file's ToC
# (which --toc-txt copies to tools/Docs/Html Table Of Contents.txt: THAT file
# maps the inside of index.html, THIS one maps the repo around it). Every
# path that ships in the repo is DECLARED HERE first — the same declare-first
# rule as the settings schema: a registry path missing from the tree, or a
# real file in a mapped folder missing from the registry, fails --tree-txt
# and the release gate's DOCS TOC PAIR check. Rows are (path, kind, desc);
# directories carry a trailing slash. Folders with declared children are
# WALKED (every file in them must be declared); the big asset folders under
# tools/ are declared as single dir rows and are existence-checked only —
# their binaries are not navigation.
REPO_TREE = [
    # the repo root — the game, the builder, the standing docs
    ('index.html', 'file', 'THE GAME — generated by build.py, never edit by hand'),
    ('version.txt', 'file', 'the version stamp — single source of truth'),
    ('build.py', 'file', 'the one-command builder: src/ + settings/ -> index.html'),
    ('build.cmd', 'file', 'the Windows wrapper for python build.py'),
    ('AI_GUIDE.md', 'file', 'the one-page task-to-file map — start here (R5)'),
    ('AI-EDITOR-STANDING-DIRECTIVE.md', 'file', 'the standing rule: edit src/+settings/, rebuild'),
    ('CHANGELOG.md', 'file', 'every version documented, newest first'),
    ('README.md', 'file', 'the repo front page — game, tech, build, versioning'),
    ('grove-map.webp', 'file', 'the Grove Map world-map art (source in tools/Map)'),
    ('index OG.html', 'file', 'the original pre-restructure build, kept for reference'),
    ('apple-touch-icon.png', 'file', 'PWA icon — the iOS home-screen touch icon'),
    ('icon-512.png', 'file', 'PWA icon, 512px'),
    ('icon-maskable-512.png', 'file', 'PWA maskable icon, 512px (safe-zone padded)'),
    ('icon-monochrome-512.png', 'file', 'PWA monochrome icon, 512px'),
    # .github — Actions
    ('.github/', 'dir', 'GitHub workflow config'),
    ('.github/workflows/', 'dir', 'the Actions workflows + the harness twin'),
    ('.github/workflows/pt1-release.yml', 'file', 'historical PT1 patch-and-release workflow'),
    ('.github/workflows/release_check.py', 'file', 'the release gate twin (identical to patch/)'),
    ('.github/workflows/pt3_harness.py', 'file', 'the 89-check regression suite twin'),
    ('.github/workflows/pt7_sprites.py', 'file', 'PT1.8 sprite generator twin'),
    ('.github/workflows/phase4_polish_harness.py', 'file', 'the polish harness twin'),
    ('.github/workflows/pt1_harness.py', 'file', 'historical 12-check suite twin'),
    ('.github/workflows/pt2_harness.py', 'file', 'historical 21-check suite twin'),
    ('.github/workflows/pt2-release.yml', 'file', 'the PT2 release workflow (reference copy)'),
    ('.github/workflows/phase4_baseline.json', 'file', 'the phase-4 polish baselines twin'),
    ('.github/workflows/pt1_harness_results.json', 'file', 'recorded PT1 harness results twin'),
    ('.github/workflows/pt2_harness_results.json', 'file', 'recorded PT2 harness results twin'),
    ('.github/workflows/pt3_hashes.json', 'file', 'the PT3 sprite pixel hashes twin'),
    ('.github/workflows/pt2_patch.py', 'file', 'PT2 patch builder twin'),
    ('.github/workflows/pt3_patch.py', 'file', 'PT3 patch builder twin'),
    ('.github/workflows/pt4_patch.py', 'file', 'PT4/PT1-raid patch builder twin'),
    ('.github/workflows/v26.12.24-PT2_patch.py', 'file', 'v26.12.24-PT2 patch builder twin'),
    ('.github/workflows/v26.12.24-PT3_patch.py', 'file', 'v26.12.24-PT3 patch builder twin'),
    ('.github/workflows/v26.12.24-PT3.1_patch.py', 'file', 'v26.12.24-PT3.1 patch builder twin'),
    ('.github/workflows/v26.12.24-PT3.2_patch.py', 'file', 'v26.12.24-PT3.2 patch builder twin'),
    ('.github/workflows/v26.12.24-PT3.3_patch.py', 'file', 'v26.12.24-PT3.3 patch builder twin'),
    ('.github/workflows/v26.12.24-PT4_patch.py', 'file', 'v26.12.24-PT4 patch builder twin'),
    ('.github/workflows/v26.12.26-PT1_patch.py', 'file', 'v26.12.26-PT1 patch builder twin'),
    ('.github/workflows/v26.12.26-PT2_patch.py', 'file', 'v26.12.26-PT2 patch builder twin'),
    ('.github/workflows/v26.12.26-PT3_patch.py', 'file', 'v26.12.26-PT3 patch builder twin'),
    # settings/ — the five YAML files (R2-R4 + RPT0.1)
    ('settings/', 'dir', 'the five YAML settings files (R2-R4, RPT0.1)'),
    ('settings/theme.yaml', 'file', 'fonts & colors — every repeated value (R2)'),
    ('settings/characters.yaml', 'file', 'the roster — names, icons, stats, costs, pets (R3)'),
    ('settings/balance.yaml', 'file', 'the shared numbers — cooldowns, curves, economy (R4)'),
    ('settings/layout.yaml', 'file', 'the stage plan — zones, slots, HUD anchors (R4)'),
    ('settings/enhancements.yaml', 'file', 'boons, golden d20 buffs, Forge perks, merchant (RPT0.1)'),
    # src/ — the game source, one file per [SEC] section
    ('src/', 'dir', 'the game source — 42 [SEC] section files in 9 folders'),
    ('src/page/', 'dir', 'markup: document head, HUD, town, SVG tail'),
    ('src/page/01-head.html', 'file', '[SEC-01] html head, meta, PWA manifest, fonts, icons'),
    ('src/page/03.4-hud-markup.html', 'file', '[SEC-03.4] stage, menu bar, HUD cards, trays'),
    ('src/page/05.2-town-markup.html', 'file', '[SEC-05.2] town overlay, modal root, toast root'),
    ('src/page/06.5-svg-defs-tail.html', 'file', '[SEC-06.5] golden dice SVG defs, body/html close'),
    ('src/styles/', 'dir', 'all CSS — ten files in cascade-critical order'),
    ('src/styles/02.1-theme-base.css', 'file', '[SEC-02.1] root vars, stage, frame, canvas'),
    ('src/styles/03.1-hud.css', 'file', '[SEC-03.1] HUD cards, pips, banners, party frame'),
    ('src/styles/04.1-shared-ui.css', 'file', '[SEC-04.1] buttons, modals, cards, slots, dice'),
    ('src/styles/05.1-town.css', 'file', '[SEC-05.1] town overlay, rail tabs, PT5 sidebar'),
    ('src/styles/03.2-hud-tray.css', 'file', '[SEC-03.2] info card dock, party tray, log tray'),
    ('src/styles/07.1-market.css', 'file', '[SEC-07.1] market ledger polish (PT5)'),
    ('src/styles/06.1-minigames.css', 'file', '[SEC-06.1] three-card dragon deck styling (PT5)'),
    ('src/styles/03.3-hud-overrides.css', 'file', '[SEC-03.3] icon sizing, party HUD, boon dock (PT2)'),
    ('src/styles/07.2-market-reskin.css', 'file', '[SEC-07.2] market reskin, companion cards (PT2)'),
    ('src/styles/02.2-responsive.css', 'file', '[SEC-02.2] portrait + Android tiers, head close'),
    ('src/assets/', 'dir', 'the embedded pack — edit keys, not the base64 blobs'),
    ('src/assets/13-assets.js', 'file', '[SEC-13] the base64 sprite + audio pack (one line)'),
    ('src/assets/ASSETS.md', 'file', 'what every asset key shows, by name'),
    ('src/core/', 'dir', 'utilities, audio engine, save/load, services, boot'),
    ('src/core/14-core.js', 'file', '[SEC-14] GAME, fmt, rng, combat math'),
    ('src/core/10-audio.js', 'file', '[SEC-10] WebAudio synth, SFX + music playback'),
    ('src/core/11-saveload.js', 'file', '[SEC-11] localStorage saves, export/import'),
    ('src/core/15-run-services.js', 'file', '[SEC-15] market sim, combat log, coach, achievements'),
    ('src/core/16-loop-boot.js', 'file', '[SEC-16] run start, input, main loop, boot'),
    ('src/data/', 'dir', 'the data tables behind shop, foes, boons, market'),
    ('src/data/08.1-shop.js', 'file', '[SEC-08.1] merchant upgrade definitions'),
    ('src/data/09.1-foes.js', 'file', '[SEC-09.1] enemy roster, tiers, boss flavor'),
    ('src/data/08.2-augments.js', 'file', '[SEC-08.2] eldritch augment definitions'),
    ('src/data/06.3-encounters.js', 'file', '[SEC-06.3] DM encounters, die art, d20 buffs'),
    ('src/data/05.3-perks-ventures.js', 'file', '[SEC-05.3] renown perks, guild ventures'),
    ('src/data/07.3-fighters.js', 'file', '[SEC-07.3] fighter market roster'),
    ('src/combat/', 'dir', 'the run engine, spawning, combat core, run end'),
    ('src/combat/09.2-run-engine.js', 'file', '[SEC-09.2] run state, ZONES, raid slots, pets'),
    ('src/combat/09.3-spawning.js', 'file', '[SEC-09.3] phases, waves, floor flow, bosses'),
    ('src/combat/09.4-combat-core.js', 'file', '[SEC-09.4] clicks, damage, coins, allies, AI'),
    ('src/combat/09.5-run-end.js', 'file', '[SEC-09.5] run end, death and victory screens'),
    ('src/render/', 'dir', 'the canvas renderer'),
    ('src/render/12-renderer.js', 'file', '[SEC-12] canvas draw, sprites, biome bands'),
    ('src/ui/', 'dir', 'icons, HUD render, modals, draft, merchant, DM'),
    ('src/ui/04.3-icons.js', 'file', '[SEC-04.3] game-icons SVG registry + gi() helper'),
    ('src/ui/03.5-hud.js', 'file', '[SEC-03.5] menu bar, HUD, party tray, toasts, log'),
    ('src/ui/04.2-modals.js', 'file', '[SEC-04.2] modal veil/card core helpers'),
    ('src/ui/08.3-draft-modal.js', 'file', '[SEC-08.3] post-boss augment draft (1-of-3)'),
    ('src/ui/07.4-merchant.js', 'file', '[SEC-07.4] between-floor merchant shop'),
    ('src/ui/06.4-dm-modal.js', 'file', '[SEC-06.4] DM intervention modal + d20 roll'),
    ('src/town/', 'dir', 'the Guild Tavern tabs and town shell'),
    ('src/town/05.4-town-shell.js', 'file', '[SEC-05.4] town shell, rail tabs, header'),
    ('src/town/06.2-tavern.js', 'file', '[SEC-06.2] dice duel + three-card dragon'),
    ('src/town/07.5-market-tab.js', 'file', '[SEC-07.5] fighter market tab and ledger'),
    ('src/town/05.5-ventures.js', 'file', '[SEC-05.5] guild ventures tab, offline income'),
    ('src/town/05.6-records-settings.js', 'file', '[SEC-05.6] records, settings, welcome back'),
    # tests/ — the untouched test-save fixtures (the gate + the harnesses
    # moved to patch/ and .github/workflows/ in the owner's reorganize)
    ('tests/', 'dir', 'the untouched test-save fixtures'),
    ('tests/test_saves/', 'dir', 'the untouched test-save fixtures'),
    ('tests/test_saves/oldest_legacy.txt', 'file', 'the oldest legacy save fixture'),
    ('tests/test_saves/rogue-tyrants-save-2026-12-29.txt', 'file', 'the v26.12.29-PT1 save export fixture'),
    # patch/ — the gate, the harnesses, the patch builders (build history):
    # the tests/ successor; an identical twin lives in .github/workflows/
    ('patch/', 'dir', 'the release gate, the harnesses, the patch builders'),
    ('patch/release_check.py', 'file', 'the release gate — 9 checks, never publishes'),
    ('patch/pt3_harness.py', 'file', 'the 89-check regression suite (current release)'),
    ('patch/pt7_sprites.py', 'file', 'PT1.8 sprite generator (biome rosters/bosses)'),
    ('patch/phase4_polish_harness.py', 'file', 'the polish harness — S0-S6 checks'),
    ('patch/pt1_harness.py', 'file', 'historical 12-check suite (pinned v26.12.26-PT1)'),
    ('patch/pt2_harness.py', 'file', 'historical 21-check suite (pinned v26.12.26-PT2)'),
    ('patch/pt1-release.yml', 'file', 'the PT1 release workflow (reference copy)'),
    ('patch/pt2-release.yml', 'file', 'the PT2 release workflow (reference copy)'),
    ('patch/phase4_baseline.json', 'file', 'the phase-4 polish baselines'),
    ('patch/pt1_harness_results.json', 'file', 'recorded PT1 harness results'),
    ('patch/pt2_harness_results.json', 'file', 'recorded PT2 harness results'),
    ('patch/pt3_hashes.json', 'file', 'the PT3 sprite pixel hashes'),
    ('patch/pt2_patch.py', 'file', 'PT2 patch builder (build history)'),
    ('patch/pt3_patch.py', 'file', 'PT3 patch builder (build history)'),
    ('patch/pt4_patch.py', 'file', 'PT4/PT1-raid patch builder (build history)'),
    ('patch/v26.12.24-PT2_patch.py', 'file', 'v26.12.24-PT2 patch builder (build history)'),
    ('patch/v26.12.24-PT3_patch.py', 'file', 'v26.12.24-PT3 patch builder (build history)'),
    ('patch/v26.12.24-PT3.1_patch.py', 'file', 'v26.12.24-PT3.1 patch builder (build history)'),
    ('patch/v26.12.24-PT3.2_patch.py', 'file', 'v26.12.24-PT3.2 patch builder (build history)'),
    ('patch/v26.12.24-PT3.3_patch.py', 'file', 'v26.12.24-PT3.3 patch builder (build history)'),
    ('patch/v26.12.24-PT4_patch.py', 'file', 'v26.12.24-PT4 patch builder (build history)'),
    ('patch/v26.12.26-PT1_patch.py', 'file', 'v26.12.26-PT1 patch builder (build history)'),
    ('patch/v26.12.26-PT2_patch.py', 'file', 'v26.12.26-PT2 patch builder (build history)'),
    ('patch/v26.12.26-PT3_patch.py', 'file', 'v26.12.26-PT3 patch builder (build history)'),
    # tools/ — non-build assets: art, docs, backups, sounds, UI
    ('tools/', 'dir', 'non-build assets: art, docs, backups, sounds, UI'),
    ('tools/Art/', 'dir', 'level art and abilities/skills (2D Art + skill-art)'),
    ('tools/Character/', 'dir', 'hero, ally, NPC, monster & boss packs (2D + 3D)'),
    ('tools/Fonts/', 'dir', 'the bitmap game fonts (.fnt + page images)'),
    ('tools/Items/', 'dir', 'in-game items — arrows, coins, gold, masks'),
    ('tools/Levels/', 'dir', 'level / tileset packs and biome backgrounds'),
    ('tools/Map/', 'dir', 'game maps — the Grove Map source'),
    ('tools/Sounds/', 'dir', 'game sounds and music (ogg/wav sources)'),
    ('tools/UI/', 'dir', 'game frames, bars, icons, VFX, buttons, tiles'),
    ('tools/Backups/', 'dir', 'the live index.html snapshot before each push'),
    ('tools/Backups/index OG.html', 'file', 'the original pre-release build (root copy too)'),
    ('tools/Backups/PT3 Candidate index.html', 'file', 'the PT3 candidate build'),
    ('tools/Backups/V26.12.23-PT2.html', 'file', 'the v26.12.23-PT2 build, backed up'),
    ('tools/Backups/v26.12.23-PT3.html', 'file', 'the v26.12.23-PT3 build, backed up'),
    ('tools/Backups/v26.12.24-PT2.html', 'file', 'the v26.12.24-PT2 build, backed up'),
    ('tools/Backups/index_v26.12.26-PT2.html', 'file', 'the v26.12.26-PT2 build, backed up'),
    ('tools/Backups/index_v26.12.26-PT3.html', 'file', 'the v26.12.26-PT3 build, backed up'),
    ('tools/Backups/index_v26.12.27-PT-R1.html', 'file', 'the v26.12.27-PT-R1 build, backed up'),
    ('tools/Backups/index_v26.12.27-PT-R2.html', 'file', 'the v26.12.27-PT-R2 build, backed up'),
    ('tools/Backups/index_v26.12.27-PT-R3.html', 'file', 'the v26.12.27-PT-R3 build, backed up'),
    ('tools/Backups/index_v26.12.27-PT-R4.html', 'file', 'the v26.12.27-PT-R4 build, backed up'),
    ('tools/Backups/index_v26.12.27-PT-R5.html', 'file', 'the v26.12.27-PT-R5 build, backed up (R6)'),
    ('tools/Backups/index_v26.12.27-PT-R6.html', 'file', 'the v26.12.27-PT-R6 build, backed up (PT0)'),
    ('tools/Backups/index_v26.12.28-PT0.html', 'file', 'the v26.12.28-PT0 build, backed up (PT1)'),
    ('tools/Backups/index_v26.12.28-PT1.html', 'file', 'the v26.12.28-PT1 build, backed up (PT1.2)'),
    ('tools/Backups/index_v26.12.28-PT2.html', 'file', 'the v26.12.28-PT2 build, backed up (PT1.3)'),
    ('tools/Backups/index_v26.12.28-PT3.html', 'file', 'the v26.12.28-PT3 build, backed up (PT1.5)'),
    ('tools/Backups/index_v26.12.28-PT4.html', 'file', 'the v26.12.28-PT4 build, backed up (PT1.6)'),
    ('tools/Backups/index_v26.12.28-PT5.html', 'file', 'the v26.12.28-PT5 build, backed up (PT1.7)'),
    ('tools/Backups/index_v26.12.28-PT6.html', 'file', 'the v26.12.28-PT6 build, backed up (PT1.8)'),
    ('tools/Backups/index_v26.12.28-PT7.html', 'file', 'the v26.12.28-PT7 build, backed up (PT1.9)'),
    ('tools/Backups/index_v26.12.28-PT8.html', 'file', 'the v26.12.28-PT8 build, backed up (PT1.10)'),
    ('tools/Backups/index_v26.12.28-PT9.html', 'file', 'the v26.12.28-PT9 build, backed up (PT1.11)'),
    ('tools/Backups/index_v26.12.29-PT1.html', 'file', 'the v26.12.29-PT1 build, backed up (RPT0.1)'),
    ('tools/Backups/pt4-ship.zip', 'file', 'the PT4 ship bundle'),
    ('tools/Backups/Html Table Of Contents.txt', 'file', 'a historical ToC copy (tools/Docs is live)'),
    # tools/Docs/ — references, plans, reports — and the ToC pair
    ('tools/Docs/', 'dir', 'references, plans, reports — and the ToC pair'),
    ('tools/Docs/Html Table Of Contents.txt', 'file', 'PAIR 1/2 — the inside of index.html (43 rows)'),
    ('tools/Docs/Repo Tree Table Of Contents.txt', 'file', 'PAIR 2/2 — the repo around index.html'),
    ('tools/Docs/Project Instructions.txt', 'file', 'the project instructions (rewritten for R6)'),
    ('tools/Docs/Update_Planning.doc', 'file', 'the rolling update plan + status log'),
    ('tools/Docs/Update_Plans v26.12.24-PT2 - v26.12.29-PT1 archived.doc', 'file', 'the archived pre-RPT0 plans (reference)'),
    ('tools/Docs/Yaml Game file structure template.doc', 'file', 'the YAML file-structure template'),
    ('tools/Docs/New Game Library Templete Diagram.svg', 'file', 'new-game library template diagram'),
    ('tools/Docs/Tavern And Tyrants Referance Index.html', 'file', 'the T&T reference index (art reference)'),
    ('tools/Docs/math of idle games part i.pdf', 'file', 'idle-games math, part I (balance)'),
    ('tools/Docs/math of idle games part ii.pdf', 'file', 'idle-games math, part II (balance)'),
    ('tools/Docs/math of idle games part iii.pdf', 'file', 'idle-games math, part III (renown)'),
    ('tools/Docs/Reports/', 'dir', 'the phase reports and reviews'),
    ('tools/Docs/Reports/Phase4_Polish_Baseline.docx', 'file', 'the phase-4 polish baseline report'),
    ('tools/Docs/Reports/Phase6_Renown_Report.docx', 'file', 'the renown economy report'),
    ('tools/Docs/Reports/v26.12.26_Full_Review.docx', 'file', 'the full review of the PT1/PT2 builds'),
    ('tools/Docs/Patch Notes/', 'dir', 'the patch notes, by version'),
    ('tools/Docs/Patch Notes/v26.12.23-PT4_PATCH_NOTES.md', 'file', 'v26.12.23-PT4 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.24-PT2_PATCH_NOTES.md', 'file', 'v26.12.24-PT2 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.24-PT3_PATCH_NOTES.md', 'file', 'v26.12.24-PT3 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.24-PT3.1_PATCH_NOTES.md', 'file', 'v26.12.24-PT3.1 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.24-PT3.2_PATCH_NOTES.md', 'file', 'v26.12.24-PT3.2 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.24-PT3.3_PATCH_NOTES.md', 'file', 'v26.12.24-PT3.3 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.26-PT1_PATCH_NOTES.md', 'file', 'v26.12.26-PT1 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.26-PT2_PATCH_NOTES.md', 'file', 'v26.12.26-PT2 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.26-PT3_PATCH_NOTES.md', 'file', 'v26.12.26-PT3 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R0_Inventory_and_Settings_List.docx', 'file', 'R0 — the inventory + settings list'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R1_PATCH_NOTES.md', 'file', 'R1 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R1_Phase_Report.docx', 'file', 'R1 phase report — the split'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R2_PATCH_NOTES.md', 'file', 'R2 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R2_Phase_Report.docx', 'file', 'R2 phase report — theme settings'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R3_PATCH_NOTES.md', 'file', 'R3 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R3_Phase_Report.docx', 'file', 'R3 phase report — characters & pets'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R4_PATCH_NOTES.md', 'file', 'R4 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R4_Phase_Report.docx', 'file', 'R4 phase report — balance & layout'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R5_PATCH_NOTES.md', 'file', 'R5 patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R5_Phase_Report.docx', 'file', 'R5 phase report — guide & safeguards'),
    ('tools/Docs/Patch Notes/v26.12.27-PT-R6_PATCH_NOTES.md', 'file', 'the R6 closeout patch notes'),
    ('tools/Docs/Reports/v26.12.27-PT-R6_After_Update_Summary_Audit_Report.docx', 'file', 'the after-update summary audit report'),
    ('tools/Docs/Patch Notes/v26.12.28-PT0_PATCH_NOTES.md', 'file', 'v26.12.28-PT0 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT1_PATCH_NOTES.md', 'file', 'v26.12.28-PT1 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT2_PATCH_NOTES.md', 'file', 'v26.12.28-PT2 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT3_PATCH_NOTES.md', 'file', 'v26.12.28-PT3 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT4_PATCH_NOTES.md', 'file', 'v26.12.28-PT4 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT5_PATCH_NOTES.md', 'file', 'v26.12.28-PT5 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT6_PATCH_NOTES.md', 'file', 'v26.12.28-PT6 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT7_PATCH_NOTES.md', 'file', 'v26.12.28-PT7 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT8_PATCH_NOTES.md', 'file', 'v26.12.28-PT8 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.28-PT9_PATCH_NOTES.md', 'file', 'v26.12.28-PT9 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.29-PT1_PATCH_NOTES.md', 'file', 'v26.12.29-PT1 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.1_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.1 patch notes — this update'),
    ('tools/Docs/Reports/v26.12.30-RPT0.0_Enhancement_Inventory_and_Baseline.docx', 'file', 'RPT0.0 — the enhancement inventory + baseline'),
    # version/ — the archived known-good builds
    ('version/', 'dir', 'archived known-good builds (suites pin here)'),
    ('version/vOG/', 'dir', 'the original build'),
    ('version/vOG/index.html', 'file', 'the original build, archived'),
    ('version/v26.12.23-PT3/', 'dir', 'the v26.12.23-PT3 archive'),
    ('version/v26.12.23-PT3/index.html', 'file', 'the v26.12.23-PT3 release, archived'),
    ('version/v26.12.23-PT4/', 'dir', 'the v26.12.23-PT4 archive'),
    ('version/v26.12.23-PT4/index.html', 'file', 'the v26.12.23-PT4 release, archived'),
    ('version/v26.12.24-PT1/', 'dir', 'the v26.12.24-PT1 archive'),
    ('version/v26.12.24-PT1/index.html', 'file', 'the v26.12.24-PT1 release, archived'),
    ('version/v26.12.24-PT2/', 'dir', 'the v26.12.24-PT2 archive'),
    ('version/v26.12.24-PT2/index.html', 'file', 'the v26.12.24-PT2 release, archived'),
    ('version/v26.12.24-PT3.1/', 'dir', 'the v26.12.24-PT3.1 archive'),
    ('version/v26.12.24-PT3.1/index.html', 'file', 'the v26.12.24-PT3.1 release, archived'),
    ('version/v26.12.24-PT3.3/', 'dir', 'the v26.12.24-PT3.3 archive'),
    ('version/v26.12.24-PT3.3/index.html', 'file', 'the v26.12.24-PT3.3 release, archived'),
    ('version/v26.12.26-PT1/', 'dir', 'the v26.12.26-PT1 archive'),
    ('version/v26.12.26-PT1/index.html', 'file', 'the v26.12.26-PT1 release, archived'),
    ('version/v26.12.26-PT2/', 'dir', 'the v26.12.26-PT2 archive'),
    ('version/v26.12.26-PT2/index.html', 'file', 'the v26.12.26-PT2 release, archived'),
    ('version/v26.12.26-PT3/', 'dir', 'the v26.12.26-PT3 archive'),
    ('version/v26.12.26-PT3/index.html', 'file', 'the v26.12.26-PT3 release, archived'),
    ('version/v26.12.27-PT-R1/', 'dir', 'the v26.12.27-PT-R1 archive'),
    ('version/v26.12.27-PT-R1/index.html', 'file', 'the v26.12.27-PT-R1 release, archived'),
    ('version/v26.12.27-PT-R2/', 'dir', 'the v26.12.27-PT-R2 archive'),
    ('version/v26.12.27-PT-R2/index.html', 'file', 'the v26.12.27-PT-R2 release, archived'),
    ('version/v26.12.27-PT-R3/', 'dir', 'the v26.12.27-PT-R3 archive'),
    ('version/v26.12.27-PT-R3/index.html', 'file', 'the v26.12.27-PT-R3 release, archived'),
    ('version/v26.12.27-PT-R4/', 'dir', 'the v26.12.27-PT-R4 archive'),
    ('version/v26.12.27-PT-R4/index.html', 'file', 'the v26.12.27-PT-R4 release, archived'),
    ('version/v26.12.27-PT-R5/', 'dir', 'the v26.12.27-PT-R5 archive'),
    ('version/v26.12.27-PT-R5/index.html', 'file', 'the v26.12.27-PT-R5 release, archived'),
    ('version/v26.12.27-PT-R6/', 'dir', 'the v26.12.27-PT-R6 archive'),
    ('version/v26.12.27-PT-R6/index.html', 'file', 'the v26.12.27-PT-R6 release, archived'),
    ('version/v26.12.28-PT0/', 'dir', 'the v26.12.28-PT0 archive'),
    ('version/v26.12.28-PT0/index.html', 'file', 'the v26.12.28-PT0 release, archived'),
    ('version/v26.12.28-PT1/', 'dir', 'the v26.12.28-PT1 archive'),
    ('version/v26.12.28-PT1/index.html', 'file', 'the v26.12.28-PT1 release, archived'),
    ('version/v26.12.28-PT2/', 'dir', 'the v26.12.28-PT2 archive'),
    ('version/v26.12.28-PT2/index.html', 'file', 'the v26.12.28-PT2 release, archived'),
    ('version/v26.12.28-PT3/', 'dir', 'the v26.12.28-PT3 archive'),
    ('version/v26.12.28-PT3/index.html', 'file', 'the v26.12.28-PT3 release, archived'),
    ('version/v26.12.28-PT4/', 'dir', 'the v26.12.28-PT4 archive'),
    ('version/v26.12.28-PT4/index.html', 'file', 'the v26.12.28-PT4 release, archived'),
    ('version/v26.12.28-PT5/', 'dir', 'the v26.12.28-PT5 archive'),
    ('version/v26.12.28-PT5/index.html', 'file', 'the v26.12.28-PT5 release, archived'),
    ('version/v26.12.28-PT6/', 'dir', 'the v26.12.28-PT6 archive'),
    ('version/v26.12.28-PT6/index.html', 'file', 'the v26.12.28-PT6 release, archived'),
    ('version/v26.12.28-PT7/', 'dir', 'the v26.12.28-PT7 archive'),
    ('version/v26.12.28-PT7/index.html', 'file', 'the v26.12.28-PT7 release, archived'),
    ('version/v26.12.28-PT8/', 'dir', 'the v26.12.28-PT8 archive'),
    ('version/v26.12.28-PT8/index.html', 'file', 'the v26.12.28-PT8 release, archived'),
    ('version/v26.12.28-PT9/', 'dir', 'the v26.12.28-PT9 archive'),
    ('version/v26.12.28-PT9/index.html', 'file', 'the v26.12.28-PT9 release, archived'),
    ('version/v26.12.29-PT1/', 'dir', 'the v26.12.29-PT1 archive'),
    ('version/v26.12.29-PT1/index.html', 'file', 'the v26.12.29-PT1 release, archived'),
    ('version/v26.12.30-RPT0.1/', 'dir', 'the v26.12.30-RPT0.1 archive'),
    ('version/v26.12.30-RPT0.1/index.html', 'file', 'the v26.12.30-RPT0.1 release, archived'),
]

TREE_RULE   = '═' * 126
TREE_TITLE  = '     CRITICAL ELEMENTS: ROGUE TYRANTS · {ver} · REPO TREE TABLE OF CONTENTS'
TREE_PROSE = [
    '     This is the REPOSITORY table of contents: every folder and file that ships in the',
    '     repo, in tree order, with what lives in each. It is the sibling and pair of "Html',
    '     Table Of Contents.txt" in this same folder — THAT file maps the inside of the built',
    '     index.html (its 43 [SEC-XX] section rows with exact line ranges); THIS file maps',
    '     the repository around it. Both are refreshed by the builder:',
    '         python build.py --toc-txt "tools/Docs/Html Table Of Contents.txt"',
    '         python build.py --tree-txt "tools/Docs/Repo Tree Table Of Contents.txt"',
    '     and patch/release_check.py verifies the pair together on every release (the DOCS',
    '     TOC PAIR check). The map is declare-first: every path below is registered in',
    '     build.py\'s REPO_TREE — a registry path missing from the tree, or a real file in',
    '     a mapped folder missing from this map, fails the refresh and the gate. The big',
    '     asset folders under tools/ are mapped at folder level; every other folder is',
    '     mapped file-by-file.',
]
TREE_HEADER = 'PATH'.ljust(66) + '  WHAT LIVES HERE'
TREE_PATH_W = 66
TREE_DESC_W = 56


def _tree_display(path):
    """(indent + leaf name) for one registry path — depth = parent folders."""
    depth = path.count('/') - (1 if path.endswith('/') else 0)
    name = path.rstrip('/').rsplit('/', 1)[-1] + ('/' if path.endswith('/') else '')
    return '  ' * depth + name


def render_tree_txt(ver):
    """Render the repo tree table of contents from REPO_TREE — the exact
    bytes --tree-txt writes and the release gate's DOCS TOC PAIR check
    compares against the docs copy."""
    rows = []
    seen = set()
    for path, kind, desc in REPO_TREE:
        if path in seen:
            raise BuildError(f'REPO_TREE: duplicate path {path!r}')
        seen.add(path)
        if kind == 'dir' and not path.endswith('/'):
            raise BuildError(f'REPO_TREE: dir rows end with a slash — {path!r}')
        if kind == 'file' and path.endswith('/'):
            raise BuildError(f'REPO_TREE: file rows carry no slash — {path!r}')
        if kind not in ('dir', 'file'):
            raise BuildError(f'REPO_TREE: kind must be "dir"/"file" — {kind!r} ({path})')
        if not desc:
            raise BuildError(f'REPO_TREE: empty description for {path!r}')
        field = _tree_display(path)
        if len(field) > TREE_PATH_W:
            raise BuildError(f'REPO_TREE: path too long for the fixed column '
                             f'({len(field)} > {TREE_PATH_W} chars): {path!r}')
        if len(desc) > TREE_DESC_W:
            raise BuildError(f'REPO_TREE: description too long ({len(desc)} > '
                             f'{TREE_DESC_W} chars): {path!r}')
        rows.append(field.ljust(TREE_PATH_W) + '  ' + desc)
    # structural sanity: every parent folder of every row is declared too
    declared = {p for p, _k, _d in REPO_TREE}
    for path, _kind, _desc in REPO_TREE:
        parent = path.rstrip('/')
        parent = parent[:parent.rfind('/')] if '/' in parent else ''
        while parent:
            if parent + '/' not in declared:
                raise BuildError(f'REPO_TREE: parent folder {parent + "/"!r} of '
                                 f'{path!r} is not declared')
            parent = parent[:parent.rfind('/')] if '/' in parent else ''
    n_dirs = sum(1 for _p, k, _d in REPO_TREE if k == 'dir')
    n_files = len(REPO_TREE) - n_dirs
    footer = (f'     {len(REPO_TREE)} paths mapped ({n_dirs} folders, {n_files} files) — '
              f'regenerated from build.py REPO_TREE · {ver}')
    return '\n'.join([TREE_RULE, TREE_TITLE.format(ver=ver), *TREE_PROSE, TREE_RULE,
                      TREE_HEADER, *rows, TREE_RULE, footer, TREE_RULE]) + '\n'


def verify_tree(skip=frozenset()):
    """The REPO_TREE registry must match the real repository: every declared
    path exists, and every real file in a mapped folder is declared (the
    declare-first rule). Returns (n_dirs, n_files). Called by --tree-txt and
    by the release gate's DOCS TOC PAIR check. `skip` exempts paths from the
    existence check only (used by --tree-txt for its own output file on a
    first generation; the gate calls this with no skip after proving the
    docs copy exists)."""
    for path, kind, _desc in REPO_TREE:
        if path in skip:
            continue
        full = os.path.join(HERE, path)
        if kind == 'dir' and not os.path.isdir(full):
            fail(path, 'declared as a folder in REPO_TREE but missing from the tree')
        if kind == 'file' and not os.path.isfile(full):
            fail(path, 'declared in REPO_TREE but missing from the tree')
    declared_files = {p for p, k, _d in REPO_TREE if k == 'file'}
    by_folder = {}                        # folder -> declared basenames
    for p in declared_files:
        parent, _, base = p.rpartition('/')
        by_folder.setdefault(parent, set()).add(base)
    mapped = {''}
    for p, _k, _d in REPO_TREE:
        q = p.rstrip('/')
        mapped.add(q[:q.rfind('/')] if '/' in q else '')
    for folder in sorted(mapped):
        full = os.path.join(HERE, folder)
        if not os.path.isdir(full):
            continue                      # already failed the existence check
        real = {f for f in os.listdir(full)
                if os.path.isfile(os.path.join(full, f))}
        stray = sorted(real - by_folder.get(folder, set()))
        if stray:
            where = folder + '/' if folder else 'the repo root'
            fail('REPO_TREE', f'undeclared file(s) in {where}: {", ".join(stray)} — '
                             f'declare them in build.py REPO_TREE first, or remove them')
    return (sum(1 for _p, k, _d in REPO_TREE if k == 'dir'),
            sum(1 for _p, k, _d in REPO_TREE if k == 'file'))


def main():
    args = sys.argv[1:]
    verify_ref = args[args.index('--verify') + 1] if '--verify' in args else None
    toc_txt = args[args.index('--toc-txt') + 1] if '--toc-txt' in args else None
    tree_txt = args[args.index('--tree-txt') + 1] if '--tree-txt' in args else None
    out = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, 'index.html')
    verbose = '--check' in args

    ver = load_version()
    settings = load_settings()
    used = set()
    lines, pos = assemble(ver, settings, used)
    verify_banners(lines, pos)
    # the dead-setting rule: every setting in every settings file must be
    # referenced by at least one token in src/ (or one {ref} inside another
    # setting's value) — the R2 rule, now covering both files
    leaves = set()
    for g in THEME_GROUPS:
        for name in settings['theme'][g]:
            leaves.add(('theme', g, name))
    for g in CHAR_GROUPS:
        for iid, fields in settings[g].items():
            for f in fields:
                leaves.add((g, iid, f))
    for prefix, groups in (('balance', BAL_GROUPS), ('layout', LAYOUT_GROUPS)):
        for g in groups:
            for name in settings[prefix][g]:
                leaves.add((prefix, g, name))
    for g in ENH_GROUPS:
        for iid, fields in settings[g].items():
            for f in fields:
                leaves.add((g, iid, f))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        raise BuildError(f'settings: {", ".join(dead)} referenced by no token in src/ '
                         f'and no {{ref}} in the settings — remove the setting or use it')
    data = ('\n'.join(lines) + '\n').encode('utf-8')

    if verify_ref is not None:
        ref = open(verify_ref, 'rb').read()
        if data == ref:
            print(f'VERIFIED: build is byte-identical to {verify_ref} '
                  f'({len(data):,} bytes, {len(lines)} lines, {ver})')
            return 0
        ref_lines = ref.decode('utf-8').split('\n')
        import difflib
        diff = list(difflib.unified_diff(ref_lines, lines,
                                         fromfile=os.path.basename(verify_ref),
                                         tofile='build', n=1, lineterm=''))
        print('\n'.join(diff[:120]))
        if len(diff) > 120:
            print(f'... {len(diff) - 120} more diff lines')
        n_changed = sum(1 for l in diff if l[:1] in '+-' and l[:3] not in ('+++', '---'))
        print(f'\nMISMATCH: {len(data):,} built bytes vs {len(ref):,} reference bytes '
              f'({n_changed} changed lines). Nothing was written.')
        return 2

    with open(out, 'wb') as f:
        f.write(data)

    if toc_txt:
        toc_path = os.path.join(HERE, toc_txt)
        os.makedirs(os.path.dirname(toc_path), exist_ok=True)
        with open(toc_path, 'wb') as f:
            f.write(('\n'.join(lines[1:1 + TOC_HEIGHT]) + '\n').encode('utf-8'))
        print(f'docs ToC copy refreshed: {toc_txt}')

    if tree_txt:
        skip = os.path.relpath(os.path.join(HERE, tree_txt), HERE).replace(os.sep, '/')
        n_dirs, n_files = verify_tree(skip={skip})
        tree_path = os.path.join(HERE, tree_txt)
        os.makedirs(os.path.dirname(tree_path), exist_ok=True)
        with open(tree_path, 'wb') as f:
            f.write(render_tree_txt(ver).encode('utf-8'))
        print(f'docs REPO TREE ToC copy refreshed: {tree_txt} '
              f'({n_dirs} folders + {n_files} files, verified against the tree)')

    print(f'BUILT index.html — {len(data):,} bytes, {len(lines)} lines, version {ver}')
    print(f'  42 sections, ToC regenerated and verified banner-for-banner '
          f'(map L0002-L{1 + TOC_HEIGHT:04d}, body L{pos["01"][0]}-L{pos["06.5"][1]})')
    n_theme = sum(len(settings['theme'][g]) for g in THEME_GROUPS)
    n_chars = sum(len(f) for g in CHAR_GROUPS for f in settings[g].values())
    n_bal = sum(len(settings['balance'][g]) for g in BAL_GROUPS)
    n_lay = sum(len(settings['layout'][g]) for g in LAYOUT_GROUPS)
    n_enh = sum(len(f) for g in ENH_GROUPS for f in settings[g].values())
    print(f'  settings: {THEME_FILE} ({n_theme}) + {CHARACTERS_FILE} ({n_chars}) + '
          f'{BAL_FILE} ({n_bal}) + {LAYOUT_FILE} ({n_lay}) + {ENH_FILE} ({n_enh}), '
          f'{len(used)} settings in use across src/ tokens and {{refs}}')
    if verbose:
        for tag, name, _ in TOC_ROWS[1:]:
            s, e = pos[tag]
            print(f'  L{s:04d}-L{e:04d}  [SEC-{tag.ljust(4)}] {name}')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except BuildError as e:
        print(f'BUILD FAILED — {e}', file=sys.stderr)
        sys.exit(1)
