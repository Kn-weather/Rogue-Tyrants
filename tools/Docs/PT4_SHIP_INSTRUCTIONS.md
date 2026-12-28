# PT4 ship instructions — v26.12.28-PT4 (PT1.5: Combat Log Improvements)

## What this is
The complete v26.12.28-PT4 update bundle. Every changed and new file is
here in its repo-relative path. Replace the repo counterparts (or let
GitHub Desktop sync the folder), then verify with the two gates.

## Files in this bundle
Modified (21): index.html (rebuilt), version.txt, CHANGELOG.md, README.md,
build.py, AI-EDITOR-STANDING-DIRECTIVE.md,
src/core/15-run-services.js, src/ui/03.5-hud.js,
src/combat/09.4-combat-core.js, src/combat/09.2-run-engine.js,
src/core/16-loop-boot.js, src/ui/08.3-draft-modal.js,
src/styles/03.1-hud.css, src/town/05.6-records-settings.js,
src/page/01-head.html, tests/pt3_harness.py,
tests/phase4_polish_harness.py, tests/release_check.py,
"tools/Docs/Project Instructions.txt",
"tools/Docs/Html Table Of Contents.txt",
"tools/Docs/Repo Tree Table Of Contents.txt"

New (4): tools/Backups/index_v26.12.28-PT3.html (the pre-update release),
tools/Docs/v26.12.28-PT4_PATCH_NOTES.md,
tools/Docs/v26.12.28-PT4_Planning_Entry_Drafts.txt,
version/v26.12.28-PT4/index.html (the archived new release)

## Apply
1. Copy every file in this bundle over the repo (paths preserved).
2. Optional reproducibility check: `python build.py` — the rebuilt
   index.html is byte-identical (5,051,308 bytes, 5,338 lines).
3. Run both gates on the exact release file:
   - `python build.py --check`
   - `python tests/release_check.py`
   Expected: all 9 checks, REGRESSIONS 58/58.
4. Update Update_Planning.doc from the paste-ready drafts
   (v26.12.28-PT4_Planning_Entry_Drafts.txt): the status line, the
   PT1.4 + PT1.5 phase flips, the new history entry.
5. Commit + push as usual (e.g. "v26.12.28-PT4 update").

## Rollback
tools/Backups/index_v26.12.28-PT3.html is the pre-update release —
copy it back to index.html to restore v26.12.28-PT3.

## Version note
v26.12.28-PT4 — the fourth patch counter on the series date. If the push
happens after midnight your time, the rename is the standard three-place
touch (version.txt, the T1 pin in tests/pt3_harness.py + the S0 pin in
tests/phase4_polish_harness.py, the CHANGELOG.md heading — plus the
README line) and a rebuild.
