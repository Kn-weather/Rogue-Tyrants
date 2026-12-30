# ASSETS.md — the embedded asset pack (`src/assets/13-assets.js`, [SEC-13])

The whole art and audio library ships as **one generated file**: a single-line
`window.ASSETS = {...}` object that `build.py` mounts inside its own
`<script>` block. It is by far the largest part of the game (~5.5 MB of the
~6.0 MB build) — and since **Dev-RPT0.1** it is **GENERATED on every build**
from two manifests, exactly the way `index.html` is generated from `src/`:

- **`settings/graphics.yaml`** — every one of the 745 sprite keys → its
  source file + size + format. 34 keys point straight at the owner's own
  `tools/` sources (level art, gold, flames, candles, chest, bars — matched
  byte-for-byte by the one-time `--extract-assets` reconciliation); the other
  711 live in `assets_src/sprites/<family>/` and `assets_src/sprites/statics/`.
- **`settings/audio.yaml`** — all 16 cues → source file + size + format +
  channel (`music` / `effects`), plus the die_<chassis> rule: every POOLED
  `mobs.yaml` chassis composes its death cue as `die_<chassis id>`
  (bat / skeleton / mushroom / orc — the Mimic ships no cue, silence as
  shipped). 12 cues point at `tools/Sounds/*` (die_bat → BatDeath.ogg, the
  audit's verified anchor); the 4 music/synthesized cues live in
  `assets_src/audio/`.

**Never hand-edit `src/assets/13-assets.js`** — the next build regenerates it
and throws the edit away, exactly like `index.html`.

- **745 PNG sprites + 16 audio clips** (14 OGG + 2 WAV), all base64 data URIs.
- Two top-level groups: `sprites` (745 — 275 original + the 470 PT1.8 biome-roster/boss frames) and `audio` (16).
- Consumers: the renderer (`src/render/12-renderer.js` — the animation
  metadata now lives in **`settings/sprites.yaml`**, RPT0.5; this file is
  the embedded data the catalog validates against) and the audio engine
  (`src/core/10-audio.js`).
- Credit: base template art + balance DNA from the **Idle Clicker Template**
  by Vegetato (purchased license — embedded with credit, not for re-use
  outside this game). The hero/ally/foe/boss frame packs were regenerated from
  the 3D-rotation character sets and the 2D monster library in later patches
  (see CHANGELOG v26.12.23-PT2/PT3/PT4 and v26.12.28-PT7); every UI icon is a
  game-icons.net SVG (CC BY 3.0)
  and lives in `src/ui/04.3-icons.js`, **not** in this pack.

To change art or audio: replace the FILE the manifest row points at
(keep the pack key name — keys are permanent IDs), then rebuild
(`python build.py`). The build verifies each file exists at the manifest's
recorded size (a missing or resized file fails the build with the key named)
and regenerates this file from the manifests. Animation metadata (frame
counts, rates, starting offsets) is DATA too: **`settings/sprites.yaml`**
(RPT0.5) — a new pack key must be declared there (the `statics:` catalog
is closed), and every frame a family claims must resolve against the pack.
Never edit `index.html` directly.

## Sprites — environment & level art

| Keys | What they show |
| --- | --- |
| `moon_bg`, `clouds`, `buildings` | Night sky layers behind the arena |
| `level` | The Sunless Gate band art (floors 1–20) |
| `level_band1` … `level_band5` | The five deeper biomes, every 20 floors: Fungal Hollows, Frozen Hollows, Ember Halls, Void Sanctum, Abyssal Court |
| `tiled_floor`, `smoke` | Floor strip + smoke wisp effect |
| `flame_1` … `flame_6`, `candle_1` … `candle_6` | Torch / candle flame animation frames (Sunless Gate fixtures — not rendered past floor 20) |

## Sprites — UI, economy & projectiles

| Keys | What they show |
| --- | --- |
| `gold_1` … `gold_4` | Spinning coin frames |
| `gold_bag`, `gold_icon` | Coin bag / gold currency icon |
| `boss_icon`, `arrow` | Boss marker, arrow projectile |
| `hp_bar`, `hp_bar_bg`, `small_bar` | Party HP bar + bar backgrounds |
| `chest_idle`, `chest_hurt`, `chest_destroyed` | Treasure chest states |
| `bomb` | Grenadier's thrown bomb |
| `shard` | Sentinel's ice-shard projectile |
| `bolt` | Seraph's arcane bolt projectile |

## Sprites — the hero (`player_*`)

| Keys | What they show |
| --- | --- |
| `player_idle_1` … `player_idle_15` | Breathing idle cycle (15 frames) |
| `player_attack_10` … `player_attack_22` | Greatsword slash (13 frames; the template ships 10–22 — frame 13 is the held wind-up pose the charge attack uses) |
| `player_move_1` … `player_move_8` | Walk cycle (spare template asset) |

## Sprites — allies (per set: idle + attack frames)

| Keys | Who | Frames |
| --- | --- | --- |
| `king_*` | Oathbound Knight (Holy_Templar pack) | idle 12, attack 12 |
| `archer_*` | Silverstorm Sentinel | idle 8, attack 10 |
| `bard_*` | Crimson Cleric (legacy key prefix from the Wandering Bard era — save keys never rename) | idle 6, attack 6 |
| `mage_*` | Oathbreaker Seraph | idle 6, attack 6 |
| `engi_*` | Gothic Grenadier | idle 6, attack 8 |

## Sprites — companions

| Keys | Who | Frames |
| --- | --- | --- |
| `pet_*` | Shadow Phantom | idle 6, attack 8 |
| `wolf_*` | Dire Wolf | idle 6, attack 8 |
| `golem_*` | Stone Golem | idle 6, attack 6 |

## Sprites — foes (legacy key prefixes kept; current names in parentheses)

| Keys | Who | Frames |
| --- | --- | --- |
| `skeleton_*` | the Shadow Phantom foe (was Rattling Skeleton) | idle 4, hurt 3, death 4 |
| `mushroom_*` | the Gothic Warbeast (was Gravecap Brute) | idle 4, walk 6, hurt 3, death 4 |
| `orc_*` | the Mutated Warbrute (was Pit Orc) | idle 4, walk 6, hurt 3, death 4 |
| `bat_*` | the Abyssal Creep (was Dire Bat) | idle 8, hurt 3, death 4 |
| `boss_*` | the Minotaur Chieftain — the Sunless Gate's Tyrants (everyday floor Tyrants + the Gate's Zone Boss) | idle 4, walk 6, hurt 3, death 6 |

## Sprites — the PT1.8 biome rosters (`BIOME_FOES`/`BIOME_ELITES`/`BIOME_BOSSES` in [SEC-09.1])

The five deeper biomes each field their own standard-foe MODELS over the shared
stat chassis (`sprites` map in `BIOME_FOES`), one elite champion, and dedicated
Major/Zone boss models. Sources: the `tools/Character/2D` packs (16 px pixel art,
integer NEAREST scale; the Enemy_Animations_Set ships real idle/move/hurt/death
strips) and the `tools/Character/3D` west rotations for every boss (generated by
`tests/pt7_sprites.py`, palette-quantized; static single-rotation packs get
bob-synthesized idle/walk, the pt3 bat technique). All frames are feet-anchored
(pad_bottom 6 — the shared ground line), hitboxes are the click x-band + sprite
bounds, and each biome's effects palette is its `BIOMES` fx color (the elite
aura and weather already read it).

| Biome | Standard foes (chassis → model) | Elite | Major / Zone boss |
| --- | --- | --- | --- |
| 1 The Sunless Gate | the original 3D bodies (no override) | `vamp_*` Nightstalker (64 px) | `bmaj1_*` / `boss_*` |
| 2 The Fungal Hollows | `myc_*` 48px · `cadaver_*` 32px · `sporebat_*` 32px | `shriek_*` (64 px) | `bmaj2_*` / `bzone2_*` |
| 3 The Frozen Hollows | `rimeye_*` 32px (flyer) · `frosts_*` 32px (full strips) · `icegolem_*` 48px | `cyclops_*` (64 px) | `bmaj3_*` / `bzone3_*` |
| 4 The Ember Halls | `balor_*` 48px · `cimp_*` 32px · `felem_*` 32px (flyer) | `pyro_*` (64 px) | `bmaj4_*` / `bzone4_*` |
| 5 The Void Sanctum | `wskull_*` 32px · `nwisp_*` 32px (flyer) · `dspawn_*` 48px | `owatcher_*` (64 px) | `bmaj5_*` / `bzone5_*` |
| 6 The Abyssal Court | `dbones_*` 32px (full strips) · `stroll_*` 48px · `thound_*` 48px | `ettin_*` (64 px) | `bmaj6_*` / `bzone6_*` |

Boss model sources (all `tools/Character/3D`): bmaj1 Crimsoncrest_Warbrute ·
bmaj2 Plague_Alchemist (static) · bmaj3 Construct_Golem (static) · bmaj4
Azure_Ember_Wraith (static) · bmaj5 Abyssal_Necromancer (static) · bmaj6
Minotaur_Warbeast · bzone2 Crimson_Parasitic_Horror · bzone3
Icecrown_Imperial_Runeguard · bzone4 Bloodforge_Abomination · bzone5
Mutated_Abyssal_Guardian · bzone6 Infernal_Gothic_Templar. Boss frame shape:
idle 4, walk 6, hurt 3, death 6; pixel rosters idle 4, hurt 3, death 4 (walk
falls back to idle, like the skeleton/bat chassis always has); full-strip sets
idle 6, walk 6, hurt 3, death 6.

## Audio (`audio` group — 16 clips)

| Keys | What they are |
| --- | --- |
| `music_ingame`, `music_menu` | Music loops (OGG) |
| `swing`, `boss_roar`, `gold`, `chest`, `upgrade`, `boss_die` | General SFX (OGG) |
| `die_bat`, `die_skeleton`, `die_mushroom`, `die_orc` | Per-foe death SFX (OGG) |
| `archer`, `king` | Ally attack SFX (OGG) |
| `mage`, `engi` | Ally attack SFX (WAV — synthesized, added v26.12.23-PT2) |
