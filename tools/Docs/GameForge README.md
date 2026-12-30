# GameForge

A local editor for game data stored in YAML files, laid out like Kenshi's FCS.

## Build (Windows)
1. Install Python from python.org.
2. Double-click `build_exe.bat` (needs internet the first time).
3. Run `dist\GameForge.exe`.

To run without building: `py -m pip install PySide6 ruamel.yaml`, then `py gameforge.py`.

## How files appear
- Each `.yaml` or `.yml` file in the folder is a tab. `schema.yaml` is skipped.
- Each top-level key is an entry in the list.
- If every value under a key is itself a set of fields, the key is a drop-down group
  (`chassis` > `bat`, `skeleton`).
- A top-level entry made only of sub-groups is also shown as a group.

## Editing
| Button | What it does |
|---|---|
| Open folder (Ctrl+O) | Choose your settings folder |
| Save all (Ctrl+S) | Back up, then save changed files |
| Undo (Ctrl+Z) | Undo the last change in this tab |
| Add entity (Ctrl+N) | New ID. In a group, copies the first entry's fields, blank |
| Duplicate (Ctrl+D) | New ID with the selected entry's values |
| Delete entity | Remove the selected entry or group |
| Add field (Ctrl+Shift+N) | Add to the entry, or inside the selected group or list |
| Delete field | Remove the selected field |
| Restore backup | Copy a backup over the open folder |
| Reload (F5) | Read the files again |

Green entries are new. Orange entries have changed since the folder was opened.
IDs can't be renamed.

## Backups
Saved to `GameForgeBackups` in your user folder, one dated folder per save or restore.
Each holds all the YAML files as they were on disk just before. Files a restore
doesn't include are left as they are.

## Limits
- No schema checks or linked-ID dropdowns. Value dropdowns only offer values already in the file.
- No Git buttons.
- Comments in lists or near deleted entries may move or disappear.
- Deleting an ID doesn't update anything that refers to it.

## After editing
Run your game's build (for Rogue Tyrants, `python build.py`) and test before committing.
A new field or ID only works if the game's code supports it.
