# GameForge

A no-code editor for game data stored in YAML files. Point it at a folder: each file becomes a tab, each top-level entry appears in the list, and you edit its fields on the right. The Build and Play buttons close the loop — edit, save, build, play, without writing code or hand-editing YAML.

It was built for Rogue Tyrants (`settings/` folder), but works on any folder of block-style YAML data.

## Build and run (Windows)

1. Install [Python](https://www.python.org/downloads/).
2. Unzip the folder and double-click `build_exe.bat`. It needs internet access to download PySide6, ruamel.yaml and PyInstaller.
3. Run `dist\GameForge.exe`.
4. Click **Open folder** and pick `sample` to try it out.

To run it without building an `.exe`, open a terminal in the GameForge folder:

```
py -m pip install PySide6 ruamel.yaml
py gameforge.py sample
```

## The no-code loop

| Button | Shortcut | What it does |
|---|---|---|
| Project | | Set the game name, build command, build folder, play file and drop-down lists — both path fields have a **Browse** picker |
| Build | Ctrl+B | Save if asked, then run the game's own build command |
| Play | Ctrl+P | Open the built game file |

- Open a `settings` folder whose parent holds `build.py` and `index.html`, and the project fills itself in: build command `python build.py`, play file `index.html`. If your machine needs `py build.py` instead, change it once in Project.
- The Browse pickers open where the field already points: the build folder picker at the build folder, the play file picker at the game file (offering `*.html` first, then anything).
- Build output streams into the panel at the bottom. If the build fails, GameForge jumps to the file it complained about — and to the entry, when the build names a line.
- Profile files live in `GameForge` in your user folder, never inside the game folder, so the game's repo checks stay green.
- The last folder you opened is remembered for next time.

## Your data files

- GameForge reads the `.yaml` and `.yml` files directly inside the folder you open, not in subfolders.
- A file named `schema.yaml` or `schema.yml` is ignored.
- Each file must be a set of named entries. The name is the entry's ID:

```yaml
wolf:
  name: Dire Wolf
  cost: 40
  unlocked: false
golem:
  name: Stone Golem
  cost: 90
  tags: [tank, front]
```

- In the list, group children show a friendly label — `bat  —  Abyssal Creep` — built from the `name` or `title` field (per file, if you set it in Project's Drop-down lists / labels).
- A file that can't be read gets a tab marked **(error)** and is left unchanged.

## The `{dotted.ref}` dialect

Some games read bare reference values, like `cd_speed: {balance.cooldowns.battle_fervor_speed}`. GameForge shows them as-is in the editor, and typing `{balance.anything.value}` into a text field stores it as a live ref — not as quoted text.

## Using it

| Action | Shortcut | What it does |
|---|---|---|
| New file | | Create a new YAML file in the folder (a new tab) |
| Open folder | Ctrl+O | Choose the folder to edit |
| Save all | Ctrl+S | Back up the data files, then save every changed file |
| Save a copy | Ctrl+Shift+S | Write a second copy of this file under a new name |
| Undo | Ctrl+Z | Undo the last change in the current tab |
| Redo | Ctrl+Y | Redo the last undone change in the current tab |
| Copy | Ctrl+C | Copy the selected entry or field (also as YAML text to the clipboard) |
| Paste | Ctrl+V | Paste what was copied — entries get a suggested renamed ID, a clashing field name is asked for |
| Add | Ctrl+N | Create an entry with a new ID (blank fields; in a group, the first entry's layout) |
| Duplicate | Ctrl+D | Copy the selected entry under a new ID |
| Delete | | Remove the selected entry, after asking |
| Add field | Ctrl+Shift+N | Add to the entry, or inside the selected group or list |
| Delete field | | Remove the selected field, after asking |
| Restore backup | | Copy a backup's files over the ones in your folder |
| Reload | F5 | Read the folder from disk again |

- Copy and paste work across files: copy an entry in one tab, paste it in another.
- Ctrl+C inside a text box copies selected text, as usual — the entry clipboard is untouched.
- The search box filters the current tab by ID, label or field value.
- The editor opens with the read-only ID as the first row; the fields follow.
- New entries are shown in green and changed ones in orange, until you reload.
- A `*` in the window title and tab means unsaved changes.
- A number field only accepts numbers. A whole-number field doesn't accept decimals.
- Text is always saved single-quoted, exactly as the game's strict YAML dialects expect.
- If a file was changed by another program since you opened it, nothing is saved. Reload first, which discards your unsaved changes.

## Backups

Saved to `GameForgeBackups` in your user folder, one dated folder per save or restore, per data folder. Each holds all the YAML files as they were on disk just before. Files a restore doesn't include are left as they are.

## Limits

- No schema checks or linked-ID dropdowns. Value dropdowns offer values already in the file, plus any you list in Project.
- Comments attached to edited or removed rows may move or disappear; everything else keeps its place — all nine Rogue Tyrants settings files round-trip byte-for-byte.
- Deleting an ID doesn't update anything that refers to it.
- A new entry only works if the game's build accepts it: duplicate a working entry and change its values, rather than adding from blank.
- Rogue Tyrants declares its settings files: a new file or a saved copy in its `settings/` folder will fail the game's repo check. Keep copies elsewhere, or move one in deliberately when you mean it.

## The AI coder's guide

`AI_CODER.md` (beside this file) is written for AI coding assistants that work
on the game: use GameForge as the dev environment, put every change you can
into the YAML settings, keep IDs stable, and run the game's own gates before
calling anything done. Hand it to any AI you enlist.

## Testing

Version 0.7 was checked headless on Linux against a copy of the Rogue Tyrants repo: 69 checks covering tabs, labels, editing, the ref dialect, save byte-fidelity, backups, add/duplicate/delete/undo, and the full edit → save → `build.py` → play loop (including a deliberately broken build and recovery), and the Project dialog's Browse pickers. The `.exe` build was not re-tested.
