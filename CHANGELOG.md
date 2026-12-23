# Changelog — Critical Elements: Rogue Tyrants

All notable changes to this game are documented here.

**Versioning scheme (from v26.12.23-PT1 on):** calendar versioning with a patch counter — `vYY.MM.DD-PTn`, where the date is the day the patch ships and `PTn` is the patch number that day (PT1, PT2, …). A new day starts a new date. Earlier builds used internal `R#` revision labels; those entries are kept below for history. The current version always lives in `version.txt` in the repo root and in the game itself (town screen footer, Records snapshot, version badge).

---

## [v26.12.23-PT2] — 2026-12-23

The party gets a full art overhaul with the new character set from `tools/Character/2D`, and the roster grows from three hires to five.

### Changed
- **Main hero replaced with the Basic Hero** — the click-controlled hero is now the armored knight from `tools/Character/2D/Basic hero`, with real baked animations: 15-frame breathing idle, 13-frame greatsword slash (with the art's own slash arc), and an 8-frame walk cycle (`player_move`, currently a spare template asset). Scaled and foot-anchored to match the old sprite's ground line.
- **Raid member art replaced** — the three hireable allies now use the new `tools/Character/2D` sets:
  - **Elven Archer** — `Elven_Archer` (same role: arrow every 1.4s).
  - **Wandering Bard** (was Tidecaller Cleric) — `Human_Bard_01`; the old blue-shifted archer-sprite hack is gone, the bard now has his own idle/strum frames. Role unchanged (heal every 5s, `Heart Surge` still boosts him).
  - **Oathbound Knight** (was The First Tyrant) — `Human_Knight_01` front-line slam with a baked lunge animation. Role unchanged (area slam; enemies still stop at the same range).
  - Internal save keys (`archer` / `cleric` / `king`) are unchanged, so existing saves, shop levels and the mid-run snapshot keep working.
- Idle sprites now breathe (1px baked bob) and attack frames carry recoil/lunge offsets, so static rotations read as animation in-game.

### Added
- **Court Archmage** (`Human_Archmage`) — a new hireable raid member: fires an arcane bolt every 2.2s at the front foe, splashing 50% damage to nearby enemies. Unlock 45 gold, +5 bolt damage per level.
- **Dwarf Engineer** (`Dwarf_Engineer_01`) — a new hireable raid member: lobs a bomb every 3.5s that arcs over the party and detonates for area damage with shockwave and screen shake. Unlock 55 gold, +6 bomb damage per level.
- New embedded art: `bolt` (glowing arcane orb with additive glow) and `bomb` (tumbling fuse bomb) projectiles; `bard_*`, `mage_*`, `engi_*` frame sets with ANIMS/SPRITE_KEYS manifest entries.
- New synthesized SFX: `mage` (FM zap sweep) and `engi` (filtered noise boom + thump), embedded as base64 WAV.
- Mage and Engineer are wired through the whole run pipeline: merchant shop, ally rail HUD cards (now six, including the Necromancy pet), run snapshot save/resume, and the `pierce` / `economy` augments apply to them like every other ally.
- Help ("How to play") modal and the Heart Surge augment description updated to the new roster names.

### Notes
- File size grows ~285 KB (new art + SFX minus the removed old hero/ally frame sets). `index.html` remains a single self-contained file.

---

## [v26.12.23-PT1] — 2026-12-23

First release under the new `vYY.MM.DD-PTn` patch scheme, and the first tagged GitHub release.

### Fixed
- **Version strings unified.** The shipped build reported different versions in different places (HTML header comment said `R3`, the in-game `GAME.version` said `R2`, the repo commit said `R4`). Every surface now reports **`v26.12.23-PT1`**: HTML header comment, source banner, town screen footer, Records snapshot and version badge.
- **`version.txt` corrected.** It contained only `v26.12.23` (no patch suffix); it now carries the exact current version, `v26.12.23-PT1`.

### Added
- **This `CHANGELOG.md`** — the project changelog starts here.
- **`levels/` shipped in the repo.** The five standalone level-art PNGs (`level_1_fungal.png` … `level_5_abyss.png`) were referenced by the README but missing from the repo; they are now checked in alongside the embedded copies in `index.html`.
- **Git tag & GitHub Release** for `v26.12.23-PT1`.

### Notes
- No gameplay, balance or art changes in this patch — it is release/versioning hygiene only. Saves are unaffected (`critical_elements_rogue_v1`).

---

## [v26.12.23-R4] — 2026-12-22

The "new depths" build: hand-built level art every 20 floors, plus the visual QA fixes.

### Added
- **Five new level backgrounds**, each hand-drawn in the Idle Clicker Template `Level.png` style (new art, not re-used template assets), embedded in `index.html` and shipped as standalone PNGs in `levels/`:
  - **The Fungal Hollows** (floors 21–40) — mushroom pillars and big glowing fungi.
  - **The Frozen Hollows** (41–60) — ice columns and icicles.
  - **The Ember Halls** (61–80) — forge kilns and lava cracks.
  - **The Void Sanctum** (81–100) — obsidian pillars and floating runes.
  - **The Abyssal Court** (101+) — a bone-pillared throne room with crimson carpet.
- **Band switching every 20 floors** — background, torchlight color, weather particles and vignette change with the depth band, with a gold banner heralding each new depth. *The Sunless Gate* (floors 1–20) keeps the original torchlit stone look.

### Fixed
- **Enemies no longer walk backwards** — sprites flip on the X axis to face their movement direction.
- **Sprites no longer sink into the floor** — feet are anchored to the floor line.
- **Archer arrows point the way they fly** — the arrow sprite orientation now matches its flight direction.

---

## [v26.12.23-R3] — 2026-12-22

### Changed
- **UI re-themed to match the clicker template's look** — antique-gold trim on warm bronze panels, engraved floor plaques, gold corner rivets, Cinzel display type, JetBrains Mono numbers; panels and HUD restyled to sit in the same visual family as *Tavern & Tyrants* and the Idle Clicker Template UI.

---

## [v26.12.22-R2] — 2026-12-22

### Fixed
- Run snapshot preservation (quit mid-delve, resume at the start of your current floor).
- Chest soft-lock (an unopened chest could stall a run).
- HP bar rendering.

---

## [v26.12.22-R1] — 2026-12-22

### Initial release
- **A run-based roguelite clicker** in a single self-contained `index.html` (~3.5 MB, zero dependencies, works offline and from `file://`).
- **The Delve:** click monsters to attack with d20 attack rolls (natural 20 = ×5 crit, natural 1 = fumble + lost combo); 10 phases per floor, phase 10 is the floor **Tyrant**; Eldritch Boon draft (1 of 3) and Dungeon Merchant after each Tyrant; Dungeon Master interventions; the occasional golden d20.
- **Allies:** the Archer (shoots), the Cleric (heals) and the First Tyrant (area slam) fight beside you.
- **The Guild Tavern (meta):** Forge of Renown, The Lucky d20 Tavern, Fighter Market, Guild Ventures, Records — Renown and part of your gold persist between runs.
- **Offline earnings** up to 8h (grows with tavern levels), with a "Welcome back" collection banner.
- **Legacy import** — Renown from *Critical Elements: Tavern & Tyrants* carries over automatically.
- **Independent save** — `critical_elements_rogue_v1` (localStorage), fully separate from the original game's save.
- Pixel art and audio from the purchased *Idle Clicker Template* by Vegetato, embedded as base64 with credit.
- Balance DNA from the template: upgrade cost curve ×1.4, enemy HP scaling, boss every 10 waves, coin drops and chests.

---

[Unreleased]: https://github.com/Kn-weather/Rogue-Tyrants/compare/v26.12.23-PT2...HEAD
[v26.12.23-PT2]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT2
[v26.12.23-PT1]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT1
