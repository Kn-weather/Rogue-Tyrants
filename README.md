# Critical Elements: Rogue Tyrants

[Critical Elements: Rogue Tyrants](https://kn-weather.github.io/Rogue-Tyrants).

A **D&D roguelite clicker** — roll the d20, delve the Tyrants' depths, draft eldritch boons, and grow your Guild Tavern between runs.

Standalone sibling of *Critical Elements: Tavern & Tyrants*. Where the first game was an endless idle climb, this one is **run-based**: every delve can be your last, and everything banked at the tavern makes the next hero stronger.

> **Play**: open `index.html` — one file, zero dependencies, works offline. (Or host it anywhere static, e.g. GitHub Pages.) The file is *generated* — see [Repository structure & build](#repository-structure--build).

---

## The Delve (a run)

- **Click monsters** to attack. Every click rolls a **d20** that flavors your damage.
  - **Natural 20** → critical hit (×5 damage)
  - **Natural 1** → fumble: brief stun, combo lost
- **Tap to strike — the swing lands the moment you lift** (v26.12.29-PT1: a hold to charge no longer opens with a quick attack). **Hold** past 0.5 s and the Hero **raises his blade** — a faint ring telegraphs the charge, the ring fills as it builds, and at full charge (a 1.5 s hold) a pulsing **MAX!** halo flares — then release to swipe: the hold pays **only the charged strike**, up to **+200% damage** and a wider crit range. Holds interrupted (stun, tab change) cancel safely. The charged strike then rests on the same **90s cooldown economy** as class abilities (level & boons trim it; Battle Fervor ticks it 2×).
- **10 phases per floor.** Phase 10 is the floor's **Tyrant** — kill it to clear the floor. Every 10th floor brings a **Major Boss**; every 20th floor, the **Zone Boss** heralds a new depth.
- **The depths change face every 20 floors** — six biomes, each with its own hand-built level art, foe roster and bosses: *The Sunless Gate* (torchlit stone), *The Fungal Hollows*, *The Frozen Hollows*, *The Ember Halls*, *The Void Sanctum* and *The Abyssal Court*. Since v26.12.28-PT7 every biome fields **its own monster models** (myconids and sporebats in the Hollows, ice golems and frost skeletons in the Frozen depths, pit balors and living flame in the Ember Halls…), a rare **elite champion** with a gold-trimmed bar and a biome-colored aura, and **dedicated Major Boss and Zone Boss models** — no recolored stand-ins.
- **Potions & trophies (v26.12.28-PT8).** Bosses drop consumable flasks into the raid satchel — the floor Tyrant sometimes, each biome's **Major Boss** and **Zone Boss** always — up to three of each per delve. Two flask buttons ride the top of the combat log: tap to **drink for the whole raid** (health = half of every living member's max HP; mana = half their mana; the fallen stay fallen). Unused potions die with the delve — but the **trophies** are forever: one per Major/Zone Boss victory, exactly once, on the **Trophy Shelf in Records**.
- **Achievements (v26.12.28-PT9).** The saga's milestones unlock **exactly once, forever**, announced in the combat log and shelved in **Records** with their dates: the first Tyrant felled, the Sunless Gate cleared, any Major or Zone Boss, the **full company** fielded (five allies and a companion), the Cleric raising the fallen Hero, Floor 50 reached, and the first boss trophy claimed. A retroactive scan pays past deeds from banked evidence (trophies, best floor, delve history) — one toast, never repeated.
- After each Tyrant: take an **Eldritch Boon** (1 of 3 — boons stack), then shop the **Dungeon Merchant** — blades, allies, armor, and **companions**.
- **Raid with a party of five plus a companion** — the **Knight** (Shield Wall), **Sentinel** (Arrow Rain), **Cleric** (Mass Mend & resurrection), **Seraph** (Arcane Nova), **Grenadier** (Cluster Bomb; bombs chests). Foes fight the raid line slot by slot; reposition members with **◀ ▶** or **drag a card to a new slot**. Every auto-attacker follows one **targeting ladder**: living foes first, then **Mimics**, then reward chests once the field is clear.
- **Some "chests" bite**: a share of the wave's chest rolls is a **Mimic** — a blood-tinted chest that walks in with the wave and bites the raid line. Slay it to claim the hoard it swallowed (the same gold a chest pays).
- **Class abilities share a 90s base cooldown**, trimmed by the wielder's level, the **Battle Cadence** / **Quickened Sigils** boons and the **Battle Fervor** buff. Those are your **active** abilities — you press the button. **Passives** (like the Cleric's oath triage after a resurrection) trigger on their own when their condition is met, through the game's reusable passive framework.
- **The left menu bar is always available** — peek at the **Forge, Tavern, Market, Guild or Records mid-run** (the raid pauses behind a translucent pane; the sword slot resumes it), and in town the same slot is **Delve**. Mute and Options live there too.
- **Eldritch Boons ride in the raid info frame** — a labeled pill under your gold that **expands on hover** to the full stack.
- **The combat log narrates the delve** — every buff lands with its **effect, duration and source** and calls out when it **wears off**; every boon is logged with its **effect and stack count**; every entry is stamped with the run clock. **Tap any buff chip, boon chip or marked log line** — desktop or phone — to read exactly what it does.
- **Build your hero with D&D attributes** — **STR, DEX, CON, CHA** (10–20), a persistent build that seeds every delve. The **Dungeon Master** opens his character sheet at his first meeting (**8 points**) and again whenever points are waiting; every **even hero level** first reached pays **+1** (lifetime cap 20 — not every score can be maxed). He now stands **between phase 9 and each floor's Tyrant**, and his checks roll the **true modifier** of the attribute they name.
- **Mana is the raid's breath, and attack speed always pays** — every ally attack spends mana, and the bar refills **faster while hastened** (Quickdraw, **Action Economy**, **Battle Hymn**): a sped-up unit swings *and* recovers faster, so speed boons deliver their full cadence instead of starving out. The Seraph's bolt is an efficient 14 mana, and the hero's own regen (12/s) keeps his crit boons (**Crit Fireball** splash, **Vampiric Essence** heal) firing on realistic crit rates — while the big spends (30-mana class specials, the Cleric's full-bar resurrection oath) still bite.
- **Saves anywhere**: Options (in-run or town) offers **Copy to clipboard, Import, and Export/Open save files**. Importing first **backs up your current save** — **Restore Backup** in town Options undoes an import — and a corrupt save is never auto-saved over. Testers get a `window.RT` console API (forced d20 rolls, pinned RNG, time travel) — see the v26.12.26-PT1 patch notes.
- **Companions are bought at the Dungeon Merchant** behind their own requirements — **Dire Wolf** (Hero L2), **Stone Golem** (Grenadier L3), **Shadow Phantom** (Hero L4 + Necromancy) — then summoned and swapped at the companion slot.
- If the Hero falls, the party fights on: a living **Cleric raises the fallen at the next floor** for 100% of their mana. No Cleric standing? The raid is lost — Renown and part of your gold persist in the Guild Tavern forever.
- The **Dungeon Master** stands between phase 9 and each floor's Tyrant — pass his checks for loot, buffs and heals. A **golden d20** sometimes drifts by. Click it. Trust me.

## The Guild Tavern (the meta)

Between runs, the town at the mouth of the depths:

| Place | What it does |
| --- | --- |
| **Forge of Renown** | Spend Renown on permanent perks (crit range, HP, ally command…) |
| **The Lucky d20 Tavern** | Slots, Three-Card Dragon & d20 duels — gamble gold, win delve buffs (including **Battle Fervor**) |
| **Fighter Market** | Pit-brawler stocks with rank badges, price swings, purses and the Tavern Brawl Wire |
| **Guild Ventures** | Taproom, rigged slots, loaded dice… idle gold per second, even offline |
| **Records** | Run history and lifetime stats |

- **Offline earnings** — up to 8h (grows with tavern levels), with a "Welcome back" collection banner.
- **Legacy import** — if you played *Tavern & Tyrants* on the same site, your old Renown carries over automatically.
- **Runs save between floors** — quit mid-delve, resume at the start of your current floor (companions included).

## The D&D soul

d20 attack rolls, crits and fumbles, ability scores (STR/DEX/CON/CHA), combo windows, element-flavored boons, a Cleric with a resurrection oath, Renown prestige, a tavern that never closes — the DNA of *Critical Elements*, rebuilt as a roguelite.

## Tech

- **One self-contained `index.html`** (~5.0 MB): game code + all pixel art and audio embedded as base64 — zero *runtime* dependencies, works from `file://` or any static host. The file is **generated** from the `src/` tree by `build.py` (see below) — never edit it by hand.
- **Installable** (PWA): Chrome/Edge *Install app*, iOS *Add to Home Screen*.
- **Dev menu** (Options → Dev, since DEV-PT0.1): a version/info/warning/error **log console** with export, a **save dump** and **copy diagnostics** — the log plus a settings digest of every loaded surface (since DEV-PT0.3) — and a **perf overlay** (FPS + memory, plus a friends · foes · coins entity census) that floats translucent and draggable over the game until toggled off. Under it, graceful data handling — an unknown id, clip or stat degrades to a logged fallback instead of a crash (the build's schema gate still refuses bad settings at build time).
- **The menu bar never vanishes mid-delve** (since DEV-PT0.2): on thin-margin desktop viewports (16:9 and tighter — 1920×1080 maximized, 1440×900…) the in-run bar **collapses to a slim flush-left handle** (the delve/retreat slot) — hover or tap expands the compact form, a click outside folds it away; portrait and the full town keep their by-design hide rules.
- UI styled after *Tavern & Tyrants*: antique-gold trim on warm bronze panels, Cinzel display type, JetBrains Mono numbers.
- All UI icons are embedded **game-icons.net** SVGs (CC BY 3.0).
- **Save format `critical_elements_rogue_v1`** (localStorage) — fully independent from the original game's save.
- Mobile & desktop friendly (16:9 responsive canvas + UI, drag-and-drop party works on touch).
- **Code map**: `index.html` opens with a fixed-width **TABLE OF CONTENTS** right under the DOCTYPE — every section carries a `[SEC-XX]` banner comment with exact, verified line ranges; the CSS, markup and JS parts of one feature share decimal sub-tags (e.g. `[SEC-09.x]` Monsters & Combat: data, run engine, spawning, combat core, run-end modal).
- **Zone-measured layout** (per the update plan): the raid info frame (party HP, boons pill, floor/zone plaques) rides **above the roof line** — both cards dock to the top edge inside the black roof band of the level art, clear of the cornice and wall; boss banners ride the wall over the Raid Arena, which spans ceiling→floor line (y≈192 on the 640×360 stage); the party formation tray and the combat log fill the Raid HUD band under the floor line; the menu bar lives in the left background screen — verified against Android landscape viewports, where the mobile view mirrors the desktop zones (one row of seven cards).

## Repository structure & build

Since **v26.12.27-PT-R1** the game builds from source files — one command, one output file (restructure phases R1–R5 of the `v26.12.27-PT-R#` plan, closed out by the R6 audit + repo map pair; **Reconstruction Part 2** — the `v26.12.29-RPT0` plan — moves the content itself into YAML, phase by phase):

```
build.py / build.cmd   one command -> index.html (python build.py)
AI-EDITOR-STANDING-DIRECTIVE.md   index.html is generated — never edit it by hand
AI_GUIDE.md            the one-page task -> file map — start here (R5)
version.txt            the version stamp — single source of truth ({{VERSION}} token)
settings/
  theme.yaml           the fonts & colors — every repeated value, edited here (R2)
  characters.yaml      the roster — names, icons, stats, costs, pets (R3)
  balance.yaml         the shared numbers — cooldowns, curves, economy (R4)
  layout.yaml          the stage plan — zones, slots, HUD anchors (R4)
  enhancements.yaml    boons, golden d20 buffs, Forge perks, merchant (RPT0.1)
  dm_interventions.yaml  the DM narrative — tales, choices, buffs, curses (RPT0.2)
  biomes.yaml          the world table — bands, floors, weather, pools (RPT0.3)
  mobs.yaml            the foe table — chassis, rosters, bosses, elites (RPT0.4)
  sprites.yaml         the sprite & animation catalog — families, models, statics (RPT0.5)
  graphics.yaml        the sprite manifest — every pack key to its source file (Dev-RPT0.1)
  audio.yaml           the audio manifest — every cue to its source + channel (Dev-RPT0.1)
assets_src/           the extracted pack source — sprites by family + audio (the manifests point here; keys that match tools/ sources point there)
src/
  page/      01 head · 03.4 HUD · 05.2 town · 06.5 SVG tail     (markup)
  styles/    the ten CSS sections, in cascade-critical original order
  assets/    13 the base64 pack — GENERATED from graphics.yaml + audio.yaml (Dev-RPT0.1) · ASSETS.md
  core/      14 utilities · 10 audio · 11 save/load · 15 run services · 16 loop/boot
  data/      08.1 shop · 09.1 foes · 08.2 boons · 06.3 encounters · 05.3 perks · 07.3 fighters
  combat/    09.2 run engine · 09.3 spawning · 09.4 combat core · 09.5 run end
  render/    12 canvas renderer & biome bands
  ui/        04.3 icons · 03.5 HUD · 04.2 modals · 08.3 draft · 07.4 merchant · 06.4 DM modal
  town/      05.4 shell · 06.2 tavern · 07.5 market · 05.5 ventures · 05.6 records/settings
patch/               the release gate, the harnesses, the patch builders (build history; identical twin in .github/workflows/)
tests/               the untouched test-save fixtures
index.html    GENERATED — do not edit
```

- **Build:** `python build.py` (Windows: `build.cmd`). `--check` verifies verbosely; `--verify REF` byte-compares against a reference build without writing; `--extract-assets` is the one-time migration that generated the manifests + assets_src/ (Dev-RPT0.1); `--toc-txt "tools/Docs/Html Table Of Contents.txt"` refreshes the docs ToC copy; `--tree-txt "tools/Docs/Repo Tree Table Of Contents.txt"` refreshes the repo-tree ToC copy (R6); `--assets-txt` regenerates the asset inventory docs pair from the manifests (Dev-RPT0.3 — the fold-in of the old prototype script; the gate's ASSETS INVENTORY check refuses a stale pair).
- **GameForge (the owner's tool):** a no-code editor for the `settings/` files — it now develops in its own repository (github.com/Kn-weather/GameForge, with the packaged .exe and its own repo tree map); this repo carries the shipped snapshot in `tools/Docs/GameForge/` (with the `settings/GameForge.lnk` shortcut) and `tools/Docs/GameForge.zip`. It reads/writes the YAMLs directly, keys entries by id, saves with backups, and closes the loop with its own Build (Ctrl+B) and Play (Ctrl+P) buttons. Since 0.9 it also carries the **Assets page** (Dev-RPT0.2): the whole art & sound manifest as a browsable tree — families, party models, statics, audio by channel — with per-key **Replace file…** (type-checked, copied into `assets_src/` under the key's own path; the key never changes, the owner's `tools/` sources are never overwritten) and **Add new key…** (a new clip frame, static or cue, under the build's own name rules). Swap, Build, Play — no code, no AI. The build + gate remain the authority; the game's own `build.py` verifies every swapped file's bytes and refuses bad art by key name.
- **The tables-of-contents pair (R6):** `tools/Docs/Html Table Of Contents.txt` maps the *inside* of `index.html` (the 43 `[SEC-XX]` rows with exact line ranges — a byte-copy of the ToC block under the DOCTYPE); `tools/Docs/Repo Tree Table Of Contents.txt` maps the *repository around it* — every folder and file (334 paths) with what lives in each, regenerated from build.py's declare-first `REPO_TREE` registry. The release gate verifies the pair together (DOCS TOC PAIR).
- **Fonts & colors (R2):** edit `settings/theme.yaml`, never the source files — `src/` references the settings by name (`{{theme.colors.gold}}`, `{{theme.colors.gold@55}}` for alpha, `{{theme.colors.gold_deep|rgb}}` for rgba() triples, `{{theme.fonts.mono|url}}` for the Google-Fonts link), and the build stamps the values in, including the PWA manifest colors (from `ink` / `page_bg`). The build and the release gate both fail on a misspelled setting, a wrong format, or a dead (unused) setting.
- **Characters & pets (R3):** edit `settings/characters.yaml` — the hero and allies' names, raid-role labels, icons, stats and hire costs, the class specials' names and mana, and the pets' sprites, stats, costs and unlock requirements. `src/` references them by name (`{{characters.king.name}}`, `{{characters.king.role}}` for the raid HUD label, `{{specials.king.name|upper}}` for log headlines, `{{pets.wolf.requires}}` for unlock text), and values may reference each other (`requires: '{characters.hero.name} Level 2'`) so a rename flows into menus, tooltips and logs from one edit. IDs are the permanent save keys — rename display names freely, never the ids.
- **Balance numbers (R4):** edit `settings/balance.yaml` — the ability-cooldown economy (base, level trim and cap, the Cadence/Sigils multipliers, the floor, Battle Fervor's tick speed), the charge-attack curve, the merchant price curve and CHA discount, hero base stats and crit, the combo window, pet swap/re-summon cooldowns, the golden d20 and DM first timers, offline income, the renown economy, and the market block (tick, bouts, purses, drift, the six fighter base prices). `src/` references them by name (`{{balance.cooldowns.base}}`, `{{balance.shop.cost_curve}}`, …); formulas stay in code, only the numbers they read are settings.
- **Stage positions (R4):** edit `settings/layout.yaml` — the 640×360 canvas coordinate space, the ZONES screen plan, the WORLD actor anchors, the raid slot map (SLOT_X, the foe stop offset, default slots) and the HUD CSS anchors (info cards, party tray, banners, toasts, the menu bar's width and hide margin, the phone-tier log width). One edit moves every element that uses it (`{{layout.raid_slots.x}}`, `{{layout.hud.banners_top}}`, …); the responsive tier overrides that deliberately differ (40 px bar, 132 px log, 28% toasts) stay in the stylesheets.
- **Dungeon Master (RPT0.2):** edit `settings/dm_interventions.yaml` — the six encounters (`dm_001`…, the id is the order), each with its title, story and a list of choices (any count), each choice naming a true attribute, a difficulty and its success/failure pair (optional flavor text + the registered effects: gold, heal, dmg, buff, curse), plus the favor/curse vocabulary, the tavern's next-run buffs and the selection knobs: `mode: random | sequential | weighted_random`, `prevent_immediate_repeats` / `repeat_cooldown`, and per-tale `min_floor` / `weight`. **Adding a scenario is one YAML item — no code, no build.py declaration.** The build validates everything (ids, attributes, DCs, effect fields, buff/curse references) and embeds the data; the roll math and depth scaling stay in code.
- **The world / depth bands (RPT0.3):** edit `settings/biomes.yaml` — one entry per depth band (`sunless_gate` … `abyssal_court`, the last running open from floor 101): each band's `name`, flavor `sub`, explicit `floors {start, end}` (the bands must tile the depths from floor 1 — a gap or overlap fails the build), `background` level-art key, the four rgba light-grading strings, `weather` (none | spores | snow | embers | motes) + its hex `weather_color`, and the `mob_pool` foe mix (quoted chassis ids — bat / skeleton / mushroom / orc; the Mimic never joins a pool). The floor → band mapping, the cross-into banner and the level art all follow from one edit. **Adding or moving a band is one YAML item** — and its roster table in `settings/mobs.yaml` (RPT0.4) keys by the same band id, so the build refuses a band that does not match 1:1. Depth scaling, wave size and the boss milestones (%20) stay in code.
- **Art & audio (Dev-RPT0.1):** swap art or sound by replacing the FILE a manifest row points at — `settings/graphics.yaml` (745 sprite keys) and `settings/audio.yaml` (16 cues + channels) map every pack key to its source (most cues and 34 sprites point at the owner's own `tools/` sources; the rest live in `assets_src/`). Pack keys are permanent — keep the key name, replace the file, rebuild. The build verifies each file exists at the manifest's recorded size and regenerates `src/assets/13-assets.js` (never hand-edit it — it is generated, like `index.html`).
- **The foe table (RPT0.4):** edit `settings/mobs.yaml` — the enemy identities: the five chassis (`bat` / `skeleton` / `mushroom` / `orc` / `mimic` — runtime ids, keep them stable): each with its template `name`, `sprite` model key, `facing` (west/east — the direction the named family's art faces; [SEC-12] mirrors when it opposes the draw), `fly` flag (the bat hovers), `category` (`normal` may join a biome pool; `mimic` never does — it arrives through the chest roll), and the `hp` / `dmg` curves as bare coefficients (`hp = base + floor×f + phase×p` — the exact shipped formulas, re-composed at load; no executable YAML), plus `spd` / `atk` / `gold` / `tier`. Under `bands:` each depth carries its roster table: `foes` display overrides (`{name, sprite, facing}` per chassis — absent means the chassis' own face, the Sunless Gate's original 3D bodies), its `boss` milestone pair (`major`/`major_art` at %20==10, `zone`/`zone_art` at %20==0 and for everyday Tyrants) and its `elite` champion. Every sprite reference is validated against the REAL embedded pack (`13-assets.js` key names — a model must carry idle/hurt/death frames, bosses also walk) **and against the declared families of `settings/sprites.yaml`** (RPT0.5): no silent substitution. The elite orc-chassis ride, boss HP/scale/summons and the floor gates stay in code.
- **The sprite & animation catalog (RPT0.5):** edit `settings/sprites.yaml` — the animation families (the registered clips `idle`/`walk`/`hurt`/`death`/`attack`/`move`/`flick`, each with `frames`, `fps` and the optional `first` starting frame number; every frame key is walked against the real embedded pack in order — deterministic, no silent substitution), the party bindings (`models:` — the nine runtime ids over their legacy pack prefixes: hero→player, cleric→bard, engineer→engi, phantom→pet; swap a character's pack by adding the family and pointing the model at it — the plan's "change src/sprites/hero to src/sprites/hero2", in pack-key terms), and the closed statics list (`statics:` — every non-frame pack key declared; a renamed pack key is caught by the build, not by a blank screen). Per-family `facing` is west/east ([SEC-12] mirrors when the art opposes the draw) and must agree with every facing mobs.yaml declares. The draw calls, the bottom-anchored ground line (the pixel packs are feet-anchored — frame dimensions may vary inside a clip) and the per-role attack windows stay in code.
- **Enhancements (RPT0.1):** edit `settings/enhancements.yaml` — the four families a player drafts, rolls, banks and buys: the 21 eldritch boons (name / tier / description), the 5 golden d20 buffs (plus each one's effect magnitude, duration and drop weight), the 10 Forge of Renown perks (renown cost, ranks, description) and the 8 Dungeon Merchant upgrades (base price, per-level text — the ally hires' roster identity stays in `characters.yaml`). `src/` references them by name (`{{boons.tempo.name}}`, `{{golden_d20.frenzy.dmg_mult}}`, `{{forge.quickdraw.cost}}`, `{{merchant.blade.base}}`); descriptions may reference other settings (`desc: '{characters.cleric.role} healing…'`), a single quote writes twice (`'Titan''s Might'`), and every id is a permanent save key declared in `build.py`'s `ENH_IDS` — rename display text freely, never the ids. The effect formulas stay in code, keyed by the ids.
- **Type-checked settings (R5):** every `balance.yaml` / `layout.yaml` setting is declared in `build.py`'s `BAL_TYPES` / `LAYOUT_TYPES` schema with the shape its value must have — `num` (bare number), `pct` (`'NN%'`), `array` (`'[n, n, …]'`), `object` (`'{ key: n, … }'`). A value that is missing, misspelled or the wrong type fails the build with the file, line and setting name; new settings are declared in the schema first. **`AI_GUIDE.md`** (repo root) is the one-page map of which file to open for which task.
- **Version bumps:** edit `version.txt`, the T1 pin in `patch/pt3_harness.py`, and add the `CHANGELOG.md` section — then rebuild; `patch/release_check.py` enforces that all six stamped surfaces match.
- **Tests:** `python patch/release_check.py` is the release gate (version sync, changelog, ToC integrity, theme settings, character settings, balance + layout settings incl. the R5 type check, enhancement settings incl. the RPT0.1 schema, DM narrative settings incl. the RPT0.2 validation, biome settings incl. the RPT0.3 tiling/art/pool validation, mob settings incl. the RPT0.4 pack/band/pool validation, sprite settings incl. the RPT0.5 frame/catalog/closure validation, the docs ToC pair, the assets inventory pair incl. the Dev-RPT0.3 manifest regeneration check, the full 108-check regression suite — it never publishes). `--selftest` proves it catches 38 deliberately broken builds. Historical suites run against their pinned builds in `version/`. The `.github/workflows/` copies are identical twins — keep them in sync when a harness changes.
- Files are concatenated in their **original section order** (the build manifest) — CSS cascade order and JS load order are load-bearing; the build never reorders them.

## Versioning

- Calendar versioning with a patch counter: **`vYY.MM.DD-PTn`** — the date the patch ships plus the patch number that day (PT1, PT2, …). The restructure series shipped as **`vYY.MM.DD-PT-Rn`** (R0–R6, complete); the Reconstruction Part 2 series shipped as **`vYY.MM.DD-RPTn.m`** (RPT0.1 = the enhancements YAML, RPT0.2 = the DM narrative, RPT0.3 = the biome world table, RPT0.4 = the foe table, RPT0.5 = the sprite & animation catalog, RPT0.6 = the final verification — the series is complete), the dev-update series ships as **`vYY.MM.DD-DEV-PTn.m`** (DEV-PT0.1 = graceful data handling + the in-game dev menu; DEV-PT0.2 = the Delve menu-bar fix), and the asset-pipeline reconstruction ships as **`vYY.MM.DD-DEV-RPTn.m`** (DEV-RPT0.1 = the pack source tree + the graphics/audio manifests — [SEC-13] becomes generated; DEV-RPT0.2 = GameForge 0.9's Assets page — the no-code art & sound swap, plus the build's broken-bytes net; DEV-RPT0.3 = the inventory fold-in — `--assets-txt` regenerates both inventory docs from the manifests — plus the pack-closure check). Current version: **`v26.12.31-DEV-RPT0.3`**.
- The current version lives in three places that always match: [`version.txt`](version.txt) (repo root), the game itself (town screen footer, Records snapshot, version badge), and the [releases page](https://github.com/Kn-weather/Rogue-Tyrants/releases).
- Every release is documented in [`CHANGELOG.md`](CHANGELOG.md).

## Credits

- **Pixel art, audio and upgrade-curve DNA**: [*Idle Clicker Template*](https://vegetato.itch.io/) by **Vegetato** (purchased license — assets embedded with credit, not for re-use outside this game).
- **UI icons**: [game-icons.net](https://game-icons.net/) — Lorc, Delapouite & friends, CC BY 3.0.
- Original game design, systems, code and balance: [Kn-weather](https://github.com/Kn-weather).
- A sibling project of [Critical Elements: Tavern & Tyrants](https://github.com/Kn-weather/Tavern-Tyrants).

---

*Roll well, hero. The Tyrants are waiting below.*
