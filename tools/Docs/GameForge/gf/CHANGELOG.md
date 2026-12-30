# GameForge changelog

Version numbers were assigned when this log was written. All versions date from December 2026.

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
Checked on Linux without a visible window. Not every button has been tested,
and the `.exe` build was not tested by the assistant.
