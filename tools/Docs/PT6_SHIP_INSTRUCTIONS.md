# PT6 ship instructions — v26.12.28-PT6 (PT1.7: Mana Economy Balancing)

## What this is
The complete v26.12.28-PT6 update bundle. Every changed and new file is
here in its repo-relative path. Replace the repo counterparts (or let
GitHub Desktop sync the folder), then verify with the two gates.

## Files in this bundle
Modified (17): index.html (rebuilt), version.txt, CHANGELOG.md, README.md,
build.py, AI-EDITOR-STANDING-DIRECTIVE.md,
src/combat/09.4-combat-core.js, src/town/05.6-records-settings.js,
src/page/01-head.html, settings/characters.yaml, settings/balance.yaml,
tests/pt3_harness.py, tests/phase4_polish_harness.py,
tests/release_check.py,
"tools/Docs/Project Instructions.txt",
"tools/Docs/Html Table Of Contents.txt",
"tools/Docs/Repo Tree Table Of Contents.txt"

New (4): tools/Backups/index_v26.12.28-PT5.html (the pre-update release),
tools/Docs/v26.12.28-PT6_PATCH_NOTES.md,
tools/Docs/PT6_SHIP_INSTRUCTIONS.md (this file — note it lives in
tools/Docs/ now, matching where you put PT4's and PT5's),
version/v26.12.28-PT6/index.html (the archived new release)

NOT repo files (bundle root only — paste into Update_Planning.doc, then
discard): v26.12.28-PT6_Planning_Entry_Drafts.txt

## The repo-map repair in this update
Your PT5 apply moved PT4_SHIP_INSTRUCTIONS.md and PT5_SHIP_INSTRUCTIONS.md
from the repo root into tools/Docs/ — which is fine, but build.py's
REPO_TREE still declared them at the root, so the release gate's DOCS TOC
PAIR check failed on the pristine baseline (recorded in the patch notes,
§1). This update repoints both rows to their real tools/Docs/ locations
and declares PT6's ship instructions there directly — nothing for you to
do, just don't be surprised that the file list above puts this file in
tools/Docs/.

## Apply
1. Copy every file in this bundle over the repo (paths preserved).
2. Optional reproducibility check: `python build.py` — the rebuilt
   index.html is byte-identical (5,066,723 bytes, 5,547 lines).
3. Run both gates on the exact release file:
   - `python build.py --check`
   - `python tests/release_check.py`
   Expected: all 9 checks, REGRESSIONS 70/70.
4. Update Update_Planning.doc from the paste-ready drafts
   (v26.12.28-PT6_Planning_Entry_Drafts.txt at the bundle root): the
   status line, the PT1.7 phase flip, the new history entry.
5. Commit + push as usual (e.g. "v26.12.28-PT6 update").

## Rollback
tools/Backups/index_v26.12.28-PT5.html is the pre-update release —
copy it back to index.html to restore v26.12.28-PT5.

## Player-facing note
Mana starvation is gone: a hasted raid (Quickdraw + Action Economy +
Battle Hymn) now fights at the speed it paid for instead of collapsing to
a quarter of it, the Seraph's bolts sustain (14 mana, was 16), and the
hero's crit boons (Crit Fireball splash, Vampiric Essence heal) fire on
realistic crit rates. Class specials (30 mana), the Cleric's full-bar
resurrection oath and the hero's all-crit windows still drain — resource
management stays meaningful. Existing saves are untouched (mana is
run-state only).

## The two balance values, for your veto
Both are one edit + rebuild if you want them different:
- `settings/balance.yaml` → `mana.hero_regen` (shipped 12, was a hardcoded
  6) — the hero's crit-proc fuel recovery.
- `settings/characters.yaml` → `mage.attack_mana` (shipped 14, was 16) —
  the Seraph's bolt cost.
Everything else is the shipped PT5 value.

## Version note
v26.12.28-PT6 — the sixth patch counter on the series date. If the push
happens after midnight your time, the rename is the standard three-place
touch (version.txt, the T1 pin in tests/pt3_harness.py + the S0 pin in
tests/phase4_polish_harness.py, the CHANGELOG.md heading — plus the
README line) and a rebuild.
