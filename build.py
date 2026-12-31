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

RPT0.2 adds the sixth settings file, settings/dm_interventions.yaml — the
Dungeon Master's narrative: the six encounters (title / story / choices
with attribute, difficulty and outcome pairs), the favor and curse
vocabularies, the tavern's next-run buffs and the selection knobs
(random / sequential / weighted_random, with a repeat cooldown). The
encounter ids are FREE TO GROW (dm_NNN, the id is the order) — a new
scenario is one YAML item, no build.py declaration; the loader is a
small strict block-YAML parser + schema validator + payload emitter
(nested lists cannot ride the flat per-value token grammar, so the
validated data embeds as generated JSON through one token per payload:
{{dm.buffs.payload}} and siblings). Every choice outcome must resolve
against the registered effect fields (gold / heal / dmg / buff / curse)
and the buffs: / curses: vocabularies — missing effect ids fail the
build, the plan's rule.

RPT0.3 adds the seventh settings file, settings/biomes.yaml — the world
table. The six depth bands (id / name / flavor / floor range / level art
/ light grading / weather / foe pool) that were hand-built in [SEC-12]
and [SEC-09.1] are data now, emitted through the one {{biomes.bands.payload}}
token and consumed by the shared biomeIndexOf() both sections call. The
block-YAML engine born in RPT0.2 (_by_tokens and siblings) is shared —
each loader points BY_FILE at its own file for error attribution, and
scalar list items (biomes' mob_pool: '- chassis') joined the grammar.
Validation holds the plan's acceptance criteria: the floor ranges tile
the depths from floor 1 with no gaps or overlaps (the last band may run
open-ended), every background key is a known level art (no silent
fallback), every weather is registered with its hex color exactly when
set, and every mob_pool ref is a declared chassis (the Mimic never
joins a pool — it arrives through the chest roll).

RPT0.4 adds the eighth settings file, settings/mobs.yaml — the foe
table. The five chassis (template name, sprite model, facing, the fly
flag, category, and the hp/dmg curves as bare coefficients the engine
re-composes at load — hp = base + floor x f + phase x p, dmg = base +
floor x f, the exact shipped formulas, no executable YAML) plus the six
bands' roster tables (per-band foe display names/models, the Major/Zone
boss pairs and the elite champions, keyed by the biomes.yaml band ids)
ride the one {{mobs.table.payload}} token [SEC-09.1] consumes.
Validation holds the plan's acceptance criteria: every sprite reference
resolves against the REAL embedded pack (src/assets/13-assets.js key
names — a model must carry idle/hurt/death frames, bosses also walk, the
Mimic's chest family must exist), facing is the west vocabulary the
pack ships, the stats are well-typed, the band ids match biomes.yaml
exactly 1:1, and every biome mob_pool names a normal chassis (the Mimic
never joins a pool — the chest roll).

RPT0.5 adds the ninth settings file, settings/sprites.yaml — the sprite
& animation catalog. The 46 animation families [SEC-12]'s hand-built
ANIMS table played (frame counts, playback rates, starting offsets —
the template hero's attack ships frames 10-22 among them), the nine
party bindings (runtime id -> pack family: hero -> player, cleric ->
bard, phantom -> pet — the legacy prefixes), and the 28 static pack
keys ride the one {{sprites.table.payload}} token [SEC-12] consumes.
Validation holds the plan's acceptance criteria: every clip's frame
keys resolve against the REAL embedded pack, walked IN ORDER from
first for exactly frames (deterministic — no globbing, no silent
substitution), the clip vocabulary is the registered set, the models
are exactly the runtime ids and every model family carries the
idle/attack draw contract, the statics catalog is CLOSED (every pack
key is either a declared clip frame or a declared static — declare-
first, like every registry in this repo), every foe family named by
mobs.yaml is declared here with its facing in agreement (the facing
vocabulary grows to west/east — [SEC-12] mirrors east-facing foe art
at draw time, and a west-facing party family, so a differently-facing
pack drops in without re-authoring a frame), and the two fixture
flickers (flame/candle) ride the same grammar with bare-numbered keys.

  * Dev-RPT0.1 (v26.12.31-DEV-RPT0.1, the asset-pipeline reconstruction of
    the Dev-RPT0 plan): the embedded pack's SOURCE moves out of the
    hand-built [SEC-13] blob into loose files + two manifests, and the blob
    becomes GENERATED. settings/graphics.yaml maps every sprite pack key to
    its source file (assets_src/sprites/<family>/<key>.png, or the owner's
    existing tools/ sources where they match byte-for-byte -- the one-time
    --extract-assets reconciled the two) with per-key meta; settings/audio.yaml
    does the same for the 16 cues (+ channel, + the die_<chassis> composition
    rule). Every build re-reads the manifests, verifies each file exists at
    the recorded size (a missing file fails the build with the key named) and
    regenerates src/assets/13-assets.js byte-exactly: same keys, same order,
    same single-line shape -- proven by the byte-identical rebuild. Pack keys
    are permanent IDs; swap art by replacing the file a manifest row points
    at, never by renaming a key. Hand-editing the blob is retired: the next
    build overwrites it, exactly like index.html.

  * Dev-RPT0.2 (v26.12.31-DEV-RPT0.2, phase two of the Dev-RPT plan): the
    no-silent-bad-art net — every manifest file's BYTES must really decode as
    the format the row declares (PNG signature + IHDR for sprites, OggS /
    RIFF-WAVE for audio). A renamed or truncated file fails the build with
    the key named, before it can reach the embedded pack; GameForge 0.9's
    Assets page checks the same magic at the picker and copies swaps into
    assets_src/ under the key's own path (the key never changes).

  * Dev-RPT0.3 (v26.12.31-DEV-RPT0.3, phase three — the series closes):
    the inventory fold-in + pack closure. --assets-txt regenerates the two
    asset inventory docs in tools/Docs/ FROM THE MANIFESTS (the retired
    make_asset_inventory.py prototype), asserting as it writes: the embedded
    pack's keys equal the manifests' keys in pack order, every base64 value
    is exactly the length its manifest file size encodes, and the audio
    doc's music + trigger tables cover exactly the manifest's cues. The
    release gate's ASSETS INVENTORY check (the fifteenth) byte-compares the
    docs pair against the fresh render; the harness's Y18 pins pack ==
    manifest == catalog on the exact release file.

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
  python build.py --assets-txt   # after building, also regenerate the two
                                 #   asset inventory docs from the manifests
                                 #   (Dev-RPT0.3 — the fold-in of the
                                 #   make_asset_inventory.py prototype):
                                 #   tools/Docs/Game Graphics Inventory.txt
                                 #   + tools/Docs/Game Audio Inventory.txt
  python build.py --out PATH     # write the build somewhere else
  python build.py --extract-assets
                                 # ONE-TIME (Dev-RPT0.1): decode the current
                                 #   [SEC-13] pack, reconcile every key against
                                 #   the tools/ sources (byte-for-byte), extract
                                 #   the rest to assets_src/, and generate
                                 #   settings/graphics.yaml + settings/audio.yaml
"""
import base64
import hashlib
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
VER_RX = re.compile(r'v\d{2}\.\d{2}\.\d{2}-(?:PT(?:-R)?|RPT|DEV-PT|DEV-RPT)\d+(?:\.\d+)?')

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
    # DEV-PT0.2: the thin-margin collapse width — below menu_bar_min_margin_px
    # the in-run bar docks flush-left as this-wide handle instead of hiding
    'hud.menu_bar_collapse_width_px': 'num',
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
    '     Every section opens with a one-line [SEC-XX] banner comment written in the syntax of its',
    '     own block: CSS blocks use slash-star comments, HTML markup uses angle-bracket comments,',
    '     JavaScript uses double-slash comments. Each range below INCLUDES its banner line and',
    '     runs to the line just above the next banner (L1 above this block is the DOCTYPE).',
    '     Decimal sub-tags tie the CSS, markup and JS parts of one feature together; line numbers',
    '     are verified line-for-line. The repo tree: tools/Docs/"Repo Tree Table Of Contents.txt".',
]
TOC_SEP    = '     ' + '═' * 93
TOC_HEADER = '     LINES        TAG         SECTION                               WHAT LIVES HERE'
TOC_BOTTOM = '     ' + '═' * 93 + ' -->'

# ── The 44 ToC rows: [SEC-00] (this map) + the 43 code sections, in build order.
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
    ('17',    'DEV TOOLS · JS', 'dev log, perf overlay, graceful data (dev update)'),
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
    ('17',   'src/core/17-dev-tools.js',          [], []),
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


# ── dm_interventions.yaml (RPT0.2, the v26.12.29-RPT0 plan): the DM's   ────
# narrative file — the plan's most story-bearing YAML. Unlike the four
# flat settings files, this one carries a NESTED structure (a list of
# interventions, each a list of choices, each an outcome pair), so the
# loader is a small strict block-YAML parser (2-space nesting, mappings
# and lists of mappings, single-quoted strings with the '' escape, bare
# numbers, true/false, and {dotted.refs} to the other settings files)
# followed by a schema validation and a payload EMITTER: the validated
# data is embedded as generated JSON through one token per payload
# ({{dm.buffs.payload}} etc. — "generate the game's configuration data",
# the plan's build step). The encounter ids are FREE TO GROW — a new
# scenario is one YAML item, no build.py declaration — but the id must
# match dm_NNN and agree with its order (the owner's rule: the number
# order is part of the id), and every choice outcome must resolve against
# the registered effect fields and the buffs:/curses: vocabularies.
DM_FILE = 'settings/dm_interventions.yaml'
DM_GROUPS = ('selection', 'buffs', 'curses', 'town_buffs', 'interventions')
DM_MODES = ('random', 'sequential', 'weighted_random')
DM_ATTRIBUTES = ('STR', 'DEX', 'CON', 'CHA')
DM_ENC_ID_RX = re.compile(r'^dm_[0-9]{3,}$')        # the id carries the order
DM_ITEM_ID_RX = re.compile(r'^[a-z][a-z0-9_]*$')    # buffs / curses / choices
BY_KEY_RX = re.compile(r'^([a-z0-9_]+):(.*)$')
# the registered buff/curse effect fields — snake_case here, camelCase in
# the emitted payload (the keys the combat engine's buffMult reads)
DM_BUFF_EFFECTS = {
    'dmg_mult': 'dmgMult', 'all_crit': 'allCrit', 'ally_mult': 'allyMult',
    'gold_mult': 'goldMult', 'heal': 'heal', 'crit_plus': 'critPlus',
    'cd_speed': 'cdSpeed', 'ally_speed': 'allySpeed', 'foe_dmg': 'foeDmg',
}
# the registered outcome effect fields (a choice's success / failure)
DM_OUTCOME_EFFECTS = ('gold', 'heal', 'dmg', 'buff', 'curse')
BY_LEAF_RX = re.compile(r"^'((?:[^']|'')*)'\s*(?:#.*)?$")   # a trailing # comment may follow
BY_NUM_RX = re.compile(r'^-?[0-9]+(?:\.[0-9]+)?$')
BY_REF_RX = re.compile(r'^\{([a-z0-9_]+(?:\.[a-z0-9_]+){2})\}$')
DM_MAX_COOLDOWN = 16          # a tale rests at most 16 tells — the deque bound

# ── the shared block-YAML engine ────────────────────────────────────────────
# _by_tokens / _by_leaf / _by_block_at / _by_mapping / _by_value parse the
# strict indented-block grammar every nested settings file speaks (2-space
# indents, no tabs, # comments, single-quoted leaves, {dotted.refs}). The
# engine was born inside the DM loader (RPT0.2) and generalized in RPT0.3
# when biomes.yaml joined — each loader points BY_FILE at its own file so
# the engine's errors name the right source. dm_interventions.yaml and
# biomes.yaml both ride it.
BY_FILE = ''                 # the file the engine is parsing (error attribution)


def _by_tokens(text):
    """(line number, indent, stripped) for every content line — blanks and
    # comments dropped; tabs refused (the file's indent is spaces)."""
    toks = []
    for n, raw in enumerate(text.split('\n'), 1):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        if '\t' in raw:
            fail(BY_FILE, f"line {n}: tabs are not this file's indent — use spaces")
        toks.append((n, len(raw) - len(raw.lstrip(' ')), raw.strip()))
    return toks


def _by_leaf(n, val, refs, used):
    """One scalar: 'single-quoted text' ('' escapes a quote), a bare number,
    true/false, or a {dotted.ref} resolved against the already-loaded
    settings files (one value, one place — cd_speed rides balance.yaml).
    A `# comment` may trail the value (whitespace-separated)."""
    m = BY_LEAF_RX.match(val)
    if m:
        rest = val[m.end():].strip()
        if rest and not rest.startswith('#'):
            fail(BY_FILE, f"line {n}: unexpected text after the closing quote — got {rest!r}")
        s = m.group(1).replace("''", "'")
        if not s:
            fail(BY_FILE, f'line {n}: empty string value')
        return ('str', s)
    val = re.sub(r'\s+#.*$', '', val).strip()      # a trailing comment (after a space)
    if val in ('true', 'false'):
        return ('bool', val)
    if BY_NUM_RX.fullmatch(val):
        return ('num', val)
    m = BY_REF_RX.match(val)
    if m:
        ref = m.group(1)
        node = refs
        for s in ref.split('.'):
            if not isinstance(node, dict) or s not in node:
                fail(BY_FILE, f'line {n}: {{{ref}}} does not resolve — misspelled, or the '
                              f'setting lives in a file this one cannot see?')
            node = node[s]
        if not isinstance(node, tuple):
            fail(BY_FILE, f'line {n}: {{{ref}}} resolves to a group, not a setting value')
        if used is not None:
            used.add(tuple(ref.split('.')))
        return node
    fail(BY_FILE, f"line {n}: {val!r} is not a block-YAML value — single-quoted text, a "
                   f"bare number, true/false, or a {{dotted.ref}}")


def _by_block_at(toks, i, refs, used):
    """Parse the nested block starting at toks[i] — a mapping (fields at
    toks[i]'s indent) or a list ('- ' items at that indent; each item is
    either "key: …" opening a mapping or a bare scalar — biomes.yaml's
    mob_pool is a list of 'quoted' chassis ids)."""
    n, indent, txt = toks[i]
    if txt.startswith('- '):
        first = txt[2:]
        m = BY_KEY_RX.match(first)
        if not m:
            # a scalar list: every item is a leaf value ('quoted' text, a
            # bare number, true/false, {dotted.ref}) at the list's indent
            items = []
            while i < len(toks) and toks[i][1] == indent and toks[i][2].startswith('- '):
                ln, _ind, item = toks[i]
                items.append(_by_leaf(ln, item[2:], refs, used))
                i += 1
            return items, i
        items = []
        while i < len(toks) and toks[i][1] == indent and toks[i][2].startswith('- '):
            n, _ind, item = toks[i]
            first = item[2:]
            m = BY_KEY_RX.match(first)
            if not m:
                fail(BY_FILE, f'line {n}: a list item opens "key: …" after the dash, got {first!r}')
            entry, i = _by_mapping(toks, i + 1, indent + 2, m.group(1), m.group(2).strip(), n, refs, used, first_key_line=n)
            items.append(entry)
        return items, i
    # a plain mapping: the first field sits on toks[i] itself
    m = BY_KEY_RX.match(txt)
    if not m:
        fail(BY_FILE, f'line {n}: expected "key: value" at indent {indent}, got {txt!r}')
    return _by_mapping(toks, i + 1, indent, m.group(1), m.group(2).strip(), n, refs, used, first_key_line=n)


def _by_mapping(toks, i, field_indent, key, rest, key_line, refs, used, first_key_line=None):
    """Read one mapping whose fields sit at field_indent. The first key/value
    arrives from the caller (a group header or a list dash); the rest are
    read from toks while the indent matches. `key:` with no value opens a
    nested block at a deeper indent. Returns (mapping, next_i)."""
    out = {}
    while True:
        if key in out:
            fail(BY_FILE, f'line {key_line}: duplicate field {key!r}')
        if rest == '':
            if i < len(toks) and toks[i][1] > field_indent:
                out[key], i = _by_block_at(toks, i, refs, used)
            else:
                fail(BY_FILE, f'line {key_line}: {key}: has no value and no nested block')
        else:
            out[key] = _by_leaf(key_line, rest, refs, used)
        if (i < len(toks) and toks[i][1] == field_indent
                and not toks[i][2].startswith('- ')):
            key_line, _ind, txt = toks[i]
            m = BY_KEY_RX.match(txt)
            if not m:
                fail(BY_FILE, f'line {key_line}: expected "key: value" at indent {field_indent}, got {txt!r}')
            key, rest = m.group(1), m.group(2).strip()
            i += 1
        else:
            return out, i


def _by_value(leaf):
    """A (kind, raw) leaf as a Python value for payload emission."""
    kind, raw = leaf
    if kind == 'str':
        return raw
    if kind == 'bool':
        return raw == 'true'
    f = float(raw)
    return int(f) if f.is_integer() else f


def _dm_check_buff_group(group, tree, where):
    """Validate one buffs:/curses:/town_buffs: group; return the emitted
    payload object (camelCase keys, id added from the group key)."""
    if not isinstance(tree, dict) or not tree:
        fail(DM_FILE, f'{group}: must list at least one definition')
    payload = {}
    for iid, fields in tree.items():
        if not DM_ITEM_ID_RX.match(iid):
            fail(DM_FILE, f'{group}.{iid}: ids are lowercase snake_case (letters, digits, underscore)')
        if not isinstance(fields, dict):
            fail(DM_FILE, f'{group}.{iid}: must be a field list, not a single value')
        out = {'id': iid}
        effects = 0
        for fname, leaf in fields.items():
            kind, _raw = leaf
            if fname in ('name', 'icon', 'desc'):
                if kind != 'str':
                    fail(DM_FILE, f'{group}.{iid}.{fname}: quote the text — single quotes, '' doubled')
                out[fname] = _by_value(leaf)
            elif fname == 'dur':
                if kind != 'num':
                    fail(DM_FILE, f'{group}.{iid}.{fname}: dur is a bare number of seconds')
                if float(leaf[1]) < 0:
                    fail(DM_FILE, f'{group}.{iid}.{fname}: a duration cannot be negative')
                out['dur'] = _by_value(leaf)
            elif fname in DM_BUFF_EFFECTS:
                if kind != 'num':
                    fail(DM_FILE, f'{group}.{iid}.{fname}: effect magnitudes are bare numbers')
                out[DM_BUFF_EFFECTS[fname]] = _by_value(leaf)
                effects += 1
            else:
                fail(DM_FILE, f'{group}.{iid}.{fname} is not a known field — the card is name/icon/desc/dur '
                              f'plus at least one registered effect ({", ".join(DM_BUFF_EFFECTS)})')
        for req in ('name', 'icon', 'desc', 'dur'):
            if req not in fields:
                fail(DM_FILE, f'{group}.{iid} is missing its {req}')
        if not effects:
            fail(DM_FILE, f'{group}.{iid} declares no effect — a buff or curse needs at least '
                          f'one of {", ".join(DM_BUFF_EFFECTS)} (the registered effect ids '
                          f'the combat engine reads)')
        payload[iid] = out
    return payload


def load_dm(refs=None, used=None):
    """Parse + validate settings/dm_interventions.yaml and emit the game's
    DM configuration. Returns the 'dm' settings subtree: the two selection
    scalars (mode, the effective repeat_cooldown) and the four validated
    payloads (buffs, curses, town_buffs, interventions) as JSON strings.
    Fails loudly — file, line, setting — on anything unknown, mistyped,
    duplicated or dangling. `used` collects every {ref} resolved (they
    feed the dead-setting check like any token)."""
    global BY_FILE
    BY_FILE = DM_FILE
    path = os.path.join(HERE, DM_FILE)
    if not os.path.isfile(path):
        fail(DM_FILE, 'missing — the dm tokens under src/ cannot resolve without it')
    toks = _by_tokens(open(path, encoding='utf-8').read())
    used = used if used is not None else set()
    if not toks:
        fail(DM_FILE, 'the file is empty')
    refs = refs if refs is not None else {}
    tree, i = {}, 0
    while i < len(toks):
        n, indent, txt = toks[i]
        if indent != 0:
            fail(DM_FILE, f'line {n}: unexpected indent — the five groups sit at column 0')
        m = BY_KEY_RX.match(txt)
        if not m or m.group(1) not in ('schema_version',) + DM_GROUPS:
            fail(DM_FILE, f'line {n}: expected one of {", ".join(DM_GROUPS)}: (or schema_version:), got {txt!r}')
        key, rest = m.group(1), m.group(2).strip()
        if not rest.startswith("'"):
            if rest.startswith('#'):
                rest = ''                                   # the whole remainder is a comment
            else:
                rest = re.sub(r'\s+#.*$', '', rest).strip()  # a trailing # comment may follow
        if key in tree:
            fail(DM_FILE, f'line {n}: group {key} appears twice')
        if key == 'schema_version':
            if rest != '1':
                fail(DM_FILE, f'line {n}: schema_version must be 1 — this loader reads exactly that shape')
            tree[key] = ('num', '1')
            i += 1
        else:
            if rest != '':
                fail(DM_FILE, f'line {n}: {key}: is a group header — its content nests below')
            tree[key], i = _by_block_at(toks, i + 1, refs, used)
    missing = [g for g in DM_GROUPS if g not in tree]
    if missing:
        fail(DM_FILE, f'no {", ".join(missing)} group(s) found — every group must be present')

    # selection — the story engine's knobs
    sel = tree['selection']
    if not isinstance(sel, dict) or 'mode' not in sel:
        fail(DM_FILE, 'selection.mode is required (random / sequential / weighted_random)')
    if set(sel) - {'mode', 'prevent_immediate_repeats', 'repeat_cooldown'}:
        fail(DM_FILE, f'selection: unknown field(s) {sorted(set(sel) - {"mode", "prevent_immediate_repeats", "repeat_cooldown"})}')
    kind, mode = sel['mode']
    if kind != 'str' or mode not in DM_MODES:
        fail(DM_FILE, f'selection.mode: {mode!r} is not one of {", ".join(DM_MODES)}')
    repeats = sel.get('prevent_immediate_repeats', ('bool', 'false'))
    if repeats[0] != 'bool':
        fail(DM_FILE, 'selection.prevent_immediate_repeats is true or false, bare')
    cooldown = sel.get('repeat_cooldown', ('num', '0'))
    if cooldown[0] != 'num' or not float(cooldown[1]).is_integer():
        fail(DM_FILE, 'selection.repeat_cooldown is a bare whole number of tells')
    cd = int(cooldown[1])
    if not 0 <= cd <= DM_MAX_COOLDOWN:
        fail(DM_FILE, f'selection.repeat_cooldown must sit 0-{DM_MAX_COOLDOWN} (got {cd})')
    if repeats[1] == 'true':
        cd = max(cd, 1)          # the switch is the 1-tell cooldown

    # the vocabularies
    buffs = _dm_check_buff_group('buffs', tree['buffs'], None)
    curses = _dm_check_buff_group('curses', tree['curses'], None)
    town = _dm_check_buff_group('town_buffs', tree['town_buffs'], None)

    # the saga — every intervention, its choices, its outcomes
    encs = tree['interventions']
    if not isinstance(encs, list) or not encs:
        fail(DM_FILE, 'interventions: must list at least one scenario')
    seen, payload = set(), []
    for enc in encs:
        where = enc.get('id', ('str', '?'))[1]
        def enc_err(msg):
            fail(DM_FILE, f'interventions.{where}: {msg}')
        if set(enc) - {'id', 'order', 'title', 'story', 'min_floor', 'weight', 'choices'}:
            enc_err(f'unknown field(s) {sorted(set(enc) - {"id", "order", "title", "story", "min_floor", "weight", "choices"})}')
        for req in ('id', 'order', 'title', 'story', 'choices'):
            if req not in enc:
                enc_err(f'missing its {req}')
        kind, eid = enc['id']
        if kind != 'str' or not DM_ENC_ID_RX.match(eid):
            enc_err(f'the id {eid!r} must read dm_NNN — the number order is part of the id')
        if eid in seen:
            enc_err('this id appears twice')
        seen.add(eid)
        kind, order = enc['order']
        if kind != 'num' or not float(order).is_integer() or int(order) < 1:
            enc_err('order is a bare positive whole number')
        if int(eid[3:]) != int(order):
            enc_err(f'the id says {int(eid[3:])} but order says {int(order)} — they must agree')
        for req in ('title', 'story'):
            if enc[req][0] != 'str' or not enc[req][1]:
                enc_err(f'{req} is quoted text')
        out = {'id': eid, 'order': int(order),
               'title': _by_value(enc['title']), 'story': _by_value(enc['story'])}
        if 'min_floor' in enc:
            if enc['min_floor'][0] != 'num' or not float(enc['min_floor'][1]).is_integer() \
                    or int(enc['min_floor'][1]) < 1:
                enc_err('min_floor is a bare whole floor number (1 = always eligible)')
            out['minFloor'] = int(enc['min_floor'][1])
        if 'weight' in enc:
            if enc['weight'][0] != 'num' or float(enc['weight'][1]) <= 0:
                enc_err('weight is a bare positive number (its rarity in weighted_random)')
            out['weight'] = _by_value(enc['weight'])
        choices = enc['choices']
        if not isinstance(choices, list) or not choices:
            enc_err('choices must list at least one option')
        cseen = set()
        out['choices'] = []
        for ch in choices:
            cid = ch.get('id', ('str', '?'))[1]
            def ch_err(msg):
                enc_err(f'choice {cid!r}: {msg}')
            if set(ch) - {'id', 'text', 'attribute', 'difficulty', 'success', 'failure'}:
                ch_err(f'unknown field(s) {sorted(set(ch) - {"id", "text", "attribute", "difficulty", "success", "failure"})}')
            for req in ('id', 'text', 'attribute', 'difficulty', 'success', 'failure'):
                if req not in ch:
                    ch_err(f'missing its {req}')
            if ch['id'][0] != 'str' or not DM_ITEM_ID_RX.match(cid):
                ch_err('the id is lowercase snake_case (letters, digits, underscore)')
            if cid in cseen:
                ch_err('this choice id appears twice in the encounter')
            cseen.add(cid)
            if ch['text'][0] != 'str' or not ch['text'][1]:
                ch_err('text is quoted text')
            attr = ch['attribute']
            if attr[0] != 'str' or attr[1] not in DM_ATTRIBUTES:
                ch_err(f'attribute {attr[1]!r} is not one of {", ".join(DM_ATTRIBUTES)}')
            diff = ch['difficulty']
            if diff[0] != 'num' or not float(diff[1]).is_integer() or not 1 <= int(diff[1]) <= 30:
                ch_err('difficulty is a bare whole DC 1-30')
            cout = {'id': cid, 'text': _by_value(ch['text']), 'attribute': attr[1],
                    'difficulty': int(diff[1])}
            for side in ('success', 'failure'):
                node = ch[side]
                if not isinstance(node, dict):
                    ch_err(f'{side} nests its fields (text and the effects) below the key')
                o = {}
                for fname, leaf in node.items():
                    fkind, fraw = leaf
                    if fname == 'text':
                        if fkind != 'str' or not fraw:
                            ch_err(f'{side}.text is quoted text')
                        o['text'] = fraw
                    elif fname in DM_OUTCOME_EFFECTS:
                        if fname in ('buff', 'curse'):
                            if fkind != 'str':
                                ch_err(f'{side}.{fname} names an id — quote it')
                            table = buffs if fname == 'buff' else curses
                            if fraw not in table:
                                ch_err(f'{side}.{fname}: {fraw!r} is not defined in '
                                       f'{"buffs" if fname == "buff" else "curses"}: — the plan\'s '
                                       f'"missing effect IDs fail validation" rule')
                            o[fname] = fraw
                        else:
                            if fkind != 'num':
                                ch_err(f'{side}.{fname} is a bare number (gold may be negative)')
                            if fname in ('heal', 'dmg') and float(fraw) <= 0:
                                ch_err(f'{side}.{fname} is a positive magnitude')
                            o[fname] = _by_value(leaf)
                    else:
                        ch_err(f'{side}.{fname} is not a registered effect field '
                               f'({", ".join(DM_OUTCOME_EFFECTS)})')
                cout[side] = o
            out['choices'].append(cout)
        payload.append(out)

    import json as _json
    def emit(obj):
        return _json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    return {'dm': {
        'selection': {'mode': ('str', mode),
                      'repeat_cooldown': ('num', str(cd))},
        'buffs': {'payload': ('payload', emit(buffs))},
        'curses': {'payload': ('payload', emit(curses))},
        'town_buffs': {'payload': ('payload', emit(town))},
        'interventions': {'payload': ('payload', emit(payload))},
    }}


# ── biomes.yaml (RPT0.3, the v26.12.29-RPT0 plan): the depth bands ──────────
BIOME_FILE = 'settings/biomes.yaml'
BIOME_ID_RX = re.compile(r'^[a-z][a-z0-9_]*$')      # a band id (new, not a save key)
# the level-art keys the renderer may draw (SPR keys in [SEC-12]) — a
# misspelled key would silently fall back to the template art, so the
# build refuses it instead (the plan's no-silent-substitution rule)
BIOME_ARTS = ('level', 'level_band1', 'level_band2', 'level_band3',
              'level_band4', 'level_band5')
BIOME_WEATHER = ('none', 'spores', 'snow', 'embers', 'motes')
# RPT0.4: the pool chassis vocabulary is no longer declared here —
# settings/mobs.yaml owns the chassis (load_mobs cross-checks every
# biome mob_pool ref against its category 'normal' bodies; the Mimic
# never joins a pool — it arrives through the wave's chest roll,
# [SEC-09.3] beginPhase).
BIOME_RGBA_RX = re.compile(r'^rgba\([0-9]{1,3},[0-9]{1,3},[0-9]{1,3},0?\.[0-9]+\)$')
BIOME_HEX_RX = re.compile(r'^#[0-9a-f]{6}$')


def load_biomes(refs=None, used=None):
    """Parse + validate settings/biomes.yaml and emit the game's world
    table — the 'biomes' settings subtree (one payload token: the six-band
    depth table [SEC-09.1]/[SEC-12] consume). RPT0.3 of the plan moves the
    bands out of JavaScript: each band names itself, tiles its floor
    range, picks its level art, grades the light (tint/torch/candle/
    vignette + weather) and fields its foe mix. Validation holds the
    plan's acceptance criteria: the ranges tile the depths from floor 1
    with no gaps or overlaps (the last band may run open-ended), every
    background key is a known level art, the weather is a registered kind
    with its hex color exactly when set, the grading strings are
    well-formed rgba/hex, and every mob_pool is a list of quoted chassis
    ids (the vocabulary itself — normal bodies only, the Mimic refused —
    is cross-checked against settings/mobs.yaml by load_mobs, which owns
    the chassis since RPT0.4). The emitted payload keeps the
    renderer's keys (art/tint/torch/candle/vign/fx/fxColor) and adds the
    id/start/end/mobPool the shared biomeIndexOf() reads."""
    global BY_FILE
    BY_FILE = BIOME_FILE
    path = os.path.join(HERE, BIOME_FILE)
    if not os.path.isfile(path):
        fail(BIOME_FILE, 'missing — the biome token under src/ cannot resolve without it')
    toks = _by_tokens(open(path, encoding='utf-8').read())
    if not toks:
        fail(BIOME_FILE, 'the file is empty')

    tree, i = {}, 0
    while i < len(toks):
        n, indent, txt = toks[i]
        if indent != 0:
            fail(BIOME_FILE, f'line {n}: unexpected indent — the two groups sit at column 0')
        m = BY_KEY_RX.match(txt)
        if not m:
            fail(BIOME_FILE, f'line {n}: expected "key: value", got {txt!r}')
        key, rest = m.group(1), m.group(2).strip()
        if rest.startswith('#'):
            rest = ''
        if rest == '':
            tree[key], i = _by_block_at(toks, i + 1, refs, used)
        else:
            tree[key] = _by_leaf(n, rest, refs, used)
            i += 1
    unknown = set(tree) - {'schema_version', 'biomes'}
    if unknown:
        fail(BIOME_FILE, f'unknown top-level key(s): {", ".join(sorted(unknown))}')
    if tree.get('schema_version') != ('num', '1'):
        fail(BIOME_FILE, 'schema_version must be 1')
    bands_in = tree.get('biomes')
    if not isinstance(bands_in, dict) or not bands_in:
        fail(BIOME_FILE, 'biomes: must open the band table (at least one band)')

    def _txt(bid, field, leaf):
        if not isinstance(leaf, tuple) or leaf[0] != 'str' or not leaf[1].strip():
            fail(BIOME_FILE, f'{bid}.{field} must be single-quoted text')
        return leaf[1]

    def _floor(bid, field, leaf):
        if not isinstance(leaf, tuple) or leaf[0] != 'num':
            fail(BIOME_FILE, f'{bid}.floors.{field} must be a bare number (a whole floor)')
        f = float(leaf[1])
        if not f.is_integer():
            fail(BIOME_FILE, f'{bid}.floors.{field} must be a whole floor, got {leaf[1]}')
        return int(f)

    bands = []
    for bid, entry in bands_in.items():
        if not BIOME_ID_RX.match(bid):
            fail(BIOME_FILE, f'{bid!r} is not a band id — lowercase snake_case')
        if not isinstance(entry, dict):
            fail(BIOME_FILE, f'{bid}: must be a block of fields')
        unknown = set(entry) - {'name', 'sub', 'floors', 'background', 'tint',
                                'torch', 'candle', 'vignette', 'weather',
                                'weather_color', 'mob_pool'}
        if unknown:
            fail(BIOME_FILE, f'{bid}: unknown field(s) {", ".join(sorted(unknown))}')
        for req in ('name', 'sub', 'floors', 'background', 'tint', 'torch',
                    'candle', 'vignette', 'weather', 'mob_pool'):
            if req not in entry:
                fail(BIOME_FILE, f'{bid}.{req} is required')
        name = _txt(bid, 'name', entry['name'])
        sub = _txt(bid, 'sub', entry['sub'])
        art = _txt(bid, 'background', entry['background'])
        if art not in BIOME_ARTS:
            fail(BIOME_FILE, f'{bid}.background {art!r} is not a known level art — '
                             f'the renderer may draw {", ".join(BIOME_ARTS)}')
        weather = _txt(bid, 'weather', entry['weather'])
        if weather not in BIOME_WEATHER:
            fail(BIOME_FILE, f'{bid}.weather {weather!r} is not registered — '
                             f'one of {", ".join(BIOME_WEATHER)}')
        if weather == 'none':
            if 'weather_color' in entry:
                fail(BIOME_FILE, f'{bid}: weather_color belongs to a weather kind — '
                                 f'drop it, or set the band a weather')
            wcolor = ''
        else:
            if 'weather_color' not in entry:
                fail(BIOME_FILE, f'{bid}.weather_color is required when weather is {weather}')
            wcolor = _txt(bid, 'weather_color', entry['weather_color'])
            if not BIOME_HEX_RX.match(wcolor):
                fail(BIOME_FILE, f'{bid}.weather_color must be a #rrggbb hex string')
        for f in ('tint', 'torch', 'candle', 'vignette'):
            v = _txt(bid, f, entry[f])
            if not BIOME_RGBA_RX.match(v):
                fail(BIOME_FILE, f'{bid}.{f} must be an rgba(r,g,b,0.a) string')
        fl = entry['floors']
        if not isinstance(fl, dict):
            fail(BIOME_FILE, f'{bid}.floors must open start (and end)')
        unknown = set(fl) - {'start', 'end'}
        if unknown:
            fail(BIOME_FILE, f'{bid}.floors takes start (and optional end), got {", ".join(sorted(unknown))}')
        if 'start' not in fl:
            fail(BIOME_FILE, f'{bid}.floors.start is required')
        start = _floor(bid, 'start', fl['start'])
        if start < 1:
            fail(BIOME_FILE, f'{bid}.floors.start must be floor 1 or deeper, got {start}')
        end = _floor(bid, 'end', fl['end']) if 'end' in fl else None
        if end is not None and end < start:
            fail(BIOME_FILE, f'{bid}.floors.end {end} precedes its start {start}')
        pool = entry['mob_pool']
        if not isinstance(pool, list) or not pool:
            fail(BIOME_FILE, f'{bid}.mob_pool must list at least one foe chassis')
        mobpool = []
        for leaf in pool:
            if not isinstance(leaf, tuple) or leaf[0] != 'str':
                fail(BIOME_FILE, f'{bid}.mob_pool items are single-quoted chassis ids')
            mobpool.append(leaf[1])
            # RPT0.4: the pool vocabulary (the declared normal chassis —
            # the Mimic refused) is cross-checked by load_mobs against
            # settings/mobs.yaml, the file that owns the chassis now
        bands.append({'id': bid, 'name': name, 'sub': sub, 'start': start, 'end': end,
                      'art': art, 'tint': entry['tint'][1], 'torch': entry['torch'][1],
                      'candle': entry['candle'][1], 'vignette': entry['vignette'][1],
                      'weather': weather, 'wcolor': wcolor, 'mobpool': mobpool})

    # the plan's acceptance criteria: every floor maps to exactly one band —
    # the ranges tile the depths from floor 1, no gaps, no overlaps, and
    # only the last band may run open-ended
    bands.sort(key=lambda b: b['start'])
    if bands[0]['start'] != 1:
        fail(BIOME_FILE, f'the first band ({bands[0]["id"]}) must start at floor 1, '
                         f'got {bands[0]["start"]}')
    for prev, nxt in zip(bands, bands[1:]):
        if prev['end'] is None:
            fail(BIOME_FILE, f'{prev["id"]} runs open-ended — only the LAST band '
                             f'may omit floors.end')
        if nxt['start'] != prev['end'] + 1:
            fail(BIOME_FILE, f'{nxt["id"]} starts at {nxt["start"]} but {prev["id"]} ends '
                             f'at {prev["end"]} — the bands must tile the depths with no gap or overlap')

    import json as _json
    payload = [{'id': b['id'], 'name': b['name'], 'sub': b['sub'],
                'start': b['start'], 'end': b['end'], 'art': b['art'],
                'tint': b['tint'], 'torch': b['torch'], 'candle': b['candle'],
                'vign': b['vignette'],
                'fx': None if b['weather'] == 'none' else b['weather'],
                'fxColor': b['wcolor'], 'mobPool': b['mobpool']} for b in bands]
    return {'biomes': {'bands': {'payload': ('payload',
            _json.dumps(payload, ensure_ascii=False, separators=(',', ':')))}}}



# ── mobs.yaml (RPT0.4, the v26.12.29-RPT0 plan): the foe table ──────────────
MOB_FILE = 'settings/mobs.yaml'
MOB_ID_RX = re.compile(r'^[a-z][a-z0-9_]*$')   # a chassis or band id
MOB_FACING = ('west', 'east')   # the art's native direction — [SEC-12] mirrors when it opposes the draw (RPT0.5)
MOB_CATEGORY = ('normal', 'mimic')             # only normal chassis join a biome pool
MOB_CHEST_ART = ('chest_idle', 'chest_hurt', 'chest_destroyed')   # the Mimic's borrowed body
MOB_CHASSIS_FIELDS = ('name', 'sprite', 'facing', 'fly', 'category',
                      'hp', 'dmg', 'spd', 'atk', 'gold', 'tier')
MOB_HP_FIELDS = ('base', 'floor', 'phase')     # hp = base + floor x f + phase x p
MOB_DMG_FIELDS = ('base', 'floor')             # dmg = base + floor x f
MOB_FOE_FIELDS = ('name', 'sprite', 'facing')   # a band's display override
MOB_BOSS_FIELDS = ('major', 'zone', 'major_art', 'zone_art')
MOB_ELITE_FIELDS = ('name', 'art', 'facing')

# RPT0.5 — settings/sprites.yaml: the sprite & animation catalog
SPR_FILE = 'settings/sprites.yaml'
SPRITE_ID_RX = re.compile(r'^[a-z][a-z0-9_]*$')   # a family or model id
SPRITE_FACING = ('west', 'east')   # west = drawn as the pack ships it; east = [SEC-12] mirrors foes (west mirrors the party)
SPRITE_CLIPS = ('idle', 'walk', 'hurt', 'death', 'attack', 'move', 'flick')
SPRITE_MODEL_IDS = ('hero', 'king', 'archer', 'cleric', 'mage', 'engineer',
                    'wolf', 'golem', 'phantom')   # the runtime ids (permanent)
SPRITE_MODEL_CLIPS = ('idle', 'attack')   # the draw contract every party family carries
SPRITE_FOE_CLIPS = ('idle', 'hurt', 'death')   # a walking body — walk is optional (falls back to idle)
SPRITE_BOSS_CLIPS = ('idle', 'walk', 'hurt', 'death')   # the boss shape also walks


def _pack_sprite_keys():
    """The embedded sprite pack's key names, read straight out of [SEC-13]
    without decoding a byte — the REAL drawable vocabulary (loadSprites
    fills SPR from exactly these keys, so a frame referenced by
    sprites.yaml or a model referenced by mobs.yaml must exist here:
    the plan's no-silent-substitution rule)."""
    path = os.path.join(HERE, 'src/assets/13-assets.js')
    if not os.path.isfile(path):
        fail(SPR_FILE, 'src/assets/13-assets.js is missing — the sprite vocabulary cannot be read')
    keys = set(re.findall(r'"([A-Za-z0-9_]+)":"data:image/',
                          open(path, encoding='utf-8').read()))
    if not keys:
        fail(SPR_FILE, 'no sprite keys found in src/assets/13-assets.js — unexpected pack shape')
    return keys


# ── Dev-RPT0.1: the asset manifests + the generated [SEC-13] ────────────────
# The pack's SOURCE lives in loose files now: settings/graphics.yaml maps
# every sprite pack key to its file (assets_src/sprites/<family>/<key>.png or
# a byte-matching tools/ source), settings/audio.yaml does the same for the
# cues (+ channel). Every build re-reads them and REGENERATES
# src/assets/13-assets.js — same keys, same order, same single-line shape —
# so the game still reads window.ASSETS untouched. Pack keys are permanent
# IDs; a missing file fails the build with the key named.
GRAPHICS_FILE = 'settings/graphics.yaml'
AUDIO_FILE = 'settings/audio.yaml'
ASSETS_FILE = 'src/assets/13-assets.js'
ASSETS_BANNER = '<!-- [SEC-13] EMBEDDED ASSETS · DATA · window.ASSETS base64 pack -->'
ASSET_FMT_RX = {'sprites': ('png',), 'audio': ('ogg', 'wav')}
AUDIO_CHANNELS = ('music', 'effects')
MANIFEST_ID_RX = re.compile(r'^[a-z0-9_]+$')          # pack keys are snake_case
MANIFEST_FIELD_RX = re.compile(
    r"^([a-z0-9_]+):\s*(?:'([^']*)'|(-?[0-9]+(?:\.[0-9]+)?))\s*(?:#.*)?$")


def _load_manifest(path, group, required):
    """Parse one asset manifest in the same strict dialect as the other
    settings files: a single group header at column 0, 2-space id lines,
    4-space field lines (single-quoted text or a bare number). Returns an
    ORDERED {id: {field: value}} — the file's key order IS the pack order."""
    global BY_FILE
    BY_FILE = path
    if not os.path.isfile(os.path.join(HERE, path)):
        fail(path, 'missing — run "python build.py --extract-assets" once '
                   '(Dev-RPT0.1) to generate the manifests, or restore the file')
    toks = _by_tokens(open(os.path.join(HERE, path), encoding='utf-8').read())
    if not toks:
        fail(path, 'the file is empty')
    n, indent, txt = toks[0]
    if indent != 0 or txt != group + ':':
        fail(path, f'line {n}: expected the one group "{group}:" at column 0, got {txt!r}')
    i, entries = 1, {}
    while i < len(toks):
        n, indent, txt = toks[i]
        if indent != 2 or not txt.endswith(':'):
            fail(path, f'line {n}: expected a two-space "key:" id line, got {txt!r}')
        mid = txt[:-1]
        if not MANIFEST_ID_RX.fullmatch(mid):
            fail(path, f'line {n}: {mid!r} is not a snake_case pack key')
        if mid in entries:
            fail(path, f'line {n}: duplicate key {mid!r}')
        i += 1
        fields = {}
        while i < len(toks) and toks[i][1] == 4:
            fn, ftxt = toks[i][0], toks[i][2]
            m = MANIFEST_FIELD_RX.match(ftxt)
            if not m:
                fail(path, f'line {fn}: expected "    field: \'value\'" (quoted) or '
                           f'"    field: 123" (bare) at four spaces, got {ftxt!r}')
            fname, sval, nval = m.group(1), m.group(2), m.group(3)
            if fname in fields:
                fail(path, f'line {fn}: duplicate field {fname!r} on key {mid!r}')
            fields[fname] = nval if nval is not None else sval
            i += 1
        missing = [f for f in required if f not in fields]
        if missing:
            fail(path, f'line {n}: key {mid!r} is missing its {", ".join(missing)}')
        entries[mid] = fields
    if not entries:
        fail(path, 'no keys under the group — the manifest cannot be empty')
    return entries


def _content_ok(fmt, path):
    """The no-silent-bad-art net (Dev-RPT0.2): the file's bytes must really
    decode as the format the manifest row declares — a renamed, truncated or
    corrupt file fails the build with the key named, before it can reach the
    embedded pack. PNG: the signature + a readable IHDR with real dimensions
    (the same check GameForge 0.9's picker runs); OGG: the OggS capture
    pattern; WAV: RIFF/WAVE."""
    try:
        with open(path, 'rb') as f:
            head = f.read(24)
    except OSError:
        return False
    if fmt == 'png':
        if len(head) < 24 or not head.startswith(b'\x89PNG\r\n\x1a\n'):
            return False
        if head[12:16] != b'IHDR':           # the first chunk must be the header
            return False
        w = int.from_bytes(head[16:20], 'big')
        h = int.from_bytes(head[20:24], 'big')
        return w > 0 and h > 0
    if fmt == 'ogg':
        return head[:4] == b'OggS'
    if fmt == 'wav':
        return head[:4] == b'RIFF' and head[8:12] == b'WAVE'
    return True


def _manifest_errors(group, entries, required_formats):
    """Per-key validation shared by the build and the extractor: formats,
    channels, sizes, the file's existence, and (Dev-RPT0.2) that the bytes
    really decode as the declared format (the key is named)."""
    problems, existing = [], {}
    for mid, fields in entries.items():
        fmt = fields.get('format')
        if fmt not in required_formats:
            problems.append(f'{mid}: format {fmt!r} is not one of '
                            f'{"/".join(required_formats)}')
        if group == 'audio' and fields.get('channel') not in AUDIO_CHANNELS:
            problems.append(f'{mid}: channel {fields.get("channel")!r} is not '
                            f'music/effects')
        rel = fields.get('file', '')
        if not rel or '..' in rel.split('/') or rel.startswith('/') or '..' in rel:
            problems.append(f'{mid}: file {rel!r} must be a repo-relative path')
            continue
        p = os.path.join(HERE, rel)
        if os.path.isfile(p):
            size = os.path.getsize(p)
            try:
                want = int(fields.get('size', '-1'))
            except ValueError:
                want = -1
            if size != want:
                problems.append(f'{mid}: the file at {rel} is {size} bytes but the '
                                f'manifest says {fields.get("size")!r} — replace the '
                                f'file or update the manifest')
            if '.' in p and p.rsplit('.', 1)[1] != fmt:
                problems.append(f'{mid}: the file at {rel} is not a .{fmt}')
            if not _content_ok(fmt, p):
                problems.append(f'{mid}: the file at {rel} does not decode as a '
                                f'readable .{fmt} (its bytes are broken or renamed) '
                                f'— no silent bad art: replace the file again or fix it')
            existing[mid] = p
        else:
            problems.append(f'{mid}: the file {rel} named by the manifest does not '
                            f'exist — restore it or point the key at a real source')
    return problems, existing


def _read_assets_blob():
    """The current window.ASSETS object, ordered, straight out of [SEC-13]."""
    path = os.path.join(HERE, ASSETS_FILE)
    if not os.path.isfile(path):
        fail(ASSETS_FILE, 'missing — the pack lives here (extraction reads it)')
    lines = open(path, encoding='utf-8').read().split('\n')
    if len(lines) < 2 or not lines[1].startswith('window.ASSETS = '):
        fail(ASSETS_FILE, 'unexpected shape — expected the banner + one window.ASSETS line')
    return json.loads(lines[1][len('window.ASSETS = '):].rstrip(';'))


def _write_assets_blob(obj):
    """Regenerate src/assets/13-assets.js byte-exactly: the banner, one
    window.ASSETS line (pack order preserved), trailing newline."""
    payload = json.dumps(obj, separators=(',', ':'))
    content = ASSETS_BANNER + '\n' + 'window.ASSETS = ' + payload + ';\n'
    path = os.path.join(HERE, ASSETS_FILE)
    if os.path.isfile(path) and open(path, encoding='utf-8').read() == content:
        return False                    # already current — no write needed
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    return True


def _b64_of(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode('ascii')


def regen_assets_file():
    """Dev-RPT0.1 build step: read both manifests, validate every key's file
    (existence + size, the key named on any failure), and regenerate
    src/assets/13-assets.js from the FILES — the blob is generated output."""
    gfx = _load_manifest(GRAPHICS_FILE, 'sprites', ('file', 'size', 'format'))
    aud = _load_manifest(AUDIO_FILE, 'audio', ('file', 'size', 'format', 'channel'))
    problems, _ = _manifest_errors('sprites', gfx, ASSET_FMT_RX['sprites'])
    problems2, _ = _manifest_errors('audio', aud, ASSET_FMT_RX['audio'])
    if problems or problems2:
        fail(GRAPHICS_FILE if problems else AUDIO_FILE,
             '; '.join((problems + problems2)[:3]) +
             (' …' if len(problems + problems2) > 3 else ''))
    obj = {'sprites': {k: 'data:image/' + m['format'] + ';base64,' + _b64_of(
                os.path.join(HERE, m['file'])) for k, m in gfx.items()},
           'audio': {k: 'data:audio/' + m['format'] + ';base64,' + _b64_of(
                os.path.join(HERE, m['file'])) for k, m in aud.items()}}
    _write_assets_blob(obj)
    return gfx, aud


def _assets_cross_checks(settings):
    """The pack's integrity rules that need the other settings files: every
    pooled mobs.yaml chassis composes its death cue as die_<chassis id> (the
    audio manifest must carry it — the Mimic is category mimic and ships no
    cue, silence on death, exactly as today), and the manifest's sprite keys
    are exactly the pack the sprite catalog closed over (the SPRITES gate
    already proves every catalog reference resolves; this proves the reverse
    — no key the game can never draw)."""
    gfx = _load_manifest(GRAPHICS_FILE, 'sprites', ('file', 'size', 'format'))
    aud = _load_manifest(AUDIO_FILE, 'audio', ('file', 'size', 'format', 'channel'))
    mobs = json.loads(settings['mobs']['table']['payload'][1])
    pooled = [cid for cid, ch in mobs['chassis'].items() if ch.get('category') == 'normal']
    missing = [f'die_{cid}' for cid in pooled if f'die_{cid}' not in aud]
    if missing:
        fail(AUDIO_FILE, 'the die_<chassis> composition rule is broken — no cue for '
                         f'the pooled chassis: {", ".join(missing)} '
                         f'(settings/audio.yaml must carry every die_<pooled id>)')
    sprites = json.loads(settings['sprites']['table']['payload'][1])
    catalog_keys = set(sprites['statics'])
    for fam, meta in sprites['families'].items():
        for clip, cmeta in meta['clips'].items():
            first = cmeta.get('first', 1)
            for k in range(first, first + cmeta['frames']):
                catalog_keys.add(f'{fam}_{k}' if clip == 'flick'
                                 else f'{fam}_{clip}_{k}')
    for mid in sprites['models'].values():
        catalog_keys.update(k for k in gfx if k.startswith(mid['family'] + '_'))
    stray = sorted(set(gfx) - catalog_keys)
    if stray:
        fail(GRAPHICS_FILE, f'manifest sprite keys the catalog can never draw: '
                            f'{", ".join(stray[:5])} — pack keys are permanent; a key '
                            f'must be a clip frame, a model family frame or a declared static')
    return gfx, aud


def _classify_sprite_keys(settings):
    """(families, statics) buckets for the extractor: each family's frame
    keys by longest prefix, then the declared statics. Every pack key must
    land in exactly one bucket (the closed catalog)."""
    sprites = json.loads(settings['sprites']['table']['payload'][1])
    gfx = _read_assets_blob()['sprites']
    fam_ids = sorted(sprites['families'], key=len, reverse=True)
    statics = set(sprites['statics'])
    buckets, unsorted = {}, []
    for key in gfx:
        hit = next((f for f in fam_ids if key.startswith(f + '_')), None)
        if hit is not None:
            buckets.setdefault(hit, []).append(key)
        elif key in statics:
            buckets.setdefault('_statics', []).append(key)
        else:
            unsorted.append(key)
    if unsorted:
        fail(SPR_FILE, 'pack keys that are neither a family frame nor a declared '
                       f'static: {", ".join(unsorted[:5])} — the catalog is closed')
    return buckets


def extract_assets(settings):
    """ONE-TIME (Dev-RPT0.1): decode the current [SEC-13] pack, reconcile
    every key against the owner's tools/ sources (byte-for-byte — the
    manifest points THERE wherever a file matches), extract the rest to
    assets_src/, and write the two manifests in pack order."""
    obj = _read_assets_blob()
    # hash-index the owner's source folders once
    index = {}
    for folder in ('tools/Art', 'tools/Character', 'tools/Fonts', 'tools/Items',
                   'tools/Levels', 'tools/Map', 'tools/Sounds', 'tools/UI'):
        root = os.path.join(HERE, folder)
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            for fn in files:
                fp = os.path.join(dirpath, fn)
                try:
                    size = os.path.getsize(fp)
                    h = hashlib.sha256(open(fp, 'rb').read()).hexdigest()
                except OSError:
                    continue
                index.setdefault((size, h), []).append(fp)
    buckets = _classify_sprite_keys(settings)
    gfx_rows, aud_rows = [], []
    stats = {'matched': 0, 'extracted': 0}
    for group, src in (('sprites', obj['sprites']), ('audio', obj['audio'])):
        for key, uri in src.items():
            head, b64 = uri.split(',', 1)
            mime = head.split(':', 1)[1].split(';', 1)[0]
            ext = mime.split('/', 1)[1]
            blob = base64.b64decode(b64)
            h = hashlib.sha256(blob).hexdigest()
            stem = key.rsplit('_', 1)[0] if group == 'audio' else key
            cands = index.get((len(blob), h), [])
            if cands:
                # a byte-identical owner source: prefer the same stem, then the
                # shortest path (stable, deterministic)
                cands.sort(key=lambda p: (0 if os.path.splitext(os.path.basename(p))[0].lower() == stem.lower() else 1, p))
                rel = os.path.relpath(cands[0], HERE).replace(os.sep, '/')
                stats['matched'] += 1
            else:
                if group == 'sprites':
                    fam = next((f for f in buckets if key in buckets[f]), None)
                    sub = 'statics' if fam == '_statics' else fam
                else:
                    sub = 'audio'
                rel = f'assets_src/sprites/{sub}/{key}.{ext}' if group == 'sprites' else f'assets_src/audio/{key}.{ext}'
                dest = os.path.join(HERE, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, 'wb') as f:
                    f.write(blob)
                stats['extracted'] += 1
            row = {'file': rel, 'size': len(blob), 'format': ext}
            if group == 'audio':
                row['channel'] = 'music' if key.startswith('music_') else 'effects'
            (gfx_rows if group == 'sprites' else aud_rows).append((key, row))
    _write_manifest_yaml(GRAPHICS_FILE, 'sprites', gfx_rows,
                         '# settings/graphics.yaml — the sprite manifest (Dev-RPT0.1)')
    _write_manifest_yaml(AUDIO_FILE, 'audio', aud_rows,
                         '# settings/audio.yaml — the audio manifest (Dev-RPT0.1)')
    # the round-trip proof rides the extraction: rebuilding from the
    # manifests must reproduce the blob byte-for-byte
    regen_assets_file()
    same = json.dumps(_read_assets_blob(), separators=(',', ':')) == \
        json.dumps(obj, separators=(',', ':'))
    print(f"extract-assets: {stats['matched']} keys matched a tools/ source, "
          f"{stats['extracted']} extracted to assets_src/ · [SEC-13] regenerated · "
          f"round-trip {'byte-identical' if same else 'DIVERGED'}")
    if not same:
        raise BuildError('extraction round-trip diverged — the manifests do not '
                        'reproduce the pack; nothing else has been touched')
    return 0


def _write_manifest_yaml(path, group, rows, header):
    """Write one manifest in the strict dialect: header comments, the group,
    2-space ids in PACK ORDER, 4-space fields (quoted text, bare numbers)."""
    lines = [header,
             '# (Dev-RPT0.1: every pack key -> its source file + meta. Keys are',
             '#  PERMANENT IDs — swap art by replacing the file a row points at,',
             '#  never by renaming a key. The build verifies each file exists at the',
             '#  recorded size and regenerates src/assets/13-assets.js from these.)']
    if group == 'audio':
        lines.append('# The die_<chassis> rule: every POOLED mobs.yaml chassis composes')
        lines.append('# its death cue as die_<chassis id> (bat/skeleton/mushroom/orc).')
        lines.append("# The Mimic is category mimic — it ships no die_ cue (silence).")
    lines.append(group + ':')
    for key, fields in rows:
        lines.append(f'  {key}:')
        for fname in ('file', 'size', 'format', 'channel'):
            if fname not in fields:
                continue
            v = fields[fname]
            if isinstance(v, int) or (isinstance(v, str) and v.isdigit()):
                lines.append(f'    {fname}: {v}')
            else:
                lines.append(f"    {fname}: '{v}'")
    with open(os.path.join(HERE, path), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def load_mobs(refs=None, used=None):
    """Parse + validate settings/mobs.yaml and emit the game's foe table —
    the 'mobs' settings subtree (one payload token: the chassis stats +
    band rosters [SEC-09.1] consumes). RPT0.4 of the plan moves the enemy
    identities out of JavaScript: the five chassis (template name, sprite
    model, facing, the fly flag, category, and the hp/dmg curves as bare
    coefficients the engine re-composes at load — no executable YAML),
    plus each depth band's roster tables keyed by the biomes.yaml band
    id: the foe display overrides, the Major/Zone boss pair and the
    elite champion. Validation holds the plan's acceptance criteria:
    every sprite reference resolves against the real embedded pack (a
    model must carry idle/hurt/death frames — bosses also walk — and
    the Mimic's chest family must exist), facing is the west vocabulary
    the pack ships, the stats are well-typed and non-negative, the band
    ids match settings/biomes.yaml exactly 1:1 (the payload is emitted
    in the world table's floor order, index-aligned), and every biome
    mob_pool names a normal chassis (the Mimic never joins a pool — it
    arrives through the wave's chest roll)."""
    global BY_FILE
    BY_FILE = MOB_FILE
    if not refs or 'biomes' not in refs or 'bands' not in refs.get('biomes', {}):
        fail(MOB_FILE, 'settings/biomes.yaml must load first — the band ids are cross-checked')
    path = os.path.join(HERE, MOB_FILE)
    if not os.path.isfile(path):
        fail(MOB_FILE, 'missing — the mobs token under src/ cannot resolve without it')
    spr = _pack_sprite_keys()
    toks = _by_tokens(open(path, encoding='utf-8').read())
    if not toks:
        fail(MOB_FILE, 'the file is empty')

    tree, i = {}, 0
    while i < len(toks):
        n, indent, txt = toks[i]
        if indent != 0:
            fail(MOB_FILE, f'line {n}: unexpected indent — the two groups sit at column 0')
        m = BY_KEY_RX.match(txt)
        if not m:
            fail(MOB_FILE, f'line {n}: expected "key: value", got {txt!r}')
        key, rest = m.group(1), m.group(2).strip()
        if rest.startswith('#'):
            rest = ''
        if rest == '':
            tree[key], i = _by_block_at(toks, i + 1, refs, used)
        else:
            tree[key] = _by_leaf(n, rest, refs, used)
            i += 1
    unknown = set(tree) - {'schema_version', 'chassis', 'bands'}
    if unknown:
        fail(MOB_FILE, f'unknown top-level key(s): {", ".join(sorted(unknown))}')
    if tree.get('schema_version') != ('num', '1'):
        fail(MOB_FILE, 'schema_version must be 1')

    def _txt(mid, field, leaf):
        if not isinstance(leaf, tuple) or leaf[0] != 'str' or not leaf[1].strip():
            fail(MOB_FILE, f'{mid}.{field} must be single-quoted text')
        return leaf[1]

    def _num(mid, field, leaf, lo=0):
        if not isinstance(leaf, tuple) or leaf[0] != 'num':
            fail(MOB_FILE, f'{mid}.{field} must be a bare number')
        v = float(leaf[1])
        if v < lo:
            fail(MOB_FILE, f'{mid}.{field} must be {lo} or more, got {leaf[1]}')
        return int(v) if v.is_integer() else v

    def _facing(mid, field, leaf):
        v = _txt(mid, field, leaf)
        if v not in MOB_FACING:
            fail(MOB_FILE, f'{mid}.{field} {v!r} is not registered — one of '
                           f'{"/".join(MOB_FACING)} (the direction the named family\'s '
                           f'art faces; [SEC-12] mirrors when it opposes the draw — the '
                           f'family itself declares and must agree: settings/sprites.yaml)')
        return v

    def _require(mid, entry, fields):
        for f in fields:
            if f not in entry:
                fail(MOB_FILE, f'{mid}.{f} is required')

    def _no_unknown(mid, entry, fields):
        extra = set(entry) - set(fields)
        if extra:
            fail(MOB_FILE, f'{mid}: unknown field(s) {", ".join(sorted(extra))}')

    def _coeffs(mid, field, blk, want):
        """A stat curve as bare coefficients — the engine re-composes the
        exact shipped formula at load ([SEC-09.1]); no executable YAML."""
        if not isinstance(blk, dict):
            fail(MOB_FILE, f'{mid}.{field} must open {"/".join(want)}')
        unknown = set(blk) - set(want)
        if unknown:
            fail(MOB_FILE, f'{mid}.{field} takes {"/".join(want)}, got {", ".join(sorted(unknown))}')
        _require(f'{mid}.{field}', blk, want)
        return {f: _num(f'{mid}.{field}', f, blk[f]) for f in want}

    def _foe_model(mid, key):
        """A walking/attacking/dying body: the idle/hurt/death frames must
        exist in the embedded pack (walk is optional — the renderer falls
        back to idle, exactly as the shipped pixel rosters always have)."""
        for fam in ('idle_1', 'hurt_1', 'death_1'):
            if key + '_' + fam not in spr:
                fail(MOB_FILE, f'{mid} names the model {key!r} — {key}_{fam} is not in the '
                               f'embedded pack (src/assets/13-assets.js): no silent substitution')

    def _boss_model(mid, key):
        """The boss shape also walks."""
        for fam in ('idle_1', 'walk_1', 'hurt_1', 'death_1'):
            if key + '_' + fam not in spr:
                fail(MOB_FILE, f'{mid} names the boss model {key!r} — {key}_{fam} is not in the '
                               f'embedded pack (src/assets/13-assets.js): no silent substitution')

    # ── the chassis: the five shared bodies the waves field ──────────────
    chassis_in = tree.get('chassis')
    if not isinstance(chassis_in, dict) or not chassis_in:
        fail(MOB_FILE, 'chassis: must open the body table (at least one chassis)')
    chassis, pool_ids = {}, []
    for cid, entry in chassis_in.items():
        if not MOB_ID_RX.match(cid):
            fail(MOB_FILE, f'{cid!r} is not a chassis id — lowercase snake_case')
        if not isinstance(entry, dict):
            fail(MOB_FILE, f'{cid}: must be a block of fields')
        _no_unknown(cid, entry, MOB_CHASSIS_FIELDS)
        _require(cid, entry, MOB_CHASSIS_FIELDS)
        name = _txt(cid, 'name', entry['name'])
        sprite = _txt(cid, 'sprite', entry['sprite'])
        facing = _facing(cid, 'facing', entry['facing'])
        if not isinstance(entry['fly'], tuple) or entry['fly'][0] != 'bool':
            fail(MOB_FILE, f'{cid}.fly must be true or false (bare)')
        fly = entry['fly'][1] == 'true'
        cat = _txt(cid, 'category', entry['category'])
        if cat not in MOB_CATEGORY:
            fail(MOB_FILE, f'{cid}.category {cat!r} is not registered — one of '
                           f'{", ".join(MOB_CATEGORY)}')
        if cat == 'mimic':
            # the Mimic wears the chest's own art ([SEC-12] drawEnemy's chest branch)
            if sprite != 'chest':
                fail(MOB_FILE, f"{cid}.sprite must be 'chest' — the Mimic is drawn through "
                               f'the chest family (chest_idle/hurt/destroyed)')
            for k in MOB_CHEST_ART:
                if k not in spr:
                    fail(MOB_FILE, f'{cid}: the chest art {k!r} is not in the embedded pack')
        else:
            _foe_model(f'{cid}.sprite', sprite)
            pool_ids.append(cid)
        chassis[cid] = {'name': name, 'sprite': sprite, 'facing': facing, 'fly': fly,
                        'category': cat,
                        'hp': _coeffs(cid, 'hp', entry['hp'], MOB_HP_FIELDS),
                        'dmg': _coeffs(cid, 'dmg', entry['dmg'], MOB_DMG_FIELDS),
                        'spd': _num(cid, 'spd', entry['spd']),
                        'atk': _num(cid, 'atk', entry['atk']),
                        'gold': _num(cid, 'gold', entry['gold']),
                        'tier': _num(cid, 'tier', entry['tier'], lo=1)}
    if not pool_ids:
        fail(MOB_FILE, "no category 'normal' chassis — every biome pool would be empty")
    if 'mimic' not in chassis or chassis['mimic']['category'] != 'mimic':
        fail(MOB_FILE, "a 'mimic' chassis of category 'mimic' is required — the wave's chest "
                       'roll names it ([SEC-09.3] beginPhase)')

    # ── the bands: the six roster tables, keyed by the biomes.yaml ids ──
    bands_in = tree.get('bands')
    if not isinstance(bands_in, dict) or not bands_in:
        fail(MOB_FILE, 'bands: must open the roster table (one entry per depth band)')
    import json as _json
    world = _json.loads(refs['biomes']['bands']['payload'][1])
    world_ids = [b['id'] for b in world]
    extra = set(bands_in) - set(world_ids)
    missing = set(world_ids) - set(bands_in)
    if extra or missing:
        det = []
        if extra:
            det.append('no such biome band: ' + ', '.join(sorted(extra)))
        if missing:
            det.append('missing roster for: ' + ', '.join(sorted(missing)))
        fail(MOB_FILE, 'the band ids must match settings/biomes.yaml exactly — '
                       + '; '.join(det))
    bands_out = []
    for wb in world:               # the world table's floor order — index-aligned
        bid = wb['id']
        entry = bands_in[bid]
        if not isinstance(entry, dict):
            fail(MOB_FILE, f'{bid}: must be a block of fields')
        _no_unknown(bid, entry, ('foes', 'boss', 'elite'))
        _require(bid, entry, ('boss', 'elite'))
        foes = {}
        if 'foes' in entry:
            if not isinstance(entry['foes'], dict) or not entry['foes']:
                fail(MOB_FILE, f'{bid}.foes must open at least one chassis override (or be omitted '
                               f'— absent means the chassis\' own name/model)')
            for k, v in entry['foes'].items():
                if k not in chassis:
                    fail(MOB_FILE, f'{bid}.foes names {k!r} — the declared chassis are '
                                   f'{", ".join(chassis)}')
                if k == 'mimic':
                    fail(MOB_FILE, f'{bid}.foes cannot override {k!r} — the Mimic wears the '
                                   f"chest's own art; it is never renamed or re-modeled per band")
                if not isinstance(v, dict):
                    fail(MOB_FILE, f'{bid}.foes.{k}: must be a block of fields')
                _no_unknown(f'{bid}.foes.{k}', v, MOB_FOE_FIELDS)
                _require(f'{bid}.foes.{k}', v, MOB_FOE_FIELDS)
                fname = _txt(f'{bid}.foes.{k}', 'name', v['name'])
                fsprite = _txt(f'{bid}.foes.{k}', 'sprite', v['sprite'])
                ffacing = _facing(f'{bid}.foes.{k}', 'facing', v['facing'])
                _foe_model(f'{bid}.foes.{k}.sprite', fsprite)
                foes[k] = {'name': fname, 'sprite': fsprite, 'facing': ffacing}
        boss_in = entry['boss']
        if not isinstance(boss_in, dict):
            fail(MOB_FILE, f'{bid}.boss must open the milestone identities')
        _no_unknown(f'{bid}.boss', boss_in, MOB_BOSS_FIELDS)
        _require(f'{bid}.boss', boss_in, MOB_BOSS_FIELDS)
        boss = {'major': _txt(f'{bid}.boss', 'major', boss_in['major']),
                'zone': _txt(f'{bid}.boss', 'zone', boss_in['zone']),
                'majorArt': _txt(f'{bid}.boss', 'major_art', boss_in['major_art']),
                'zoneArt': _txt(f'{bid}.boss', 'zone_art', boss_in['zone_art'])}
        _boss_model(f'{bid}.boss.major_art', boss['majorArt'])
        _boss_model(f'{bid}.boss.zone_art', boss['zoneArt'])
        el_in = entry['elite']
        if not isinstance(el_in, dict):
            fail(MOB_FILE, f'{bid}.elite must open the champion')
        _no_unknown(f'{bid}.elite', el_in, MOB_ELITE_FIELDS)
        _require(f'{bid}.elite', el_in, MOB_ELITE_FIELDS)
        elite = {'name': _txt(f'{bid}.elite', 'name', el_in['name']),
                 'art': _txt(f'{bid}.elite', 'art', el_in['art'])}
        elite['facing'] = _facing(f'{bid}.elite', 'facing', el_in['facing'])
        _foe_model(f'{bid}.elite.art', elite['art'])
        bands_out.append({'id': bid, 'foes': foes, 'boss': boss, 'elite': elite})

    # ── the pools cross-check: biomes.yaml ↔ this file's vocabulary ──────
    for wb in world:
        for ref in wb['mobPool']:
            if ref not in pool_ids:
                fail(MOB_FILE, f'biomes.yaml {wb["id"]}.mob_pool names {ref!r} — the pool '
                               f'chassis are declared here as {", ".join(pool_ids)} '
                               f'(the Mimic arrives through the chest roll, never a pool)')

    payload = {'chassis': chassis, 'bands': bands_out}
    return {'mobs': {'table': {'payload': ('payload',
            _json.dumps(payload, ensure_ascii=False, separators=(',', ':')))}}}



def load_sprites(refs=None, used=None):
    """Parse + validate settings/sprites.yaml and emit the game's sprite
    & animation catalog — the 'sprites' settings subtree (one payload
    token: the animation families + party bindings [SEC-12] consumes).
    RPT0.5 of the plan moves the animation table out of JavaScript: the
    frame counts, playback rates and starting offsets that lived in
    [SEC-12]'s hand-built ANIMS, the runtime-id -> pack-family party
    bindings (hero -> player, cleric -> bard, the companions), and the
    static pack keys (environment, level art, the coin/chest/projectile
    one-offs). Validation holds the plan's acceptance criteria: every
    clip's frame keys resolve against the REAL embedded pack, walked in
    order from `first` for exactly `frames` (deterministic ordering, no
    globbing, no silent substitution — the plan's "reject missing
    animation frames" rule), the clip vocabulary is the registered set,
    the models are exactly the runtime ids and every model's family
    carries the idle/attack draw contract ("required animations
    exist"), the statics catalog is CLOSED (every pack key is either a
    declared clip frame or a declared static — the plan's "reject
    invalid asset paths"), every foe family named by settings/mobs.yaml
    is declared here with its facing in agreement (mobs.yaml owns the
    roster; this file owns the animation vocabulary — the same
    ownership split RPT0.4 gave the pools), and frame dimensions are
    never assumed uniform (the pixel packs are feet-anchored — see the
    file header; the bottom-anchored draw keeps the ground line)."""
    global BY_FILE
    BY_FILE = SPR_FILE
    if not refs or 'mobs' not in refs or 'table' not in refs.get('mobs', {}):
        fail(SPR_FILE, 'settings/mobs.yaml must load first — its model references are cross-checked')
    path = os.path.join(HERE, SPR_FILE)
    if not os.path.isfile(path):
        fail(SPR_FILE, 'missing — the sprites token under src/ cannot resolve without it')
    spr = _pack_sprite_keys()
    toks = _by_tokens(open(path, encoding='utf-8').read())
    if not toks:
        fail(SPR_FILE, 'the file is empty')

    tree, i = {}, 0
    while i < len(toks):
        n, indent, txt = toks[i]
        if indent != 0:
            fail(SPR_FILE, f'line {n}: unexpected indent — the three groups sit at column 0')
        m = BY_KEY_RX.match(txt)
        if not m:
            fail(SPR_FILE, f'line {n}: expected "key: value", got {txt!r}')
        key, rest = m.group(1), m.group(2).strip()
        if rest.startswith('#'):
            rest = ''
        if rest == '':
            tree[key], i = _by_block_at(toks, i + 1, refs, used)
        else:
            tree[key] = _by_leaf(n, rest, refs, used)
            i += 1
    unknown = set(tree) - {'schema_version', 'families', 'models', 'statics'}
    if unknown:
        fail(SPR_FILE, f'unknown top-level key(s): {", ".join(sorted(unknown))}')
    if tree.get('schema_version') != ('num', '1'):
        fail(SPR_FILE, 'schema_version must be 1')

    def _whole(mid, field, leaf, lo):
        """A bare whole number with a floor (frames and first are counts)."""
        if not isinstance(leaf, tuple) or leaf[0] != 'num':
            fail(SPR_FILE, f'{mid}.{field} must be a bare number')
        v = float(leaf[1])
        if not v.is_integer():
            fail(SPR_FILE, f'{mid}.{field} must be a whole number, got {leaf[1]}')
        if v < lo:
            fail(SPR_FILE, f'{mid}.{field} must be {lo} or more, got {leaf[1]}')
        return int(v)

    def _require(mid, entry, fields):
        for f in fields:
            if f not in entry:
                fail(SPR_FILE, f'{mid}.{f} is required')

    def _no_unknown(mid, entry, fields):
        extra = set(entry) - set(fields)
        if extra:
            fail(SPR_FILE, f'{mid}: unknown field(s) {", ".join(sorted(extra))}')

    def _clip_check(fam, clip, blk):
        """One clip: {frames, fps, first?} — every frame key must exist in
        the real pack, walked in order (deterministic, no substitution)."""
        if not isinstance(blk, dict):
            fail(SPR_FILE, f'families.{fam}.{clip} must open frames / fps')
        _require(f'families.{fam}.{clip}', blk, ('frames', 'fps'))
        _no_unknown(f'families.{fam}.{clip}', blk, ('frames', 'fps', 'first'))
        frames = _whole(f'families.{fam}.{clip}', 'frames', blk['frames'], 1)
        fpsleaf = blk['fps']
        if not isinstance(fpsleaf, tuple) or fpsleaf[0] != 'num':
            fail(SPR_FILE, f'families.{fam}.{clip}.fps must be a bare number')
        fps = float(fpsleaf[1])
        if fps <= 0:
            fail(SPR_FILE, f'families.{fam}.{clip}.fps must be more than 0, got {fpsleaf[1]}')
        fps = int(fps) if fps.is_integer() else fps
        first = (_whole(f'families.{fam}.{clip}', 'first', blk['first'], 1)
                 if 'first' in blk else 1)
        keys = [(f'{fam}_{k}') if clip == 'flick' else (f'{fam}_{clip}_{k}')
                for k in range(first, first + frames)]
        return {'frames': frames, 'fps': fps, 'first': first}, keys

    # ── families: the animation catalog, one block per pack family ────
    fams_in = tree.get('families')
    if not isinstance(fams_in, dict) or not fams_in:
        fail(SPR_FILE, 'families: must open the catalog (at least one family)')
    families, claimed = {}, set()
    for fid, entry in fams_in.items():
        if not SPRITE_ID_RX.match(fid):
            fail(SPR_FILE, f'{fid!r} is not a family id — lowercase snake_case')
        if not isinstance(entry, dict):
            fail(SPR_FILE, f'{fid}: must be a block of clips')
        facing = 'west'
        if 'facing' in entry:
            leaf = entry['facing']
            if not isinstance(leaf, tuple) or leaf[0] != 'str':
                fail(SPR_FILE, f'{fid}.facing must be quoted text')
            if leaf[1] not in SPRITE_FACING:
                fail(SPR_FILE, f'{fid}.facing {leaf[1]!r} is not registered — one of '
                               f'{"/".join(SPRITE_FACING)} (the direction the art faces; '
                               f'[SEC-12] mirrors when it opposes the draw)')
            facing = leaf[1]
        clips_in = {k: v for k, v in entry.items() if k != 'facing'}
        if not clips_in:
            fail(SPR_FILE, f'{fid}: must declare at least one clip')
        unknown = set(clips_in) - set(SPRITE_CLIPS)
        if unknown:
            fail(SPR_FILE, f'{fid}: unknown clip(s) {", ".join(sorted(unknown))} — the '
                           f'registered clips are {", ".join(SPRITE_CLIPS)}')
        clips = {}
        for clip in SPRITE_CLIPS:               # the vocabulary's order — deterministic
            if clip not in clips_in:
                continue
            data, keys = _clip_check(fid, clip, clips_in[clip])
            for k in keys:
                if k not in spr:
                    last = data['first'] + data['frames'] - 1
                    fail(SPR_FILE, f'{fid}.{clip} names the frame {k!r} — it is not in the '
                                   f'embedded pack (src/assets/13-assets.js): no silent '
                                   f'substitution (the clip walks frames '
                                   f'{data["first"]}-{last})')
            claimed.update(keys)
            clips[clip] = data
        families[fid] = {'facing': facing, 'clips': clips}

    # ── models: the party bindings, exactly the runtime ids ───────────
    mods_in = tree.get('models')
    if not isinstance(mods_in, dict) or not mods_in:
        fail(SPR_FILE, 'models: must open the party bindings (one entry per runtime id)')
    extra = set(mods_in) - set(SPRITE_MODEL_IDS)
    missing = set(SPRITE_MODEL_IDS) - set(mods_in)
    if extra or missing:
        det = []
        if extra:
            det.append('unknown model id(s): ' + ', '.join(sorted(extra)))
        if missing:
            det.append('missing binding(s): ' + ', '.join(sorted(missing)))
        fail(SPR_FILE, 'the models must be exactly the runtime ids — '
                       + '; '.join(det) + f' (the set is {", ".join(SPRITE_MODEL_IDS)})')
    models = {}
    for mid, entry in mods_in.items():
        if not isinstance(entry, dict):
            fail(SPR_FILE, f'models.{mid}: must be a block of fields')
        _no_unknown(f'models.{mid}', entry, ('family',))
        _require(f'models.{mid}', entry, ('family',))
        leaf = entry['family']
        if not isinstance(leaf, tuple) or leaf[0] != 'str' or not leaf[1].strip():
            fail(SPR_FILE, f'models.{mid}.family must be single-quoted text')
        fam = leaf[1]
        if fam not in families:
            fail(SPR_FILE, f'models.{mid}.family names {fam!r} — it is not a declared '
                           f'family (families: {", ".join(sorted(families))})')
        for clip in SPRITE_MODEL_CLIPS:
            if clip not in families[fam]['clips']:
                fail(SPR_FILE, f'models.{mid}: the family {fam!r} has no {clip} clip — '
                               f'the draw contract ([SEC-12]) requires '
                               f'{" + ".join(SPRITE_MODEL_CLIPS)}')
        models[mid] = {'family': fam}

    # ── statics: the pack's non-frame keys — the catalog is CLOSED ────
    stats_in = tree.get('statics')
    if not isinstance(stats_in, dict) or not stats_in:
        fail(SPR_FILE, 'statics: must open the static key list')
    statics = set()
    for k, leaf in stats_in.items():
        if not isinstance(leaf, tuple) or leaf[0] != 'bool' or leaf[1] != 'true':
            fail(SPR_FILE, f'statics.{k} must be a bare true (the list entry marks the key)')
        statics.add(k)
    for k in statics:
        if k not in spr:
            fail(SPR_FILE, f'statics names the key {k!r} — it is not in the embedded pack '
                           f'(src/assets/13-assets.js): no silent substitution')
    undeclared = spr - claimed - statics
    overstated = statics - spr
    if undeclared or overstated:
        det = []
        if undeclared:
            det.append('pack key(s) claimed by no clip and declared static: '
                       + ', '.join(sorted(undeclared)))
        if overstated:
            det.append('declared static(s) missing from the pack: '
                       + ', '.join(sorted(overstated)))
        fail(SPR_FILE, 'the statics catalog is closed — every pack key is either a '
                       'declared clip frame or a declared static: ' + '; '.join(det))

    # ── the mobs.yaml cross-check: models name declared families ──────
    import json as _json
    mobs = _json.loads(refs['mobs']['table']['payload'][1])

    def _foe_family(where, fam, face):
        if fam not in families:
            fail(SPR_FILE, f'mobs.yaml {where} names the model {fam!r} — it is not a '
                           f'declared family here (the catalog owns the animation '
                           f'vocabulary since RPT0.5)')
        for clip in SPRITE_FOE_CLIPS:
            if clip not in families[fam]['clips']:
                fail(SPR_FILE, f'mobs.yaml {where} names {fam!r} — the family has no '
                               f'{clip} clip (a walking body requires '
                               f'{" + ".join(SPRITE_FOE_CLIPS)}; walk is optional — '
                               f'[SEC-12] falls back to idle)')
        if face != families[fam]['facing']:
            fail(SPR_FILE, f'mobs.yaml {where} declares facing {face!r} but the family '
                           f'{fam!r} declares {families[fam]["facing"]!r} here — the two '
                           f'files must agree (the family owns the art)')

    def _boss_family(where, fam):
        if fam not in families:
            fail(SPR_FILE, f'mobs.yaml {where} names the boss model {fam!r} — it is not '
                           f'a declared family here')
        for clip in SPRITE_BOSS_CLIPS:
            if clip not in families[fam]['clips']:
                fail(SPR_FILE, f'mobs.yaml {where} names {fam!r} — the boss shape '
                               f'requires {" + ".join(SPRITE_BOSS_CLIPS)}')

    for cid, ch in mobs['chassis'].items():
        if ch['category'] == 'mimic':
            # the Mimic wears the chest's STATIC states (chest_idle/hurt/
            # destroyed — [SEC-12] draws the chest branch), not a clip family
            continue
        _foe_family(f'chassis {cid}.sprite', ch['sprite'], ch['facing'])
    for band in mobs['bands']:
        for k, v in band['foes'].items():
            _foe_family(f'band {band["id"]}.foes.{k}.sprite', v['sprite'], v['facing'])
        _boss_family(f'band {band["id"]}.boss.major_art', band['boss']['majorArt'])
        _boss_family(f'band {band["id"]}.boss.zone_art', band['boss']['zoneArt'])
        _foe_family(f'band {band["id"]}.elite.art', band['elite']['art'],
                    band['elite']['facing'])

    payload = {'families': families, 'models': models,
              'statics': sorted(statics)}
    return {'sprites': {'table': {'payload': ('payload',
            _json.dumps(payload, ensure_ascii=False, separators=(',', ':')))}}}



def load_settings(used=None):
    """theme.yaml + characters.yaml + balance.yaml + layout.yaml +
    enhancements.yaml + dm_interventions.yaml + biomes.yaml + mobs.yaml +
    sprites.yaml → the combined settings tree the token resolver
    walks: {'theme': {colors/fonts}, 'characters': …, 'specials': …,
    'pets': …, 'balance': …, 'layout': …, 'boons': …, 'golden_d20': …,
    'forge': …, 'merchant': …, 'dm': …, 'biomes': …, 'mobs': …,
    'sprites': …}. theme
    leaves are
    plain strings (their group carries the kind); every other leaf is a
    (kind, raw) tuple. Also publishes the tree as the module-global
    SETTINGS that token_value() resolves against
    (patch/release_check.py's settings gates use the same entry point)."""
    global SETTINGS
    SETTINGS = {'theme': load_theme(), **load_characters(),
                'balance': load_balance(), 'layout': load_layout(),
                **load_enhancements()}
    SETTINGS.update(load_dm(SETTINGS, used))     # RPT0.2 — resolves {refs} to the loaded files
    SETTINGS.update(load_biomes(SETTINGS, used))  # RPT0.3 — the world table (same threading)
    SETTINGS.update(load_mobs(SETTINGS, used))   # RPT0.4 — the foe table (cross-reads the world table)
    SETTINGS.update(load_sprites(SETTINGS, used))  # RPT0.5 — the sprite catalog (cross-reads the foe table)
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
        fail(where or 'settings', f'{path} starts with {segs[0]!r} — the settings roots are '
                                       f'{", ".join(sorted(SETTINGS))} (theme.yaml, characters.yaml, '
                                       f'balance.yaml, layout.yaml, enhancements.yaml, '
                                       f'dm_interventions.yaml, biomes.yaml, mobs.yaml, '
                                       f'sprites.yaml)')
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
    if kind in ('bool', 'payload'):     # RPT0.2 — bare true/false and the
        if alpha or mod:                # generated DM JSON blobs substitute
            fail(where or 'settings', f'{path}: {"bools" if kind == "bool" else "payloads"} take no '
                                           f'@aa / |modifier (got {"@" + alpha if alpha else "|" + mod})')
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
    ('.github/workflows/pt3_harness.py', 'file', 'the 99-check regression suite twin'),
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
    # settings/ — the nine YAML files (R2-R4 + RPT0.1-5) + the editor shortcut
    ('settings/', 'dir', 'the eleven YAML settings files (R2-RPT0.5 + Dev-RPT0.1)'),
    ('settings/theme.yaml', 'file', 'fonts & colors — every repeated value (R2)'),
    ('settings/characters.yaml', 'file', 'the roster — names, icons, stats, costs, pets (R3)'),
    ('settings/balance.yaml', 'file', 'the shared numbers — cooldowns, curves, economy (R4)'),
    ('settings/layout.yaml', 'file', 'the stage plan — zones, slots, HUD anchors (R4)'),
    ('settings/enhancements.yaml', 'file', 'boons, golden d20 buffs, Forge perks, merchant (RPT0.1)'),
    ('settings/dm_interventions.yaml', 'file', 'the DM narrative — encounters, buffs, curses (RPT0.2)'),
    ('settings/biomes.yaml', 'file', 'the world table — bands, floors, weather, pools (RPT0.3)'),
    ('settings/mobs.yaml', 'file', 'the foe table — chassis, bosses and elites (RPT0.4)'),
    ('settings/sprites.yaml', 'file', 'the sprite catalog — families, models, statics (RPT0.5)'),
    ('settings/graphics.yaml', 'file', 'the sprite manifest — every key to its file (Dev-RPT0.1)'),
    ('settings/audio.yaml', 'file', 'the audio manifest — every cue + channel (Dev-RPT0.1)'),
    ('settings/GameForge.lnk', 'file', 'the GameForge editor shortcut (the owner\'s YAML tool)'),
    ('settings/Settings Table Of Contents.txt', 'file', 'the settings-folder ToC (the owner\'s map)'),
    # src/ — the game source, one file per [SEC] section
    ('assets_src/', 'dir', 'the asset pack source — the files the manifests point at'),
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
    ('src/assets/13-assets.js', 'file', '[SEC-13] the base64 pack — GENERATED from the manifests'),
    ('src/assets/ASSETS.md', 'file', 'what every asset key shows, by name'),
    ('src/core/', 'dir', 'utilities, audio engine, save/load, services, boot'),
    ('src/core/14-core.js', 'file', '[SEC-14] GAME, fmt, rng, combat math'),
    ('src/core/10-audio.js', 'file', '[SEC-10] WebAudio synth, SFX + music playback'),
    ('src/core/11-saveload.js', 'file', '[SEC-11] localStorage saves, export/import'),
    ('src/core/15-run-services.js', 'file', '[SEC-15] market sim, combat log, coach, achievements'),
    ('src/core/16-loop-boot.js', 'file', '[SEC-16] run start, input, main loop, boot'),
    ('src/core/17-dev-tools.js', 'file', '[SEC-17] dev log, perf overlay, graceful data'),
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
    ('patch/release_check.py', 'file', 'the release gate — 13 checks, never publishes'),
    ('patch/pt3_harness.py', 'file', 'the 99-check regression suite (current release)'),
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
    ('tools/Backups/index_v26.12.30-RPT0.1.html', 'file', 'the v26.12.30-RPT0.1 build, backed up (RPT0.2)'),
    ('tools/Backups/index_v26.12.30-RPT0.2.html', 'file', 'the v26.12.30-RPT0.2 build, backed up (RPT0.3)'),
    ('tools/Backups/index_v26.12.30-RPT0.3.html', 'file', 'the v26.12.30-RPT0.3 build, backed up (RPT0.4)'),
    ('tools/Backups/index_v26.12.30-RPT0.4.html', 'file', 'the v26.12.30-RPT0.4 build, backed up (RPT0.5)'),
    ('tools/Backups/index_v26.12.30-RPT0.5.html', 'file', 'the v26.12.30-RPT0.5 build, backed up (RPT0.6)'),
    ('tools/Backups/index_v26.12.30-RPT0.6.html', 'file', 'the v26.12.30-RPT0.6 build, backed up (RPT0.7)'),
    ('tools/Backups/index_v26.12.30-RPT0.7.html', 'file', 'the v26.12.30-RPT0.7 build, backed up (DEV-PT0.1)'),
    ('tools/Backups/index_v26.12.31-DEV-PT0.1.html', 'file', 'the v26.12.31-DEV-PT0.1 build, backed up (DEV-PT0.2)'),
    ('tools/Backups/index_v26.12.31-DEV-PT0.2.html', 'file', 'the v26.12.31-DEV-PT0.2 build, backed up (DEV-RPT0.1)'),
    ('tools/Backups/index_v26.12.31-DEV-RPT0.1.html', 'file', 'the v26.12.31-DEV-RPT0.1 build, backed up (DEV-RPT0.2)'),
    ('tools/Backups/index_v26.12.31-DEV-RPT0.2.html', 'file', 'the v26.12.31-DEV-RPT0.2 build, backed up (DEV-RPT0.3)'),
    ('tools/Backups/index_v26.12.31-DEV-RPT0.3.html', 'file', 'the v26.12.31-DEV-RPT0.3 build, backed up (DEV-PT0.3)'),
    ('tools/Backups/pt4-ship.zip', 'file', 'the PT4 ship bundle'),
    ('tools/Backups/Html Table Of Contents.txt', 'file', 'a historical ToC copy (tools/Docs is live)'),
    # tools/Docs/ — references, plans, reports — and the ToC pair
    ('tools/Docs/', 'dir', 'references, plans, reports — and the ToC pair'),
    ('tools/Docs/Html Table Of Contents.txt', 'file', 'PAIR 1/2 — the inside of index.html (43 rows)'),
    ('tools/Docs/Repo Tree Table Of Contents.txt', 'file', 'PAIR 2/2 — the repo around index.html'),
    ('tools/Docs/Project Instructions.txt', 'file', 'the project instructions (rewritten for R6)'),
    ('tools/Docs/Update_Planning.doc', 'file', 'the rolling update plan + status log'),
    ('tools/Docs/Update_Plans v26.12.29-RPT0 - v26.12.30-RPT0.7 archived.doc', 'file', 'the completed Reconstruction Part 2 plan, archived'),
    ('tools/Docs/Game Graphics Inventory.txt', 'file', 'the sprite inventory (generated by --assets-txt)'),
    ('tools/Docs/Game Audio Inventory.txt', 'file', 'the audio inventory (generated by --assets-txt)'),
    ('tools/Docs/Update_Plans v26.12.24-PT2 - v26.12.29-PT1 archived.doc', 'file', 'the archived pre-RPT0 plans (reference)'),
    ('tools/Docs/Yaml Game file structure template.doc', 'file', 'the YAML file-structure template'),
    # GameForge — the owner's desktop YAML editor (added by the owner at RPT0.3;
    # reads/writes the settings/ YAMLs directly; not part of the build pipeline)
    ('tools/Docs/GameForge/', 'dir', 'the GameForge editor source tree (not walked)'),
    ('tools/Docs/GameForge README.md', 'file', 'the GameForge editor guide (the owner\'s YAML tool)'),
    ('tools/Docs/GameForge.zip', 'file', 'the packaged GameForge editor (the owner\'s YAML tool)'),
    ('tools/Docs/New Game Library Templete Diagram.svg', 'file', 'new-game library template diagram'),
    ('tools/Docs/Tavern And Tyrants Referance Index.html', 'file', 'the T&T reference index (art reference)'),
    ('tools/Docs/math of idle games part i.pdf', 'file', 'idle-games math, part I (balance)'),
    ('tools/Docs/math of idle games part ii.pdf', 'file', 'idle-games math, part II (balance)'),
    ('tools/Docs/math of idle games part iii.pdf', 'file', 'idle-games math, part III (renown)'),
    ('tools/Docs/Reports/', 'dir', 'the phase reports and reviews'),
    ('tools/Docs/Reports/Phase4_Polish_Baseline.docx', 'file', 'the phase-4 polish baseline report'),
    ('tools/Docs/Reports/Phase6_Renown_Report.docx', 'file', 'the renown economy report'),
    ('tools/Docs/Reports/v26.12.26_Full_Review.docx', 'file', 'the full review of the PT1/PT2 builds'),
    ('tools/Docs/Reports/Reconstruction Part 2 Final Verification.docx', 'file', 'the RPT0.6 final verification report'),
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
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.1_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.1 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.2_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.2 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.3_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.3 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.4_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.4 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.5_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.5 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.6_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.6 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.30-RPT0.7_PATCH_NOTES.md', 'file', 'v26.12.30-RPT0.7 patch notes'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-PT0.1_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-PT0.1 patch notes — this update'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-PT0.2_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-PT0.2 patch notes — the Delve menu-bar fix'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-RPT0.1_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-RPT0.1 patch notes — the asset tree'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-RPT0.2_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-RPT0.2 patch notes — the Assets page'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-RPT0.3_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-RPT0.3 patch notes — the inventory fold-in'),
    ('tools/Docs/Patch Notes/v26.12.31-DEV-PT0.3_PATCH_NOTES.md', 'file', 'v26.12.31-DEV-PT0.3 patch notes — the close-out'),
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
    ('version/v26.12.30-RPT0.2/', 'dir', 'the v26.12.30-RPT0.2 archive'),
    ('version/v26.12.30-RPT0.2/index.html', 'file', 'the v26.12.30-RPT0.2 release, archived'),
    ('version/v26.12.30-RPT0.3/', 'dir', 'the v26.12.30-RPT0.3 archive'),
    ('version/v26.12.30-RPT0.3/index.html', 'file', 'the v26.12.30-RPT0.3 release, archived'),
    ('version/v26.12.30-RPT0.4/', 'dir', 'the v26.12.30-RPT0.4 archive'),
    ('version/v26.12.30-RPT0.4/index.html', 'file', 'the v26.12.30-RPT0.4 release, archived'),
    ('version/v26.12.30-RPT0.5/', 'dir', 'the v26.12.30-RPT0.5 archive'),
    ('version/v26.12.30-RPT0.5/index.html', 'file', 'the v26.12.30-RPT0.5 release, archived'),
    ('version/v26.12.30-RPT0.6/', 'dir', 'the v26.12.30-RPT0.6 archive'),
    ('version/v26.12.30-RPT0.6/index.html', 'file', 'the v26.12.30-RPT0.6 release, archived'),
    ('version/v26.12.30-RPT0.7/', 'dir', 'the v26.12.30-RPT0.7 archive'),
    ('version/v26.12.30-RPT0.7/index.html', 'file', 'the v26.12.30-RPT0.7 release, archived'),
    ('version/v26.12.31-DEV-PT0.1/', 'dir', 'the v26.12.31-DEV-PT0.1 archive'),
    ('version/v26.12.31-DEV-PT0.1/index.html', 'file', 'the v26.12.31-DEV-PT0.1 release, archived'),
    ('version/v26.12.31-DEV-PT0.2/', 'dir', 'the v26.12.31-DEV-PT0.2 archive'),
    ('version/v26.12.31-DEV-PT0.2/index.html', 'file', 'the v26.12.31-DEV-PT0.2 release, archived'),
    ('version/v26.12.31-DEV-RPT0.1/', 'dir', 'the v26.12.31-DEV-RPT0.1 archive'),
    ('version/v26.12.31-DEV-RPT0.1/index.html', 'file', 'the v26.12.31-DEV-RPT0.1 release, archived'),
    ('version/v26.12.31-DEV-RPT0.2/', 'dir', 'the v26.12.31-DEV-RPT0.2 archive'),
    ('version/v26.12.31-DEV-RPT0.2/index.html', 'file', 'the v26.12.31-DEV-RPT0.2 release, archived'),
    ('version/v26.12.31-DEV-RPT0.3/', 'dir', 'the v26.12.31-DEV-RPT0.3 archive'),
    ('version/v26.12.31-DEV-RPT0.3/index.html', 'file', 'the v26.12.31-DEV-RPT0.3 release, archived'),
    ('version/v26.12.31-DEV-PT0.3/', 'dir', 'the v26.12.31-DEV-PT0.3 archive'),
    ('version/v26.12.31-DEV-PT0.3/index.html', 'file', 'the v26.12.31-DEV-PT0.3 release, archived'),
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


# ── Dev-RPT0.3: the asset inventory docs, regenerated from the manifests ─────
ASSET_INV_GFX = 'tools/Docs/Game Graphics Inventory.txt'
ASSET_INV_AUD = 'tools/Docs/Game Audio Inventory.txt'
INV_BAR_L = '     ' + '═' * 93

# the audio doc's editorial layer — the trigger line per effects cue and the
# play note per party model. The renderer ASSERTS these cover exactly the
# shipped keys, so a cue added to the manifest without its trigger line (or a
# party model without its play note) fails the regeneration by name — the
# doc can never ship stale.
INV_TRIGGERS = [
    ('swing', "every accepted hero swing — quick and charged alike ([SEC-09.4])"),
    ('gold', "coin pickups, gold gains, venture openings ([SEC-05.5], [SEC-16])"),
    ('boss_roar', "a floor Tyrant / Major / Zone boss enters the wave ([SEC-09.3])"),
    ('chest', "a chest cracks open ([SEC-09.4] hitChest)"),
    ('upgrade', "Forge perk bought, tutorial replay ping ([SEC-05.6], [SEC-16])"),
    ('die_bat', "a bat-chassised foe dies — dynamic cue: 'die_' + chassis id"),
    ('die_skeleton', "a skeleton-chassised foe dies (dynamic cue)"),
    ('die_mushroom', "a mushroom-chassised foe dies (dynamic cue)"),
    ('die_orc', "an orc-chassised foe / elite dies (dynamic cue)"),
    ('boss_die', "a boss dies ([SEC-09.4])"),
    ('archer', "the Archer's volley fires ([SEC-07.3])"),
    ('king', "the King's rally fires ([SEC-07.3])"),
    ('mage', "the Mage's spell fires ([SEC-07.3])"),
    ('engi', "the Engineer's bomb fires ([SEC-07.3])"),
]
INV_MUSIC_PLAYS = {
    'music_menu': 'the town / menu loop (boot + Options, [SEC-16])',
    'music_ingame': 'the delve loop (startRun → run end, [SEC-16])',
}
INV_MODEL_DRAWS = {'hero': 'the clicker — idle, attack, charge poses', 'king': 'rally banner',
                   'archer': 'volley', 'cleric': 'heal + raise', 'mage': 'spellfire',
                   'engineer': 'bombs', 'wolf': 'companion', 'golem': 'companion',
                   'phantom': 'companion'}
INV_FAM_NOTES = {'flame': 'torch flicker (world FX)', 'candle': 'town candle flicker (world FX)',
                 'boss': 'the Sunless Gate zone boss · the Tyrant fallback art'}


def _inv_kb(n):
    return f"{int(round(n / 1024))} KB"


def render_asset_inventories(ver, settings=None):
    """Dev-RPT0.3: regenerate both asset inventory docs FROM THE MANIFESTS —
    the fold-in of tools/Scripts/make_asset_inventory.py (the DEV-PT0.1
    prototype, retired by this phase). Reads settings/graphics.yaml +
    settings/audio.yaml (the pack's source of truth: keys in pack order,
    source files, sizes, formats, channels), the embedded pack they generate
    (src/assets/13-assets.js — regenerated earlier in the same build run),
    and the sprite catalog + foe table payloads — and re-pins the pipeline's
    integrity on the way through: the pack's keys must equal the manifests'
    keys exactly (order included) and every base64 value must be exactly the
    length its manifest size encodes, so a stale or hand-edited blob fails
    the regeneration by name. Returns (graphics_text, audio_text); the
    --assets-txt flag writes them to the docs pair, and the release gate's
    ASSETS INVENTORY check byte-compares the same render against the
    committed docs."""
    gfx = _load_manifest(GRAPHICS_FILE, 'sprites', ('file', 'size', 'format'))
    aud = _load_manifest(AUDIO_FILE, 'audio', ('file', 'size', 'format', 'channel'))
    blob = _read_assets_blob()
    spr_pack, aud_pack = blob['sprites'], blob['audio']
    # integrity: the embedded pack IS the manifests — same keys, same order
    for group, pack, man, path in (('sprites', spr_pack, gfx, GRAPHICS_FILE),
                                   ('audio', aud_pack, aud, AUDIO_FILE)):
        if list(pack) != list(man):
            off = next((i for i, (a, b) in enumerate(zip(list(pack), list(man)))
                        if a != b), min(len(pack), len(man)))
            fail(ASSETS_FILE, f'the embedded {group} pack and {path} disagree at '
                 f'{off + 1} keys in — rebuild first (python build.py): the pack '
                 f'holds {list(pack)[off] if off < len(pack) else "(end)"} where '
                 f'the manifest says {list(man)[off] if off < len(man) else "(end)"}')
        # every embedded value is exactly its manifest file's base64 length
        for k, row in man.items():
            fmt = row['format']
            prefix = ('data:image/' if group == 'sprites' else 'data:audio/') + fmt + ';base64,'
            want = 4 * -(-int(row['size']) // 3) + len(prefix)
            if len(pack[k]) != want:
                fail(path, f'{k}: the embedded value is {len(pack[k])} base64 chars but '
                     f'the manifest\'s {row["size"]}-byte file encodes {want} — rebuild '
                     f'first (python build.py), the pack and the manifest have drifted')
    if settings is None:
        settings = load_settings()
    sprites = json.loads(settings['sprites']['table']['payload'][1])
    mobs = json.loads(settings['mobs']['table']['payload'][1])
    fams = sprites['families']
    models = sprites['models']
    statics = list(sprites['statics'])

    # who uses each family — the party bindings first, then the foe table
    model_fams = {}
    for mid, m in models.items():
        model_fams.setdefault(m['family'], []).append(mid)
    uses = {}
    for cid, ch in mobs['chassis'].items():
        uses.setdefault(ch['sprite'], []).append(f'chassis {cid}')
    for band in mobs['bands']:
        b = band['id']
        boss, elite, foes = band.get('boss') or {}, band.get('elite') or {}, band.get('foes') or {}
        for art in (boss.get('majorArt'), boss.get('zoneArt')):
            if art:
                uses.setdefault(art, []).append(
                    f"{'major' if art == boss.get('majorArt') else 'zone'} boss · {b}")
        if elite.get('art'):
            uses.setdefault(elite['art'], []).append(f'elite champion · {b}')
        for foe_cid, foe in foes.items():
            uses.setdefault(foe['sprite'], []).append(f'foe {foe_cid} · {b}')

    def who_of(fam):
        if fam in model_fams:
            return 'party model ' + ', '.join(model_fams[fam])
        if uses.get(fam):
            return '; '.join(uses[fam])
        return INV_FAM_NOTES.get(fam, '—')

    # the manifest's source split (assets_src/ vs the owner's tools/ library)
    def _split(man, path):
        n_tools = sum(1 for r in man.values() if str(r['file']).startswith('tools/'))
        n_src = sum(1 for r in man.values() if str(r['file']).startswith('assets_src/'))
        if n_tools + n_src != len(man):
            fail(path, 'manifest rows must point at assets_src/… or tools/… — '
                 'found: ' + ', '.join(sorted({r['file'] for r in man.values()
                                               if not str(r['file']).startswith(('tools/', 'assets_src/'))})))
        return n_src, n_tools
    n_src_g, n_tools_g = _split(gfx, GRAPHICS_FILE)
    n_src_a, n_tools_a = _split(aud, AUDIO_FILE)

    # ── the graphics doc ──────────────────────────────────────────────────
    L = []
    A = L.append
    A('<!' + '═' * 93)
    A(f'     CRITICAL ELEMENTS: ROGUE TYRANTS · {ver} · GAME GRAPHICS INVENTORY')
    A(INV_BAR_L)
    A('     Every graphic the game can draw, where it lives and who uses it —')
    A('     generated from the repo (settings/graphics.yaml + settings/sprites.yaml')
    A('     + settings/mobs.yaml + the pack they embed), so it never drifts from')
    A('     the real pack. The chain, since Dev-RPT0.1: every pack key\'s bytes')
    A('     live in the source file its manifest row names, the build embeds')
    A('     them as base64 inside index.html (window.ASSETS.sprites — [SEC-13]')
    A('     is generated, never hand-edit it), the catalog (settings/sprites.yaml)')
    A('     maps every family / model / static onto the pack, and the runtime')
    A('     draws through the catalog only — art is replaced by giving a pack')
    A('     key a new file (GameForge 0.9\'s Assets page does it no-code: Replace')
    A('     file… keeps the key, Add new key… grows the pack), never by')
    A('     touching code.')
    A(INV_BAR_L)
    A('')
    A('  1. THE PACK — window.ASSETS.sprites (src/assets/13-assets.js, [SEC-13])')
    A(f'     {len(spr_pack)} keys · {_inv_kb(sum(len(v) for v in spr_pack.values()))} of base64 PNG ·')
    A('     key naming: <family>_<clip>_<frame> for animation frames (bat_idle_1 …),')
    A('     bare keys for statics and world art.')
    A('')
    A('  2. THE MANIFEST — settings/graphics.yaml (the pack\'s source of truth)')
    A(f'     {len(gfx)} keys in pack order, each naming its source file + size +')
    A(f'     format: {n_src_g} rows point at assets_src/sprites/… (the extracted')
    A(f'     copies), {n_tools_g} at the owner\'s tools/ art library (the')
    A('     byte-identical originals the Dev-RPT0.1 extraction reconciled —')
    A('     level art, gold, flames, candles, chest, bars, floor). Swap art by')
    A('     replacing the file a row names and rebuilding — this doc regenerates')
    A('     from the rows, so it can never lie about the pack.')
    A('')
    A(f'  3. ANIMATION FAMILIES — settings/sprites.yaml (the catalog)')
    A(f'     {len(fams)} families · {sum(len(f["clips"]) for f in fams.values())} clips ·')
    A(f'     {sum(c["frames"] for f in fams.values() for c in f["clips"].values())} frames total.')
    A('')
    A('     FAMILY        FACING  CLIPS (frames)                       USED BY')
    A('     ' + '-' * 88)
    for fam, f in fams.items():
        clips = ' '.join(f"{c}({v['frames']})" for c, v in f['clips'].items())
        A(f'     {fam:<14} {f["facing"]:<7} {clips:<36} {who_of(fam)[:50]}')
    A('')
    A('  4. PARTY MODELS — settings/sprites.yaml models (the runtime ids)')
    A('     each model binds a runtime id to its pack family; every model carries')
    A('     the idle + attack draw contract ([SEC-12] partyFam).')
    A('')
    A('     MODEL       FAMILY      DRAWS')
    A('     ' + '-' * 52)
    for mid, m in models.items():
        fam = m['family']
        A(f'     {mid:<12} {fam:<11} {INV_MODEL_DRAWS.get(mid, "—")}')
    A('')
    A('  5. STATICS — the closed single-image catalog (key = the pack key)')
    A('')
    for i in range(0, len(statics), 4):
        A('     ' + '  '.join(s.ljust(18) for s in statics[i:i + 4]))
    A('')
    known = set(statics)
    for fam, f in fams.items():
        for clip, c in f['clips'].items():
            prefix = fam if clip == 'flick' else f'{fam}_{clip}'
            for n in range(c.get('first', 1), c.get('first', 1) + c['frames']):
                known.add(f'{prefix}_{n}')
    loose = sorted(k for k in spr_pack if k not in known)
    A('  6. PACK KEYS OUTSIDE THE CATALOG — reachable only through code')
    if loose:
        A(f'     ({len(loose)} loose keys — the catalog must close over every one;')
        A('     the build refuses them: ' + ', '.join(loose[:6]))
    else:
        A('     (none — every pack key is catalogued: families + statics cover all '
          + f'{len(spr_pack)} keys)')
    A('')
    A(INV_BAR_L)
    A(f'     Generated by build.py --assets-txt at {ver} — regenerate after any')
    A('     pack or catalog change (the release gate\'s ASSETS INVENTORY check')
    A('     refuses a stale pair).')
    A(INV_BAR_L)
    gfx_text = '\n'.join(L) + '\n'

    # ── the audio doc ─────────────────────────────────────────────────────
    music = {k for k, r in aud.items() if r['channel'] == 'music'}
    if music != set(INV_MUSIC_PLAYS):
        fail(AUDIO_FILE, 'the music-channel cues are ' + ', '.join(sorted(music)) +
             ' — the inventory\'s music section documents exactly music_menu + '
             'music_ingame; extend INV_MUSIC_PLAYS in build.py first')
    effects = [k for k, r in aud.items() if r['channel'] == 'effects']
    missing_tr = [k for k in effects if k not in dict(INV_TRIGGERS)]
    extra_tr = [k for k in dict(INV_TRIGGERS) if k not in effects]
    if missing_tr or extra_tr:
        fail(AUDIO_FILE, 'the audio inventory\'s trigger table has drifted from the '
             'manifest — cues without a trigger line: ' + ', '.join(missing_tr or ['none'])
             + '; trigger lines without a cue: ' + ', '.join(extra_tr or ['none'])
             + ' (extend INV_TRIGGERS in build.py when a cue is added)')
    L = []
    A = L.append
    A('<!' + '═' * 93)
    A(f'     CRITICAL ELEMENTS: ROGUE TYRANTS · {ver} · GAME AUDIO INVENTORY')
    A(INV_BAR_L)
    A('     Every sound and music cue, where it lives and when it plays —')
    A('     generated from the repo (settings/audio.yaml + the pack it embeds).')
    A('     The pack is embedded at build (base64 OGG in index.html as')
    A('     window.ASSETS.audio — [SEC-13] is generated); AudioSys routes the')
    A('     music-channel cues through the music channel and everything else')
    A('     through the effects channel (Options sliders: Master / Music /')
    A('     Effects).')
    A(INV_BAR_L)
    A('')
    A('  1. THE PACK — window.ASSETS.audio (src/assets/13-assets.js, [SEC-13])')
    A(f'     {len(aud_pack)} keys · {_inv_kb(sum(len(v) for v in aud_pack.values()))} of base64 OGG.')
    A('')
    A('  2. THE MANIFEST — settings/audio.yaml (the pack\'s source of truth)')
    A(f'     {len(aud)} cues in pack order, each naming its source file + size +')
    A(f'     format + channel: {n_tools_a} rows point at the owner\'s tools/Sounds')
    A(f'     library (the byte-identical originals), {n_src_a} at assets_src/audio/…')
    A('     (the extracted copies). Swap a cue by replacing the file its row')
    A('     names and rebuilding — this doc regenerates from the rows.')
    A('')
    A('  3. MUSIC — the music channel (AudioSys.music), crossfaded')
    A('')
    A('     KEY            SIZE        PLAYS')
    A('     ' + '-' * 58)
    for k in ('music_menu', 'music_ingame'):
        A(f'     {k:<15} {_inv_kb(len(aud_pack[k])):<11} {INV_MUSIC_PLAYS[k]}')
    A('')
    A('  4. EFFECTS — the effects channel (AudioSys.play), pooled + re-pitched')
    A('')
    A('     KEY            SIZE        TRIGGER')
    A('     ' + '-' * 58)
    for k, t in INV_TRIGGERS:
        A(f'     {k:<15} {_inv_kb(len(aud_pack[k])):<11} {t}')
    A('')
    A('  5. HOW A CUE PLAYS (runtime — [SEC-10] AudioSys)')
    A('     AudioSys.play(key, volume) → the effects channel, pooled and re-pitched')
    A('     per call; AudioSys.music(key) → the music channel, crossfaded. The four')
    A('     death cues are composed at runtime as \'die_\' + the chassis id — and')
    A('     the build enforces the rule: every pooled settings/mobs.yaml chassis')
    A('     must carry its die_<id> cue in settings/audio.yaml, so a new chassis')
    A('     without its cue fails the build by name (the Mimic is category mimic')
    A('     and ships no cue — silence on death, exactly as today).')
    A('')
    A(INV_BAR_L)
    A(f'     Generated by build.py --assets-txt at {ver} — regenerate after any')
    A('     pack change (the release gate\'s ASSETS INVENTORY check refuses a')
    A('     stale pair).')
    A(INV_BAR_L)
    return gfx_text, '\n'.join(L) + '\n'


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
    assets_txt = '--assets-txt' in args
    out = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, 'index.html')
    verbose = '--check' in args

    ver = load_version()
    if '--extract-assets' in args:
        used0 = set()
        return extract_assets(load_settings(used0))
    # Dev-RPT0.1: [SEC-13] is GENERATED — regenerate it from the manifests
    # BEFORE the settings gates read the pack, then cross-check the pack's
    # integrity rules that need the other settings files.
    regen_assets_file()
    used = set()
    settings = load_settings(used)
    _assets_cross_checks(settings)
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
    for g, sub in settings['dm'].items():
        for name in sub:
            leaves.add(('dm', g, name))
    for g, sub in settings['biomes'].items():
        for name in sub:
            leaves.add(('biomes', g, name))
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

    if assets_txt:
        # Dev-RPT0.3: regenerate both asset inventory docs from the manifests
        # (the fold-in of the retired make_asset_inventory.py prototype)
        inv_gfx, inv_aud = render_asset_inventories(ver, settings)
        for rel, txt in ((ASSET_INV_GFX, inv_gfx), (ASSET_INV_AUD, inv_aud)):
            inv_path = os.path.join(HERE, rel)
            os.makedirs(os.path.dirname(inv_path), exist_ok=True)
            with open(inv_path, 'wb') as f:
                f.write(txt.encode('utf-8'))
        print(f'docs ASSET INVENTORY pair refreshed: {ASSET_INV_GFX} + {ASSET_INV_AUD} '
              f'(regenerated from {GRAPHICS_FILE} + {AUDIO_FILE})')

    print(f'BUILT index.html — {len(data):,} bytes, {len(lines)} lines, version {ver}')
    print(f'  42 sections, ToC regenerated and verified banner-for-banner '
          f'(map L0002-L{1 + TOC_HEIGHT:04d}, body L{pos["01"][0]}-L{pos["06.5"][1]})')
    n_theme = sum(len(settings['theme'][g]) for g in THEME_GROUPS)
    n_chars = sum(len(f) for g in CHAR_GROUPS for f in settings[g].values())
    n_bal = sum(len(settings['balance'][g]) for g in BAL_GROUPS)
    n_lay = sum(len(settings['layout'][g]) for g in LAYOUT_GROUPS)
    n_enh = sum(len(f) for g in ENH_GROUPS for f in settings[g].values())
    n_dm = sum(len(sub) for sub in settings['dm'].values())
    import json as _json2
    n_bio = len(_json2.loads(settings['biomes']['bands']['payload'][1]))
    _mobs = _json2.loads(settings['mobs']['table']['payload'][1])
    _spr = _json2.loads(settings['sprites']['table']['payload'][1])
    n_clips = sum(len(f['clips']) for f in _spr['families'].values())
    print(f'  settings: {THEME_FILE} ({n_theme}) + {CHARACTERS_FILE} ({n_chars}) + '
          f'{BAL_FILE} ({n_bal}) + {LAYOUT_FILE} ({n_lay}) + {ENH_FILE} ({n_enh}) + '
          f'{DM_FILE} ({n_dm}) + {BIOME_FILE} ({n_bio} bands) + '
          f'{MOB_FILE} ({len(_mobs["chassis"])} chassis, {len(_mobs["bands"])} rosters) + '
          f'{SPR_FILE} ({len(_spr["families"])} families, {n_clips} clips, '
          f'{len(_spr["models"])} models, {len(_spr["statics"])} statics), '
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
