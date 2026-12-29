# PT8 ship instructions — v26.12.28-PT8 (PT1.9: Inventory, Potions and Trophies)

## What this is
The complete v26.12.28-PT8 update bundle. Every changed and new file is here
in its repo-relative path. Replace the repo counterparts (or let GitHub
Desktop sync the folder), then verify with the two gates.

## Files in this bundle
Modified (24): index.html (rebuilt), version.txt, CHANGELOG.md, README.md,
build.py, AI-EDITOR-STANDING-DIRECTIVE.md,
src/page/01-head.html, src/page/03.4-hud-markup.html,
src/combat/09.2-run-engine.js, src/combat/09.4-combat-core.js,
src/core/14-core.js, src/core/11-saveload.js, src/ui/04.3-icons.js,
src/ui/03.5-hud.js, src/styles/03.2-hud-tray.css, src/styles/05.1-town.css,
src/town/05.6-records-settings.js, settings/balance.yaml,
tests/pt3_harness.py (T1 pin + the six I-checks, 76 -> 82),
tests/phase4_polish_harness.py (S0 pin),
tests/release_check.py (the 76->82-check prose),
"tools/Docs/Project Instructions.txt",
"tools/Docs/Html Table Of Contents.txt",
"tools/Docs/Repo Tree Table Of Contents.txt"

New (4): tools/Backups/index_v26.12.28-PT7.html (the pre-update release),
tools/Docs/v26.12.28-PT8_PATCH_NOTES.md,
tools/Docs/PT8_SHIP_INSTRUCTIONS.md (this file),
version/v26.12.28-PT8/index.html (the archived new release)

NOT repo files (bundle root only — paste into Update_Planning.doc, then
discard): v26.12.28-PT8_Planning_Entry_Drafts.txt

One bookkeeping note: your PT7 apply committed the bundle-root file
`v26.12.28-PT7_Planning_Entry_Drafts.txt` into the repo root. This bundle's
build.py declares that row in REPO_TREE so the gate reads your real tree —
if you later delete that file (the consume-and-delete workflow), just remove
its REPO_TREE row in build.py at the same time (the declare-first rule will
remind you loudly otherwise).

## Apply
1. Copy every file in this bundle over the repo (paths preserved).
2. Optional reproducibility check: `python build.py` — the rebuilt index.html
   is byte-identical (6,050,696 bytes, 5,952 lines).
3. Run both gates on the exact release file:
   - `python build.py --check`
   - `python tests/release_check.py`
   Expected: all 9 checks, REGRESSIONS 82/82.
4. Update Update_Planning.doc from the paste-ready drafts
   (v26.12.28-PT8_Planning_Entry_Drafts.txt at the bundle root): the status
   line, the PT1.9 phase flip, the new history entry.
5. Commit + push as usual (e.g. "v26.12.28-PT8 update").

## Rollback
tools/Backups/index_v26.12.28-PT7.html is the pre-update release — copy it
back to index.html to restore v26.12.28-PT7.

## Player-facing note
The raid now carries a satchel. Bosses drop potions — the floor Tyrant
sometimes, each biome's Major Boss and Zone Boss always — up to three of each
per delve. Two flask buttons sit above the combat log: tap one to drink for
the WHOLE raid (health = half of every living member's max HP, mana = half
their mana; the fallen stay fallen). Unused potions die with the delve — but
trophies are forever: the first kill of each Major and Zone Boss claims its
trophy, exactly once, and the shelf of twelve lives in Records with its claim
dates. Stats, foes and progression are untouched.

## The seven inventory values, for your veto
`settings/balance.yaml` → `inventory:` (each is one edit + rebuild):
- potion_hp_frac 0.5 / potion_mp_frac 0.5 — the drink strengths
- stack_max 3 — the per-type carry cap per delve
- tyrant_drop_chance 0.35 — the everyday floor Tyrant's flask chance
- major_drop_chance 1.0 — the Major Boss guarantee
- zone_drop_hp 1 / zone_drop_mp 1 — the Zone Boss pair
Everything else in the file is the shipped PT7 value.

## Version note
v26.12.28-PT8 — the eighth patch counter on the series date. If the push
happens after midnight your time, the rename is the standard three-place touch
(version.txt, the T1 pin in tests/pt3_harness.py + the S0 pin in
tests/phase4_polish_harness.py, the CHANGELOG.md heading — plus the README
line) and a rebuild.
