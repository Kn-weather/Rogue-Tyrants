# Changelog — Critical Elements: Rogue Tyrants

All notable changes to this game are documented here.

**Versioning scheme (from v26.12.23-PT1 on):** calendar versioning with a patch counter — `vYY.MM.DD-PTn`, where the date is the day the patch ships and `PTn` is the patch number that day (PT1, PT2, …). A new day starts a new date. Earlier builds used internal `R#` revision labels; those entries are kept below for history. The current version always lives in `version.txt` in the repo root and in the game itself (town screen footer, Records snapshot, version badge).

---

## [v26.12.23-PT4] — 2026-12-23

The raid-party update: the delve becomes a 7-slot formation fight, boons stack, every 20th floor ends in a Zone Boss, and the new depths stop wearing the old zone's candles.

### Added
- **Raid party formation (7 slots).** The hero and all allies now hold formation slots 1–7 — slot 1 is the front line, "the tank position"; slot 7 is the backline. Default order (front → back): Pet, Oathbound Knight, Hero, Silverstorm Sentinel, Oathbreaker Seraph, Gothic Grenadier, Crimson Cleric. Unhired members leave their slot empty.
  - **Raid rail HUD** (replaces the old ally cards): every fielded member shows **▲/▼ reposition arrows**, an **HP bar with numbers**, a **mana bar with numbers**, **level**, and a **live DPS readout** (HPS for the Cleric). Cards are click-through except the arrows, so the battlefield behind them stays clickable; a small-height media query keeps the rail tidy on short windows.
  - **The top-left health bar is now the whole party's combined HP.**
  - **Mana** for every member: regenerates continuously, each attack spends its class cost (tuned so attack cadence ≈ PT3 — haste buffs can now out-pace mana, a real resource decision).
  - **Members take damage and can fall.** Enemies engage the front-most living member, fight them down, then step over fallen/empty slots to the next (re-ordering the raid mid-fight instantly re-aims every foe). Fallen members show a FALLEN card and **revive at half health on the next floor**; hiring or leveling a fallen ally at the merchant also stands them back up.
  - **Slot-order aggro**, exactly: foe → slot 1 → slot 2 → … → slot 7, skipping empty and fallen slots (bosses included).
  - Ally HP scales with their level and depth; the Cleric now heals the **most wounded living member** (hero included) instead of only the hero.
  - Formation and wounded-ally state persist in the mid-run snapshot (save-compatible with PT3 saves — old snapshots load with the default formation).
- **Augment stacking.** Eldritch Boons can now be **re-drafted** — duplicates stack and their effects compound (multiplicative for damage/gold/speed/merchant boons, additive for the stat/crit/HP ones; Necromancy stays one-per-run). The pill row collapses stacks into a single chip with a **×N** count, and draft cards show an "OWNED ×N — STACKS" hint.
- **Zone Boss + Zone Cleared.** Every 20th floor's Tyrant is the **Zone Boss** (×1.75 HP, harder hits, larger frame, gold banner, boss-bar and floor-tag callouts). Slaying it fires the **"— ZONE CLEARED —"** fanfare and a bonus gold burst (×2.5) before the Boon draft and the descent into the next depth's map.

### Fixed
- **Old-zone decorations no longer haunt the new depths.** Torches and candles are fixtures of the original Sunless Gate art; from floor 21 on (Fungal Hollows and beyond) they are no longer rendered on the hand-built band art (this was the "candles in the new level" bug). Torch/candle glow follows the same gate.

### Notes
- Hero death still ends the run; allies falling is survivable — that's the tank game.
- Save key unchanged (`critical_elements_rogue_v1`); existing PT3 saves and shop levels keep working.
- `pt4_patch.py` — the deterministic PT4 builder: applies all 56 edits to the committed PT3 `index.html` with one-match assertions (chain: PT3 build → `pt4_patch.py`).
- File size 4.56 MB (was 4.55 MB). Hero feet fix from PT3 is untouched and verified present.

---

## [v26.12.23-PT3] — 2026-12-23

The first stage of the full 3D-style reskin: the whole cast now uses the rotation-rendered character packs from `tools/Character/3D`, and everyone actually *moves*.

### Fixed
- **Hero's feet sank 8px below the floor.** The Basic Hero frames carry 12px of transparent heel padding, so the hero's baseline landed at y=204 while the wall/floor junction sits at y≈197 (enemies and allies stand at 196). `drawHero` now compensates — the hero stands on the floor line like everyone else. The Necromancy pet had the same bug (feet at y=210) and is fixed with its new sprite's 20px heel pad.
- **Allies froze mid-attack forever.** The ally animation clocks (`animT`) were set to 0 on each attack but never incremented, so after the first shot every ally was stuck on attack frame 1 permanently. All six clocks now tick every frame.
- **No more runtime sprite mirroring.** Old foes faced right and were mirror-flipped at draw time (which also mirrored any asymmetric detail). Every enemy now ships in its native **west** rotation, so the flip code is gone entirely.

### Changed
- **Allies now have real frame-sequenced animations** (they were single sprites with a 1px fake bob before) and are reskinned from the 3D-style packs, each in the native **east** rotation:
  - **Oathbound Knight** — `Holy_Templar`: 12-frame idle, walk-cycle charge slam (12 frames, up-to-12px lunge).
  - **Silverstorm Sentinel** (was Elven Archer) — `Silverstorm_Frost_Defender`: 8-frame idle plus the pack's real **Icespear Lunge** attack; fires a new ice-shard projectile.
  - **Crimson Cleric** (was Wandering Bard) — `Crimson_Cleric`: 6-frame idle, cast-rise heal animation.
  - **Oathbreaker Seraph** (was Court Archmage) — `Crimson_Oathbreaker_Seraph`: 6-frame idle with wing motion; her arcane bolt is now crimson (glow + splash recolored).
  - **Gothic Grenadier** (was Dwarf Engineer) — `Gothic_Beastmaster`: 6-frame idle, windup-and-throw bomb animation.
  - **Pet** — `Shadow_Phantom`: a spectral minion (the old sepia-skeleton hack is gone); 6-frame idle and pulse attack.
  - Save keys (`archer`/`cleric`/`king`/`mage`/`engineer`/`necro`) are unchanged — saves, shop levels and snapshots keep working.
  - Formation re-spaced and re-layered (backline painted first, wider art accounted for): no more edge clipping or wings cutting through neighbours.
- **Enemies reskinned with west-facing 3D rotations** — real walk cycles play while they advance:
  - **Abyssal Creep** (was Dire Bat) — `Abyssal_Creature`, floating with a bobbing/tilting idle.
  - **Shadow Phantom** (was Rattling Skeleton) — `Shadow_Phantom`, glides toward the party.
  - **Gothic Warbeast** (was Gravecap Brute) — `Gothic_Warbeast`.
  - **Mutated Warbrute** (was Pit Orc) — `Mutated_Warbrute`.
  - Hurt/death frames are baked per foe (red-tint hurt ramp, sink-and-fade death).
- **Boss is now the Minotaur Chieftain** — sliced from the pack's 8-direction sprite sheets (row 2, west), 93px tall at 1:1 scale (no more 1.45× nearest-neighbor upscale), with idle/walk cycles and 6-frame death. The boss summon log now matches ("abyssal creeps pour from the dark").

### Added
- `pt3_patch.py` — the deterministic PT3 builder: generates all 3D-pack sprites (with LANCZOS downscale and per-canvas heel pads), applies every code edit with one-match assertions, and verifies all 175 sprites against committed pixel hashes (`pt3_hashes.json`). Chain: clean checkout → `pt2_patch.py` → `pt3_patch.py`.
- The built `index.html` is committed this time (PT2 shipped only the builder), so GitHub Pages serves the same build you play locally.

### Notes
- Enemy types, stats, drop tables and SFX (`die_*` keys) are unchanged — this is a pure art/animation/presentation patch. Saves are compatible.
- File size 4.55 MB (was 3.98 MB): 175 new frames in, 166 old keys out.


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

[Unreleased]: https://github.com/Kn-weather/Rogue-Tyrants/compare/v26.12.23-PT3...HEAD
[v26.12.23-PT3]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT3
[v26.12.23-PT2]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT2
[v26.12.23-PT1]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT1
