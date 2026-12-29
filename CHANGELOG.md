# Changelog — Critical Elements: Rogue Tyrants

All notable changes to this game are documented here.

**Versioning scheme (from v26.12.23-PT1 on):** calendar versioning with a patch counter — `vYY.MM.DD-PTn`, where the date is the day the patch ships and `PTn` is the patch number that day (PT1, PT2, …). A new day starts a new date. Earlier builds used internal `R#` revision labels; those entries are kept below for history. The current version always lives in `version.txt` in the repo root and in the game itself (town screen footer, Records snapshot, version badge).

---

## [v26.12.28-PT9] — 2026-12-28

**PT1.10 — achievement system** (the eleventh phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT8` at commit `01cb6fd`). Objective (plan, verbatim): *"Reward meaningful accomplishments and improve long-term progression."* The plan's eight suggested achievements all ship, each with everything the plan requires — permanent identifier, name, description, unlock condition, unlock timestamp, persistent save state and a combat-log notification — and the two integration surfaces are exactly the plan's: Records and the combat log.

### Added
- **Eight launch achievements, forever.** `first_tyrant` **The First Tyrant Falls** (any floor's phase-10 lord — the first boss of any kind), `first_biome` **The Sunless Gate Cleared** (the first biome's Zone Boss at Floor 20), `major_slayer` **Major Boss Felled** (any biome's midpoint milestone), `zone_slayer` **Zone Boss Felled** (any biome's floor-20 finale), `full_party` **A Full Company** (all five allies hired AND a companion answering — the complete seven-slot raid), `hero_resurrected` **Death Denied** (a living Cleric raises the fallen Hero at a floor boundary), `floor_50` **Fifty Floors Down** (the descend to Floor 50), `first_trophy` **Trophy Hunter** (the first claim on the PT1.9 shelf). All eight ride one engine in [SEC-15]: `ACHIEVEMENTS` (the ordered table), `awardAchv` (the exactly-once unlock: log line + toast + fanfare + immediate bank, the `awardTrophy` construction), `unlockAchv` (pure, idempotent — a re-event can never re-award, so no reload ever re-notifies) and `checkFullParty` (the complete-raid gate, checked at every hire, every summon and every run start/resume).
- **The achievement shelf in Records** — `ACHIEVEMENTS — n / 8` above the Trophy Shelf, on the same `.tr-slot` chassis (zero new CSS): unlocked slots gold-lit with name, description and unlock date; locked slots dimmed but **named and described** — the pursuit list is visible from the first delve. The how-to-play gains the achievements line.
- **The retroactive evidence scan** (`retroAchvScan`, at boot, import and backup-restore): past deeds pay from **banked evidence only, never a guess** — trophies prove the boss deeds and the first trophy (`zone_0` specifically proves the first biome), `bestFloor ≥ 50` proves Fifty Floors Down, a delve-history floor ≥ 2 proves the floor-1 Tyrant fell. `full_party` and `hero_resurrected` are live moments by design (no banked proof exists) — they unlock when next earned. One consolidated toast ("n achievements unlocked — past deeds remembered"), and because the unlocks persist, **reloading never repeats it** — an imported pre-PT1.10 save pays the same way, exactly once.
- **Six permanent regressions (A1–A6) in `tests/pt3_harness.py` (82 → 88 checks)**, all deterministic through the real code paths: **A1** the boss deeds unlock exactly once (real `spawnBoss`/`dealDamage`/`killEnemy`; the second Tyrant never re-awards; the Major pays with its trophy claim; the floor-20 Zone Boss pays both zone deeds; a re-victory leaves every timestamp untouched). **A2** A Full Company (five hires without a companion never unlock; the real `summonPet` completes the raid; a snapshot save + reload + resume never re-awards; a raid missing one hire stays locked). **A3** Death Denied (an ally-only raise never unlocks; the real `reviveParty` stands the Hero up at full HP with the Cleric's mana at zero; a second raise keeps the first timestamp). **A4** Fifty Floors Down (the merchant's **real Descend button** clicked at floor 49; the achievement line lands directly after the descend line; the next descend to 51 never re-awards). **A5** the retro scan through the **real boot path** (an injected pre-PT1.10 save boots to exactly its five provable achievements — `first_biome` unpaid without `zone_0`, the two live moments unpaid — one toast, 5/8 shelf, reload silent; tampered ids clamp; an import pays the imported trophies' deeds at one frozen moment). **A6** Records + notifications (8 dimmed-but-described slots at 0/8; the canonical amber log line with its `data-logtip` carrying name and unlock date; the toast; the shelf re-reads 1/8 with the slot lit; the how-to-play explains).

### Changed
- **No balance, layout, theme or character setting changed** — the eight achievement definitions are content (like `BIOME_BOSSES`), not tuning levers; the shipped PT8 numbers are untouched. `Meta.achievements` joins the profile save (keyed by the eight permanent ids → unlock timestamp), clamped on every load/import path by the new `clampAchievements` (the `clampTrophies` pattern — foreign/edited ids never reach the shelf). Save keys unchanged.
- Hooks ride the existing exactly-once constructions: the boss deeds sit in `killEnemy`'s boss branches behind `dealDamage`'s dead-guard (a second lethal hit on the corpse is a no-op, as ever); `first_trophy` follows the trophy claim; the raise rides `reviveParty`; Floor 50 fires on the merchant's descend (after the descend line, in reading order); `checkFullParty` rides the hire, `summonPet` and run-start paths.
- Three test-stability repairs in the suite, same assertions: **I1** re-scoped to count each kill's pickup line at its own moment (the achievement lines double the log traffic and would age the earliest line out of the 12-line tray before an end-of-sequence count); **I4**'s shelf selectors scoped to the TROPHY grid (Records now renders two grids on the same `.tr-slot` chassis); **T3**'s freeze assertion made race-free (`t1 === t0` compared two real `Date.now()` reads across the freeze call and flaked on a millisecond boundary — observed once on the pristine PT8 baseline and once this phase; the contract "consecutive reads under the freeze are identical" is what it always meant).
- Version stamps → `v26.12.28-PT9` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.10 header note in [SEC-01], the new `REPO_TREE` rows (the PT8 backup, the PT9 archive + patch notes + ship instructions), the [SEC-15] section descriptions (build titles + repo tree — achievements joined the services module), the 82→88-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.
- **One pre-existing repo-bookkeeping failure repaired** (the recorded baseline failure): the owner's PT8 apply deleted the consumed `v26.12.28-PT7_Planning_Entry_Drafts.txt` (the consume-and-delete workflow) but its `REPO_TREE` row stayed, so the pristine remote state failed the gate's DOCS TOC PAIR — the stale row is removed this phase and the tree map reads the real repo again.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `01cb6fd` recorded, working tree clean; `build.py --check` clean; the direct 82-check regression suite on the pristine release: **82/82 in four consecutive runs** (one earlier uncaptured run read 81/82 — the T3 millisecond-boundary race, unreproduced across those four runs and repaired above). `release_check` FAILED on the pristine remote state at DOCS TOC PAIR — **one pre-existing failure**: the stale `REPO_TREE` row for the deleted PT7 planning-drafts file (repaired this phase). Backup created before any edit (`tools/Backups/index_v26.12.28-PT8.html`, sha256 `b3e5bed2…`, byte-identical to the release).
- **Every new behavior proven live in a browser before the regressions were written** (the smoke probe: fresh-boot shelf render, all four boss deeds through real kills with re-kill no-ops, the full company through the real summon, the real raise with mana drain, the real Descend button to Floor 50, the retro scan through the real boot path with an injected pre-PT1.10 save, reload silence, tamper clamps, import — 12/12, zero console errors), then locked as the A-checks above.
- **Gates on the final release:** `python build.py --check` clean; `python tests/pt3_harness.py` — **88/88**; `release_check.py` all 9 checks (REGRESSIONS 88/88); selftest **20/20**; phase-4 polish **8/8** (S0 boots `v26.12.28-PT9`); the historical pt1 **12/12** and pt2 **21/21** suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); achievements ride the meta (never the run snapshot); pre-PT1.10 saves adopt the empty shelf and pay the retro scan once; tampered values clamp on every load path; the 88-check suite re-exercises the import guard/backup/replace/restore and the parked-delve paths on the exact release file — green.
- Environment note, reported per the rules: this sandbox session hit recurring file:// navigation stalls (the PT0 §2 class — page creation timing out at 30s and again at 60s), which killed three full-suite runs mid-stream and failed two real-time-dependent checks (R1b, R3) in one completed run; every one of those checks passed in the clean completed runs, and the final gate result is from a fully-completed 88/88 run.

### Notes
- **The retro scan pays evidence, not guesses**: a veteran with `zone_0` banked before this update logs in to find The Sunless Gate Cleared already theirs (with today's date); a player whose shelf is full finds six of eight done and earns the two live moments when next they happen. If the owner would rather everyone earn everything live, deleting the `retroAchvScan` call sites (boot/import/restore — three lines) is the whole change.
- **`first_tyrant` reads "any floor's phase-10 lord"** — the plan's "Defeat the first Tyrant" made widest: the first boss of any kind pays it (in practice the floor-1 Tyrant; for a veteran, the next boss they fell).
- The shelf slots reuse the trophy chassis deliberately — one look, two collections; the `ACHIEVEMENTS — n / 8` header keeps them distinct.
- Manual owner tests that remain (the plan's exit criteria): physical Android touch play — read the shelf by finger and watch a live unlock's toast (the automated A5/A6 cover the same flows headlessly at 1280×720; N4/N5 cover the Android viewports for the untouched UI).
- Version label: `v26.12.28-PT9` — the ninth patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.11 — final gameplay stabilization.** Not authorized until owner approval.

---

## [v26.12.28-PT8] — 2026-12-28

**PT1.9 — inventory, potions and trophies** (the tenth phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT7` at commit `efa86f6`). Objective (plan, verbatim): *"Introduce a lightweight RPG inventory."* The plan's four categories ship as designed — Consumables (health/mana potions) and Collectibles (Major/Zone Boss trophies) — and every forbidden neighbor stayed out: no equipment, no crafting, no trading, no rarity tiers, no durability, no loot tables (all remain in the plan's deferred-expansion list).

### Added
- **The raid satchel — consumable potions, run-scoped.** Bosses drop flasks into the satchel on death: the **everyday floor Tyrant rolls for one random flask** (`inventory.tyrant_drop_chance 0.35`, health/mana 50/50), **each biome's Major Boss guarantees one random flask** (`major_drop_chance 1.0`), and the **Zone Boss pays a health AND a mana flask together** (`zone_drop_hp/zone_drop_mp 1+1`) — every kill awards its drop **exactly once** (the hooks ride `killEnemy`'s boss branch behind `dealDamage`'s dead-guard, the same exactly-once construction as the chest bounty; a second lethal hit on the corpse is a no-op). The carry cap is **three of each per delve** (`stack_max`) — a drop at cap is declined aloud (the "shatters on the stones" log line + toast), never an overflow.
- **The potion dock — drink for the whole raid.** Two flask buttons (a red round-flask and a blue conical-flask, both game-icons.net `lorc/potion-ball` + `lorc/erlenmeyer`, plate-stripped and theme-recolored like the existing 71-icon set — now 73) ride the top of the combat-log tray: live counts, gray-out at zero, a one-time flash on a landing drop, and the canonical description on hover. Tap to drink: a **health flask restores half of every living member's max HP** (`potion_hp_frac 0.5`), a **mana flask half of their max mana** (`potion_mp_frac 0.5`) — hero, allies and companion alike; **the fallen stay fallen** (a potion is not a resurrection), and a use that would restore nothing (everyone already at full) is **refused unconsumed** with an explanatory toast, so a stray tap can never waste the raid's last flask. Pickups, refusals-at-cap and drinks all speak in the PT1.5 log vocabulary (amber pickup lines with the run clock, emerald/sky drink lines, muted shatter lines).
- **Boss trophies — persistent collectibles, exactly once per boss.** The first victory over each biome's **Major Boss** and **Zone Boss** claims its trophy (twelve in total, keyed `{major|zone}_{biome}` in `Meta.trophies` with the claim timestamp): announced in the log ("Trophy claimed: … — Records → Trophy Shelf"), toasted, and banked to the profile save the moment the kill lands. A re-victory — same run or a later delve — never re-awards. The **Trophy Shelf in Records** renders all twelve slots (owned ones gold-lit with the boss name and claim date; unclaimed ones dimmed but named, so the collection is visible from the first delve) under a `TROPHY SHELF — n / 12` header.
- **Six permanent regressions (I1–I6) in `tests/pt3_harness.py` (76 → 82 checks)**, all deterministic on the frozen clock through the real code paths: **I1** drops award exactly once per boss class (forced rolls through the real `spawnBoss`/`dealDamage`/`killEnemy`; the second lethal hit is a no-op; every pickup has its own line). **I2** the stack cap is enforced (satchel parked at 3/3: the Tyrant roll, the Zone pair and a direct `givePotion` are all declined aloud; neither count ever exceeds the cap). **I3** the flasks function (a health flask heals Hero 20%→70% and the 1-hp Knight exactly +half his bar; the fallen stay fallen; the zero-benefit use is refused unconsumed; the mana flask restores exactly +50% max mana to both; the dock's **real clicked button** drives `usePotion` with a gray-out at zero). **I4** trophies award exactly once (the Gate Warden's first kill claims `major_0`; a second delve against the same boss never re-awards — same timestamp; the Gate Zone Boss and the Fungal Major claim their own keys; the shelf renders 12 slots, 3 owned; the profile save carries the claims). **I5** saves stay compatible (a pre-PT1.9 save boots with the empty satchel and shelf; the floor-boundary snapshot round-trips the flask counts exactly; tampered state clamps on load — counts 99/−5 → 3/0, foreign trophy keys `fake_x`/`major_99`/`zone_5` dropped). **I6** no duplicate-item exploits (a drunk flask stays drunk across a boundary save + reload + resume, twice; a fresh delve starts empty — the satchel is run-scoped; an import replaces the shelf with the imported claims; two uses always move the count exactly twice).

### Changed
- `settings/balance.yaml` — one new group `inventory:` (`potion_hp_frac 0.5, potion_mp_frac 0.5, stack_max 3, tyrant_drop_chance 0.35, major_drop_chance 1.0, zone_drop_hp 1, zone_drop_mp 1`; declared in `build.py`'s `BAL_TYPES`/`BAL_GROUPS` first, per the R5 rule). **No existing balance value changed** — the cooldown economy, the charge curve, the shop curve, hero stats, crit, pets, attributes, chests, mana, the PT6/PT7 elite values and the rest are the shipped PT7 numbers. The seven inventory values are the phase's only new balance levers, each flagged for owner veto.
- `Run.inv` joins `serializeRun`'s snapshot (a parked delve resumes with the flasks it banked at the floor boundary; pre-PT1.9 snapshots adopt the empty satchel) and `Meta.trophies` joins the profile save (clamped on every load/import path by the new `clampInv`/`clampTrophies` guards in [SEC-14], the `clampAttrs` pattern applied to the new state). Save keys unchanged.
- The how-to-play gains the potions-&-trophies line (droppers, the dock, the drink effect, the run-scoped stake, the forever shelf); `README.md` gains the feature bullet and its current-version line.
- Version stamps → `v26.12.28-PT8` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.9 header note in [SEC-01], the new `REPO_TREE` rows (the PT7 backup, the PT8 archive + patch notes + ship instructions, the root-level PT7 planning-drafts file the owner's apply committed), the 76→82-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `efa86f6` recorded, working tree clean; `build.py --check` clean; the direct 76-check regression suite on the pristine release: **76/76**. `release_check` FAILED on the pristine remote state at DOCS TOC PAIR — **one pre-existing failure**: the owner's PT7 apply committed `v26.12.28-PT7_Planning_Entry_Drafts.txt` to the repo root undeclared (the recorded repo-bookkeeping class, repaired this phase by declaring the row). Backup created before any edit (`tools/Backups/index_v26.12.28-PT7.html`, sha256 `7adbf13b…`, byte-identical to the release).
- **Every new behavior proven live in a browser before the regressions were written** (the smoke probe: dock render + empty states, pickup/clamp/decline, exact drink math both flasks, dead-stay-dead, refusal, real-button click, all three boss-class drops, re-kill no-re-award, run-end reset, shelf render, snapshot round-trip, tamper clamps, old-format defaults — zero console errors across the whole session's browser runs), then locked as the I-checks above. The two new flask icons and the shelf were verified visually on rendered screenshots (owned vs unclaimed slots measured 1.35× luminance apart).
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 82/82**; selftest **20/20**; phase-4 polish **8/8** (S0 boots `v26.12.28-PT8`); the historical pt1 **12/12** and pt2 **21/21** suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 82-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. The satchel rides the run snapshot (never the meta), trophies ride the meta (never the snapshot); old saves adopt empty defaults and tampered values clamp on every load path — proven by I5/I6.

### Notes
- **Inventory tuning is seven values** (`balance.yaml inventory.*`), each one edit + rebuild: the drink strengths, the carry cap, the Tyrant drop chance, the Major guarantee and the Zone pair. The shipped numbers make the satchel a mid-delve resource decision (a full dock = six flasks ≈ three party-wide half-heals banked) without a healing economy the Cleric doesn't already own.
- **Run-scoped by design**: unused flasks are lost when the delve ends (retreat or death) — the roguelite stake the plan's "consumables can be used during a run" implies; trophies are the forever part. The satchel persists with the floor-boundary snapshot like gold and kills: quit mid-floor and the resume replays the floor from its start (the boss is back, so a dropped-then-lost flask can be re-earned — never duplicated, proven by I6).
- **The dock buttons use native hover titles, not `data-logtip`** — deliberate: the shared tap-tooltip engine consumes taps on `[data-logtip]` surfaces, and a flask tap must drink. The canonical descriptions ride on the pickup log lines (which are tappable) and the zero-benefit refusal toasts.
- Manual owner tests that remain (the plan's exit criteria): physical Android touch play — tap a flask mid-combat and read the Records shelf by finger (the automated I3/I4 cover the same flows headlessly at 1280×720; N4/N5 cover the Android viewports for the untouched UI).
- Version label: `v26.12.28-PT8` — the eighth patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.10 — achievement system.** Not authorized until owner approval.

---

## [v26.12.28-PT7] — 2026-12-28

**PT1.8 — biome-specific monsters and bosses** (the ninth phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT6` at commit `0452131`). Objective (plan, verbatim): *"Give every dungeon biome its own visual identity."* The plan's status read "Awaiting asset selection" — the selection was made from the repo's own `tools/Character` library with a visual inventory of every candidate pack (75 2D monsters, the Enemy_Animations_Set strips, 13 3D packs), and the roster below is the result; every model choice is listed for owner veto, each a one-line swap in the tables + a `tests/pt7_sprites.py` rerun.

### Added
- **Every biome fields its own standard-foe MODELS over the untouched stat chassis** — the plan's "standard enemies". The Sunless Gate keeps the original 3D bodies (the reference roster); from floor 21 the depths change face: the **Fungal Hollows** field the Fungal Myconid ("Sporeback Brute", 48px), the Bound Cadaver ("Rotshambler", 32px) and the Vampire Bat ("Sporebat", 32px); the **Frozen Hollows** the Ghastly Eye ("Rime Watcher", 32px flyer), the full-animation frost skeleton of the Enemy_Animations_Set ("Rime Phantom", 32px) and the Ice Golem ("Jotunn Brute", 48px); the **Ember Halls** the Pit Balor ("Forgeborn Brute", 48px), the Crimson Imp ("Cinder Imp", 32px) and the Fire Elemental ("Ember Wisp", 32px flyer); the **Void Sanctum** the Warp Skull ("Void Echo"), the Glowing Wisp ("Null Wisp", flyer) and the Pointed Demonspawn ("Rift Warbrute", 48px); the **Abyssal Court** the classic skeleton of the Enemy set ("Bone Courtier"), the Stone Troll ("Abyss Warden", 48px) and the Toxic Hound ("Deep Warbeast", 48px). **No stat, pool, weight or floor gate changed** — `BIOME_FOES` gained a `sprites` map per biome, `spawnEnemy` stamps the sprite key, `drawEnemy` dispatches on it (`e.sprite || e.type`), and the Gate's entries carry no map so the chassis keys stay (the untouched game's floors 1–20 are behavior-identical by construction). Two flavor names were re-fitted to their new models ("Frost Bat" → "Rime Watcher"; "Cinder Warbeast" → "Cinder Imp"); every other biome name already described the model now wearing it.
- **The elite champions — the plan's "elite variants", one per biome.** The first true foe of a wave may rise as the biome's champion, gated like the pools are: **phase 2 on** (a floor's opening wave is always clean) and **floor 5 up** — the early floors soften the roster on purpose (mushrooms ≥ 2, orcs ≥ 3), and the phase-4 S6 honest-run check caught why that matters: an ungated floor-1 champion (orc-chassis × 2.0 at fresh-hero damage) could wall the opening game, so the gate shipped in the same session, before release. The champions: **Nightstalker** (the fully-animated vampire of the Enemy set, 64px — the Gate), **Shrieker Matriarch**, **Hoarfrost Cyclops**, **Kiln Pyromancer**, **Null Watcher** and **Abyssal Ettin** (64px each). Elites ride the **orc chassis through declared multipliers** — `balance.yaml elites.hp_mult 2.0 / dmg_mult 1.25 / gold_mult 4.0 / spawn_chance 0.07` (one champion roughly every two floors from floor 5) — wear a **gold-trimmed HP bar** and an **aura in the biome's own effects color** (the BIOMES fx palette), announce in the combat log, count toward the phase target, and die on the normal targeting ladder. All four values are flagged for owner veto.
- **Dedicated Major Boss and Zone Boss models for every biome** — the plan's "do not substitute generic recolored bosses", replacing exactly what the owner's note called out ("the tinting used for the boss to indicate it currently, looks bad"). The PT5 sepia/hue identity tints are **retired**; every milestone slot is its own art: the Gate's Major is the **Crimsoncrest Warbrute** and its Zone finale keeps the **Minotaur Chieftain** (now dedicated to that biome); the Fungal pair is the **Plague Alchemist / Crimson Parasitic Horror**; Frozen the **Construct Golem / Icecrown Imperial Runeguard**; Ember the **Azure Ember Wraith / Bloodforge Abomination**; Void the **Abyssal Necromancer / Mutated Abyssal Guardian**; the Abyssal Court the **Minotaur Warbeast / Infernal Gothic Templar**. The four caster/wraith models ship as static single-rotation packs — their idle/walk are bob-synthesized with the established pt3 bat technique (they float). **Everyday floor Tyrants now wear the biome's zone model at scale 1.0** — no more Minotaur in a fungal cave — so each biome's finale is the apex of the Tyrant you fight all biome long. Scales, HP formulas, gold and the enrage state are unchanged.
- **470 new sprite frames** in the embedded pack (275 → 745), generated deterministically by **`tests/pt7_sprites.py`** (the pt3_patch lineage, committed as build history; rerunnable byte-stable): the 15 standard-foe sets, 6 elite champions and 11 boss models, every frame feet-anchored on the shared ground line (pad 6), hurt/death synthesized with the pt3 formulas where the source ships none, and the 3D boss renders palette-quantized (128–160 colors) to keep the pack lean — the pack grows 923 KB, index.html 5.07 → 6.03 MB.
- **Six permanent regressions (V1–V6) in `tests/pt3_harness.py` (70 → 76 checks)**, all through the real code paths on the frozen clock: **V1** the rosters — every biome dispatches its own models over the untouched chassis (19 spawn rows) and all 32 new sprite sets load as real images. **V2** the elite contract — HP exactly the orc formula × 2.0 (646 at floor 25), the strike passes exactly round(orc dmg × 1.25) (74/74, measured at the damageMember boundary), the bounty exactly × 4 (204/204), never flies, announces in the log. **V3** all 14 boss slots — sprite + scale + zone/major flags for everyday/major/zone across all six biomes. **V4** the identity tints are gone from the build (no PT5 sepia/hue milestone recoloring), the enrage flash stays, and the sprite dispatch is live. **V5** the elite roll gate — phase 1 and the early floors (to 4) open clean, a forced low roll at floor 25 fields the champion as the wave's first foe counting toward phaseTarget, a high roll fields none. **V6** the new fields are transient — `serializeRun` never persists sprite/elite (the save stays PT6-shaped), the save bytes reload clean, and a fresh floor-25 wave re-derives its biome sprites from the floor alone.

### Changed
- `settings/balance.yaml` — one new group `elites:` (`spawn_chance 0.07, hp_mult 2.0, dmg_mult 1.25, gold_mult 4.0`; declared in `build.py`'s `BAL_TYPES` first, per the R5 rule). **No existing balance value changed** — the cooldown economy, the charge curve, the shop curve, hero stats, crit, pets, attributes, chests and the PT6 mana values are the shipped PT6 numbers. The four elite values are the phase's only new balance levers, each flagged for owner veto.
- The boss summon line names the biome's own bat ("Sporebats pour from the dark!" in the Hollows) instead of the fixed "abyssal creeps"; the how-to-play gains the biome-roster/elite line; `README.md` gains the feature bullet and its current-version line.
- `src/assets/ASSETS.md` documents the full PT1.8 roster — per biome: the standard models with their embed sizes, the elite, the Major/Zone boss pair, the frame shapes, the ground anchors, the hitbox model (the click x-band + sprite bounds, unchanged) and the effects palette (the BIOMES fx colors the elite aura reads).
- Version stamps → `v26.12.28-PT7` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.8 header note in [SEC-01], the new `REPO_TREE` rows (the PT6 backup, the PT7 archive + patch notes + ship instructions, the sprite generator), the 70→76-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `0452131` recorded, working tree clean; `build.py --verify` VERIFIED (the owner's applied PT6 tree rebuilds the release byte-identically — 5,066,723 bytes); `build.py --check` clean; `release_check` **PASSED — all 9 checks, REGRESSIONS 70/70** on the pristine baseline (the first run took one miss of the documented PT0 §2 sandbox-load class — no results JSON on a byte-identical artifact; the direct harness run 70/70 and the immediate gate re-run all-green confirmed it environmental). Backup created before any edit (`tools/Backups/index_v26.12.28-PT6.html`, sha256 `aa68e32b…`, byte-identical to the release).
- **The asset selection, made with visual evidence:** every candidate pack inventoried (dimensions, frame counts, animation availability across all 23 3D packs) and reviewed on rendered contact sheets — 75 2D monsters described and matched to biomes, the 3D boss candidates ranked for boss-presence, the generated frames spot-checked at embed scale (two QA findings fixed before wiring: the muddy 16px "Decrepit Bones" skeleton was replaced by the Enemy set's fully-animated classic skeleton, and the final zone boss was re-quantized at 160 colors). The Werewolf_Berserker pack was evaluated and **rejected** — a free-sample render whose ~30px character reads as mud at boss scale; it stays unused.
- **Every new behavior proven live before the regressions were written** (the probe: 6 biome fields + 14 boss slots screenshotted, zero console errors across the whole session's browser runs), then locked as the V-checks above.
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 76/76**; selftest **20/20**; phase-4 polish **8/8** (S0 boots `v26.12.28-PT7`; the first polish run caught the ungated floor-1 elite stalling the S6 honest floor-1 clear — the floor-5 gate above is the fix, and the re-runs are green); the historical pt1 **12/12** and pt2 **21/21** suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 76-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. `sprite`/`elite` are transient enemy fields (never serialized; `serializeRun` picks its fields explicitly) and the wave re-derives them from the floor on spawn — proven by V6.

### Notes
- **The model roster is the phase's owner-facing decision** — every slot is a one-line swap: the `BIOME_FOES`/`BIOME_ELITES`/`BIOME_BOSSES` tables in [SEC-09.1] name the sprite prefixes, `tests/pt7_sprites.py` maps prefix → source pack, and any swap is an edit + rerun + rebuild. The unused-library alternatives (e.g. the Murky/Crimson Slaads, the Ettin/Grave Revenard elites, the Blood Monster/Demon_A bosses when their packs carry art) remain in `tools/Character` for future tuning.
- **Elite tuning is four values** (`balance.yaml elites.*`), each one edit + rebuild. The shipped 7% / ×2.0 / ×1.25 / ×4 makes a champion a ~one-in-fourteen-wave event worth ~4 waves of ordinary foe gold — deliberately a spectacle, not a wall.
- Manual owner tests that remain (the plan's exit criteria): physical Android touch play through a biome boundary (floor 20 → 21) and one elite champion fight (the automated V/L/N suites cover the same flows headlessly at 1280×720 and the phone viewports).
- Version label: `v26.12.28-PT7` — the seventh patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.9 — inventory, potions, and trophies.** Not authorized until owner approval.

---

## [v26.12.28-PT6] — 2026-12-28

**PT1.7 — mana economy balancing** (the eighth phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT5` at commit `4162035`). Objective (plan, verbatim): *"Eliminate excessive mana starvation without making resource management meaningless."* The plan's investigation ran first, on the unmodified PT5 build — a 24-cell live probe (raid levels 1/10/20/35/40/50 × base / Action Economy ×1 / Battle Hymn / the max stack) plus a hero crit-proc sweep — and the measurements named the cause before anything changed.

### Fixed
- **Attack speed was a broken promise — the structural starvation.** Every ally's attack cadence ticks faster under the Quickdraw perk (×1.75 at 3 ranks), the **Action Economy** boon (×1.5 per copy) and the **Battle Hymn** tavern buff (×1.35), but the flat 7/s mana regen never moved. Measured live on the PT5 build at the max stack (×4.725): the raid delivered only **21–41% of the cadence it paid for**, with **53–75% of frames ready-but-mana-short** — and no level escapes it (manaMax is a buffer; regen is the ceiling; level 50 measured the same collapse, i.e. long-run play permanently regen-gated). Even a single Action Economy draft starved the Seraph to **66% delivered / 30% starved frames** at level 1. **Ally mana regen now scales with the live attack-speed multiplier** — a hasted unit fights *and* breathes faster — so speed investments pay in full at every stack level, including future ones (the fix is scale-free). Post-fix probe: **0.0% starved frames in all 24 cells**, every unit at its promised cadence.
- **The Seraph quietly starved even in the untouched game** — the one unit whose base spend (16 mana / 2.2 s = 7.27/s) outran the 7/s regen, a −0.27/s bleed that gates her cadence and parks her bar too low for Arcane Nova in any long fight (at level 1 the bar empties in ~5 minutes; at level 50 in ~65 — the long-run exit criterion). Her bolt now costs **14 mana** (`characters.yaml mage.attack_mana`, 6.36/s — net +0.64/s at base, positive at every haste level under the scaled regen). Per-hit damage, the bolt formula and her splash are untouched.
- **The five `attack_mana` settings were wired to nothing.** `ALLY_MANA_COST` (which reads `characters.yaml`) existed as a dead constant while the combat loops hardcoded matching literals — an edit to any `attack_mana` would have changed nothing in gameplay. The Sentinel/Knight/Cleric/Seraph/Grenadier attack loops now read `ALLY_MANA_COST` directly: **one edit in `characters.yaml` moves the real combat math**, per the settings-first rule (values unchanged except the Seraph's 16 → 14).
- **The hero's crit boons were mostly dead** — the "other mana-consuming units" finding. At 6/s regen, a realistic 20%-crit build with **Crit Fireball** + **Vampiric Essence** drafted delivered only **~37% of crit procs** (measured: 30 of 80 crits procced anything over 120 s; at 100% crit, 7 of 400 — the boons silently stop when the bar runs dry). The original tuning break-even (nat-20-only crit, 4 clicks/s, both boons = 5.4/s vs 6/s) never accounted for crit-rate growth. The hero's regen doubles to **12/s** (`balance.mana.hero_regen`): measured post-fix, **~97% of crits proc** at 20% crit — while 50%+ crit rates and all-crit windows still drain and stay managed (no infinite proc machine; a 100%-crit window still delivers only a few percent — E3 proves the drain).

### Added
- **The `mana` balance group** (`balance.yaml`): `hero_regen: 12`, `ally_regen: 7` — declared in `build.py`'s `BAL_TYPES` first (the R5 rule), both referenced by `[SEC-09.4]` tokens. The ally rate is the *base* rate; the live multiplier is applied in code.
- **Six permanent regressions (E1–E6) in `tests/pt3_harness.py` (64 → 70 checks)**, all deterministic on the frozen clock through the real code paths: **E1** base sustainability — hero regen 12/s and ally regen 7/s measured live, every unit (Seraph at 14 included) sustains its full cadence over 300 s with zero starved frames. **E2** haste delivers — at the 4.725× stack the regen measures 33.07/s and every unit sustains its promised cadence, zero starved frames (the pre-fix collapse recorded here for history: 21–41% delivered). **E3** no infinite mana — Arrow Rain costs exactly 30 and refills only at the regen pace; the Cleric's resurrection debt still suppresses her heals under max haste (her recovery quickens — the scaled regen — but the full-bar gate holds); a 100%-crit fireball window still drains the hero's bar past half. **E4** the settings drive combat — `ALLY_MANA_COST` values equal the live mana deltas (Seraph bolt −14, Sentinel shard −8) and the specials still cost 30. **E5** long-run gameplay — a 900-s window at the max stack with a level-50 raid: zero starved frames, bars never collapse. **E6** the hero's crit-proc economy — ~all crits proc at a realistic 20% crit rate with both boons (was ~37% at the old 6/s).

### Changed
- `settings/characters.yaml` — `mage.attack_mana` 16 → 14 (the only roster value this phase; **no other character value changed**). `settings/balance.yaml` — the new `mana` group is the only addition; **no existing balance value changed** (the cooldown economy, the charge curve, the shop curve, hero stats, crit, pets, attributes, renown and market are the PT5 values). The hero-regen 12/s and the scaled ally regen are the phase's two deliberate balance moves — both flagged for owner veto, each a one-value edit plus rebuild.
- Player-facing copy teaches the economy: the how-to-play gains the "Mana is the raid's breath" line (attacks spend mana, the bar refills faster while hastened, the big spends are the real decisions) and `README.md` gains the feature bullet.
- Version stamps → `v26.12.28-PT6` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.7 header note in [SEC-01], the REPO_TREE rows for this update (the PT5 backup, the PT6 archive + patch notes + ship instructions), the 64→70-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.
- **Repo bookkeeping** (pre-existing failure, recorded at phase start): the owner's PT5 apply moved both `PT4_SHIP_INSTRUCTIONS.md` and `PT5_SHIP_INSTRUCTIONS.md` from the repo root into `tools/Docs/`, but `REPO_TREE` still declared them at the root — the DOCS TOC PAIR gate failed on the pristine baseline (`PT4_SHIP_INSTRUCTIONS.md: declared in REPO_TREE but missing from the tree`). Both rows are repointed to their real `tools/Docs/` locations, and PT6's ship instructions are declared there directly, matching the owner's actual workflow.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `4162035` recorded, working tree clean; `build.py --verify` VERIFIED (the owner's applied PT5 tree rebuilds the release byte-identically — 5,064,257 bytes); `build.py --check` clean; `release_check` FAILED on the pristine remote state at DOCS TOC PAIR — the two stale root-level ship-instruction rows above (the only pre-existing failure; repaired this phase). The 64-check regression suite run directly on the pristine release: **64/64**. Backup created before any edit (`tools/Backups/index_v26.12.28-PT5.html`, sha256 `1c1d94f7…`, byte-identical to the release).
- **The drought, proven live before the fix** (the 24-cell probe + hero sweep on the unmodified PT5 build, zero console errors): base — every unit 97.9–100% of cadence (the Seraph's slow bleed visible only at level 1: 99% / 0.3% starved); Action Economy ×1 — Seraph 66–96% / up to 30% starved, Sentinel 72–98%, Grenadier 76–99%, wolf 72–94%; Battle Hymn — the same gradient; the max stack — **every unit 21–41% delivered, 53–75% of frames starved, at every level**; the Cleric alone immune (her heal cadence is deliberately not speed-scaled — the design confirmed rather than changed); the hero's crit procs 2–37% delivered. All numbers in `tools/Docs/v26.12.28-PT6_PATCH_NOTES.md`.
- **The fix, proven live after** (the identical probe on the new build): 0.0% starved frames in all 24 cells, base behavior byte-identical (the multiplier is 1.0 there), and the hero's proc delivery 37% → **97.5%** at 20% crit while 50–100% crit windows still drain — zero console errors across all 30 probe cells.
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 70/70** in **seven green runs of nine** on the exact release file (two runs took single misses of the documented PT0 §2 sandbox-load class — back-to-back browser-suite load, the artifact byte-identical between green and failing runs, immediate re-runs green both times); selftest **20/20**; phase-4 polish **8/8** (S0 boots `v26.12.28-PT6`); the historical pt1 suite **12/12**, and the pt2 suite **21/21** after two intermittent R3 misses against its byte-identical pinned archive (sha256 `fe04b117…`, the exact bytes R5/R6 certified — the PT0 §2 timing class on an unchanged artifact; immediate re-runs green).
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 70-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. Mana was never serialized beyond the run snapshot's `allyState`/`heroMana` fields (unchanged shape); no save, layout, art or theme value changed.

### Notes
- **What was considered and not implemented** (the plan's "do not implement all proposed solutions automatically; first identify the cause and compare alternatives"): **Sentinel improved regeneration** — unnecessary, she is base-sustainable (+1.29/s) and the scaled regen keeps her positive at every haste level; **Grenadier increased reserves** — a buffer only, which fails the long-run criterion by construction (the level-50 probe proved buffers don't save stacked raids); **a golden-d20 temporary mana-regen buff** — a band-aid on a structural cliff that also reshuffles the gd20 pool weights, a gameplay change beyond the fix. The scale-free regen fix makes all three moot; each remains available as a future tuning lever now that `mana.ally_regen` / `mana.hero_regen` are settings.
- **Damage scaling preserved** (the plan's exit criterion): no per-hit formula, multiplier or crit value changed — the only DPS change is cadence restoration (starved units fighting at their designed rate again), which is the phase's objective. The Seraph's cost cut changes her sustained cadence from regen-gated (~96%) to full — flagged for owner veto with the two regen values.
- **The Cleric under haste:** her heal cadence is still not speed-scaled (by design — heals shouldn't race), so haste now also means a faster resurrection-debt recovery (her regen scales). The full-bar oath gate itself is unchanged and regression-proven (E3).
- Manual owner tests that remain (the plan's exit criteria): physical Android touch play of a hasted raid (the automated E-suite covers the same flows headlessly at 1280×720).
- Version label: `v26.12.28-PT6` — the sixth patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.8 — biome-specific enemies and bosses.** Not authorized until owner approval.

---

## [v26.12.28-PT5] — 2026-12-28

**PT1.6 — the D&D attribute system** (the seventh phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT4` at commit `80f6115`). Objective (plan, verbatim): *"Introduce meaningful character-building decisions."*

- **Four true attributes — STR, DEX, CON, CHA (10–20), one persistent build.** The hero's scores live in the profile save (`Meta.attrs`), seed every delve's run stats, and stack with the in-run `multiclass`/`titan` boons exactly as before. STR lifts click damage, DEX the crit range, CON max HP and stun resist, CHA the merchant's discount — the hooks were already in the combat math; the scores were just hardcoded 10.
- **Character creation at the first Dungeon Master meeting** — his character sheet opens with **8 points**; every **even hero level first reached** pays **+1 more** (a high-water ladder that counts boon-boosted levels, banked through the real draft handler and at run end); the **lifetime cap is 20 granted points** (maxing all four would need 40 — the plan's "set number of allowable attribute upgrades"). The sheet reopens at any later meeting while points wait. In-window respec is allowed down to the floor of 10.
- **The Dungeon Master moves to the phase-9.5 boundary.** The old 46 s wander-timer is gone: he now stands once per floor between phase 9 and the Tyrant — allocation sheet first when points are waiting, then the d20 check, then the boss spawns as the veil falls. His modal shows the live attribute strip, and every check rolls the **true modifier of the attribute it names**.
- **The 'INTISH' ("Lore") pseudo-attribute is removed** (the plan's lore investigation: it was never a real stat — two encounter choices displayed "Lore" while secretly rolling CHA). Both now name **CHA**; the roll math is byte-identical.
- **Save/load**: the build persists with the profile, **clamped on every path** (load, import, restore — scores 10–20, grants ≤ the lifetime cap, spent never above granted); parked delves re-apply any allocation granted since their snapshot via a new `attrBase` snapshot field; old-format saves adopt the default sheet (all 10s, unbuilt).
- **Balance settings**: new `attributes` group (`max_score`, `initial_points`, `milestone_levels`, `lifetime_cap`, declared in `build.py`'s `BAL_TYPES` first); the obsolete `dungeon_master.first_event_s` is retired. No existing balance value changed.
- **Regressions**: six permanent checks (A1–A6) join `pt3_harness` — allocation works; point limits cannot be bypassed; scores never exceed 20 (tampered-save clamp); level-up points awarded correctly; attribute state saves and loads; the DM uses the correct modifiers. The suite is **64 checks**.
- **Repo bookkeeping** (pre-existing failure, recorded at phase start): the owner's PT4 push deleted 5 preview PDFs and 5 consumed planning drafts, but `build.py`'s `REPO_TREE` still declared them — the DOCS TOC PAIR gate failed on the pristine baseline. The 11 stale rows are retired; from this phase on the planning entry drafts ship as bundle-root files (not repo files) to match the owner's consume-and-delete workflow.

---

## [v26.12.28-PT4] — 2026-12-28

**PT1.5 — combat log improvements** (the sixth phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT3` at commit `6f872e6` — PT1.4, the wolf-portrait verification, closed owner-side with **no build**, its "reported fixed" confirmed across desktop, both Android orientations, the merchant and the raid HUD, so PT3 is the code baseline). Objective (plan, verbatim): *"Improve player understanding of temporary effects and character progression."* The plan marked the phase "Reported fixed; verification required" — the verification-first probe on the unmodified PT3 build proved the report wrong on five of six surfaces, and the fixes below close every gap against the plan's required-event list.

### Added
- **The canonical log vocabulary** (`[SEC-15]`): three helpers — `logBuffApplied(buff, source)`, `logBuffExpired(buff)`, `logBoon(aug, stackN)` — are now the ONE way a buff or boon event speaks, so **name, effect, duration and source read identically no matter which surface granted the effect**. Buffs land emerald, curses red (`CURSES`-checked), expirations muted, boons prismatic — the colors are part of the vocabulary.
- **The five previously-silent surfaces now log** (the plan's "Buff applied: Name, Effect, Duration, Source", proven absent live on the PT3 build before the fix): tavern buffs at run start (each announced after the descend line, in order), the Dungeon Master's **win buffs** ("· the Dungeon Master's favor"), his **curses** ("· the Dungeon Master's curse", red), the **golden d20** pickup (now carrying its source — the old line had name/effect/duration but said nothing about where it came from), and the **Knight's Shield Wall** (the canonical entry replaces the ad-hoc special line, keeping the flavor in its source label "· the Knight's oath"; the golden d20's full-heal branch gets its own line — it never was a buff).
- **Buff expiry notifications** (the plan's "Buff expired: Name + Expiration notification" — previously the buffs array was filtered in dead silence): every expiration logs `<icon> <b>Name</b> wears off (effect).` — one entry per fallen buff, fired from the same `updateRun` tick that removes it.
- **Boon entries with effect and stack count** (the plan's "Boon acquired: Name, Effect, Stack count" — the old line was name-only, and re-drafting the same boon three times produced three byte-identical lines): each draft now logs `Boon taken: <Name> — <canonical desc> · stacks ×N`, so a re-draft reads as what it is — the stack growing (distinct entries by construction, one trailing period).
- **Run-clock timestamps** (the plan's "readable timestamps or event ordering" — taken, not or): every entry carries a `m:ss` stamp since the delve began (`Run.startedAt`, resume-consistent), rendered as a small mono prefix. Stamps never run backwards down the tray.
- **Duplicate-message protection** (the plan's "Avoid duplicate messages"): `logLine` merges a consecutive identical entry into ONE line with a **×N badge** and a refreshed timestamp — a back-to-back re-grant reads "Action Surge — … ×2", never two identical lines. Interleaved events keep their own lines (no false merges).
- **The shared tap/click tooltip** (`[SEC-03.5]`, the plan's "Support tooltip interaction on desktop and mobile"): one delegated listener serves every `data-logtip` element — log entries, buff chips and boon chips — showing a small fixed-position card with the canonical description; the next click anywhere (or 5 s of quiet) dismisses it. The hook attribute is **`data-logtip`, deliberately NOT `data-tip`** — `data-tip` is the menu bar's own hover-hint namespace, and the phase's first implementation hijacked it (capture-phase stopPropagation ate every menu-button click); the suite's own N2/N3/N4 caught it within the session, before any release, and the rename leaves the menu bar untouched. Buff and boon chips moved from the native `title` (which never fires on touch) to `data-logtip`; the boon pill keeps its hover/tap flyout, and tapping a chip inside the flyout no longer snaps it closed.
- **Six permanent regressions (L1–L6) in `tests/pt3_harness.py` (52 → 58 checks)**, all deterministic on the frozen clock through the real code paths (`dmResolve`, `clickGD20`, `triggerSpecial('king')`, the real draft-modal handler, real click and real touch `page.tap`): **L1** the applied entry — name, effect, duration AND source on all five granting surfaces, curse red, canonical `data-logtip`. **L2** expiry — the 6 s wall expires with its own line while the 25 s surge lives, then the surge expires; the list empties. **L3** the boon entry — effect + stack count (×2, ×3 as the same boon re-drafts), distinct entries, single period. **L4** duplicate protection — consecutive identical grants merge (×2 badge), an interleaved grant stays separate, and the **12-line cap holds under a 200-line flood** (the plan's "preserve existing combat-log performance"). **L5** timestamps — m:ss on every entry, monotonic, a merged repeat refreshes its stamp. **L6** tooltips **on desktop AND mobile** — click/tap a log entry, buff chip or boon chip → the shared tooltip with the canonical description, dismissed by the next click, flyout stays open (real taps on the 412×915 touch context). PT0's recorded coverage gap ("no dedicated combat-log buff/boon-entry check yet (PT1.5)") is closed.

### Changed
- `settings/` untouched — **no theme, character, balance or layout value changed** (the phase is presentation and vocabulary; every number is the PT3 value).
- Player-facing copy teaches the log: the how-to-play gains the combat-log line (buffs land with effect/duration/source and wear off aloud, boons log effect and stack count, tap anything marked to read it) and `README.md` gains the same feature bullet.
- Version stamps → `v26.12.28-PT4` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.5 header note in [SEC-01], five new `REPO_TREE` rows (the PT3 backup, the PT4 archive + release, both PT4 docs), the PT3 patch-notes row retired from its "— this update" wording, the 52→58-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `6f872e6` recorded, working tree clean; `build.py --verify` VERIFIED (the owner's applied PT3 tree rebuilds the release byte-identically — 5,042,697 bytes); `build.py --check` clean; `release_check` **PASSED — all 9 checks, REGRESSIONS 52/52** on the pristine baseline (run with the phase's own backup file temporarily outside the tree so the pristine gate read the owner's exact state; declaring its `REPO_TREE` row is this phase's normal deliverable). No pre-existing failures. Backup created before any edit (`tools/Backups/index_v26.12.28-PT3.html`, sha256 `5b860cf2…`, byte-identical to the release).
- **The gaps, proven live before the fix** (pre-change probe on the unmodified PT3 build, zero console errors): the tavern chip appeared with no log entry; the DM's Action Surge chip appeared with no log entry; Wary Foes landed silently; the gd20 line lacked a source; after a 180 s travel every buff vanished without one notification; three "Boon taken: Dual Wielder." lines sat byte-identical with no effect and no stack count; chips were `title`-only and log lines had no tooltip at all.
- **Every new behavior proven live after the fix** (post-change probe): all five surfaces log the four fields; each expiry announces; the boon trio reads ×1/×2/×3 with the effect; consecutive duplicates merge (×2 on both the applied and the expiry line); stamps tick 0:00 → 3:00 across a travel; the tooltip answers a click on log line, buff chip and boon chip (flyout open) and a real **tap** on the 412×915 phone context — desktop and touch, zero console errors on both.
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 58/58** (three green runs on the exact release file); selftest **20/20**; the historical pt1 (12/12) and pt2 (21/21) suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 58-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. The log is DOM-only and buffs were never serialized (`serializeRun` picks its fields explicitly); no save, balance, layout, art or theme value changed.

### Notes
- The plan's "Maintain readable timestamps or event ordering" ships as **both**: the fading newest-at-bottom ordering is unchanged, and the run clock adds absolute context (a 2-minute-old buff vs one that landed this wave).
- The DM modal's own result text ("SUCCESS — the favor of the dice") is unchanged by design — the buff's identity, effect, duration and source now live in the log entry and the chip tooltip, one vocabulary everywhere.
- Manual owner tests that remain (the plan's exit criteria): physical Android tap play — read a buff chip tooltip and a log-entry tooltip by finger (the automated L6 covers the same flows headlessly on the 412×915 touch context; N4/N5 cover the Android viewports for the untouched UI).
- Version label: `v26.12.28-PT4` — the fourth patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.6 — D&D attribute system.** Not authorized until owner approval.

---

## [v26.12.28-PT3] — 2026-12-28

**PT1.3 — Chest targeting and the passive framework** (the fourth phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT2` at commit `1714ca9` + the planning-doc update `1d283f6`). Objective (plan, verbatim): *"Correct chest targeting and establish reusable passive-ability infrastructure."*

### Added
- **The Mimic — the owner's "chest monster", real.** The plan's targeting priority names three tiers (living hostile enemies → hostile Mimics → reward chests when ordinary combat is complete); the Mimic tier did not exist in the game, so the ladder had nothing to govern. A share of the wave's 1-in-26 chest rolls now spawns a **Mimic** instead of a plain chest — `balance.yaml chests.mimic_share` (**0.35**, one edit retunes it; declared in the R5 `BAL_TYPES` schema as `num`). The Mimic is a full hostile that wears the chest's own art blood-tinted (`[SEC-09.1]` foe entry, `[SEC-12]` renderer: idle/hurt/destroyed chest frames, a lumbering rock as it walks, the generic telegraph flash + HP bar), **walks in with the wave, bites the raid line, counts toward phaseTarget**, and on death **bursts into the destroyed-chest frame paying the exact chest bounty** — the hoard it swallowed. The spawn announces itself in the combat log ("Something lurches in with the wave — a chest with teeth…"); the how-to-play teaches it.
- **The targeting ladder — one helper, every auto surface** (`[SEC-09.4]`): `frontHostile(r)` serves tiers 1→2 (the front-most ordinary foe wins; a Mimic is targeted only when no ordinary foe stands), `eligibleChest(r)` is tier 3. The Grenadier's bombs, the companion's bites, the Sentinel's and Seraph's auto-bolts (they share `updateAllies`'s front), and the chest-eligible specials (**Cluster Bomb**, **Companion Surge**) all target through it — with a Mimic standing, everything hits the Mimic before any chest; the chest is engaged only when ordinary combat is complete. The hero's own clicks stay positional (a Mimic is an enemy — click it anywhere). This is the plan's Part A requirement list: Grenadier attacks eligible chests ✓, companion attacks eligible chests ✓ (both proven per tier), rewards granted exactly once ✓ (`hitChest`'s dead-guard + `dealDamage`'s dead-guard; `chestBounty()` is now the ONE shared hoard formula for a cracked chest and a slain Mimic), destroyed chests never block progression ✓, dead/unavailable units handled ✓.
- **The passive-ability framework (the plan's Part B)** in `[SEC-09.2]`: a `PASSIVES` registry — one entry per passive: `{ id, owner, when(r), fire(r), icd }` — ticked every combat frame by `updatePassives()` before the units act. The distinction is now architecture: **active** abilities (the six class specials + the charged strike) are player-triggered on explicit cooldowns with buttons in the party HUD; **passives** are automatically triggered, condition-based, optionally on an internal cooldown, and never manually activated. The owner gate never ticks a passive for the fallen or unhired. Per the plan's deferred-development ruling, **no new class passives ship** — the expansion plugs into this registry in its own milestone. The framework is proven live by the migrated **Cleric's oath triage** (see Changed) and testable headlessly through a new `RT.passives` harness probe (`register`/`unregister`/`list` — no gameplay code reads it).
- **Six permanent regressions (M1–M4, P1–P2) in `tests/pt3_harness.py` (46 → 52 checks)**, all deterministic on the frozen clock with direct `updateRun` pumps: **M1** the full ladder three consecutive runs (the plan's "passes repeatedly") — foe+Mimic+chest up: the bomb and the companion's bite take the FOE and the chest is untouched; foe gone: both take the MIMIC, chest untouched; Mimic gone: the bomb takes the CHEST (`txChest`). **M2** the Mimic lifecycle — spawns hostile, walks, bites the raid line, dies to damage, counts toward the phase, pays the chest bounty exactly once. **M3** rewards exactly once — a chest hammered past death (5 hits incl. post-kill), the bomb's double-hit on a 1-hp chest, and two lethal hits on a Mimic each pay exactly ONE bounty (gold deltas compared to the formula). **M4** no soft-lock — a destroyed chest never blocks the anti-softlock; a live chest waits by design (PT2's R3) and the player's click always opens it and the phase advances; a dead Grenadier leaves the companion cracking alone; a fully-fallen party with a live Mimic ends the run (no hang). **P1** the passive contract — a synthetic probe passive proves the condition gate, the 2 s internal cooldown, the owner gate (a dead owner never ticks) and unregistration, plus the shipped `cleric_triage`: releases at full mana, holds while the debt lasts, never ticks for a dead Cleric. **P2** the actives remain functional on the ladder — all six specials cast without error; Cluster Bomb takes the Mimic (never the chest) while it stands; Shield Wall lands; volley/nova hurt the Mimic. PT0's recorded coverage gap ("no Mimic-targeting check yet") is closed.
- **R3b hardened with evidence, not weakened** (the plan's intermittent-failure rule): the check's read (`!Run.chest || Run.chest.dead` after 8 real seconds) flaked once when a LATER wave's 1-in-26 chest roll legitimately spawned a new chest inside the window — the crack itself was proven deterministic by a 5-run evidence probe (the original chest dead in 5/5, gold == exactly one bounty each time, phase advancing normally). The check now holds the chest-under-test **by identity** from setup and asserts THAT chest's death — which is what its name has always meant. The 1-in-26 roll is template DNA predating PT1.3 (the Mimic split makes the false-fail strictly less likely, re-labeling 35% of those rolls as Mimics, which never trip the chest read).

### Changed
- **`settings/balance.yaml`** — one new group `chests:` with `mimic_share: 0.35` (the only balance value this phase adds; **no existing balance value changed** — the cooldown economy, the charge curve, the shop curve, hero stats, pets, renown and market are the PT2 values). Declared in `build.py`'s `BAL_TYPES` first, per the R5 rule.
- **The Cleric's resurrection mana-debt release migrated into the passive framework** — the inline block in `updateRun`'s ally loop (`if (m.resLock && m.mana >= m.manaMax) …`) is now the shipped `cleric_triage` passive: same condition, same effect, same frame (the framework ticks after mana regen, before `updateAllies` reads the lock), now reading through the same reusable registry every future passive uses. Behavior-identical by construction and by regression (P1).
- `beginPhase`'s chest roll resolves chest-or-Mimic through the tokenized setting; `hitChest` and the Mimic's death share the one `chestBounty()` formula (previously the chest math lived inline in `hitChest` — same numbers, one place now).
- Player-facing copy: the how-to-play gains the Mimic line ("Some 'chests' bite… your Grenadier and companion turn on it automatically once the ordinary foes are down") and the active-vs-passive distinction in the abilities line; `README.md` gains both, plus its current-version line.
- Version stamps → `v26.12.28-PT3` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.3 header note in [SEC-01], five new `REPO_TREE` rows (the PT2 backup, the PT3 archive + release, both PT3 docs), the PT2 patch-notes row retired from its "— this update" wording, the 46→52-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `1d283f6` recorded (owner's PT2 push + the planning-doc update), working tree clean; `build.py --verify` VERIFIED (the owner's applied PT2 tree rebuilds the release byte-identically — 5,033,503 bytes); `build.py --check` clean; `release_check` **PASSED — all 9 checks, REGRESSIONS 46/46** on the pristine baseline (run with the phase's own backup file temporarily outside the tree so the pristine gate read the owner's exact state — the DOCS TOC PAIR failure that appears the moment `tools/Backups/index_v26.12.28-PT2.html` exists is the declare-first rule doing its job; declaring the row is this phase's normal deliverable). No pre-existing failures. Backup created before any edit (`tools/Backups/index_v26.12.28-PT2.html`, sha256 `5c11d5a1…`, byte-identical to the release).
- **Every new behavior proven in a live browser before the regressions were written** (a functional probe: ladder tiers 1→2→3 with bomb-target and pet-bite assertions, the Mimic lifecycle, the exactly-once bounties, the soft-lock matrix, the passive contract, the six specials — zero console errors), then locked as the M/P checks above. A probe-side ordering lesson became a design confirmation: casting Arrow Rain before Cluster Bomb killed the floor-1 Mimic first — and the bomb correctly fell through to the chest tier (the ladder working; P2 now casts the bomb first, on a fresh field).
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 52/52** (three green runs on the exact release file — the plan's "chest-targeting regression passes repeatedly" exit criterion, with M1 itself running the ladder three times per run); selftest **20/20**; phase-4 polish **8/8** on the new build (S0 boots `v26.12.28-PT3`); the historical pt1 (12/12) and pt2 (21/21) suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 52-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. The Mimic is transient combat state (never serialized; `serializeRun` picks its fields explicitly) and `FOES` gained a key with no save footprint; `chests.mimic_share` is a build-time token with no runtime read of the settings.

### Notes
- **The live-chest semantics are unchanged by design** (PT2's R3 decision, re-proven by M4): a live chest waits for the player's click or the auto-crack — the anti-softlock advances the moment it is destroyed/opened. A chest never blocks progression once destroyed, and the click that opens it is always available (the plan's "no progression soft-lock").
- **Mimic tuning is two values:** `chests.mimic_share` (0.35 of chest rolls — a Mimic appears on ~1.3% of waves, ~13% of floors, matching the chest's reward-event rarity; one edit in balance.yaml, rebuild) and the foe entry itself in `[SEC-09.1]` (hp/dmg/spd/atk formulas, same shape as every other foe). The bounty is deliberately the chest formula, not foe gold — the Mimic IS the chest, hostile.
- Manual owner tests that remain (the plan's exit criteria): physical Android touch play against a Mimic + chest field (the automated M/P suites cover the same flows headlessly at 1280×720; N4/N5 cover the Android viewports for the untouched UI).
- Version label: `v26.12.28-PT3` — the third patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.4 — wolf portrait and visual verification.** Not authorized until owner approval.

---

## [v26.12.28-PT2] — 2026-12-28

**PT1.2 — Charged attack responsiveness** (the third phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT1` at commit `b72b3d9`). Objective (plan, verbatim): *"Make quick attacks and charged attacks reliably distinguishable."*

### Fixed
- **A 450 ms hold still armed the charge** — the old 240 ms arm threshold violated the plan's timing table (100/200/450 ms must be quick attacks; the threshold candidates are 500/800/1500 ms). The threshold now lives at **500 ms** (`balance.yaml charge_attack.arm_ms`), with the wind-up trimmed 1.35 s → 1.0 s so **full charge lands at exactly a 1.5 s total hold** — the owner's "1.5 sec hold to charge attack" note, and the phase-4 S4 cadence, preserved. One edit in `balance.yaml` switches the timing candidate; every surface follows.
- **Quick attacks waited for the release.** While the charged strike was ready, the quick swing only fired on pointer-up (the input was deferred exactly when the player was watching for it); during the 90 s cooldown the same tap fired instantly on press — an asymmetry nobody had named. **Every press is now acknowledged immediately: the quick swing fires on the press itself** (a hold simply continues from that opening swing into the wind-up), and a release below the charge floor only fires when the opening swing was throttled away — a deliberate tap never lands nothing, and a quick tap can never fire twice. Measured headless (phase-4 S1, 30 real taps): **tap-to-visible mean 51.0 → 11.7 ms, p95 63.0 → 13.2 ms** — the plan's provisional ≤50 ms tap-ack target, which MISSED at PT0, is now met on desktop headless.
- **No full-charge indicator existed** — the ring brightened continuously but nothing marked MAX. At full charge the ring now switches to gold-glow, a **second pulsing halo ring** appears, the readout flares **"MAX!"**, and a one-time **FULL CHARGE** float + audio cue fires (exactly once per hold).
- **The charge was invisible before the threshold.** From 200 ms into a hold (charge ready) a faint telegraph ring now grows toward the threshold — the hold is acknowledged and the player can see the charge approaching; taps quicker than 200 ms see nothing (rapid clicking stays visually clean).

### Added
- **The explicit charge state machine (the plan's six states)** — `idle → pressed → charging → fully charged → released`, with the 90 s cooldown as the quick-only input window. `Run.hero.chargeState` carries the live state (transient, never serialized); the tick in [SEC-09.4] arms at the threshold, fills to full and fires the cue; [SEC-16] owns the transitions. A second press during a live hold (two-finger) is a plain swing that preserves the original hold's clock — the machine never stacks.
- **Interruption = safe cancellation, everywhere.** `chargeCancel()` — no attack, no cooldown, nothing stuck — now serves touchcancel, **pointercancel**, **window blur** (the release the page never sees), **the tab hiding** (visibilitychange), mid-hold stun (existing) and hero death (new — a dead hero can no longer arm the pose from a lingering press). A **release outside the canvas** resolves through the existing window-level mouseup/touchend listeners (now proven by test, not assumed).
- **Eight permanent regressions (C1–C8) in `tests/pt3_harness.py` (38 → 46 checks)** — and they are **deterministic by construction**: the exact timing table (100/200/450/500/900/1500 ms) runs on the **frozen clock** (`RT.time.freeze()` pins `now()` — the state machine's only time source — and `travel()` advances it in exact steps; a manual `updateRun` pump builds the charge in exact quarters). The old R2 flake class — a wall-clock sleep oversleeping past the threshold under load (PT0 §2's evidence) — is structurally impossible: only the machine's clock matters and it is pinned. Real mouse events still drive every gesture. C1 the quick table; C2 the charge table + the full-charge cue; C3 rapid clicking (zero accidental charges, 1 damage per accepted tap); C4 touch/pointer-cancel + fresh next tap; C5 release outside the canvas (strike fires, nothing sticks); C6 blur; C7 stun; C8 the never-stacks rules. **R2 rewritten** to the new certified behavior (120/350 ms = plain press-fired attacks with generous real-time margins; 800 ms = charged strike + cd).
- **Phase-4 harness updated to the new input contract** (the PT0-predicted suite touch): S1's per-gesture pipeline now classifies the press-fired swing (attack between mousedown and mouseup) and measures press→acknowledged; S4 asserts the opening press swing + the release-fired strike separately (a fumbled opening swing is tolerated by design); S2's damage-integrity counts are unchanged and green.

### Changed
- `settings/balance.yaml` — `charge_attack.arm_ms` 240 → 500, `charge_attack.windup_s` 1.35 → 1.0 (the threshold evaluation below; **no other balance value changed** — the +200% curve, the 0.12 charge floor, the +5 crit range, the 90 s cooldown economy and every other setting are the PT1 values).
- Player-facing copy teaches the timing now: the Hero card tooltip and the how-to-play ("Quick taps swing the instant you press. Hold past 500 ms…") — both driven by the `arm_ms` token so a threshold switch moves the copy too.
- Version stamps → `v26.12.28-PT2` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1.2 header note in [SEC-01], five new `REPO_TREE` rows (the PT1 backup, the PT2 archive + release, both PT2 docs), the PT1 patch-notes row retired from its "— this update" wording, the 38→46-check prose (the gate's check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row), and both docs ToC copies regenerated.

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `b72b3d9` recorded, working tree clean; `build.py --verify` VERIFIED (the owner's applied PT1.1 tree rebuilds the release byte-identically); `build.py --check` clean; `release_check` **PASSED — all 9 checks, REGRESSIONS 38/38** on the pristine baseline; no pre-existing failures. Backup created before any edit (`tools/Backups/index_v26.12.28-PT1.html`).
- **The timing table, proven per row (frozen clock):** 100/200/450 ms → `pressed` throughout, one press-fired swing, no charge, no cd; 500 ms → arms at the threshold but stays below the 0.12 charge floor (release = plain attack, cd NOT consumed); 900 ms → `charging` at 0.40, release = charged strike + cd; 1500 ms → `full` at 1.00 with the one-time cue, release = a 100% charged strike. Rapid clicking (10 real taps): zero charges, 1 damage per accepted tap. Interruptions (touchcancel, pointercancel, blur, stun): safe cancel, fresh next tap. Release outside the canvas: the strike fires, nothing sticks.
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 46/46** (three green runs on the exact release file, incl. the as-delivered tree; two single-run misses of the documented PT0 §2 environment class, both investigated — an R3b 8 s-window miss, **A/B-isolated 4× each on the PT1 backup vs this build: identical behavior on both**, and an R1b spawn-frame lag under suite load — both immediate re-runs green, neither touches code this phase changed); selftest **20/20**; phase-4 polish **8/8** on the new build (S0 boots `v26.12.28-PT2`; tap-to-visible p95 13.2 ms — the ≤50 ms target now MET headless; 59.6 FPS, 99.3% frames ≤17 ms; the 1.5 s hold = opening swing + full-charge strike, release→damage 0.3 ms); the historical pt1 (12/12) and pt2 (21/21, one documented-class timing miss re-run green) suites green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 46-check suite re-exercises the import guard/backup/replace/restore, the corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green. `chargeState` is transient (never serialized; `serializeRun` picks its fields explicitly).

### Notes
- **The threshold evaluation (the plan's three candidates), evidence for the shipped 500 ms:** with the wind-up at 1.0 s — **500 ms**: quick zone <500 ms (every table row satisfied with 50 ms margin above the required 450), pose at 0.5 s, full charge at 1.5 s (the owner's stated cadence), a full second of visible progression; **800 ms**: also table-legal but the pose dead-zone doubles (charge intent is signaled late) and full charge slides to 1.8 s; **1500 ms**: the charge would not even begin until 1.5 s (no visible progression window — violates the plan's animation requirements) or the wind-up must collapse to ~0 (no progression at all). 500 ms ships; **the exit criterion "Player approves the final charge timing" remains the owner's call** — the switch is one value (`arm_ms`) plus, if wanted, `windup_s` (full charge = arm + wind-up), then rebuild.
- The opening press swing means a deliberate full hold lands one normal swing plus the charged strike (≈ the tap you would have thrown anyway; the 90 s economy and the charge damage curve are untouched) — documented as intended.
- Manual owner tests that remain (the plan's exit criteria): physical Android touch testing of the charge (the automated N/C suites cover the same flows headlessly at 1280×720, 915×412 and 412×915).
- Version label: `v26.12.28-PT2` — the second patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.3 — chest targeting and passive framework.** Not authorized until owner approval.

---

## [v26.12.28-PT1] — 2026-12-28

**PT1.1 — Menu and run-state stability** (the second phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.28-PT0` at commit `a6d26bb`). Objective: *navigation cannot accidentally create a second delve* — verification-first per the plan, and the verification found one real bug.

### Fixed
- **DESCEND inside a town peek silently REPLACED a live raid with a fresh floor-1 run.** The town rail (visible in every peek) reaches the Delve tab; with a live raid up, `UI._snapshot` is null so the tab offered a plain DESCEND button, and its handler called `startRun(null)` — a brand-new delve overwrote the running one, floor/gold/kills unbanked, no confirm. The PT2-era fix had cured the *frozen* second delve (the symptom in the owner's notes) but not the *replacement*; the old R1 regression could not see it because it compares `startedAt` under `RT.time.freeze()` — a fresh run stamps the identical frozen `now()`. Verified live on the PT0 build before the fix (floor 7 · 1234 gold · 42 kills → floor 1 · 0 · 0) and after (identical fingerprint, same run). Fix: the `#btn-descend` handler resumes whenever a live raid exists ([SEC-16]), and the Delve tab now shows a "The raid waits behind you — Floor N · Phase P/10" card with a **RESUME THE DELVE** button when the raid is live behind the peek ([SEC-05.4]). A run-less town still DESCENDs fresh; a parked snapshot still resumes at its floor.
- **`boot()` could stack a duplicate animation loop.** The frame chain starts with `requestAnimationFrame(frame)` at the end of every `boot()`; any second call (the test suites' re-init pattern, any future re-boot path) started a second chain — doubling the render+update work every frame while the shared `lastT` kept game speed looking normal, so nothing ever flagged it. `boot()` is still fully re-runnable for state re-init, but the loop now starts **exactly once, ever** (a `_loopOn` guard, [SEC-16]).

### Added
- **Five permanent menu/run-state regressions (N1–N5)** in `tests/pt3_harness.py` (**33 → 38 checks**), fingerprinting the run state (floor · phase · gold · kills · hero/allies HP+mana · raid order · foe x+HP — never `startedAt` alone): N1 all five menu tabs open peeks that pause with the raid state **frozen over real time**; N2 both close paths (sword AND DESCEND-in-peek, driven through the real rail click) resume the **same run by fingerprint**, and a run-less town still DESCENDs fresh; N3 five desktop navigation/resume cycles stay state-identical with **ONE animation loop** (updateRun calls ≡ rAF ticks, ratio 1.00) and **ONE damage event per tap** after the cycles (no duplicated input listeners); N4 Android landscape 915×412 — menu bar visible in-run, five cycles state-identical (the Android half of the phase's exit criteria); N5 Android portrait 412×915 — the bar hides **by design** (the town rail navigates) and the raid marches unharmed.
- **Test-hardening, evidence-backed (the PT0 §2 flake class, recurred this session):** both live harnesses now navigate with `wait_until='domcontentloaded'` (the game boots synchronously at script end; only the Google-Fonts `@import` rides the `load` event, and it stalls for minutes when the CDN is unreachable — two 30 s `goto` aborts this session were exactly that), and `fresh_page` retries a stalled 5 MB `file://` navigation once (60 s) before failing loudly — PT0's own investigation proved immediate retries always pass. No assertion was touched.
- **The gate's own selftest repaired — three of its 20 cases had silently rotted.** B2/B3/B19 staged their "deliberately broken" builds by string-replacing hardcoded `v26.12.27-PT-R6` literals that stopped matching the moment PT0 shipped (the staged breakage became a no-op, the intact file rightly passed, and the selftest reported MISS). `--selftest` was last run at R6, so the drift went unseen through PT0. All three cases now derive their literals from `version.txt` — they can never go stale on a version bump again. Selftest: **20/20**.

### Changed
- **The apply-note convention is retired:** the owner's `a6d26bb` push deleted `APPLY-THIS-UPDATE.txt` from the repo, which broke the DOCS TOC PAIR gate on the pristine baseline (declared in `REPO_TREE` but missing from the tree — the recorded pre-existing failure this phase repairs). The registry row is removed and `tools/Docs/Project Instructions.txt` follows the tree; update bundles carry their apply instructions in the patch notes instead of a repo file. One-line revert if the owner wants it back.
- Version stamps → `v26.12.28-PT1` (`version.txt`, the T1/S0 harness pins, `README.md`), the PT1 header note in [SEC-01], five new `REPO_TREE` rows (the PT0 backup, the PT1 archive + release, both PT1 docs), the PT0 patch-notes row retired from its "— this update" wording, and both docs ToC copies regenerated — plus the 33→38-check prose updates (`release_check`'s check-9 note, the standing directive, `README`, `Project Instructions.txt`, the `build.py` registry row).

### Verified
- **Phase-start baseline (Rule 2), before any change:** commit `a6d26bb` recorded, `build.py --check` clean, and `release_check` **FAILED on the pristine remote state** at DOCS TOC PAIR — `APPLY-THIS-UPDATE.txt: declared in REPO_TREE but missing from the tree` (the owner's deletion, unregistered). That is the only pre-existing failure; repaired above.
- **The bug, proven both ways:** probe on the unmodified PT0 build (live raid floor 7 · 1234 gold · 42 kills → peek → rail Delve tab → DESCEND → **floor 1 · 0 gold · 0 kills, new run**) and the identical probe on the fixed build (**identical fingerprint, same run, unpaused, peek closed**); the suite's 33 legacy checks re-ran green on the fixed build before the N-checks were added.
- **Gates on the final release:** `python build.py --check` clean; `python tests/release_check.py` — all 9 checks, **REGRESSIONS 38/38** (runs below); selftest **20/20** (repaired this phase — B2/B3/B19 had rotted, see Added); phase-4 polish **8/8** on the new build (S0 boots `v26.12.28-PT1`); the historical pt1 (12/12) and pt2 (21/21) suites still green against their pinned archives.
- **Save compatibility:** unchanged keys (`critical_elements_rogue_v1` + backup); the 38-check suite re-exercises the import guard/backup/replace/restore, corrupted-save lock, the eight parked-delve paths and the old-format buff/market saves on the exact release file — green; no save, balance, layout, art or theme value changed.

### Notes
- Manual owner tests that remain (per the plan's exit criteria, physical devices): five navigation/resume cycles by hand on the reference Android phone and a desktop browser — the automated N3/N4/N5 cover the same flows headlessly at the four canonical viewports.
- Version label: `v26.12.28-PT1` — the first patch counter on the series date; if the owner pushes after midnight their time, the rename is the standard three-place touch plus rebuild.
- Next phase: **PT1.2 — charged attack responsiveness.** Not authorized until owner approval.

---

## [v26.12.28-PT0] — 2026-12-28

**PT1.0 — baseline and regression verification** (the first phase of the `v26.12.28-PT1` gameplay-quality series per the Master Development Phase Plan in `Update_Planning.doc`; starting baseline `v26.12.27-PT-R6` at commit `de719e8`). **No game, balance, layout, art or save changes** — the shipped R6 game is untouched apart from the version stamps and the rolling header note. `PT0` is the owner-labeled zero-gameplay-change stamp that opens the series: it records the exact condition of the game following R6 and re-baselines every gate before the gameplay phases begin.

### Added
- **The PT1.0 baseline record — `tools/Docs/v26.12.28-PT0_PATCH_NOTES.md`:** the commit/version evidence, the build-reproduction proof, the gate runs, the performance baseline, the map of the plan's nine required regression checks onto the live 33-check suite (with the coverage gaps named for PT1.2/PT1.3/PT1.5), the intermittent-failure investigation with its evidence — and the mandatory completion report.
- **`tools/Docs/v26.12.28-PT0_Planning_Entry_Drafts.txt`** — paste-ready status entries for `Update_Planning.doc`: the PT1.0 completion entry, plus the R6 closeout entry re-offered (the doc's restructure section still reads complete-at-R5).
- **`tools/Backups/index_v26.12.27-PT-R6.html`** — the pre-update backup: sha256 `941ee50d…`, byte-identical to the release, and `build.py --verify` is green on the backup file itself — restoration proven.
- **`version/v26.12.28-PT0/`** — the archived release.

### Changed
- **Nothing in the game.** The complete R6→PT0 diff of `index.html` is the version stamps (file-header comment, ToC title stamp, JS source banner, `GAME.version`), the PT0 header note prepended to the rolling note stack in [SEC-01], and the ToC range rows the note shifts — nothing else.
- `version.txt` → `v26.12.28-PT0`; `tests/pt3_harness.py` T1 and `tests/phase4_polish_harness.py` S0 re-pinned (the release-pin rule); the `README.md` current-version line.
- `build.py` `REPO_TREE`: five new registry rows declared (the R6 backup, the PT0 archive folder + release, both PT0 docs), and the R6 patch-notes row retired from its "— this update" wording now that R6 is history; both docs ToC copies regenerated (`--toc-txt` / `--tree-txt`) and re-verified by the DOCS TOC PAIR gate.

### Verified
- **Baseline, before any change (pristine clone at `de719e8`):** `python build.py --verify index.html` VERIFIED — the repo's own tree rebuilds the shipped R6 file **byte-identically** (5,024,772 bytes / 4,934 lines, sha256 `941ee50d…`); `python build.py --check` clean; `python tests/release_check.py` **PASSED 3/3 runs — all 9 checks, REGRESSIONS 33/33 each** on the exact release file.
- **Performance baseline (phase-4 polish harness, 8/8):** tap-to-visible mean 51.0 ms / p95 63.0 ms headless (the plan's provisional ≤50 ms target misses at p95 on desktop headless; the game-side ack — release → presented frame — is 6.49 ms mean / 16.7 ms p95), 59.6 FPS avg with 99.3% of frames ≤17 ms, exactly one damage event per accepted tap (no dupes, no drops), the 1.5 s charged strike fires once with damage synced on release (90 s cooldown armed), and the floor-1 farm loop re-measured live: **15,719 Renown/hour farmed vs 252 honest** — the queued balance question, now measured three sessions running.
- **The previously reported intermittent browser-test failures, investigated with evidence:** seven `pt2_harness` runs against its pinned `v26.12.26-PT2` archive (sha256 `fe04b117…`, byte-identical to what R5/R6 certified; the working tree stayed clean throughout) → three fully green, three single-check timing misses on three *different* checks (T3 time-hook freeze, R2 charge debounce — the same check class that flaked once during the R6 session — and one not captured), and one abort at a `Page.goto` 30 s timeout before the game even booted. Non-deterministic, on an unchanged artifact, with immediate re-runs green: **test timing under back-to-back browser-suite load in this sandbox, not game regressions.** The gate-relevant R2 charge-debounce check on the *current* release passed 33/33 in all three `release_check` runs this session. If either flake recurs on the owner's PC, the remedy is test-side (widen the window / re-record the results JSON when PT1.2/PT1.3 touch those suites), not game-side.
- **Save compatibility:** the 33-check suite boots the release file and exercises the test-save fixtures — import guard/backup/replace/restore (T4/T4b/T4c), corrupted-save preservation with auto-save locked (T8), the eight parked-delve paths (W1–W8), and the old-format buff + market saves (F1/F2) — green in all three gate runs; save keys untouched and the game code byte-identical to R6.
- **Gates on the final PT0 build:** `python build.py --check` clean; `python tests/release_check.py` PASSED **3/3 runs** — all 9 checks, REGRESSIONS 33/33 on the exact PT0 file; the phase-4 polish suite re-ran **8/8** on the final build (S0 boots `v26.12.28-PT0`, measurements consistent with the baseline).

### Notes
- The label `v26.12.28-PT0` follows the owner's Update Planning status line ("Pending updates | v26.12.28-PT0") — the zero-patch baseline stamp; the gameplay phases ship as `v{date}-PTn` per the plan's release strategy.
- Coverage gaps recorded for their phases, from the plan's required regression checks: no dedicated combat-log buff/boon-entry check yet (PT1.5), no Mimic-targeting check yet (PT1.3), and the 100/200/450/900/1500 ms timing table arrives with PT1.2's charge-attack state machine. Every required check that has coverage today passed on the current release.
- Known limitation: the performance numbers are desktop-headless sandbox measurements — the plan's device-level targets (the reference Android phone) remain manual owner tests, re-measured per phase.
- Next phase: **PT1.1 — menu and run-state stability.** Not authorized until owner approval.

---

## [v26.12.27-PT-R6] — 2026-12-27

**Restructure closeout — audit, repo map & the docs ToC pair** (a seventh phase added at the owner's request after R5 completed the planned six of the `v26.12.27-PT-R#` series: "perform repo audit … create an after update summary audit report and a repo tree table of contents file and pair it with the html table of contents … also update project instructions"). **No game, balance, layout, art or save changes** — the shipped R5 build is untouched apart from the version stamps, the rolling header note, and the two ToC prose lines that name the repo map. R6 closes the books: the after-update audit, the repository map, the pair that keeps both tables of contents honest, and the rewritten instructions.

### Added
- **The repo audit + the After Update Summary Audit Report.** All six phases (R0–R5) were re-reviewed against the live tree at commit `ccfaf9e` — every phase report checked against the deliverables actually in the repo — and the full gate run live on a pristine clone **before any change**: `python build.py --verify index.html` proved the repo's own tree rebuilds the shipped R5 file **byte-identically** (5,023,887 bytes / 4,922 lines), and `python tests/release_check.py` passed all 8 checks with **33/33 regressions**. The verdict table (phase → promised → landed → verified) and the findings ship as `tools/Docs/v26.12.27-PT-R6_After_Update_Summary_Audit_Report.docx` (+ pdf preview).
- **`tools/Docs/Repo Tree Table Of Contents.txt` — the repository-level table of contents, the pair of the Html one.** Every folder and file that ships in the repo — **202 paths (43 folders + 159 files)** — in tree order, each with what lives there. Root files, `settings/`, all 43 `src/` files (every row names its `[SEC-xx]` section, cross-linking the Html ToC), `tests/`, `tools/Docs`, `tools/Backups` and the `version/` archives are mapped file-by-file; the eight big asset folders under `tools/` are mapped at folder level.
- **The `REPO_TREE` registry + `--tree-txt` in `build.py`.** The map is declare-first, like the settings schema: every path lives in build.py's `REPO_TREE` with its description, and `python build.py --tree-txt "tools/Docs/Repo Tree Table Of Contents.txt"` regenerates the docs copy — **refusing** when the registry and the real tree disagree (a declared path missing from the tree, or a real file in a mapped folder missing from the registry, fails with the path name).
- **The DOCS TOC PAIR gate** (new check 8 in `tests/release_check.py`, between BALANCE/LAYOUT and the regression suite — the gate is now 9 checks): the Html ToC docs copy must be the byte-copy of the release file's ToC block, the repo tree copy must be the render of `REPO_TREE` at this version, the registry must match the real tree, and the two files must cross-reference each other. Before R6 the docs ToC copy was refreshed by hand and never gated — it had already gone stale once before R1; now neither half of the pair can drift silently.
- **Two selftest cases** — B19 (a stale Html ToC docs copy) and B20 (a hand-edited repo tree map) — **18/18 → 20/20** caught by the right gate, both failing with the exact refresh command in the message.

### Changed
- **Nothing in the game.** The complete R5→R6 diff of `index.html` is, exhaustively, 108 changed lines — the 12-line R6 header note in [SEC-01], the two ToC prose lines that name the repo map, the ToC title stamp, the 42 ToC range rows the note shifts, the file-header comment, the JS source banner and `GAME.version` — audited hunk by hunk, nothing else. Final build: 5,024,772 bytes, 4,934 lines, reproducible byte-for-byte.
- **The ToC pairing is bidirectional:** the built file's ToC prose now ends "…line numbers are verified line-for-line. The repo tree: tools/Docs/'Repo Tree Table Of Contents.txt'" — the game file itself points at its repo map — and the tree map's header names the Html ToC back; both cross-references are gate-checked.
- **`tools/Docs/Project Instructions.txt` rewritten for the post-restructure repo.** The pre-restructure text predated `src/`, `settings/`, `build.py`, `tests/` and the ToC pair entirely, and its `/tools` listing had drifted (the live folders are `Character` and `UI`, not `Charater`/`Ui`; `tools/Patches` no longer exists — the patch builders live in `tests/` since R1). The rewrite carries the build-first rule and the two gates, the four settings files, the versioning scheme with the R-series, an expanded per-update deliverables checklist (gates + backup + archive), the ToC pair as its own section, and the corrected directory map.
- **`README.md`** — the current-version line (R5 → R6), the ToC pair in the build section, `--tree-txt` in the build bullet, and the gate description (9 checks, selftest 20/20).
- **`AI_GUIDE.md`** — the Docs & history section gains the ToC pair and the two refresh commands.
- **`AI-EDITOR-STANDING-DIRECTIVE.md`** — the R6 line in the header, the ToC pair in "What lives where", and the stale "tools/ — patches" row corrected (the patch builders live in `tests/`).
- **`tools/Docs/v26.12.27-PT-R6_Planning_Entry_Drafts.txt`** — paste-ready status entries for `Update_Planning.doc`: the R6 closeout (the R-series reads complete) and the pointer that the `v26.12.27-PT1` gameplay patch is next.
- Test tooling only: `pt3_harness` T1 and `phase4_polish_harness` S0 re-pinned to `v26.12.27-PT-R6` (the designed release-pin rule); `release_check`'s selftest B2/B3 literals follow the release.

### Verified
- **Pre-change audit (the phase's starting gate):** on the pristine R5 clone — `build.py --verify` VERIFIED (byte-identical); `release_check` PASSED (all 8 checks, REGRESSIONS 33/33).
- **Done-when (this phase's exit test): a stale docs copy is caught and the map refuses to drift.** A hand-edited repo tree map and an unrefreshed Html ToC copy both fail the DOCS TOC PAIR gate with the exact refresh command in the message (selftest B19/B20 make them permanent); a file dropped into a mapped folder without a `REPO_TREE` row fails `--tree-txt` and the gate with the path name; a declared path removed from the tree fails the same way.
- Gates on the final build: `python build.py --check` clean; `python tests/release_check.py` PASSED (all 9 checks — REGRESSIONS 33/33 on the exact R6 file); selftest **20/20**; phase4 polish **8/8** (S0 re-pinned to R6).
- Old saves still load: the 33-check regression suite boots the release file and exercises the test-save fixtures (including the failed-load/import/backup paths); game code is byte-identical to R5 and save keys are untouched.

### Notes
- Version label: `v26.12.27-PT-R6` — the R-series closeout beyond the planned six, at the owner's request; the post-restructure gameplay patch stays earmarked `v26.12.27-PT1` per the Update Planning status line.
- Audit findings queued for PT1 (unchanged since R3–R5): floor-1 retreat farming, the DM-screen "Lore" attribute question, biome monster variants + boss models (needs the new models in `tools/Character` first), combat-log buff/boon entries, and the guild/tavern/market removal decision.
- Builder: `build.py` at the repo root; harness `tests/pt3_harness.py` (33 checks); gate `tests/release_check.py` (9 checks + selftest 20).

---

## [v26.12.27-PT-R5] — 2026-12-27

**Restructure phase R5 — guide and safeguards** (the final phase, 6 of 6, of the `v26.12.27-PT-R#` plan; R4 tested and approved). **No game code, art or settings changes** — the shipped R4 build is untouched apart from the version stamps. R5 closes the restructure: the AI editor's one-page map and the settings type schema.

### Added
- **`AI_GUIDE.md` — the one-page "which file to open for which task" map** (the plan's R5 deliverable): the 30-second workflow (edit sources, `python build.py`, `python tests/release_check.py` — never `index.html`), a task → file table (colors/fonts → `theme.yaml`, roster → `characters.yaml`, numbers → `balance.yaml`, positions → `layout.yaml`, behavior/markup/styles → `src/` by `[SEC-XX]` banner, version bumps, adding a new setting), the `src/` folder map with every section tag, what refuses to build, and where docs, backups and archived builds live.
- **The settings TYPE SCHEMA in `build.py`** (the plan's R5 safeguard): every `balance.yaml` / `layout.yaml` setting is now declared in `BAL_TYPES` / `LAYOUT_TYPES` (60 declarations) with the shape its value must have — `num` (bare number), `pct` (`'NN%'`), `array` (`'[n, n, …]'`), `object` (`'{ key: n, … }'`). The build fails with the file, line and setting name if a value is **missing** (declared but absent from the file), **misspelled** (present but undeclared), or **the wrong type** (a number as quoted text, a percent as a bare number, a malformed array/object literal). The same declare-first pattern `characters.yaml` already uses (`CHAR_STR_FIELDS` / `CHAR_NUM_FIELDS`), completing the settings family: theme formats (R2), character fields (R3), balance/layout types (R5).
- **Five new selftest cases in `tests/release_check.py`** — B14–B18: a number as quoted text, a percent as a bare number, a malformed array literal, an undeclared setting, a declared-but-missing setting — **13/13 → 18/18** caught by the right gate.

### Changed
- **Nothing in the game.** With version.txt still at R4, the schema-carrying builder rebuilt the shipped R4 file **byte-identically** (verified); the complete R4→R5 diff is the four version stamps (ToC header, file-header comment, source banner, `GAME.version`), the R5 header note prepended to the rolling note stack in [SEC-01], and the ToC line ranges the note shifts — nothing else.
- `build.py`: the module docstring documents the R5 schema; a duplicated docstring bullet inherited from R4 is fixed (documentation-only, no functional impact).
- The BALANCE/LAYOUT gate (check 7) now reports the type check too: "all live and type-checked (60 R5 schema declarations, …)".
- Test tooling only: `pt3_harness` T1 re-pinned to `v26.12.27-PT-R5` (the designed release-pin rule); selftest B2/B3 literals follow the release. `phase4_polish_harness` S0 re-pinned to R5 **and repaired a browser leak**: each check now closes its Chromium (`ctx.browser.close()`), where before only the context closed and one idle browser stayed alive per check — five live browsers starved the final S6 honest-run check on memory-tight machines (this one included: S6 timed out at its 300 s budget with the leak, passes in ~70 s without it) and its idle threads skewed S6's wall-clock measurements. No assertion was touched.
- `AI-EDITOR-STANDING-DIRECTIVE.md` and `README.md` updated: the R5 schema is part of "how to make a change", the directive's closing note now points at `AI_GUIDE.md`, and the README's stale "current version" line (still saying R3) is corrected.

### Verified
- **Done-when (the plan's exit test): a deliberately broken setting is caught and old saves still load.** Seven broken values were planted live — a number as quoted text, a percent as a bare number, a malformed array literal, an undeclared setting, a declared-but-missing setting, an object as a bare number, a malformed object literal — and **all seven failed the build with the file, line and setting name** (the exact messages are in the phase report); the selftest makes five of them permanent regressions.
- **Old saves still load:** the full 33-check regression suite — which boots the release file and loads the test-save fixtures, including the failed-load/import/backup paths — passed on the exact R5 build; game code is byte-identical to R4 and save keys are untouched.
- Gates on the final build: `python build.py --check` clean; `python tests/release_check.py` PASSED (all 8 checks); selftest **18/18**; pt1 12/12 and pt2 21/21 on their pinned archives; phase4 polish 8/8.

## [v26.12.27-PT-R4] — 2026-12-27

**Restructure phase R4 — balance and layout** (phase 4 of the 6-phase `v26.12.27-PT-R#` plan; R3 tested and approved). **No balance, layout, art or visual changes — every value is the shipped v26.12.27-PT-R3 value** — apart from the two R0-approved save fixes (F1, F2) that land in this phase per Q6.

### Added
- **`settings/balance.yaml` — the shared-numbers settings file.** 38 settings across 13 groups: the class-ability + hero-charge cooldown economy (base 90 s, the −2.5%/level trim and its −25% cap, the Battle Cadence ×0.85 and Quickened Sigils ×0.75 multipliers, the 12 s floor, Battle Fervor's 2× tick), the charge-attack curve (240 ms arm, 1.35 s wind-up, 0.12 min charge, +200% at full charge with the 0.85 easing, the +5 crit range), the merchant curve (×1.4/level, −4% per CHA point capped at −45%), hero base stats (50 HP, 2 click damage, 60 mana), crit (×5, range 15–20), the 1.5 s combo window, pet swap (12 s) and re-summon (30 s) cooldowns, the golden d20's 25 s first spawn and the DM's 42 s first event, offline income (8 h base cap, 60%→95% efficiency), the renown economy (legend +12% per completed run, Mastery +50%) and the market block — tick 4 s, bouts 42 s, purses 5%, drift 0.03 — **which now also holds the six fighter base prices (F2)**. Formulas stay in code; only the numbers they read became settings.
- **`settings/layout.yaml` — the stage-plan settings file.** 22 settings across 5 groups: the 640×360 canvas coordinate space, the ZONES screen-plan constants (floor line 192, ground 202/216, the six ceilings, roof 0), the WORLD actor anchors (foe/boss y 202, chest 188, spawn x 660, hero default 128), the raid slot map (the seven SLOT_X positions, the 44 px foe stop offset, the default slot assignment) and the HUD CSS anchors PT3.1/PT3.2 moved repeatedly (info cards 0.6%, party tray 62%, banners 20%, toasts 24%, the 46 px menu bar and its 54 px hide margin, the 150 px phone-tier log).
- **Balance + layout build tokens.** 103 token references across 16 source files (`{{balance.cooldowns.base}}`, `{{layout.raid_slots.x}}`, `{{layout.hud.banners_top}}`, …) turn every drafted value site — including the six `cd:90` definitions, both cooldown formulas, all four hero-x fallbacks, every 640/360 stage measurement, the canvas element and the CSS anchors — into settings references, covering all 60 new settings.
- **F1 (R0 finding 1, approved Q6): pending tavern buffs persist as ids.** The four next-run buff definitions moved from inside `grantTownBuff` to one `TOWN_BUFFS` table in [SEC-06.3]; `Meta.nextRunBuffs` now stores **ids only** and the run start resolves them from the live definitions — old saves carrying full buff objects are matched on id, so a save can never apply stale magnitudes. The town preview resolves the same way.
- **F2 (R0 finding 2, approved Q6): the fighter market save stores runtime state only.** `ensureMarket()` re-syncs names, volatility and base prices from the definitions on every load (keyed by fighter id) and keeps only price, history, wins, losses, streak, owned — the six base prices left their hardcoded double initializer and live in `balance.market.base_prices`. A renamed or re-priced fighter now reaches every existing save.
- **BALANCE/LAYOUT gate in `tests/release_check.py`** (new check 7, between CHARACTERS and the regression suite): both files parse via the builder's own loader, every declared group is present, every setting is live, every token resolves, and the release file carries no unresolved token. The selftest gained three broken-settings cases (quoted number, dead setting, renamed setting) — **13/13** caught, up from 10/10.
- **F1/F2 regression tests in `tests/pt3_harness.py`** (the R0 rule: every confirmed finding gets a permanent test): F1a an old-format pending buff resolves from the live definitions (stale saved values never win), F1b a granted buff persists as an id and applies on the next run, F2a an old-format market save re-syncs names/base prices while keeping runtime state, F2b a fresh save persists runtime state only. **29 → 33 checks.**

### Changed
- **No values changed anywhere.** Tokenized source rebuilt the shipped v26.12.27-PT-R3 file with every token invisible in the diff; the complete R3→R4 diff is: the 14-line header note + the ToC stamp + the shifted ToC ranges + 3 version stamps + the F1/F2 blocks + **two documented expression rewrites that keep their values** — the golden d20's `now() + 25000` reads `now() + {{first_spawn_s}} * 1000` (25 s, per the draft's seconds semantics) and Renown Mastery's `? 1.5 :` reads `? 1 + {{mastery_bonus}} :` (+50%). Final build: 5,023,298 bytes, 4,914 lines, reproducible byte-for-byte.
- `build.py`: the settings family is four files — a strict two-level parser for balance.yaml/layout.yaml (declared groups, quoted-string vs bare-number typing, quoted-pure-numbers refused, duplicates and unknown groups fail with the file and line), the dead-setting rule extended to both files, and the fail-loudly list updated.
- Test tooling only: `pt3_harness` T1 and `phase4_polish_harness` S0 re-pinned to `v26.12.27-PT-R4` (the designed release-pin rule).
- `AI-EDITOR-STANDING-DIRECTIVE.md` and `README.md` updated: balance numbers and stage positions are edited in the two new settings files and rebuilt — never inside the source files.

### Verified
- **Token-identity:** with version.txt still at R3, the tokenized tree rebuilt the shipped R3 file with a diff of exactly the F1/F2 code blocks, the two expression rewrites and the mechanically regenerated ToC ranges they shift — nothing else (audited hunk by hunk; not one token appears in the diff); after the header note + stamps the build is reproducible byte-for-byte.
- **Done-when (the plan's exit test):** layout checks and tests pass, and one edit per most-changed setting moves every surface — proven live in headless Chromium for cooldowns.base, shop.cost_curve, charge_attack.crit_range_bonus, renown.legend_per_run, layout.raid_slots.x, layout.hud.party_tray_top and layout.hud.banners_top (party tray, banners, toasts and the canvas stage follow); items already proven in R2 (theme) and R3 (characters, pets) stay proven; boon magnitudes stay in code per the approved plan (section 3.5).
- `python tests/release_check.py` — RELEASE FILE / VERSION SYNC (all six surfaces == v26.12.27-PT-R4) / CHANGELOG / TOC INTEGRITY (43 rows, 42 banners, tiling L2-L4914) / THEME (72 settings, all live) / CHARACTERS (83 settings, all live) / **BALANCE/LAYOUT (60 settings across 18 groups, all live — 103 token references in src/)** / REGRESSIONS 33/33.
- Selftest: **13/13** deliberately broken builds caught by the right gate (B11 quoted number, B12 dead setting and B13 renamed setting are new).
- `pt1_harness` 12/12 and `pt2_harness` 21/21 green against their pinned archived builds; `phase4_polish_harness` 8/8 on the new build (S0 boots v26.12.27-PT-R4).
- Save keys unchanged (`critical_elements_rogue_v1` + `critical_elements_rogue_v1_backup`); R3/PT3 snapshots load as-is — F1/F2 migrate on load (old buff objects matched by id; old market saves re-synced), never on write-only.

### Notes
- Scope fidelity to the R0-approved drafts: `combo_window_s` nests under a new `combat:` group (the 3-segment token grammar needs a group); `WORLD.groundY` reads `layout.zones.ground_y` (the draft's world block omitted it — one edit moves the shared ground depth); `raid_slots.spacing` and `hud.party_card_px` are dropped (the slot array is authoritative — 42 px is its visible structure; party cards are flex-sized, no fixed width exists); `combat_log_px` covers its one live site (the ≤480 px tier — the base 280 px and the ≤400 px tier's 132 px stay in CSS per the draft's own tier note); `market.base_prices` is the Q6-mandated addition. Vetoes welcome — each is a one-line revert folded into R5.
- ZONES is the documented PT3 screen plan carried as a constant — it has no runtime reads (everything reads WORLD/SLOT_X), so `layout.world` and `layout.raid_slots` are the settings that move actors on screen; `layout.zones` keeps the plan itself editable.
- F1 was Q6-assigned to R3 but shipped there without it (R3's scope closed clean); this phase carries it. Version label: `v26.12.27-PT-R4` per the plan's series; the post-restructure gameplay patch stays earmarked `v26.12.27-PT1`. Builder: `build.py` at the repo root; harness `tests/pt3_harness.py` (33 checks); gate `tests/release_check.py` (8 checks + selftest).

---

## [v26.12.27-PT-R3] — 2026-12-27

**Restructure phase R3 — characters and pets** (phase 3 of the 6-phase `v26.12.27-PT-R#` plan; R2 tested and approved). **No gameplay, balance, art or save changes — the built game is the R2 game line-for-line, apart from the build header and the version stamps.**

### Added
- **`settings/characters.yaml` — the roster settings file.** 83 settings across 16 roster ids: the hero and the five hireable allies (display name, raid-role label, icon, base HP, HP per level, attack mana, hire cost, unlock cost), the companion slot's raid-role row, the six class specials (name + mana cost), and the three pets (name, sprite, cost, HP, HP per level, damage, damage per level, attack cooldown, unlock requirement). Every value is the shipped v26.12.27-PT-R2 value, untouched. IDs are the permanent save keys (`serializeRun`'s ally keys, the PETS and SPECIALS ids) — the parser refuses anything else.
- **Character build tokens.** `src/` references the roster by name — `{{characters.king.name}}` for a display name, `{{characters.king.role}}` for the raid HUD label, `{{characters.king.base_hp}}` for a stat, `{{specials.king.name|upper}}` for a log headline, `{{pets.wolf.requires}}` for an unlock string. **53 asserted edits across 8 source files** turned every hardcoded roster value and every player-facing line that names the hero, an ally, a class special or a pet (merchant hire + companion cards, party-tray cards, ability tooltips, the combat log, toasts, boon descriptions, the how-to-play) into settings references — **144 token references covering all 83 settings** (89 characters + 32 pets + 23 specials).
- **{references} inside settings values.** A value like `requires: '{characters.hero.name} Level 2'` resolves against the settings themselves at build time — rename the hero once and every requirement string, help line and log follows. Circular references fail loudly with the chain.
- **`|upper` token modifier** for text settings — the log headlines (SHIELD WALL!, ARROW RAIN!, THE HERO FALLS!) are the settings' own names uppercased.
- **CHARACTERS gate in `tests/release_check.py`** (new check 6, between THEME and the regression suite): characters.yaml parses via the builder's own loader, the ID sets equal the permanent save keys exactly, every setting is live (referenced by a token in src/ or a {ref} inside another setting), every token resolves, and the release file carries no unresolved token. The selftest gained three deliberately-broken-roster cases (mistyped value, dead setting, broken {ref}) — **10/10** caught, up from 7/7.
- **Completes the R2 application.** The R2 push had missed the R2-tokenized `src/` files (26), the four test harnesses and the README update — the repo's source tree no longer matched the shipped build. This patch's bundle carries all of them (with R3's changes on top), so `python build.py` reproduces the release again from the repo's own tree.

### Changed
- **No values changed anywhere.** The tokenized source rebuilds the shipped v26.12.27-PT-R2 file **byte-identical** (5,019,399 bytes, 4,859 lines) before the header note and version stamps; the complete R2→R3 diff is the 9-line header note + the ToC stamp + the 42 shifted ToC range rows + 3 version stamps — 101 changed lines, nothing else. Final build: 5,020,019 bytes, 4,868 lines, reproducible byte-for-byte.
- `build.py`: one token grammar for every settings file (theme + characters), a strict 3-level parser for characters.yaml (fixed save-key ID sets, declared field names, quoted-text vs bare-number typing — misspelled fields and unknown ids fail with the file, line and setting name), `{ref}` resolution with cycle detection, and the dead-setting rule extended to both settings files.
- Test tooling only: `pt3_harness` T1 and `phase4_polish_harness` S0 re-pinned to `v26.12.27-PT-R3` (the designed release-pin rule — the suite never lags a release).
- `AI-EDITOR-STANDING-DIRECTIVE.md` and `README.md` updated: the roster is edited in `settings/characters.yaml` and rebuilt — never inside the source files.

### Verified
- **Byte-identity:** `python build.py --verify` against the shipped R2 file passed on the tokenized-but-otherwise-untouched tree (proof above); after the R3 header + stamps the build is reproducible byte-for-byte.
- **Done-when proof (the plan's exit test):** renaming the hero and the Dire Wolf in characters.yaml — one edit each — updates every surface: the party-tray card and its tooltip (menu), the hero charge tooltip and the ability tooltips (tooltips), the move/fall/combat log lines, toasts and the merchant's requirement text (logs), plus the how-to-play. Zero old-name remnants outside the file's own header-note history and the monster roster (the foe named "Shadow Phantom" in [SEC-09.1] is a different entity, untouched by design). Reverted after the proof; the build re-verified byte-identical to the clean R3 file.
- `python tests/release_check.py` — RELEASE FILE / VERSION SYNC (all six surfaces == v26.12.27-PT-R3) / CHANGELOG / TOC INTEGRITY (43 rows, 42 banners, tiling L2-L4868) / THEME (72 settings, all live) / **CHARACTERS (83 settings across 16 roster ids, all live — 144 token references in src/, save-key ID sets verified)** / REGRESSIONS 29/29.
- Selftest: **10/10** deliberately broken builds caught by the right gate (B8 mistyped value, B9 dead setting and B10 broken {ref} are new).
- `pt1_harness` 12/12 and `pt2_harness` 21/21 green against their pinned archived builds (`version/v26.12.26-PT1`, `version/v26.12.26-PT2`); `phase4_polish_harness` 8/8 on the new build (S0 boots v26.12.27-PT-R3).
- Known findings unchanged (floor-1 retreat farming, DM-screen "Lore" checks, biome variants, combat-log buff/boon entries, guild/tavern/market removal) — all queued behind the restructure per the plan's no-gameplay-changes rule.

### Notes
- Save keys unchanged (`critical_elements_rogue_v1` + `critical_elements_rogue_v1_backup`); R2/PT3 snapshots load as-is — the game itself did not change.
- Scope fidelity: the R0-approved draft's `golem.requires` read `{characters.engineer.name} Level 3`, which would have changed the shipped text ("Grenadier Level 3" → "Gothic Grenadier Level 3"); R3 uses `.role` so the shipped string stays byte-identical. The hero row drops the draft's duplicate `role` field (name and role were both "Hero" — one field means one rename moves every hero surface, the plan's done-when), and the `necro` row (role + icon — the companion slot's raid card) is the one addition beyond the draft, needed so RAID_ROLES reads entirely from the settings. Pet icons, pet attack mana and flavor tags, special icons/cooldowns/descriptions and the foe roster stay in code (cooldown math moves to balance.yaml in R4) — the promotion path for any of them is one field + one token.
- Version label: `v26.12.27-PT-R3` per the plan's series; the post-restructure gameplay patch stays earmarked `v26.12.27-PT1`. Builder: `build.py` at the repo root; harness `tests/pt3_harness.py` (29 checks); gate `tests/release_check.py` (7 checks + selftest).

---

## [v26.12.27-PT-R2] — 2026-12-27

**Restructure phase R2 — theme settings** (phase 2 of the 6-phase `v26.12.27-PT-R#` plan; R1 tested and approved). **No gameplay, balance, art or save changes — the built game is the R1 game line-for-line, apart from the build header and the version stamps.**

### Added
- **`settings/theme.yaml` — the fonts-and-colors settings file.** 69 colors + 3 fonts (`Cinzel` / `Inter` / `JetBrains Mono`), every one a value that repeats across the game: the R0-approved 16-color core palette (the `:root` vars), black/white, the status-feedback family (mana, heal, damage, wound, danger, combo…), the golden-d20 art ramp the change history shows being re-tuned (PT3 / PT3.1), the iron/panel/well hardware shades, and the prismatic/teal/verdant tier tints. Every value is the shipped v26.12.26-PT3 value, untouched.
- **Theme build tokens.** `src/` now references the settings by name: `{{theme.colors.gold}}` for a color, `{{theme.colors.gold@55}}` for the same color at alpha 0x55, `{{theme.colors.gold_deep|rgb}}` for `rgba(138,114,32,…)` triples, `{{theme.fonts.mono}}` for a family name and `{{theme.fonts.mono|url}}` for the Google-Fonts link. **480 typed values across 26 source files became names.** The build fails with the file, line and setting name on a misspelled or missing setting, and never leaves a `{{` unresolved.
- **PWA manifest colors regenerate from the theme.** `theme_color` is stamped from `ink` and `background_color` from `page_bg`: the build decodes the base64 manifest, first proves it can reproduce it byte-for-byte, then re-stamps the two colors — no hand-editing base64, ever again.
- **THEME gate in `tests/release_check.py`** (new check 5, between ToC integrity and the regression suite): `theme.yaml` parses via the builder's own loader, every setting is live (referenced by at least one token in `src/` — dead settings fail the gate), every token resolves to a setting that exists, and the release file carries no unresolved token. The selftest gained two deliberately-broken-theme cases (malformed hex value, dead setting) — **7/7** caught, up from 5/5.

### Changed
- **No values changed anywhere.** The tokenized source rebuilds the shipped v26.12.27-PT-R1 file **byte-identical** (5,018,818 bytes, 4,850 lines) before the header note and version stamps; the complete R1→R2 diff is 9 header-note lines + the ToC stamp + the 42 ToC range rows (shifted) + 3 version stamps — 101 changed lines, nothing else.
- Test tooling only: `pt3_harness` T1 and `phase4_polish_harness` S0 re-pinned to `v26.12.27-PT-R2` (the designed release-pin rule — the suite never lags a release); `release_check`'s selftest simulations track the current version and now stage `settings/` + `src/` so the THEME gate runs inside every simulation.
- `AI-EDITOR-STANDING-DIRECTIVE.md` and `README.md` updated: fonts and colors are now edited in `settings/theme.yaml` and rebuilt — never inside the source files.

### Verified
- **Byte-identity:** `python build.py --verify` against the shipped R1 file passed on the tokenized-but-otherwise-untouched tree (proof above); after the R2 header + stamps the build is reproducible byte-for-byte — 5,019,399 bytes, 4,859 lines.
- **Done-when proof (the plan's exit test):** changing `gold` in `theme.yaml` and rebuilding updates **all 26 references** (9 solid + 17 `@aa` alpha variants) across 22 lines with zero old-value remnants; renaming `mono` updates all 20 references (19 CSS/JS + the Google-Fonts URL). Reverted after the proof.
- `python tests/release_check.py` — RELEASE FILE / VERSION SYNC (all six surfaces == v26.12.27-PT-R2) / CHANGELOG / TOC INTEGRITY (43 rows, 42 banners, tiling L2-L4859) / **THEME (69 colors + 3 fonts, all live — 480 token references)** / REGRESSIONS 29/29.
- Selftest: **7/7** deliberately broken builds caught by the right gate.
- `pt1_harness` 12/12 and `pt2_harness` 21/21 still green against their pinned archived builds (`version/v26.12.26-PT1`, `version/v26.12.26-PT2`).
- Known findings unchanged (floor-1 retreat farming, DM-screen "Lore" checks, biome variants, combat-log buff/boon entries, guild/tavern/market removal) — all queued behind the restructure per the plan's no-gameplay-changes rule.

---

## [v26.12.27-PT-R1] — 2026-12-27

**Restructure phase R1 — split the files** (the v26.12.27-PT-R# plan, 6:46 AM 12/26; R0's inventory and settings list approved, the 8:51 hold lifted). **No gameplay, balance, art or save changes.**

### Added
- **The `src/` tree — 42 source files, one per [SEC] section** — in the nine folders the plan drew: `page/` (01, 03.4, 05.2, 06.5), `styles/` (the ten CSS sections in their cascade-critical original order), `assets/` (13 + ASSETS.md), `core/` (14, 10, 11, 15, 16), `data/` (08.1, 09.1, 08.2, 06.3, 05.3, 07.3), `combat/` (09.2–09.5), `render/` (12), `ui/` (04.3, 03.5, 04.2, 08.3, 07.4, 06.4), `town/` (05.4, 06.2, 07.5, 05.5, 05.6). Every file opens with its own `[SEC-XX]` banner; the `<style>`, `</style>`, `</head>`, `<body>`, `<script>`, `</script>` wrapper lines are injected by the build at manifest positions, so the CSS files carry no style tags and the JS files no script tags.
- **`build.py` (+ `build.cmd`) — the one-command builder.** Concatenates the manifest in ORIGINAL section order (never alphabetical — CSS cascade and JS load order are load-bearing), regenerates the fixed-width 55-line TABLE OF CONTENTS with exact line ranges on every build, and stamps the version from `version.txt` into every surface via the `{{VERSION}}` token (ToC header, file-header comment, JS source banner, `GAME.version` — bump version.txt, rebuild, and all six surfaces move together). Fails loudly with the file and problem if a section file is missing, its banner mismatches the manifest, a token is left unresolved, or a regenerated ToC range drifts from the real banner lines. Modes: `--check` (verbose), `--verify REF` (byte-compare against a reference, never writes), `--toc-txt PATH` (refresh the docs ToC copy).
- **`src/assets/ASSETS.md`** — the embedded pack documented by name: 275 PNG sprites (environment, hero, five ally sets, three companion sets, four foe sets, boss, projectiles, UI) + 16 audio clips (2 music loops, 14 SFX), grouped with frame counts.
- **`AI-EDITOR-STANDING-DIRECTIVE.md`** at the repo root — the standing rule the plan asked for: index.html is generated; edit `src/`, `version.txt` and `settings/` and rebuild, never index.html directly. (The same directive rides at the top of build.py. The one-page per-task AI_GUIDE.md is R5.)
- **`tests/`** — the four harnesses (`pt1_harness` 12 checks, `pt2_harness` 21, `pt3_harness` 29, `phase4_polish_harness`) and `release_check.py` moved out of `tools/Patches/`, which keeps the historical patch builders as build history. The historical suites now default to their pinned archived builds under `version/` so they keep running; `tests/test_saves/oldest_legacy.txt` moved alongside.

### Changed
- **Test tooling only — no test scope weakened:** `pt3_harness` T1 re-pinned to `v26.12.27-PT-R1` (the designed release-pin rule — "the suite cannot lag a release"); the harnesses' default build paths now resolve the repo root (the old defaults pointed at long-gone working files in tools/Patches); `release_check`'s version-stamp rule accepts the restructure series `PT-Rn` alongside `PTn` (every sync requirement unchanged — version.txt, GAME.version, ToC stamp, source banner, file header and the harness pin must all still match), and its selftest breakage simulations track the current version.
- `tools/Docs/Html Table Of Contents.txt` is refreshed by the build (`python build.py --toc-txt "tools/Docs/Html Table Of Contents.txt"`); it had been stale since PT3.3.
- Version stamping now flows from `version.txt` through the `{{VERSION}}` token — the only remaining hand-edited version text is the release-note history inside `src/page/01-head.html`.

### Verified
- **Byte-identity gate (the R1 exit criterion):** the untouched split — before the header note and version tokens — rebuilds **byte-identical** to the shipped v26.12.26-PT3 file: 5,018,258 bytes, 4,842 lines, zero differences. With the R1 edits applied, the complete diff vs PT3 classifies exhaustively as: the ToC header stamp, the 42 ToC range rows (shifted +8 by the new header note), the 8-line R1 header note, and the 3 version stamps — 101 changed lines, nothing else. No code, style, markup, asset or save line touched.
- The full **29-check pt3_harness suite passes on the exact R1 build** (headless Chromium — it re-runs the whole PT1+PT2 scope on the live file); `phase4_polish_harness` baselines re-run; **release_check passes end-to-end** (RELEASE FILE / VERSION SYNC / CHANGELOG / TOC INTEGRITY 43 rows + 42 banners / REGRESSIONS) and its **selftest still catches 5/5 deliberately broken builds**.
- `pt1_harness` (12/12) and `pt2_harness` (21/21) re-run green against their pinned archived builds in `version/`.

### Notes
- Save keys unchanged (`critical_elements_rogue_v1` + `critical_elements_rogue_v1_backup`); PT3 snapshots load as-is — the game itself did not change.
- Version label: the restructure ships as `vYY.MM.DD-PT-Rn` per the plan's `v26.12.27-PT-R#` series; the post-restructure gameplay patch stays earmarked `v26.12.27-PT1` per the Update Planning status line. release_check accepts both forms.
- Builder: `build.py` at the repo root (this patch *is* the builder — no patch script); harness `tests/pt3_harness.py` (29 checks); gate `tests/release_check.py`.

## [v26.12.26-PT3] — 2026-12-26

**Save-safety fix** from the full review of the shipped PT1/PT2 builds (the review gate the Update Planning doc required before any next version). **No balance changes** — every perk cost, the Renown formula, the legend multiplier and all combat math are untouched (line diff vs PT2: the two save paths and version strings).

### Fixed
- **Parked delves were silently destroyed by town-time saves** (the full review's save-risk finding, reported per the plan's "report any risk of losing saves immediately" rule). With a mid-delve parked at a floor boundary — game booted, RESUME THE DELVE card up, the run not yet started — every `saveGame()` call with no active in-memory run nulled the persisted snapshot. That includes the **10-second autosave**, **mute**, **perk purchases**, **tavern gambling**, **ventures collection** and the **beforeunload** save: open the game after quitting mid-delve, wait ten seconds or buy one perk or just close the tab before clicking RESUME, and the next boot had no delve to resume. Verified live on the PT2 build in five scenarios (direct town save, real loop autosave, mute, close-and-reopen, same-session resume still working — the mitigation that kept the bug out of every earlier test, since nothing ever reloaded a parked delve). Fix: `saveGame()` persists the parked snapshot instead of nulling it, and `startRun()` consumes the parked reference so a finished run can never resurrect an old delve. Abandon, import, hard reset and run-end still clear the snapshot exactly as before.
- The shipped test-save fixtures carry no `run` field (export strings are meta-only by design), which is why the Phase 2 round-trip could not catch this; a new **`parked_delve`** fixture (a genuine floor-2 parked run) closes that gap.

### Verified (29/29 automated checks, headless Chromium)
- The full 21-test PT1+PT2 suite re-runs green on the PT3 build (dice/time hooks, import safety, floor-1 retreat report, rotation, 4-viewport zones, failed-load lock, reentry, charge debounce, chests, wolf bust, Phase-0 regressions).
- Eight new permanent regressions (W1–W8): a parked delve survives a direct town save, mute, and the real 10-second loop autosave; a reload keeps the RESUME card and DESCEND resumes floor 2; the resumed run's end does not resurrect the snapshot; abandon still kills the parked delve; import while parked still replaces it **with the pre-import backup preserving the delve byte-for-byte**; Restore Backup revives it.
- All four shipped fixtures still round-trip identically (seed and import paths, meta-only); the parked_delve fixture round-trips with its run intact.
- File ToC rebuilt and re-verified line-for-line (43 entries, 42 banners, no gaps).

### Notes
- Save keys unchanged (`critical_elements_rogue_v1` + `critical_elements_rogue_v1_backup`). PT1/PT2 snapshots load as-is.
- Builder: `tools/Patches/v26.12.26-PT3_patch.py` (asserted one-match edits on the PT2 build + ToC rebuild), harness `tools/Patches/pt3_harness.py` (29 checks).

---

## [v26.12.26-PT2] — 2026-12-26

**Bug-fix pass** from manual testing of PT1 (the 8:51 AM 12/26 raw notes, triaged against the phase plan — four in-plan bugs fixed, four deferred with findings). **No balance changes** (line diff vs PT1: only the four buggy paths and version strings).

### Fixed
- **Reentry from a menu-bar peek (the frozen second delve).** Opening Forge/Tavern/Market/Guild/Records mid-run pauses the raid — but the promised "click the sword to resume" path was dead code, and clicking DESCEND inside the peek called `startRun()` with the pause flag still up: a second delve with waves that never move. `startRun()` now always unpauses, and the sword closes an open peek (resume) before doing anything else. Verified live: sword and DESCEND-in-peek both resume the SAME run, and waves march after resume.
- **Charge attack misfire on quick clicks.** Every press entered the wind-up pose instantly, so rapid clicking flashed the charge stance, and any tap slower than 240ms (laggy mobile taps) consumed the 90-second charged-strike cooldown. The pose and the charge now arm only after a 240ms hold — the same quick-tap threshold the release path already used. Charge rate, damage and cooldown are untouched.
- **Chests swept before the raid can open them.** `nextPhase()` deleted live chests the instant a phase's last foe died — before the Grenadier/pet auto-crack (a PT5 feature) could open them, so mid-phase chests almost never paid out. Live chests now survive the phase turn (the anti-softlock still waits for them), and the manual Cluster Bomb can target a lone chest instead of refusing with "No foes in sight".
- **Wolf pet head clipped in the raid HUD.** The portrait bust crop centered on the sprite's *canvas* center; the wolf faces right with its head at x44–66 of a 79px sprite, so the crop showed mid-body. Bust crops now anchor on a per-sprite measured head position (wolf → x55), clamped inside the sprite; every other portrait keeps the centered crop.

### Added
- **Phase 0 regression tests** for the previously fixed bugs, per the plan: ally animation clocks (PT3), phone CSS order (PT3.1), menu-bar initialization (PT3.1) and the DM dice callback (PT3.1) — all four now permanent checks in the harness.
- **Test-save fixtures** (Phase 0): fresh, mid-run, after-retiring and oldest-legacy saves, exported as both save strings and JSON. All load, save and reload with identical progress; the legacy fixture (pre-perks meta) imports with every value preserved and only missing keys defaulted.

### Verified (21/21 automated checks, headless Chromium)
- The full 12-test PT1 suite re-runs green on the PT2 build (dice/time hooks, import safety, floor-1 retreat report, rotation, 4-viewport zones, failed-load lock).
- New regressions: reentry (R1/R1b), charge debounce via real mouse events (R2), chest survival + bomb + auto-crack (R3/R3b), wolf bust anchor (R4), and the four Phase-0 checks (P0-a…d). 21/21 pass.
- File ToC rebuilt and re-verified line-for-line (43 entries, 42 banners, no gaps).

### Deferred (logged, not fixed — outside the phase plan)
- **Attribute system + Lore removal** — investigation finding: "Lore" is a fake `INTISH` stat that secretly rolls the hero's CHA (`dmResolve`); the attribute redesign (STR/CHA/DEX/CON, max 20, point budget, first-intervention build window) is new gameplay, deferred to its own patch.
- **Biome monster variations + boss models** — needs the new models in `/tools/Charater` first.
- **Combat-log buff/boon entries** and **guild/tavern/market removal with code backup** — queued for a later PT.
- **Menu-bar removal / retreat+mute on the combat log frame** — the reentry bug is fixed with the bar intact; the relocation idea stays queued as a future PT if you still want it after testing.

---

## [v26.12.26-PT1] — 2026-12-26

**Test-safety patch** from the v26.12.26-PT1 plan (7:25 PM 12/25): the phased update campaign opens with controlled dice & time for testing (Phase 1) and import protection (Phase 2). **No balance changes** — every perk cost, the Renown formula, the legend multiplier and all combat math are untouched (verified by line diff against v26.12.24-PT3.3: the only touched lines are version strings, RNG indirection with identical defaults, and save-safety logic).

### Added
- **Phase 1 — controlled dice & time (test hooks).** The RNG helpers (`R`, `RI`, `d20`, `pick`, `weighted`) and `now()` now route through swappable indirections whose default behavior is byte-identical (`Math.random` / `Date.now`). A `window.RT` harness API exposes `RT.dice.queue(...)` (force exact d20 rolls — crits, fumbles, DM events), `RT.rng.fixed/sequence/restore`, `RT.time.freeze/travel/restore` (advance cooldowns, buffs, offline gold deterministically) and `RT.reset()`. The five direct `Math.random()` call sites (fumble check, DM heal, wander, market noise, duel tiebreak) route through the same hook so every random path is testable. Gameplay code still calls the same helpers; nothing reads RT in play.
- **Phase 2 — import protection.** `importSave()` now validates the payload completely **before** touching state (v must be 1, meta must be an object), then writes the current save to a sibling backup key (`critical_elements_rogue_v1_backup`) **before** replacing game state — a wrong paste can no longer erase progress. Both Import buttons (in-run quick settings and town Options) use the game's arm→confirm idiom when a delve is live, like Retreat and the hard-reset wipe. Settings gains a **Restore Backup** button (armed) that undoes an import.
- **Phase 2 — failed-load lock.** A corrupted main save no longer gets silently overwritten: `loadGame()` failure stashes the raw bytes into the backup slot and locks auto-save until a successful load, a confirmed import/restore, or a confirmed hard reset.

### Fixed
- **Stale resume card after import.** `importSave()` left `UI._snapshot` alive, so after importing mid-run the town still offered RESUME THE DELVE for the replaced run — clicking it re-persisted the old run over the imported save. Import now clears the snapshot (verified: the resume card dies with the run).
- `hardReset()` now also clears the run snapshot and stale resume pointers instead of leaving them to resurface.

### Verified (12/12 automated checks, headless Chromium)
- Boot on the new build: `v26.12.26-PT1` badge, town opens, zero console errors; forced d20 sequences land through the real attack path (nat-20 → crit); time freeze/travel/restore behaves.
- Import safety round-trip: garbage string changes nothing; validation-only pass replaces nothing; confirmed import backs up the exact previous save, replaces, kills the run and the resume card; Restore Backup round-trips; the failed-load lock preserves a corrupted save against auto-save.
- **Phase 6 report (verified live, no code change):** five immediate floor-1 retreats paid exactly +3 Renown each and each counted as a completed run, raising the Guild Ventures legend multiplier from ×1.00 to ×1.60 (+12% per quick retreat). The full Renown perk tree costs 79 Renown, so **27 floor-1 retreats buy the entire tree** — the farm loop flagged in review is real. Balance response is deferred to the next planning cycle per the plan's no-balance-changes rule.
- Phase 3 rotation: portrait→landscape mid-play keeps every zone intact (HUD cards, party tray, menu bar design rules) with zero console errors; the PT3.2 zone measurement re-run passes on all four viewports (desktop 1280×720, Android landscape 915×412 and 800×360, portrait 412×915).
- ToC rebuilt from the real banner lines and re-verified line-for-line (43 entries, 42 banners, no gaps).

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); new sibling key `critical_elements_rogue_v1_backup` holds the pre-import / failed-load copy. PT3.3 snapshots load as-is.
- Builder: `tools/Patches/v26.12.26-PT1_patch.py` style (asserted one-match edits on the PT3.3 build + ToC rebuild), harness `tools/Patches/pt1_harness.py` (12 checks).

---

## [v26.12.24-PT3.3] — 2026-12-24

Dev update: **index.html now opens with a verified Table of Contents.** Right under the `<!DOCTYPE html>` line sits a fixed-width 55-line HTML comment that maps the entire file — every section's exact line range (`L0002-L0056` style), its unique `[SEC-XX]` tag, its name, and a short summary of what lives there — and every section in the file opens with a matching one-line `[SEC-XX]` banner comment written in the syntax of its own block (`/* … */` inside the stylesheet, `<!-- … -->` in markup, `// …` inside the scripts).

### Added
- **[SEC-XX] section map across CSS, markup and JS.** The file is grouped into 43 sections (the ToC itself plus 42 code sections), feature-numbered: Theme (02.x), HUD & Layout (03.x), Shared UI & Modals (04.x), Town & Guild (05.x), Minigames & Dice (06.x), Market & Economy (07.x), Upgrades & Boons (08.x), **Monsters & Combat (09.x — data, run engine, spawning, combat core, run-end)**, Audio (10), Save/Load (11), Renderer & Biomes (12), Embedded Assets (13), Game Core (14), Run Services (15), Game Loop/Input/Boot (16). Decimal sub-tags tie the language parts of one feature together — e.g. Monsters & Combat lives at [SEC-09.1] data, [SEC-09.2] run engine, [SEC-09.3] spawning, [SEC-09.4] combat core, [SEC-09.5] run-end modal — so every place a feature lives is visible at a glance.
- **Line-exact by construction.** The ToC block's height is fixed (55 lines) *before* any line number is computed, so the ranges cannot drift as the comments are inserted; the builder then re-reads the finished file, finds every real `[SEC-XX]` banner line, and asserts each table range matches line-for-line (with an auto-patch loop if anything ever shifted — it didn't: 42/42 banners matched on the first pass). The section banners cover the file completely — from L57 ([SEC-01], the `<html>` line) to L4662 (`</html>`), with no gaps and no overlaps.

### Verified
- All 43 table entries parse back out of the shipped file and match the real banner lines exactly; the columns are strictly fixed-width (every summary starts at byte 68 of its line); no stray double-hyphen hides inside the ToC comment (valid HTML comment syntax).
- The game is untouched: headless Chromium boots the build, the town opens with the `v26.12.24-PT3.3` badge, a run starts, the DM-event dice mount, and the zone-layout regression (desktop 1280×720, Android landscape 915×412 and 800×360, portrait 412×915) still passes every check with zero console errors. The ToC parses in the live DOM as a proper 55-line comment node right after the DOCTYPE.

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); PT3/PT3.1/PT3.2 snapshots load as-is.
- Builder: `tools/Patches/v26.12.24-PT3.3_patch.py` — 4 version edits + the ToC generator + 42 banner insertions on the PT3.2 build, with the built-in line-for-line verifier.

---

## [v26.12.24-PT3.2] — 2026-12-24

The raid info frame rides **above the roof line** — the PT3.1 move is undone: both HUD cards leave the wall band and dock to the top edge, living entirely inside the **black roof band** of the level art (stage y 0–48, measured near-black in all six biomes), their bottoms **above the top of their PT3.1 spot** (stage y ≈ 65), exactly as the plan asked ("move it above its current location so the bottom of the raid info frames are above the top of its current location, in the black area").

### Changed
- **Both raid info cards dock to the top edge** (`top:0.6%`): the pooled party HP + gold + combo card (with the buff chips and the **Eldritch Boons pill** now sharing one row) on the left, the FLOOR · PHASE pips + depth plaque on the right. The left card re-flows into a wrap-friendly column — HP / gold+combo / buffs+boons — and slims so it stays a low strip inside the band on every viewport (≈88px at 720p against the 96px band; bottoms land at stage y ≈ 47.6 desktop, 34.5/36.2 on the phone tiers). Nothing hangs onto the cornice or the brick wall anymore — the whole Raid Arena (cornice, wall art, stained-glass window, banners, walking actors, the wandering golden d20) is unobstructed.
- **Phone tiers flatten the cards into the band.** The ≤480px-tall tier (915×412-class) turns the card into a wrapping flow row — HP + gold + combo inline, then buffs + boons — ≈37px against the 55px band; the ≤400px-tall tier (800×360-class) slims one more step (≈34px against the 48px band, the depth plaque at 8px).
- **Toasts drop from `top:9%` to `top:24%`** — they used to float where the docked right card now lives; they now ride the arena wall beside the banner column.
- **Portrait phones stack the two cards** (PT3.1 left both at the same `top:18%` and they overlapped each other on 412px-wide screens). The left card takes the flat phone layout, the floor card docks under it at a fixed offset; both stay in the black letterbox above the letterboxed arena art (bottoms at stage y ≈ 27.7 / 47.1 against the old spot at 165 page-px).
- **A short-window tier (`≤640px`-tall landscape)** covers laptop half-screen and split-view windows with one more slim step, so the cards never leave the band as it shrinks below 86px.

### Verified (headless Chromium, zero console errors)
- Desktop 1280×720, Android landscape 915×412 and 800×360, portrait 412×915 — every card bottom sits **above the top of the PT3.1 spot** and (except the portrait stack's lower card, by design of the taller letterbox) **inside the black roof band**; no card/card, card/party-tray or card/frame overlaps; no content clipping (strict sub-pixel `scrollWidth` check); the MAJOR BOSS banner renders over the wall clear of both cards; the DM intervention modal still rolls the golden icosahedron (emerald on this won check) with its math and result lines intact.

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); PT3/PT3.1 snapshots load as-is.
- Builder: `tools/Patches/v26.12.24-PT3.2_patch.py` — 13 one-match asserted edits on the PT3.1 build.

---

## [v26.12.24-PT3.1] — 2026-12-24

The fix pass after PT3 ("not fully finished, needs fixes"): the Dungeon Master and tavern-duel dice finally wear the TRUE golden icosahedron, the raid info frame drops below the roof line into the raid arena zone, the party frame grows into a full-width formation tray that fills the black under-floor band, and the Android landscape view mirrors the desktop zones — plus two genuine PT3 bugs fixed (a menu bar that never showed in-run on phones, and a winning DM roll that crashed its own callback).

### Fixed
- **DM-intervention & tavern-duel dice now match the golden d20** (the plan's first item, against the T&T `Index v26.12.22-W-7.html` reference). `.d20big` was still a flat CSS hexagon; it is now the real golden icosahedron traced from W-7 — six shaded gradient faces, engraved facet lines, grain, glint, the number riding the bright front face — served from shared SVG `<defs>` at the end of `<body>` and mounted as three outcome variants on the W-7 round d20-tray: **gold** at rest, **emerald on a success, red on a failure** (the duel winner's die goes emerald; the Keeper keeps his gold). The number span stays the first child, so the rolling code is untouched.
- **A winning DM roll crashed its own callback.** `classList.add(out.win ? '' : 'fail')` threw a `DOMTokenList` `SyntaxError` on the empty token, so any WON check that wasn't a natural 20 never rendered the math, the result line or the audio — the die just froze mid-roll. The tint is outcome-driven now and never passes an empty token.
- **The left menu bar never showed in-run on phones.** `startRun()` called `layoutMenuBar()` before the run state existed (`Run` still `null`, the HUD still hidden), so the bar stayed `.hidden` for the whole run until a window resize happened to fire the layout. The layout now runs after `newRun`/`UI.hud()` — the bar really appears on Android landscape (measured: 46px wide inside the 91px left margin at 915×412).
- **The phone tiers never applied at all.** The old `≤480px`/`≤400px` media blocks sat *before* the base `.ph-card`/`#party-hud` rules in the stylesheet, so the later rules always won the cascade — phone cards stayed desktop-sized (92px) and wrapped into two rows (exactly the "Mobile view" screenshot). The PT3.1 tiers live at the end of the stylesheet, after every base and override rule, and actually apply.

### Changed — the zone plan, per the PT3.1 planning note
- **The raid info frame goes below the roof line and crosses into the raid arena zone.** Both HUD cards — the pooled party HP + gold/combo/buffs/**Eldritch Boons pill** on the left, the FLOOR · PHASE pips + THE SUNLESS GATE · BEST FLOOR plaque on the right — moved off the roof band (top:2.2% ≈ stage y 8) down onto the wall band of the level art (**top:18% ≈ stage y 65**, under every biome's ceiling cornice: Sunless Gate y=64, bands 1–5 y=48). The boss / zone-cleared / biome banners join them (**top:20%**, over the wall, clear of both cards), so the whole raid info frame now lives inside the Raid Arena zone. The roof band stays empty, and nothing covers the walking actors or the wandering golden d20.
- **The party frame fills the blank black area under the bottom floor line.** The rail is now a **formation tray**: anchored from just under the walking ground (**top:62% ≈ stage y 223**) to the stage bottom, the seven slots flex equally edge-to-edge. Desktop cards grow 92px → **128px wide × 265px tall** (at 720p) with the content distributed — portrait/name/bars/DPS centered as a group, the ability button pinned to the card bottom — and empty slots render as dashed trays with a ghost slot number (still drag-and-drop targets). The combat log joined it as a full-height tray: chat-style bottom-anchored lines with a 12-line fading history.
- **Android landscape mirrors the desktop view, phone-optimized.** Same zones, one row: the log slims to 150px (132px on ≤360px-tall viewports) so all seven formation cards keep **ONE row** in the band — 72px cards at 915×412, 63px at 800×360 — with compact portrait/name/bar/button tiers; the S-slot tag hides so names like **"Stone Golem"** render untruncated. Portrait phones keep their bottom-docked trays with a 4+3 wrap (96px cards, nothing truncated there either).

### Verified (headless Chromium, zero console errors)
- Desktop 1280×720, Android landscape 915×412 and 800×360, portrait 412×915: 7 cards, single row (the intended 4+3 wrap on portrait), **no name truncation, no content clipping** (measured with a strict sub-pixel `scrollWidth` check), cards flush to the frame's right margin, both info cards below the roof line, party + log trays inside the under-floor band, menu bar in the left margin (and only there).
- The golden icosahedron dice: DM success **emerald** / failure **red**, duel winner emerald — numbers centered on the front face, trays rendered, no missing art; a full boot → delve → DM event → save → reload round-trip runs clean on desktop and Android viewports.

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); PT3 snapshots load as-is.
- File size 4.99 MB (was 4.98 MB — the shared SVG defs + die art). Builder: `tools/Patches/v26.12.24-PT3.1_patch.py` — 38 one-match asserted edits on the committed PT3 build (`tools/Patches/pt31_w7_d20_art.json` holds the traced W-7 die art); every planning item verified in a headless browser.

---

## [v26.12.24-PT3] — 2026-12-24

The zone-layout patch from the 8:47 PM planning section: the screen is measured into zones (Raid HUD / Raid Arena / Raid info frame / left Menu Bar), the menu bar becomes the always-visible navigation, the boons move into the raid info frame as a hover pill, the dice all wear the golden texture, the charged attack joins the 90s cooldown economy, and the save system gains copy/import/export. Five planning bugs fixed.

### Fixed (planning bugs)
- **The '20' on the golden d20 sat left of center.** The die's whole reference frame hung down-right of its anchor point, so the label (and the wobble pivot and halo) were off the true center. The frame is now centered on the die's centroid and the 20 rides the front face's centroid — verified centered.
- **Hero charged attack now starts at a 90s cooldown** (was a flat 3.5s). It joins the class-ability economy: −2.5%/level (cap −25%), Battle Cadence −15%/stack, Quickened Sigils −25%/stack, floor 12s, and Battle Fervor ticks it 2× (measured: 10s of cooldown in a 5s window). The card tooltip shows the live number; taps still swing normally while it recharges.
- **Ally portraits on the party frame clipped the heads off.** Full-body sprites squeezed into a square box were the culprit. Every portrait now renders a cached **head-and-shoulders bust** (top 52% of the sprite, centered on the head) and the CSS anchors `object-position: 50% 12%` — heads fully visible on cards and in the merchant's companion section.
- **The left wall torch clipped the Sunless Gate's stained-glass window.** Removed; the right torch (x=490) keeps the Gate lit.
- **Dungeon Master quest dice and tavern duel dice didn't match the golden d20.** `.d20big` is reskinned as the golden icosahedron — engraved facet lines, shaded faces, bright front face, the number centered on the face centroid (numbers ride a positioned span now).

### Added
- **Zone measurements (the plan's measurement request).** Measured from the six level band arts and documented as the `ZONES` constant: floor line y=192, walking ground y=202–216, ceiling bottoms y=64 (Sunless Gate) / y=48 (bands 1–5), roof y=0, on the 640×360 stage. Page zones: **Raid info frame** above the roof, **Raid Arena** ceiling→floor line, **Raid HUD** below the floor line, **Menu Bar** in the left background screen.
- **Left Menu Bar (always visible).** Eight slots — Delve/Retreat, Forge, Tavern, Market, Guild, Records | Mute, Options — living in the page margin outside the arena, never over it. In-run the top slot is **Retreat** (arm→confirm); in town it is **Delve**. Town tabs open as a **non-modal peek**: the raid stays visible behind a translucent pane with a "raid paused" tag, and updateRun's pause guard freezes combat until you resume (the sword slot). Portrait phones hide the bar (their town rail already navigates); it reappears whenever the left margin is ≥54px.
- **Save copy / import / export.** The in-run Quick Settings and the town Options tab both gain: **Copy to clipboard**, **Export as .txt file**, **Import from string**, **Open save file** from disk. Round-trip verified.
- **Four new icons** (copy, download, upload, folder — game-icons.net, CC BY 3.0, plate-stripped and recolored like the PT2 set).

### Changed
- **Eldritch Boons live in the raid info frame now** — a gold-trimmed **ELDRITCH BOONS ×N pill under the gold amount** that expands open on hover (tap toggles on touch) and closes when the pointer leaves. The PT2 floating dock and its resize choreography are retired.
- **Bigger party frame filling the Raid HUD zone**: cards 88→92px (84px portrait), portraits 26→30px (27px), taller ability buttons, the rail anchored to the stage's bottom band under the floor line.
- **Android landscape fixes**: menu-bar and card sizing steps at ≤480px and ≤400px heights (viewport 915×412 audited: menu bar fits the 91px left margin, cards 92×103 sit inside the HUD band, no overflow).
- The old left-sidebar buttons (mute, retreat, quick settings) are gone — their functions moved to the menu bar.

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); PT2 snapshots load as-is.
- How-to-play mentions the menu bar; coach tips and tooltips updated for the 90s charged attack.
- File size 4.98 MB (was 4.96 MB). Builder: `tools/Patches/v26.12.24-PT3_patch.py` — 58 one-match asserted edits on the committed PT2 build; all planning items verified in a headless browser (zero console errors).

---

## [v26.12.24-PT2] — 2026-12-24

The Update-Planning patch: the party frame mirrors the raid, boons leave the arena for the background screen, companions become merchant unlocks, class cooldowns move to a 90s economy, and the d20 + Market wear the Tavern & Tyrants reference art. Every emoji UI icon is replaced with game-icons.net SVGs.

### Fixed
- **Coins sank under the floorline** (a bug in every version so far). Coins now rest on the lit floor line with the actors (`WORLD.enemyY - 4`, not `groundY - 4` — 14px lower than the floor edge).
- **The Hero stood frozen in idle.** The hero now visibly breathes: a living procedural bob rides on top of the baked 15-frame idle cycle.
- **Party members clipped through each other.** Slot spacing widened from ~38px to a uniform 42px (`SLOT_X = [266…14]`), keeping the front line at the same reach.

### Changed — party frame (Update Planning)
- **The rail now mirrors the standing order**: cards render slot 7 → slot 1, so the leftmost card is the backline — exactly how the party stands on the field.
- **Reposition arrows are ◀ ▶** (landscape) instead of ▲ ▼.
- **Drag-and-drop reordering:** click-hold a card (~220ms) and drag it to any slot — occupied slots swap, empty slots receive. Ability buttons keep their clicks; quick flicks never arm a drag.
- **Bigger frames:** cards 66→88px (76px in portrait), portraits 22→26px, taller ability buttons.

### Changed — augments leave the arena
- The augment pills moved **out of the left sidebar onto the background screen** — docked into the unused space outside the level art: the page margin beside the frame on wide windows, the band above/below the battle strip on portrait phones, and only when a window is exactly 16:9 (no background space at all) do they hug the arena's right edge. Titled "ELDRITCH BOONS", hidden until the first boon is drafted.

### Added — cooldown overhaul (90s economy)
- Every class ability now sits on a **90-second base cooldown**, trimmed by: the wielder's level (−2.5%/level, cap −25%), two new draftable boons — **Battle Cadence** (iron, −15%/stack) and **Quickened Sigils** (gold, −25%/stack) — and the new **Battle Fervor** temp buff (cooldowns tick 2× faster for 45s; granted by the Bottled Tempest Djinn and by winning Three-Card Dragon). Ability tooltips show the live effective cooldown. Fully stacked at L5 that's ~52s; at L11 ~48s.

### Changed — hero charged attack (balance pass + hold pose)
- While charging, the Hero now **holds the sword-raised wind-up pose** (attack frame 13) with a growing tremble and glow; releasing **resumes the baked swipe-down from that exact frame** (the slash arc now tracks the real swipe for taps too).
- Charge curve balance (Orteil/idle-math pass): wind-up 1.2s→1.35s, damage curve eased (`2·ch^0.85` — partial charges pay more, full charge still +200%), crit range widened by 5 at full charge, post-strike cooldown 3s→3.5s.

### Changed — companion unlock progression
- **No more free starter Dire Wolf.** Companions are unlocked at the **Dungeon Merchant** with a new COMPANIONS section (portraits, requirements, prices): Dire Wolf — Hero L2, 40 gold; Stone Golem — Grenadier L3, 90 gold; Shadow Phantom — Hero L4 + a Necromancy boon, 70 gold. Necromancy 101 now *wakes* the Phantom for purchase instead of summoning it outright. Unlocks persist in the mid-run save; PT1 snapshots keep the pet they had fielded.
- **Pet stat balance pass:** Wolf 80/13→70/12 HP/dmg base (1.2s bites), Golem 170→200 base HP +55/level (a real sponge), Phantom 45→50 HP, 6→7 damage.

### Changed — Tavern & Tyrants reskins
- **Golden d20:** redrawn as vector art to the T&T reference — an icosahedron seen corner-on, six shaded gradient faces, engraved edges, halo, the 20 in Cinzel.
- **d20 duel / DM dice:** `.d20big` reskinned from a rounded square to the gold icosahedron-face die (hexagon clip-path, engraved shade, white engraved number).
- **Fighter Market:** re-laid-out to the T&T reference — sky-tinted portfolio panel with Wallet/Portfolio/Next-bout tiles, per-fighter cards (2 columns) with #rank badges (top-2 gold, 3-4 sky, rest zinc), W–L record, streak flame, price with ▲/▼ and %, bigger sparklines, holding line, emerald BUY / crimson SELL, and a "Tavern Brawl Wire" log box.

### Changed — icons
- **Every emoji UI icon replaced with game-icons.net SVGs** (CC BY 3.0 — Lorc, Delapouite & friends; embedded as 67 data-URI icons, ~133 KB): town tabs, sidebar buttons, shop/perk/venture cards, boon tiers, party cards and ability buttons, pets, tavern slots & card backs, toasts, logs, and canvas hint pulses (chest, stun) and shield/charge floats. The only survivors are two ✦ ornaments on the draft header (typography, not icons).

### Notes
- Save key unchanged (`critical_elements_rogue_v1`); PT1 snapshots load with their pet auto-granted.
- How-to-play, coach tips and boon text updated for the new systems.
- File size 4.96 MB (was 4.80 MB — the icon set). Builder: `tools/Patches/v26.12.24-PT2_patch.py` (deterministic, 162 one-match edits on the PT1 build).

---

## [v26.12.24-PT1] — 2026-12-24

The raid/party/UI/gameplay overhaul (also merges the PT3 3D-rotation reskin into the live game). Full patch notes: `tools/Docs/v26.12.24-PT1_PATCH_NOTES.md`.

### Added
- **Raid failure & the Cleric's oath.** The Hero's death no longer ends the run — the party fights on; the raid fails only if the Hero is dead with no living Cleric at the next floor, or the whole party wipes. At every floor transition a living Cleric raises all fallen members for 100% of their mana and cannot heal again until the bar is full. Mana persists between floors.
- **Companions.** Dire Wolf (Hero), Stone Golem (Grenadier), Shadow Phantom (Necromancy boon) — one active pet per raid, living-pet swapping (12s cd), separate dead-pet re-summon (30s cd), no auto-revive between floors.
- **Class special abilities** with buttons in the party HUD: Shield Wall, Arrow Rain, Mass Mend, Arcane Nova, Cluster Bomb, Companion Surge.
- **Hero charged attack:** hold to charge (up to +200% damage, widened crit range), release to strike; 3s cooldown; quick taps stay plain attacks.
- **Smarter auto-combat:** Grenadier and pet auto-attack chests when no foes remain.
- **Horizontal WoW-style party HUD** beside the event log (portraits, HP/mana bars, DPS/HPS, ability buttons, reposition arrows). Top bar = pooled party HP. Left sidebar: mute, retreat, quick settings, stacked augment pills.
- **Major Bosses** at every biome's midpoint (floors 10, 30, …), per-biome foe rosters, and the Three-Card Dragon tavern minigame.
- PWA manifest + embedded icons — the single file is installable on Chrome/Edge/Android/iOS.

### Fixed
- Boss floated above the floor while walking (hooves now land on the lit floor edge).
- Version strings unified (`v26.12.24-PT1` on every surface); `version.txt` corrected.
- Augment pills stack into one chip with ×N; candles/torches no longer leak past floor 20.

### Notes
- Save key unchanged (`critical_elements_rogue_v1`). The PT3 sprite set is regenerated and pixel-verified (175 sprites) plus 26 companion frames. Builder: `tools/Patches/v26.12.24-PT4_patch.py` (the PT1 builder — file kept its working name).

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

[Unreleased]: https://github.com/Kn-weather/Rogue-Tyrants/compare/v26.12.24-PT3.1...HEAD
[v26.12.24-PT3.1]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.24-PT3.1
[v26.12.24-PT3]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.24-PT3
[v26.12.24-PT2]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.24-PT2
[v26.12.24-PT1]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.24-PT1
[v26.12.23-PT4]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT4
[v26.12.23-PT3]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT3
[v26.12.23-PT2]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT2
[v26.12.23-PT1]: https://github.com/Kn-weather/Rogue-Tyrants/releases/tag/v26.12.23-PT1
