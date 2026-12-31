# AI_GUIDE — which file to open for which task

*One page, no lore. Established by restructure R5 (v26.12.27-PT-R5) per the
`v26.12.27-PT-R#` plan. The standing rule lives in
[AI-EDITOR-STANDING-DIRECTIVE.md](AI-EDITOR-STANDING-DIRECTIVE.md);
the build details live in `build.py`'s header. This is the map.*

## The 30-second version

1. Edit files under `src/`, `settings/`, or `version.txt` — **never `index.html`** (it is generated; the next build throws hand edits away).
2. `python build.py` (Windows: `build.cmd`).
3. `python patch/release_check.py` — the full gate (15 checks). It never publishes.

## Task → file

| You want to… | Open | Watch out for |
| --- | --- | --- |
| Change a color or font | `settings/theme.yaml` | `{{theme.colors.gold}}` · `@55` alpha · `\|rgb` triples · `\|url` font links; the PWA manifest regenerates from `ink` / `page_bg` |
| Rename or re-stat a hero, ally, special or pet | `settings/characters.yaml` | ids are the **permanent save keys** — rename display names, never ids; a NEW field must be declared in `build.py` (`CHAR_STR_FIELDS` / `CHAR_NUM_FIELDS`) first |
| Tune a number (cooldown, curve, price, rate) | `settings/balance.yaml` | numbers go **bare**; a new setting must be declared in `build.py`'s `BAL_TYPES` first |
| Add or re-word a DM scenario, choice, outcome or buff | `settings/dm_interventions.yaml` | ids read `dm_NNN` and the number IS the order; attributes are the four true ones; outcomes carry the registered effects (gold/heal/dmg/buff/curse) — a `buff:`/`curse:` id must exist in the file; a new scenario is ONE list item (no build.py declaration) |
| Add, re-name or re-tune a depth band (name, floors, art, weather, foe mix) | `settings/biomes.yaml` | the bands must **tile the floors from 1** (gap/overlap fails the build; only the last band omits `end`); `background` must be a known level-art key; `weather_color` exactly when the weather is set; `mob_pool` refs are bat/skeleton/mushroom/orc (never the Mimic — the vocabulary is cross-checked by the MOBS gate); a NEW band needs its matching roster table (boss pair + elite) in `settings/mobs.yaml`, keyed by the same band id |
| Re-stat, re-name or re-model an enemy, boss or elite; re-tune a foe curve | `settings/mobs.yaml` | chassis ids (`bat`/`skeleton`/`mushroom`/`orc`/`mimic`) are RUNTIME ids — keep them stable; the hp/dmg curves are bare coefficients (`hp: {base, floor, phase}` → `base + floor×f + phase×p` — formulas stay in code); `fly` is a flag, not an id; every `sprite` must exist in the embedded pack (idle/hurt/death, bosses also walk) **and be a declared `settings/sprites.yaml` family**; `facing` is `west`/`east` and must agree with the family's (RPT0.5); band blocks key by the **biomes.yaml band id** and must match it 1:1; the Mimic is category `mimic` and never joins a pool |
| Re-time an animation, swap a character's pack, or add art to the embedded pack | `settings/sprites.yaml` | family ids ARE the pack prefixes (`bat` draws bat_idle_1…); clips are `idle`/`walk`/`hurt`/`death`/`attack`/`move`/`flick` with `frames`/`fps`/`first` (the hero attack ships frames 10–22 → `first: 10`); every frame key is walked against the real pack in order; `models:` binds the nine runtime ids to their pack families (hero→player, cleric→bard, phantom→pet — the legacy prefixes); `statics:` is CLOSED (a new pack key must be declared); `facing` `west`/`east` mirrors at draw ([SEC-12]) |
| Re-word / re-tier a boon, re-tune a golden d20 buff, re-price a perk or merchant upgrade | `settings/enhancements.yaml` | ids are the **permanent save keys** (declared in `build.py`'s `ENH_IDS`); a boon tier must be `iron`/`gold`/`pris`; every golden-d20 buff needs ≥ 1 effect field; a single quote writes twice (`'Titan''s Might'`); the effect formulas stay in code |
| Move something on screen | `settings/layout.yaml` | stage, zones, world anchors, raid slots, HUD anchors; the same `BAL_TYPES`-style rules apply via `LAYOUT_TYPES` |
| Change game behavior | the matching `src/` file | find it by its `[SEC-XX]` banner — `python build.py --check` prints the live line map |
| Change markup | `src/page/*.html` | wrappers (`<style>`/`<script>`/`<body>`) are injected by the build — don't add them |
| Change styling | `src/styles/*.css` | file order IS the CSS cascade — never reorder |
| Change art / audio data | `settings/graphics.yaml` + `settings/audio.yaml` (+ `assets_src/`) | pack keys are PERMANENT — replace the file a row points at, never the key; the no-code path is GameForge 0.9's Assets page (Replace file… copies into `assets_src/` under the key's path and updates the row; Add new key… for a new clip frame / static / cue under the build's name rules); `src/assets/13-assets.js` is GENERATED from the manifests (never hand-edit it); every file is verified at the manifest's recorded size AND its bytes must really decode as the declared format — a broken image fails the build with the key named (Dev-RPT0.1/0.2) |
| Find where something lives in the repo | `tools/Docs/Repo Tree Table Of Contents.txt` | the file-by-file repo map — every path, what lives in it; its pair `Html Table Of Contents.txt` maps the inside of index.html |
| Bump the version | `version.txt` **and** the T1 pin in `patch/pt3_harness.py` **and** a new `CHANGELOG.md` section | then rebuild; the gate enforces all stamped surfaces match (`PTn`, `PT-Rn`, `RPTn.m` labels all accepted) |
| Add a balance / layout setting | `build.py` (`BAL_TYPES` / `LAYOUT_TYPES`) **first**, then the YAML, then a `{{balance.…}}` / `{{layout.…}}` token in `src/` | declare the type (`num` / `pct` / `array` / `object` / `text`) or the build refuses it |
| Add a theme setting | `settings/theme.yaml` + a token in `src/` | dead settings (no token) fail the build |
| Add a character field | `build.py` field sets **first**, then the YAML + token | ids are fixed; fields grow freely once declared |

## Where the code lives (`src/`, 42 sections in 9 folders)

| Folder | Sections | Holds |
| --- | --- | --- |
| `page/` | 01 · 03.4 · 05.2 · 06.5 | head & PWA, HUD markup, town markup, SVG tail |
| `styles/` | 02.1–07.2 (ten files) | all CSS, cascade-critical order |
| `assets/` | 13 | base64 sprite + audio pack |
| `core/` | 14 · 10 · 11 · 15 · 16 | utilities, audio engine, save/load, run services, game loop & boot |
| `data/` | 08.1 · 09.1 · 08.2 · 06.3 · 05.3 · 07.3 | shop, foes, boons, encounters, perks/ventures, fighters |
| `combat/` | 09.2–09.5 | run engine (ZONES/WORLD/slots), spawning, combat core, run end |
| `render/` | 12 | canvas renderer & biome bands |
| `ui/` | 04.3 · 03.5 · 04.2 · 08.3 · 07.4 · 06.4 | icons, HUD, modal core, boon draft, merchant, DM modal |
| `town/` | 05.4 · 06.2 · 07.5 · 05.5 · 05.6 | town shell, tavern, market tab, ventures, records/settings |

Feature shortcuts: cooldowns & charge attack 09.2/09.4/16 · merchant 08.1/07.4 ·
boon draft 08.2/08.3 · tavern minigames 06.1/06.2/06.4/06.5 · fighter market
07.1/07.2/07.3/07.5/15 · town & guild 05.1–05.6 · saves 11 (key
`critical_elements_rogue_v1`) · PWA manifest 01 · the sprite catalog
settings/sprites.yaml → [SEC-12] (RPT0.5).

## What refuses to build (the safeguards)

- A section file missing, or its `[SEC-XX]` banner not matching the manifest.
- Any `{{token}}` unresolved, misspelled, or pointing at a removed setting.
- A dead setting — defined but referenced by no token and no `{ref}`.
- Wrong formats: theme colors must be `#rrggbb`, fonts plain family names.
- Wrong types: characters fields per `CHAR_STR_FIELDS`/`CHAR_NUM_FIELDS`;
  **balance and layout per the R5 `BAL_TYPES`/`LAYOUT_TYPES` schema** — `num`
  bare · `pct` `'NN%'` · `array` `'[n, n, …]'` · `object` `'{ key: n, … }'`;
  **enhancements per the RPT0.1 `ENH_IDS`/`ENH_STR_FIELDS`/`ENH_NUM_FIELDS`
  schema** — the 44 save-key ids, the tier whitelist, the required fields
  per family, ≥ 1 registered effect field per golden-d20 buff.
  Missing, misspelled or wrongly typed values fail with the file, line and
  setting name.
- Version surfaces out of sync (version.txt, `GAME.version`, ToC header,
  source banner, file-header comment, the pt3 T1 pin).
- **Biomes per the RPT0.3 rules** — floor ranges that don't tile the depths
  from floor 1 (gaps, overlaps, a non-last open end), an unknown level-art
  key (no silent fallback), an unregistered weather, or a malformed rgba/hex
  grading string.
- **Mobs per the RPT0.4 rules** — a chassis or band id that isn't snake_case,
  a model missing from the embedded pack (no silent substitution), a facing
  outside `west`/`east`, a negative or non-numeric stat, a band that doesn't
  match biomes.yaml 1:1, a foes override naming the Mimic, or a biome pool
  naming anything but the category `normal` chassis.
- **Sprites per the RPT0.5 rules** — a clip outside the registered
  vocabulary (`idle`/`walk`/`hurt`/`death`/`attack`/`move`/`flick`), a frame
  key missing from the embedded pack anywhere in a clip's walked range
  (deterministic order, no silent substitution), a quoted / zero /
  fractional frame count, `fps ≤ 0`, `first < 1`, an unregistered facing, a
  models block that isn't exactly the nine runtime ids, a model family
  without the idle+attack draw contract, a statics catalog that isn't
  closed (every pack key a declared clip frame or a declared static), or a
  family mobs.yaml names that isn't declared (with its facing in agreement).

`python patch/release_check.py --selftest` proves the gate catches 38
deliberately broken builds; `build.py --verify REF` byte-compares a build.

## Docs & history

- `CHANGELOG.md` — one section per version, newest first.
- `tools/Docs/` — patch notes, phase reports, the Update Planning doc, and the
  **ToC pair**: `Html Table Of Contents.txt` (the inside of `index.html` —
  refresh with `python build.py --toc-txt "tools/Docs/Html Table Of Contents.txt"`)
  and `Repo Tree Table Of Contents.txt` (the repo around it — refresh with
  `python build.py --tree-txt "tools/Docs/Repo Tree Table Of Contents.txt"`;
  new repo files are declared in build.py's `REPO_TREE` first).
- `tools/Backups/` — the live `index.html` snapshot before each update push.
- `tools/Docs/Reports/` — the phase reports, including **Reconstruction Part 2
  Final Verification.docx** (RPT0.6 — the whole reconstruction on one page).
- `tools/Docs/GameForge/` — the owner's no-code YAML editor for `settings/`
  (edit, add/duplicate/delete entities and fields, copy/paste, new files and
  copies, Build + Play — see its README; `gf/AI_CODER.md` is the guide for AI
  coding assistants using it as the dev environment). GameForge now develops
  in its own repository — github.com/Kn-weather/GameForge — and this folder
  (+ `GameForge.zip` in `tools/Docs/`) is the shipped snapshot the game repo
  carries; keep the two in step when the editor changes.
- `tools/Docs/Game Graphics Inventory.txt` + `Game Audio Inventory.txt` —
  every sprite family / model / static / audio cue, its pack key, the
  manifest and who uses it (regenerate with `python build.py --assets-txt` —
  Dev-RPT0.3, the fold-in of the old prototype script; the release gate's
  ASSETS INVENTORY check refuses a stale pair).
- `version/` — archived known-good builds (historical suites pin here).
