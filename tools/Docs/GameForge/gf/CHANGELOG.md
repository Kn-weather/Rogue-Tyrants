# GameForge changelog

Version numbers were assigned when this log was written. All versions date from December 2026.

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
0.7 was checked headless on Linux against a copy of the Rogue Tyrants repo —
69 checks: tabs, labels, ID-first editing, the ref dialect, save byte-fidelity,
backups, add/duplicate/delete/undo, the full edit → save → `build.py` → play
loop (including a deliberately broken build and its recovery), and the Project
dialog's Browse pickers, and the 0.7 set (redo, copy/paste, new files, Save As). The `.exe` build was not re-tested.
