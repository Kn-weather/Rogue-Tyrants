# AI_CODER.md — using GameForge as this game's dev environment

You (an AI coding assistant) are working on a game whose owner edits data through
**GameForge** — a no-code YAML editor. Your job is to make changes that the owner
can later re-make, tune and extend **without code and without you**. This guide
is the contract between your work and their editing surface.

## Where GameForge lives

GameForge develops in its own repository — github.com/Kn-weather/GameForge (the
source, the packaged .exe, its own README + CHANGELOG and repo tree map). The
game repository carries the shipped snapshot: `tools/Docs/GameForge/` (the loose
gf/ source tree) + `tools/Docs/GameForge.zip`. The two must always tell one
story — when the editor changes, resync both copies, and the game's CHANGELOG
records which GameForge version shipped with it.

## The one rule

Art and audio ride the same principle since Dev-RPT0.1: the pack keys live in
`settings/graphics.yaml` (745 sprite keys) and `settings/audio.yaml` (16
cues + channels), each row pointing at the file that holds the bytes
(`assets_src/…`, or the owner's `tools/…` sources where they matched
byte-for-byte). The build regenerates the embedded pack from these manifests
— swap art by replacing the file a row points at, never by renaming a key.
Since GameForge 0.9 (Dev-RPT0.2) the owner swaps art through its **Assets
page** without you: Replace file… copies the new art into `assets_src/`
under the key's own path (the `tools/` sources are repointed, never
overwritten) and moves the manifest row; Add new key… lands a new clip
frame, static or cue under the build's own name rules. Your job on art
tasks is the plumbing around that loop (a new family or model binding,
draw-path changes, the build's validation) — not the bytes. And the build
polices the loop: a file whose bytes don't decode as the declared format
fails the build with the key named, so bad art can't ship silently. After
any pack or catalog change, regenerate the game's two inventory docs
(`python build.py --assets-txt`, Dev-RPT0.3): the release gate's ASSETS
INVENTORY check refuses a stale pair, and those docs are the map the Assets
page's grouping mirrors.

**Every change you can put in a YAML settings file, you must.** Code lives in
`src/`; data lives in `settings/*.yaml`. If you find yourself hardcoding a name,
a number, a color, a roster entry or a cooldown into JavaScript, stop — add the
setting to the right YAML file (declaring it in the game's build schema if the
game validates one), and read it through the file's token/reference system.
Each setting you promote is one more thing the owner can edit in GameForge,
forever. The game's own `AI_GUIDE.md` maps tasks to files.

## The loop (learn it, use it, recommend it)

1. **Open folder** — point GameForge at the game's `settings/` folder (it
   auto-detects a `build.py` + `index.html` parent and fills in the Project).
2. **Edit** — tabs are files, the left list is entries (grouped, with friendly
   labels), the right side is fields. The ID is the first row and read-only —
   IDs are permanent save keys. On the game's `settings/` folder an **Assets**
   tab sits beside the YAML tabs: the whole art & sound manifest grouped like
   the game's inventory docs — pick a key, Replace file…, Add new key….
3. **Save all (Ctrl+S)** — backs up first, writes byte-faithful YAML
   (single-quoted text, list indents, bare `{dotted.ref}` values all survive).
4. **Build (Ctrl+B)** — runs the game's own build. Failures stream into the
   panel and jump to the offending file (and entry when the build names a
   line); a manifest failure names the KEY and the Assets page selects it.
5. **Play (Ctrl+P)** — opens the built game.

If you are making a data-only change, doing it through the game's YAML directly
is fine — but verify with the game's own build before calling it done. Never
hand-edit the generated `index.html`; it is rebuilt from `src/` + `settings/`
and your edits would be thrown away.

## Data rules the editor preserves (and you must not break)

- Text values are **single-quoted**; numbers are bare. The editor enforces this.
- A value like `cd_speed: {balance.cooldowns.battle_fervor_speed}` is a **live
  reference** — type it as `{a.b.c}` in GameForge and it stays live.
- **IDs never get renamed.** Display names change freely; ids are save keys.
- New entities should be made by **Duplicate + rename + edit** (a valid entry
  copied), not from blank — the game's build validates closed field sets, and a
  blank entry usually fails it.
- Comments, ordering and layout survive a GameForge save byte-for-byte.

## Safety net

- GameForge backs up every save to `GameForgeBackups` in the user folder
  (per data folder, timestamped) — Restore Backup is there when needed.
- Project settings (build command, play file, drop-down lists) live OUTSIDE the
  game folder, so repo hygiene checks stay green.

## Before you call any change done

Run the game's own gates on the exact file that will ship (for Rogue Tyrants:
`python build.py --check` and `python patch/release_check.py` from the repo
root — both must pass; the gate includes the ASSETS INVENTORY pair, so a pack
or catalog change needs its `--assets-txt` regeneration first). Then the
owner's part stays true: their push is the only manual step.
