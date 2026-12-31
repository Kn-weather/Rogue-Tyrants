# GameForge

A no-code editor for game data stored in YAML files. Point it at a folder: each file becomes a tab, each top-level entry appears in the list, and you edit its fields on the right. The Build and Play buttons close the loop — edit, save, build, play, without writing code or hand-editing YAML. And since 0.9, when the folder is the **Rogue Tyrants** `settings/` folder, an **Assets** tab turns the game's art & sound manifest into the same no-code loop: pick a key, replace its file, build, play.

It was built for Rogue Tyrants (`settings/` folder), but works on any folder of block-style YAML data.

GameForge develops in its own repository — github.com/Kn-weather/GameForge (this source, the packaged
.exe and its own repo tree map); the game repository carries the shipped snapshot
(`tools/Docs/GameForge/` + `GameForge.zip`).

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

## The Assets page (0.9 — art & sound, no code)

Open the Rogue Tyrants `settings/` folder and the last tab is **Assets**: the whole embedded pack — 745 sprite keys and 16 audio cues — grouped the way the game's own inventory docs group them.

- **The tree**: 48 sprite families (each labelled with its clips and frame counts, every frame a leaf), 9 party models (each bound family's frames), 28 statics, and audio split into music and effects. The search box filters it like any tab; a new key lists green and a swapped row orange.
- **The panel**: pick a key and see its read-only ID, the file its bytes come from, the size, the format (+ channel for cues) and a live sprite preview with real dimensions. Group nodes explain themselves and carry the Add button.

| Button | What it does |
|---|---|
| Replace file… | Pick the new PNG/OGG/WAV. GameForge checks the file's real bytes (a renamed or broken file is refused before anything is written), shows the old → new sizes — warning when the new file is over 4× the old or 256 KB — then copies it into `assets_src/` under the key's own path and moves the manifest row with it. **The key never changes**; keys that pointed at the game's `tools/` sources are repointed at their own `assets_src/` copy, so the library files are never overwritten. |
| Add new key… | Three shapes, each under the game build's own name rules: a new last frame for a family's clip (the key is computed, and the sprite catalog's frame count grows with it), a new static (snake_case, no collisions, no family-prefixed names), or a new audio cue (channel picked, format read from the bytes). |

- The loop is the same one: Replace → **Save all (Ctrl+S)** → **Build (Ctrl+B)** → **Play (Ctrl+P)**. The game's build embeds the new bytes and regenerates the pack; a failed build that names a manifest key jumps straight to that key on the Assets page.
- Undo (Ctrl+Z) on the Assets tab steps back the manifest edits. A swapped file stays on disk (unreferenced, harmless) — if the row and the file disagree, the key's panel says so and the game's build names the key. Replace again to settle it.
- The game's build is the authority: every file must exist at the manifest's recorded size **and** its bytes must really decode as the declared format — a broken image fails the build with the key named, so bad art can't ship silently.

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
| Add | Ctrl+N | Create an entry with a new ID (blank fields; in a group, the first entry's layout) — on the Assets tab it opens Add new key… instead |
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
- Comments attached to edited or removed rows may move or disappear; everything else keeps its place — all eleven Rogue Tyrants settings files round-trip byte-for-byte.
- Deleting an ID doesn't update anything that refers to it.
- A new entry only works if the game's build accepts it: duplicate a working entry and change its values, rather than adding from blank.
- Rogue Tyrants declares its settings files: a new file or a saved copy in its `settings/` folder will fail the game's repo check. Keep copies elsewhere, or move one in deliberately when you mean it.
- On the Assets page, the entity tools (Duplicate, Delete, Add field, Copy, Paste) don't act — the page edits art through its own buttons. A brand-new animation family is still a catalog edit: duplicate a family on the Sprites tab, then add its frames with Add new key….

## The AI coder's guide

`AI_CODER.md` (beside this file) is written for AI coding assistants that work
on the game: use GameForge as the dev environment, put every change you can
into the YAML settings, keep IDs stable, and run the game's own gates before
calling anything done. Hand it to any AI you enlist.

## Testing

Version 0.9 was checked headless on Linux against a copy of the Rogue Tyrants repo: 85 checks — the 0.7 set (redo, copy/paste, new files, Save As, the Browse pickers, tabs, labels, the ref dialect, save byte-fidelity, backups, and the full edit → save → `build.py` → play loop including a deliberately broken build and recovery) plus the Assets page: the grouped tree and its counts, previews, the search filter, Replace refusals (non-PNG, broken PNG, wrong audio format) and the tools/ repoint, all three Add-new-key shapes with their refusal paths, the undo semantics, the build-error jump to the named key, and the game build's own refusal of a hand-corrupted image and audio file. A real swap (the level background + the bat death cue) was built and played in a live delve, then reverted byte-for-byte. The `.exe` build was not re-tested.
