# GameForge changelog

Version numbers were assigned when this log was written. All versions date from December 2026.

## 0.9
- Added: the **Assets page** (Dev-RPT0.2) — the game's art & sound manifest as a tab beside the YAML tabs (it appears when the opened folder holds `graphics.yaml` + `audio.yaml` + `sprites.yaml` and sits inside the game). The tree groups the pack the way the game's inventory docs do: 48 sprite families (717 frames, each family labelled with its clips), 9 party models, 28 statics, and audio by channel. Sprite keys show a live preview with real dimensions.
- Added: **Replace file…** — a native picker per key (PNG for sprites, OGG/WAV for audio), checked against the file's real bytes before anything is written, confirmed with the old→new sizes, size-warned past 4× or 256 KB. The picked file is copied into `assets_src/` under the key's own path and the manifest row follows it — the key never changes, and the owner's `tools/` sources are repointed, never overwritten. Swap, Save all, Build, Play is the whole loop.
- Added: **Add new key…** — three shapes, each under the game build's own name rules: a new last frame for a family's clip (the key is computed and `sprites.yaml`'s frame count grows with it), a new declared static (snake_case, no collisions, no family-prefixed names), and a new audio cue (channel picked, format read from the bytes).
- Added: the build-error jump now lands on the KEY a manifest failure names (on the Assets page), and a manifest-vs-disk size mismatch — an undone swap — says so on the key's panel.
- Changed: Undo/Redo on the Assets tab step back the asset files' edits (the manifest row is the undoable edit; a swapped file stays on disk, unreferenced — the game's build names any mismatch).
- Fixed (repo drift): the repo's loose `gameforge.py` was a stale 0.5-era copy while this log and the README documented 0.7 — resynced from `GameForge.zip` as the 0.9 baseline, so the repo, the zip and the docs tell one story.

## 0.8
- Added: `AI_CODER.md` — the guide for AI coding assistants using GameForge as the game's dev environment (data over code, IDs stable, the edit-save-build-play loop, the game's own gates).

## 0.7
- Added: Redo (Ctrl+Y).
- Added: copy and paste — Ctrl+C copies the selected entry or field (and puts it on the clipboard as YAML text); Ctrl+V pastes it, with a suggested renamed ID for entries and a prompt when a field name clashes. Works across files.
- Added: New file (a new tab) and Save a copy (Ctrl+Shift+S) — a second copy of the current file under a new name.

## 0.6
- Added: Browse pickers in Project — a folder picker for the build folder, a file picker for the play file. Both open where the field already points.
- Added: Open folder starts at the folder you already have open.

## 0.5
- Added: Project, Build (Ctrl+B) and Play (Ctrl+P) — the no-code loop: edit, save, build, play.
- Added: the build runs the game's own command, streams its output into a panel, and on failure jumps to the file — and to the entry when the build reports a line.
- Added: friendly labels in the entry list (`bat  —  Abyssal Creep`).
- Added: the last opened folder is remembered; per-folder profiles (game name, build command, build folder, play file, drop-down lists, label fields) live outside the game folder, so the game's repo checks stay green.
- Added: bare `{dotted.ref}` values display as-is and typing one stores a live ref.
- Changed: saving keeps each file's exact layout — single-quoted text, list indents and bare refs survive a save byte-for-byte (verified on all nine Rogue Tyrants settings files, whose own `build.py` passes on files saved by the editor).
- Fixed: a duplicated entry no longer inherits its source's file position, so a build-error jump lands on the right entry.

## 0.4
- Added: group drop-downs on the left (e.g. `chassis` > `bat`), one entry per ID.
- Added: read-only ID as the first row of the editor.
- Changed: Add entity creates the ID inside the selected group, with blank fields.
- Added: README and this changelog.

## 0.3
- Added: Add field suggests field names already used in the file and copies their layout.
- Added: editable value drop-downs for text fields with two or more known values.
- Added: mouse wheel no longer changes drop-down values.

## 0.2
- Added: Add field (text, whole number, decimal, true/false, group, list) and Delete field.

## 0.1
- First version: open a YAML folder, one tab per file.
- Edit values, search, add, duplicate, delete and undo.
- Backups before saving, restore, and a check for files changed outside the app.
- Broken files are reported and left unchanged.
- `build_exe.bat` to build the Windows `.exe`, plus sample data.

## Testing
0.9 was checked headless on Linux against a copy of the Rogue Tyrants repo —
85 checks: the 0.7 set (redo, copy/paste, new files, Save As, Browse pickers,
tabs, labels, the ref dialect, save byte-fidelity, backups, the full
edit → save → `build.py` → play loop including a deliberately broken build
and recovery) plus the Assets page — the grouped tree, previews, the search
filter, Replace refusals (non-PNG, broken PNG, wrong audio format) and the
tools/ repoint, all three Add-new-key shapes with their refusal paths, the
undo semantics, the build-error jump to the named key, and the game build's
own refusal of a hand-corrupted image and audio file (the key named both
times). A real swap (background + bat death cue) was then built and played
in a live delve before everything was reverted byte-for-byte. The `.exe`
build was not re-tested.
