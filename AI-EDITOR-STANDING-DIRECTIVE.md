# AI-EDITOR STANDING DIRECTIVE — Rogue Tyrants

*Established by restructure R1 (v26.12.27-PT-R1) per the v26.12.27-PT-R#
plan: "edit source and settings files and rebuild, never index.html
directly." R2 (v26.12.27-PT-R2) made the settings half real:
fonts and colors now live in `settings/theme.yaml`. R3
(v26.12.27-PT-R3) added the roster: names, role labels, icons, stats,
costs and pets now live in `settings/characters.yaml`. R4
(v26.12.27-PT-R4) added the numbers and the stage plan: shared balance
values live in `settings/balance.yaml`, positions in `settings/layout.yaml`.
R5 (v26.12.27-PT-R5) closed the restructure: every balance/layout setting
is type-checked against build.py's `BAL_TYPES` / `LAYOUT_TYPES` schema, and
`AI_GUIDE.md` is the one-page task → file map. R6 (v26.12.27-PT-R6) closed
the series out: the repo audit, the rewritten Project Instructions, and the
docs ToC pair — `tools/Docs/Repo Tree Table Of Contents.txt` (the repo
around index.html) beside `tools/Docs/Html Table Of Contents.txt` (the
inside of it), refreshed by `--tree-txt` / `--toc-txt` and verified together
by the release gate's DOCS TOC PAIR check. RPT0.1 (v26.12.30-RPT0.1,
Reconstruction Part 2 of the v26.12.29-RPT0 plan) opened the second
reconstruction: the four enhancement families — the 21 eldritch boons, the
5 golden d20 buffs, the 10 Forge of Renown perks and the 10 Dungeon
Merchant upgrades — now live in `settings/enhancements.yaml`, with their
save-key ids declared in build.py's `ENH_IDS` and their formulas in code.
RPT0.2 (v26.12.30-RPT0.2) moved the Dungeon Master's narrative: the six
encounters (dm_001…, the id is the order), the favor/curse vocabulary and
the tavern's next-run buffs live in `settings/dm_interventions.yaml` —
parsed, validated and embedded as generated data by the build (a new
scenario is one YAML item), with the story engine — selection modes
random / sequential (Meta.dmProgress) / weighted_random, a repeat
cooldown and a min-floor gate — in code. RPT0.3 (v26.12.30-RPT0.3) moved
the world table: the six depth bands — id, name, flavor, explicit floor
range, level art, light grading, weather and foe pool — live in
`settings/biomes.yaml`, tiled from floor 1 and consumed through the one
shared `biomeIndexOf()`; the block-YAML parser born in RPT0.2 is the
shared engine both files ride. RPT0.4 (v26.12.30-RPT0.4) moved the foe
table: the five chassis — bat, skeleton, mushroom, orc and the chest-born
Mimic (template names, sprite models, west facing, fly flags, categories,
and the hp/dmg curves as bare coefficients the load-time engine
re-composes) — plus the six bands' roster tables (foe display overrides,
the Major/Zone boss pairs, the elite champions, keyed by the biomes.yaml
band ids) now live in `settings/mobs.yaml`, emitted as the MOBS payload;
every sprite reference validates against the real embedded pack
(13-assets.js key names), the band ids match biomes.yaml 1:1, and the pool
vocabulary cross-check rides the MOBS gate, which owns the chassis.
RPT0.5 (v26.12.30-RPT0.5) moved the sprite & animation catalog: the 48
animation families [SEC-12]'s hand-built ANIMS table played (the clip
vocabulary, frame counts, playback rates, starting offsets — the hero
attack's frames 10–22 among them), the nine party bindings (the runtime
ids over their legacy pack prefixes: hero→player, cleric→bard,
phantom→pet), and the closed statics list (the 28 non-frame pack keys) now
live in `settings/sprites.yaml`, emitted as the SPRITES payload; every
frame key is walked against the real pack in order (deterministic, no
silent substitution), the statics catalog is closed (declare-first),
every family mobs.yaml names is declared with its facing in agreement
(the vocabulary grew to west/east — [SEC-12] mirrors when the art opposes
the draw), and the catalog gate (SPRITES) is the last settings gate.
RPT0.6 (v26.12.30-RPT0.6) closed the series with the final verification:
the whole-reconstruction legacy-save check (Y13 — one pre-RPT0.1-shape
save exercising every migrated family), the deterministic cross-build
delve against the pre-reconstruction v26.12.29-PT1 archive (Y14 — the same
scripted run on both builds, every state snapshot identical), and the
final verification report in tools/Docs/Reports/. The nine settings files
are the edit surface; the build validates all of them and embeds the
data.*

## The one rule

**`index.html` is a GENERATED file. Never edit it by hand.** It is rebuilt
from the `src/` tree by `build.py` on every change — any hand edit to it is
thrown away by the next build.

## How to make a change

1. **Edit the source**, never the build:
   - game code / markup / styles → the matching `src/` file (find it by its
     `[SEC-XX]` banner — the build's `--check` output is the live map);
   - the version → `version.txt` (repo root) — the `{{VERSION}}` token
     stamps it into every surface (ToC header, file-header comment, JS
     source banner, `GAME.version`);
   - fonts or colors → **`settings/theme.yaml`** (R2). The `src/` files
     reference them by name — `{{theme.colors.gold}}`, `{{theme.colors.gold@55}}`
     (alpha), `{{theme.colors.gold_deep|rgb}}` (rgba triples),
     `{{theme.fonts.mono}}` / `{{theme.fonts.mono|url}}` (family name /
     Google-Fonts URL). The PWA manifest colors are regenerated from
     `ink` / `page_bg` — never hand-edit the base64 manifest. The build
     fails naming the file and setting on anything misspelled, wrongly
     formatted, or dead (unused), and so does the release gate's THEME check.
   - characters or pets → **`settings/characters.yaml`** (R3). Display
     names, raid-role labels, icons, per-ally stats, hire costs, special
     names/mana and the pets' sprites, stats, costs and unlock strings —
     `{{characters.king.name}}` (merchant cards + prose),
     `{{characters.king.role}}` (the raid HUD labels),
     `{{specials.king.name|upper}}` (log headlines), `{{pets.wolf.requires}}`
     (unlock text). Values may reference each other —
     `requires: '{characters.hero.name} Level 2'` — so one rename flows
     into menus, tooltips and logs. IDs are the PERMANENT SAVE KEYS:
     rename display names freely, never the ids. The release gate's
     CHARACTERS check enforces all of this.
   - balance numbers → **`settings/balance.yaml`** (R4). Cooldowns
     (`{{balance.cooldowns.base}}` — one edit moves every class ability AND
     the hero charge), the charge-attack curve, the merchant curve and CHA
     discount, hero/crit stats, the combo window, pet swap/re-summon
     cooldowns, the golden d20 first timer, the PT1.6 attribute points, offline,
     renown and the market block (tick, bouts, purses, drift, the six fighter base prices
     — `{{balance.market.base_prices}}`). Formulas stay in code; numbers go
     bare (a quoted number fails the build), array/object literals stay
     quoted strings. **R5: every setting is declared in build.py's
     `BAL_TYPES` with its type (`num` / `pct` / `array` / `object`) — a
     missing, misspelled or wrongly typed value fails the build with the
     file, line and setting name, and a NEW setting must be declared there
     first.**
   - stage positions → **`settings/layout.yaml`** (R4). The canvas space
     (`{{layout.stage.w}}`), the ZONES screen plan, the WORLD actor anchors,
     the raid slot map (`{{layout.raid_slots.x}}`, the foe stop offset,
     default slots) and the HUD CSS anchors (`{{layout.hud.banners_top}}`,
     the party tray, toasts, the menu bar's width, hide margin and
     thin-margin collapse width (DEV-PT0.2 — below the margin the in-run
     bar collapses to the flush-left handle instead of hiding), the
     phone-tier log width). Responsive tiers that deliberately differ (40 px
     bar, 132 px log, 28% toasts) stay in the stylesheets. The same R5 type
     rules apply via build.py's `LAYOUT_TYPES`.
   - Dungeon Master content → **`settings/dm_interventions.yaml`**
     (RPT0.2). The tales (`dm_NNN`, the id IS the order), their choices
     (true attributes, difficulties, success/failure pairs with flavor
     text and the registered effect fields), the favor/curse vocabulary
     and the tavern's next-run buffs. A new scenario is one list item —
     the build validates it (ids, attributes, DCs, effect references) and
     embeds the data; the roll math and depth scaling stay in code; the
     selection modes and the story counter (Meta.dmProgress) are code.
   - enhancement content → **`settings/enhancements.yaml`** (RPT0.1). The
     four families a player drafts, rolls, banks and buys: boons
     (`{{boons.tempo.name}}`), golden d20 buffs
     (`{{golden_d20.frenzy.dmg_mult}}`), Forge perks
     (`{{forge.quickdraw.cost}}`) and merchant upgrades
     (`{{merchant.blade.base}}`). Values may reference other settings
     (`{characters.cleric.role} healing…`); a single quote writes twice
     (`'Titan''s Might'`). The ids are the permanent save keys (declared in
     `ENH_IDS`); a boon tier must be `iron`/`gold`/`pris`; every
     golden-d20 buff needs at least one registered effect field
     (`dmg_mult` / `all_crit` / `ally_mult` / `gold_mult` / `heal`). The
     effect formulas stay in code, keyed by the ids.
   - the foe table → **`settings/mobs.yaml`** (RPT0.4). The enemy identities:
     the five chassis — `bat` / `skeleton` / `mushroom` / `orc` / `mimic`
     (RUNTIME ids — keep them stable): each carries its template `name`,
     `sprite` model key, `facing` (the `west` vocabulary the embedded pack
     ships), `fly` flag, `category` (`normal` joins pools, `mimic` never
     does — it arrives through the chest roll), and the `hp` / `dmg` curves
     as bare coefficients (`hp: {base, floor, phase}` re-composes to
     `base + floor×f + phase×p` at load — the exact shipped formulas, no
     executable YAML), plus `spd` / `atk` / `gold` / `tier`. Under `bands:`
     each depth band (keyed by its biomes.yaml id, matched 1:1) carries
     its roster: optional `foes` display overrides (`{name, sprite,
     facing}` per chassis — the Sunless Gate has none, keeping the original
     3D bodies), its `boss` milestone pair (`major`/`major_art`,
     `zone`/`zone_art`) and its `elite` champion (`name`/`art`/`facing`).
     Every sprite reference resolves against the real embedded pack
     (13-assets.js key names — idle/hurt/death required, bosses also walk):
     no silent substitution. The elite orc-chassis ride, boss
     HP/scale/summons and the floor gates stay in code.
   - the sprite & animation catalog → **`settings/sprites.yaml`**
     (RPT0.5). The animation families (the registered clips —
     idle/walk/hurt/death/attack/move/flick — each with `frames`, `fps`
     and the optional `first` starting frame; every frame key walked
     against the real pack in order, no silent substitution), the party
     bindings (`models:` — exactly the nine runtime ids over their pack
     families, each family carrying the idle/attack draw contract; swap
     a character's pack by pointing its model at a new family) and the
     closed statics list (every non-frame pack key declared) live here,
     emitted as the SPRITES payload [SEC-12] consumes. Per-family `facing`
     grows the vocabulary RPT0.4 promised: `west`/`east` — [SEC-12]
     mirrors when the art opposes the draw; it must agree with every
     facing mobs.yaml declares for the family. The draw calls, anchors
     and per-role attack windows stay in code.
   - art / audio files → **`settings/graphics.yaml`** + **`settings/audio.yaml`**
     (Dev-RPT0.1). The two manifests map every pack key to the FILE holding
     its bytes (`file` + `size` + `format`, audio also `channel`) —
     `assets_src/sprites/<family>/`, `assets_src/audio/`, or the owner's
     existing `tools/` sources where the one-time `--extract-assets`
     reconciliation matched them byte-for-byte. Pack keys are PERMANENT:
     swap art by replacing the file a row points at, never by renaming a
     key. The owner's no-code path is GameForge 0.9's Assets page
     (Dev-RPT0.2): Replace file… copies the new art into `assets_src/`
     under the key's own path (the `tools/` sources are repointed, never
     overwritten) and moves the manifest row with it; Add new key… lands a
     new clip frame, static or cue under the build's own name rules. The
     build verifies each file exists at the recorded size AND that its
     bytes really decode as the declared format — a broken image fails the
     build with the key named (the no-silent-bad-art net) — and
     regenerates `src/assets/13-assets.js` from the manifests — the blob
     is generated output, never hand-edited (a missing die_<pooled
     chassis> cue fails the build too). After any pack or catalog change,
     also refresh the inventory docs pair: `python build.py --assets-txt`
     (Dev-RPT0.3) — the gate's ASSETS INVENTORY check refuses a stale pair.
2. **Rebuild:** `python build.py` (Windows: `build.cmd`).
3. **Verify:** `python build.py --check` (structure) and the release gate
   `python patch/release_check.py` (version sync, changelog, ToC integrity,
   theme settings, character settings, balance + layout settings,
   enhancement settings, DM narrative settings, biome settings, mob
   settings, sprite settings, the docs ToC pair, the assets inventory
   pair (Dev-RPT0.3), the full 108-check regression suite).

## What lives where

| Path | Contents |
| --- | --- |
| `build.py`, `build.cmd` | The one-command builder (+ `--check` / `--verify REF` / `--toc-txt` / `--tree-txt` / `--assets-txt`) — owns the `BAL_TYPES` / `LAYOUT_TYPES` type schema (R5), the `ENH_IDS` / `ENH_STR_FIELDS` / `ENH_NUM_FIELDS` enhancements schema (RPT0.1), the `REPO_TREE` repo map registry (R6) and the asset inventory renderer (Dev-RPT0.3 — `--assets-txt` regenerates the docs pair from the manifests) |
| `version.txt` | The version stamp — single source of truth |
| `settings/theme.yaml` | Fonts and colors (R2) — 69 colors + 3 fonts, referenced by name from `src/` |
| `settings/characters.yaml` | Characters & pets (R3) — 83 roster settings across 16 ids, referenced by name from `src/` |
| `settings/balance.yaml` | Shared numbers (R4, grown since) — 48 settings across 16 groups: cooldowns, charge attack, shop, hero, crit, combat, pets, golden d20, attributes (PT1.6), chests, mana (PT1.7), elites (PT1.8), offline, renown, market, ventures |
| `settings/layout.yaml` | Stage plan (R4) — 22 settings across 5 groups: stage size, ZONES, WORLD anchors, raid slots, HUD anchors |
| `settings/enhancements.yaml` | Enhancements (RPT0.1) — 160 settings across 44 save-key ids in 4 groups: boons, golden d20 buffs, Forge perks, merchant upgrades |
| `settings/dm_interventions.yaml` | The DM narrative (RPT0.2) — the 6 tales + choices, the favor/curse vocabulary, the tavern buffs, the selection knobs; embedded as validated payloads |
| `settings/biomes.yaml` | The world table (RPT0.3) — the 6 depth bands: names, flavor, floor ranges (tiled from 1), level art, light grading, weather, foe pools; one payload the shared `biomeIndexOf()` reads |
| `settings/mobs.yaml` | The foe table (RPT0.4) — the 5 chassis (names, models, west facing, fly flags, categories, hp/dmg coefficients) + the 6 bands' roster tables (foe overrides, boss pairs, elite champions), keyed by the biomes.yaml band ids; one payload [SEC-09.1] consumes |
| `settings/sprites.yaml` | The sprite & animation catalog (RPT0.5) — the 48 animation families (clips → frames/fps/first, facing west/east), the 9 party bindings (runtime ids → pack families, the legacy prefixes) and the closed statics list (28 keys); one payload [SEC-12] consumes |
| `AI_GUIDE.md` | The one-page task → file map (R5) — start here |
| `src/` | 42 section files in 9 folders: `page/`, `styles/`, `assets/`, `core/`, `data/`, `combat/`, `render/`, `ui/`, `town/` |
| `settings/graphics.yaml` | The sprite manifest (Dev-RPT0.1) — every pack key to its source file + size + format; 34 keys point at the owner's `tools/` sources, the rest at `assets_src/sprites/` |
| `settings/audio.yaml` | The audio manifest (Dev-RPT0.1) — every cue to its source + channel, with the die_<pooled chassis> rule build-enforced |
| `src/assets/13-assets.js` | **GENERATED** (Dev-RPT0.1) — the embedded pack, rebuilt from the two manifests on every build; never hand-edit it |
| `src/assets/ASSETS.md` | The embedded sprite + audio pack, documented by name |
| `patch/` | The release gate + pt1/pt2/pt3 + phase4 harnesses + the patch builders (build history) — the `tests/` successor; identical twins live in `.github/workflows/` (keep them in sync when a harness changes) |
| `tests/` | The untouched test-save fixtures |
| `tools/` | Art, docs, backups, sounds, UI — non-build assets; the patch builders live in `patch/`, not here |
| `tools/Docs/` | References, plans, phase reports, patch notes — and the **ToC pair**: `Html Table Of Contents.txt` (the inside of `index.html`) + `Repo Tree Table Of Contents.txt` (the repo around it; declare-first in `REPO_TREE`) — plus the **asset inventory pair** (Dev-RPT0.3): `Game Graphics Inventory.txt` + `Game Audio Inventory.txt`, regenerated from the manifests by `--assets-txt` and gate-checked |
| `index.html` | **Generated output** — do not touch |

## Standing rules of the house

- The build manifest order is the ORIGINAL file order — never alphabetical,
  never reordered: CSS cascade order and JS load order are load-bearing.
- The TABLE OF CONTENTS (lines 2–56) and every `[SEC-XX]` line range are
  regenerated by the build — never hand-edit line numbers.
- Version bumps touch exactly three places, and the gate enforces all of
  them: `version.txt`, the T1 pin in `patch/pt3_harness.py`, and the new
  `## [version]` section in `CHANGELOG.md`. Then rebuild.
- Never weaken or skip a test. Historical suites (pt1/pt2) are pinned to
  their archived builds under `version/` and stay runnable.
- Save keys (`critical_elements_rogue_v1`, ally/pet/perk/market fighter IDs)
  are permanent — never rename them. Pending tavern buffs persist as ids and
  the market save stores runtime state only (R4, F1/F2): definitions live in
  code/settings and resolve on load — never bake values into a save.

*(R5 added `AI_GUIDE.md` — the one-page "which file to open for which
task" map. Start there; this directive remains the standing rule. R6 added
the docs ToC pair and made the release gate 9 checks; RPT0.4 added the MOBS
gate, which made it 13; RPT0.5 added the SPRITES gate, which made it 14.)*
