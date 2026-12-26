# ASSETS.md — the embedded asset pack (`src/assets/13-assets.js`, [SEC-13])

The whole art and audio library lives in **one source file**: a single-line
`window.ASSETS = {...}` object that `build.py` mounts inside its own
`<script>` block (the wrapper tags are injected by the build — the file itself
is pure data). It is by far the largest part of the game (~4.5 MB of the
~5.0 MB build).

- **275 PNG sprites + 16 audio clips** (14 OGG + 2 WAV), all base64 data URIs.
- Two top-level groups: `sprites` (275) and `audio` (16).
- Consumers: the renderer (`src/render/12-renderer.js` — `SPRITE_KEYS` list +
  `ANIMS` frame/rate table) and the audio engine (`src/core/10-audio.js`).
- Credit: base template art + balance DNA from the **Idle Clicker Template**
  by Vegetato (purchased license — embedded with credit, not for re-use
  outside this game). The hero/ally/foe/boss frame packs were regenerated from
  the 3D-rotation character sets in later patches (see CHANGELOG
  v26.12.23-PT2/PT3/PT4); every UI icon is a game-icons.net SVG (CC BY 3.0)
  and lives in `src/ui/04.3-icons.js`, **not** in this pack.

To change art or audio: replace the data URI for the key in
`src/assets/13-assets.js` (keep the key name, or update `SPRITE_KEYS` /
`ANIMS` in `src/render/12-renderer.js` to match), then rebuild
(`python build.py`). Never edit `index.html` directly.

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
| `boss_*` | the Minotaur Chieftain (floor Tyrants) | idle 4, walk 6, hurt 3, death 6 |

## Audio (`audio` group — 16 clips)

| Keys | What they are |
| --- | --- |
| `music_ingame`, `music_menu` | Music loops (OGG) |
| `swing`, `boss_roar`, `gold`, `chest`, `upgrade`, `boss_die` | General SFX (OGG) |
| `die_bat`, `die_skeleton`, `die_mushroom`, `die_orc` | Per-foe death SFX (OGG) |
| `archer`, `king` | Ally attack SFX (OGG) |
| `mage`, `engi` | Ally attack SFX (WAV — synthesized, added v26.12.23-PT2) |
