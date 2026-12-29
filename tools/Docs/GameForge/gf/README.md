# GameForge

A small desktop editor for game data stored in YAML files. Point it at a folder: each file becomes a tab, each top-level entry appears in the list, and you edit its fields on the right.

This is a first version. It has not yet been tested on Windows, so work on copies of your files.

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

A file that can't be read gets a tab marked **(error)** and is left unchanged.

## Using it

| Action | Shortcut | What it does |
|---|---|---|
| Open folder | Ctrl+O | Choose the folder to edit |
| Save all | Ctrl+S | Back up the data files, then save every changed file |
| Undo | Ctrl+Z | Undo the last change in the current tab |
| Add | Ctrl+N | Create an entry with a new ID and a `name` field |
| Duplicate | Ctrl+D | Copy the selected entry under a new ID |
| Delete | | Remove the selected entry, after asking |
| Restore backup | | Copy a backup's files over the ones in your folder |
| Reload | F5 | Read the folder from disk again |

- The search box filters the current tab by ID or field value.
- New entries are shown in green and changed ones in orange, until you reload.
- A `*` in the window title means there are unsaved changes.
- A number field only accepts numbers. A whole-number field doesn't accept decimals.
- If a file was changed by another program since you opened it, nothing is saved. Reload first, which discards your unsaved changes.

## Backups

Every save and restore first copies your data files to:

```
%USERPROFILE%\GameForgeBackups\<folder name>-<code>\<date and time>\
```

To go back, click **Restore backup** and choose one of the dated folders. Files that aren't in the backup are left as they are. Old backups are never deleted automatically.

## Limits

- You can edit existing fields, but can't add or remove fields or list items. Duplicate a similar entry to get the same fields.
- You can't rename an ID. Deleting an entry does not update other entries that refer to it.
- Comments inside lists or near deleted entries may move or disappear, and saving may change some indentation.
- There are no linked dropdowns or Git buttons.
