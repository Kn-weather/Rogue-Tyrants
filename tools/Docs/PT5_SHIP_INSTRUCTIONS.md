# PT5 ship instructions — v26.12.28-PT5 (PT1.6: The D&D Attribute System)

## What this is
The complete v26.12.28-PT5 update bundle. Every changed and new file is
here in its repo-relative path. Replace the repo counterparts (or let
GitHub Desktop sync the folder), then verify with the two gates.

## Files in this bundle
Modified (23): index.html (rebuilt), version.txt, CHANGELOG.md, README.md,
build.py, AI-EDITOR-STANDING-DIRECTIVE.md,
src/core/14-core.js, src/core/11-saveload.js,
src/combat/09.2-run-engine.js, src/combat/09.4-combat-core.js,
src/data/06.3-encounters.js, src/ui/06.4-dm-modal.js,
src/ui/08.3-draft-modal.js, src/town/05.6-records-settings.js,
src/page/01-head.html, settings/balance.yaml, tests/pt3_harness.py,
tests/phase4_polish_harness.py, tests/release_check.py,
"tools/Docs/Project Instructions.txt",
"tools/Docs/Html Table Of Contents.txt",
"tools/Docs/Repo Tree Table Of Contents.txt"

New (4): tools/Backups/index_v26.12.28-PT4.html (the pre-update release),
tools/Docs/v26.12.28-PT5_PATCH_NOTES.md,
version/v26.12.28-PT5/index.html (the archived new release),
PT5_SHIP_INSTRUCTIONS.md (this file)

NOT repo files (bundle root only — paste into Update_Planning.doc, then
discard; keeping them out of tools/Docs is deliberate, see below):
v26.12.28-PT5_Planning_Entry_Drafts.txt

## About the planning drafts (changed workflow)
Your PT4 push deleted the consumed planning drafts and the preview PDFs
from tools/Docs — which is fine, but build.py's REPO_TREE still declared
them, so the release gate's DOCS TOC PAIR check failed on the pristine
baseline (recorded in the patch notes, §1). This phase retires those 11
stale rows, and from now on the planning entry drafts ship at the BUNDLE
ROOT instead of tools/Docs/ — paste them into Update_Planning.doc and
delete the file; nothing in the repo tree depends on them.

## Apply
1. Copy every file in this bundle over the repo (paths preserved).
2. Optional reproducibility check: `python build.py` — the rebuilt
   index.html is byte-identical (5,064,257 bytes, 5,522 lines).
3. Run both gates on the exact release file:
   - `python build.py --check`
   - `python tests/release_check.py`
   Expected: all 9 checks, REGRESSIONS 64/64.
4. Update Update_Planning.doc from the paste-ready drafts
   (v26.12.28-PT5_Planning_Entry_Drafts.txt at the bundle root): the
   status line, the PT1.5 + PT1.6 phase flips, the new history entry.
5. Commit + push as usual (e.g. "v26.12.28-PT5 update").

## Rollback
tools/Backups/index_v26.12.28-PT4.html is the pre-update release —
copy it back to index.html to restore v26.12.28-PT4.

## Player-facing note
The first Dungeon Master meeting after this update opens CHARACTER
CREATION (8 attribute points) at the phase-9.5 boundary of the first
floor — existing saves adopt the default all-10s sheet and meet him at
their next floor's boundary. Nothing else changes for ongoing saves.

## Version note
v26.12.28-PT5 — the fifth patch counter on the series date. If the push
happens after midnight your time, the rename is the standard three-place
touch (version.txt, the T1 pin in tests/pt3_harness.py + the S0 pin in
tests/phase4_polish_harness.py, the CHANGELOG.md heading — plus the
README line) and a rebuild.
