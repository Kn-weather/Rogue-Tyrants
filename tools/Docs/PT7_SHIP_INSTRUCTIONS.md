# PT7 ship instructions — v26.12.28-PT7 (PT1.8: Biome-Specific Monsters and Bosses)

## What this is
The complete v26.12.28-PT7 update bundle. Every changed and new file is here
in its repo-relative path. Replace the repo counterparts (or let GitHub
Desktop sync the folder), then verify with the two gates.

## Files in this bundle
Modified (21): index.html (rebuilt), version.txt, CHANGELOG.md, README.md,
build.py, AI-EDITOR-STANDING-DIRECTIVE.md,
src/page/01-head.html, src/data/09.1-foes.js, src/combat/09.3-spawning.js,
src/combat/09.4-combat-core.js, src/render/12-renderer.js,
src/assets/13-assets.js, src/assets/ASSETS.md,
src/town/05.6-records-settings.js, settings/balance.yaml,
tests/pt3_harness.py, tests/phase4_polish_harness.py,
tests/release_check.py (the 70->76-check prose),
"tools/Docs/Project Instructions.txt",
"tools/Docs/Html Table Of Contents.txt",
"tools/Docs/Repo Tree Table Of Contents.txt"

New (5): tests/pt7_sprites.py (the PT1.8 sprite generator — build history),
tools/Backups/index_v26.12.28-PT6.html (the pre-update release),
tools/Docs/v26.12.28-PT7_PATCH_NOTES.md,
tools/Docs/PT7_SHIP_INSTRUCTIONS.md (this file),
version/v26.12.28-PT7/index.html (the archived new release)

NOT repo files (bundle root only — paste into Update_Planning.doc, then
discard): v26.12.28-PT7_Planning_Entry_Drafts.txt

## Apply
1. Copy every file in this bundle over the repo (paths preserved).
2. Optional reproducibility check: `python build.py` — the rebuilt index.html
   is byte-identical (6,029,985 bytes, 5,695 lines; the sprite generator
   `python tests/pt7_sprites.py` is also rerunnable byte-stable if you ever
   want to prove the pack).
3. Run both gates on the exact release file:
   - `python build.py --check`
   - `python tests/release_check.py`
   Expected: all 9 checks, REGRESSIONS 76/76.
4. Update Update_Planning.doc from the paste-ready drafts
   (v26.12.28-PT7_Planning_Entry_Drafts.txt at the bundle root): the status
   line, the PT1.8 phase flip, the new history entry.
5. Commit + push as usual (e.g. "v26.12.28-PT7 update").

## Rollback
tools/Backups/index_v26.12.28-PT6.html is the pre-update release — copy it
back to index.html to restore v26.12.28-PT6.

## Player-facing note
Every biome now fields its own monsters: from floor 21 the depths change face
(myconids and sporebats in the Fungal Hollows, ice golems and frost skeletons
in the Frozen Hollows, pit balors and living flame in the Ember Halls, warp
skulls and null wisps in the Void Sanctum, bone courtiers and stone trolls in
the Abyssal Court). The milestone bosses are dedicated models — no more
recolored stand-ins — and each biome's rare elite champion (gold-trimmed bar,
an aura in the biome's color) is worth four waves of gold. Stats, saves and
progression are untouched; the Sunless Gate keeps its classic roster.

## The model roster + the four elite values, for your veto
Every roster slot is a one-line swap (the table in [SEC-09.1] +
`tests/pt7_sprites.py` + rebuild):
- Standard foes: BIOME_FOES `sprites` maps (myc/cadaver/sporebat ·
  rimeye/frosts/icegolem · balor/cimp/felem · wskull/nwisp/dspawn ·
  dbones/stroll/thound); the Gate keeps the original 3D bodies.
- Elites: BIOME_ELITES (Nightstalker, Shrieker Matriarch, Hoarfrost Cyclops,
  Kiln Pyromancer, Null Watcher, Abyssal Ettin).
- Bosses: BIOME_BOSSES majorArt/zoneArt (Crimsoncrest/Chieftain ·
  Alchemist/Parasitic Horror · Golem/Runeguard · Wraith/Bloodforge ·
  Necromancer/Guardian · Warbeast/Templar).
The four elite balance values live in `settings/balance.yaml` → `elites:`
(spawn_chance 0.07, hp_mult 2.0, dmg_mult 1.25, gold_mult 4.0) — each is one
edit + rebuild. Everything else is the shipped PT6 value.

## Version note
v26.12.28-PT7 — the seventh patch counter on the series date. If the push
happens after midnight your time, the rename is the standard three-place touch
(version.txt, the T1 pin in tests/pt3_harness.py + the S0 pin in
tests/phase4_polish_harness.py, the CHANGELOG.md heading — plus the README
line) and a rebuild.
