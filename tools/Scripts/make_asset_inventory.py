#!/usr/bin/env python3
"""Generate tools/Docs/Game Graphics Inventory.txt + Game Audio Inventory.txt
from the repo's real data: the embedded pack (src/assets/13-assets.js), the
sprite catalog (settings/sprites.yaml) and the foe table (settings/mobs.yaml).
Run from the repo root:  python3 scripts/make_asset_inventory.py [version]
(planned to fold into build.py as --assets-txt in Dev-RPT0.3)."""
import json, re, sys
from collections import OrderedDict

VER = sys.argv[1] if len(sys.argv) > 1 else open('version.txt').read().strip()
BAR_L = '     ' + '═' * 93

# ── the pack ────────────────────────────────────────────────────────────────
src = open('src/assets/13-assets.js').read()
assets = json.loads(src[src.index('{'):].rstrip().rstrip(';'))
SPR, AUD = assets['sprites'], assets['audio']
kb = lambda n: f"{int(round(n / 1024))} KB"

# ── the sprite catalog ──────────────────────────────────────────────────────
sy = open('settings/sprites.yaml').read()
def section(name, stop):
    return sy[sy.index('\n' + name + ':'):sy.index('\n' + stop + ':')]
fams = OrderedDict()
for m in re.finditer(r'^  ([a-z0-9_]+):\n((?:    .*\n)+)', section('families', 'models'), re.M):
    fam, body = m.group(1), m.group(2)
    clips = OrderedDict()
    for cm in re.finditer(r'^    ([a-z_]+):\n((?:      .*\n)+)', body, re.M):
        clip, cb = cm.group(1), cm.group(2)
        g = lambda f, d='?': (re.search(rf'^      {f}: (\S+)', cb, re.M) or [None, d])[1]
        if re.search(r'^      frames:', cb, re.M):
            clips[clip] = dict(frames=int(g('frames')), fps=g('fps'), first=int(g('first', '1')))
    if clips:
        fc = re.search(r"^    facing: '(\w+)'", body, re.M)
        fams[fam] = dict(facing=fc.group(1) if fc else 'west', clips=clips)
models = OrderedDict()
for m in re.finditer(r'^  ([a-z0-9_]+):\n((?:    .*\n)+)', section('models', 'statics'), re.M):
    models[m.group(1)] = re.search(r"family: '?([a-z0-9_]+)'?", m.group(2)).group(1)
statics = [m.group(1) for m in re.finditer(r'^  ([a-z0-9_]+): true', sy[sy.index('\nstatics:'):], re.M)]

# ── the foe table: who uses each family ─────────────────────────────────────
my = open('settings/mobs.yaml').read()
chassis_txt = my[my.index('\nchassis:'):my.index('\nbands:')]
bands_txt = my[my.index('\nbands:'):]
uses = {}
for cid, spr in re.findall(r"^  ([a-z0-9_]+):\n(?:    [^\n]*\n)*?    sprite: '([a-z0-9_]+)'", chassis_txt, re.M):
    uses.setdefault(spr, []).append(f'chassis {cid}')
for band in re.finditer(r'^  ([a-z0-9_]+):\n((?:    .*\n)+)', bands_txt, re.M):
    b, body = band.group(1), band.group(2)
    for kind, art in re.findall(r"^      (major_art|zone_art): '([a-z0-9_]+)'", body, re.M):
        uses.setdefault(art, []).append(f"{kind.replace('_art', '')} boss · {b}")
    for art in re.findall(r"^      art: '([a-z0-9_]+)'", body, re.M):
        uses.setdefault(art, []).append(f"elite champion · {b}")
    for foe, spr in re.findall(r"^      ([a-z0-9_]+):\n(?:        [^\n]*\n)*?        sprite: '([a-z0-9_]+)'", body, re.M):
        uses.setdefault(spr, []).append(f"foe {foe} · {b}")
model_fams = {v: [k for k, x in models.items() if x == v] for v in models.values()}
FAM_NOTES = {'flame': 'torch flicker (world FX)', 'candle': 'town candle flicker (world FX)',
             'boss': 'the Sunless Gate zone boss · the Tyrant fallback art'}
def who_of(fam):
    if fam in model_fams:
        return 'party model ' + ', '.join(model_fams[fam])
    if uses.get(fam):
        return '; '.join(uses[fam])
    return FAM_NOTES.get(fam, '—')

# ── graphics doc ────────────────────────────────────────────────────────────
L = []
A = L.append
A('<!' + '═' * 93)
A(f'     CRITICAL ELEMENTS: ROGUE TYRANTS · {VER} · GAME GRAPHICS INVENTORY')
A(BAR_L)
A('     Every graphic the game can draw, where it lives and who uses it —')
A('     generated from the repo (src/assets/13-assets.js + settings/sprites.yaml')
A('     + settings/mobs.yaml), so it never drifts from the real pack. The')
A('     chain: the pack is embedded at build (base64 inside index.html as')
A('     window.ASSETS.sprites), the catalog (settings/sprites.yaml) maps every')
A('     family / model / static onto it, and the runtime draws through the')
A('     catalog only — art is replaced by giving a pack key a new image,')
A('     never by touching code. The Dev-RPT0 plan (Update_Planning.doc) moves')
A('     the pack source to files + manifest so GameForge can swap it no-code.')
A(BAR_L)
A('')
A('  1. THE PACK — window.ASSETS.sprites (src/assets/13-assets.js, [SEC-13])')
A(f'     {len(SPR)} keys · {kb(sum(len(v) for v in SPR.values()))} of base64 PNG ·')
A('     key naming: <family>_<clip>_<frame> for animation frames (bat_idle_1 …),')
A('     bare keys for statics and world art.')
A('')
A('  2. ANIMATION FAMILIES — settings/sprites.yaml (the catalog)')
A(f'     {len(fams)} families · {sum(len(f["clips"]) for f in fams.values())} clips ·')
A(f'     {sum(c["frames"] for f in fams.values() for c in f["clips"].values())} frames total.')
A('')
A('     FAMILY        FACING  CLIPS (frames)                       USED BY')
A('     ' + '-' * 88)
for fam, f in fams.items():
    clips = ' '.join(f"{c}({v['frames']})" for c, v in f['clips'].items())
    A(f'     {fam:<14} {f["facing"]:<7} {clips:<36} {who_of(fam)[:50]}')
A('')
A('  3. PARTY MODELS — settings/sprites.yaml models (the runtime ids)')
A('     each model binds a runtime id to its pack family; every model carries')
A('     the idle + attack draw contract ([SEC-12] partyFam).')
A('')
A('     MODEL       FAMILY      DRAWS')
A('     ' + '-' * 52)
DRAWN = {'hero': 'the clicker — idle, attack, charge poses', 'king': 'rally banner',
         'archer': 'volley', 'cleric': 'heal + raise', 'mage': 'spellfire',
         'engineer': 'bombs', 'wolf': 'companion', 'golem': 'companion',
         'phantom': 'companion'}
for mid, fam in models.items():
    A(f'     {mid:<12} {fam:<11} {DRAWN.get(mid, "—")}')
A('')
A('  4. STATICS — the closed single-image catalog (key = the pack key)')
A('')
for i in range(0, len(statics), 4):
    A('     ' + '  '.join(s.ljust(18) for s in statics[i:i + 4]))
A('')
known = set(statics)
for fam, f in fams.items():
    for clip, c in f['clips'].items():
        prefix = fam if clip == 'flick' else f'{fam}_{clip}'
        for n in range(c['first'], c['first'] + c['frames']):
            known.add(f'{prefix}_{n}')
loose = sorted(k for k in SPR if k not in known)
A('  5. PACK KEYS OUTSIDE THE CATALOG — reachable only through code')
if loose:
    A('     (the Dev-RPT0 plan folds these into the catalog so every graphic is data)')
    A('')
    A('     KEY                        SIZE        FIRST-KEY NOTE')
    A('     ' + '-' * 60)
    NOTED = set()
    for k in loose:
        base = k.rsplit('_', 1)[0] if k.rsplit('_', 1)[-1].isdigit() else k
        if base not in NOTED:
            NOTED.add(base)
            n = sum(1 for x in loose if x.rsplit('_', 1)[0] == base or x == base)
            A(f'     {base:<27} {kb(max(len(SPR[k]) for k in loose if k.startswith(base))):<11} {n} frame(s)/key(s) — see the pack')
else:
    A('     (none — every pack key is catalogued: families + statics cover all '
      + f'{len(SPR)} keys)')
A('')
A(BAR_L)
A(f'     Generated by scripts/make_asset_inventory.py at {VER} — regenerate after')
A('     any pack or catalog change.')
A(BAR_L)
open('tools/Docs/Game Graphics Inventory.txt', 'w').write('\n'.join(L) + '\n')
print(f'graphics inventory: {len(L)} lines ({len(fams)} families, {len(statics)} statics, {len(loose)} loose keys)')

# ── audio doc ───────────────────────────────────────────────────────────────
L = []
A = L.append
A('<!' + '═' * 93)
A(f'     CRITICAL ELEMENTS: ROGUE TYRANTS · {VER} · GAME AUDIO INVENTORY')
A(BAR_L)
A('     Every sound and music cue, where it lives and when it plays —')
A('     generated from the repo. The pack is embedded at build (base64 OGG in')
A('     index.html as window.ASSETS.audio); AudioSys routes the two music keys')
A('     through the music channel and everything else through the effects')
A('     channel (Options sliders: Master / Music / Effects).')
A(BAR_L)
A('')
A('  1. THE PACK — window.ASSETS.audio (src/assets/13-assets.js, [SEC-13])')
A(f'     {len(AUD)} keys · {kb(sum(len(v) for v in AUD.values()))} of base64 OGG.')
A('')
A('  2. MUSIC — the music channel (AudioSys.music), crossfaded')
A('')
A('     KEY            SIZE        PLAYS')
A('     ' + '-' * 58)
A(f'     music_menu     {kb(len(AUD["music_menu"])):<11} the town / menu loop (boot + Options, [SEC-16])')
A(f'     music_ingame   {kb(len(AUD["music_ingame"])):<11} the delve loop (startRun → run end, [SEC-16])')
A('')
A('  3. EFFECTS — the effects channel (AudioSys.play), pooled + re-pitched')
A('')
A('     KEY            SIZE        TRIGGER')
A('     ' + '-' * 58)
TRIGGERS = [
    ('swing', "every accepted hero swing — quick and charged alike ([SEC-09.4])"),
    ('gold', "coin pickups, gold gains, venture openings ([SEC-05.5], [SEC-16])"),
    ('boss_roar', "a floor Tyrant / Major / Zone boss enters the wave ([SEC-09.3])"),
    ('chest', "a chest cracks open ([SEC-09.4] hitChest)"),
    ('upgrade', "Forge perk bought, tutorial replay ping ([SEC-05.6], [SEC-16])"),
    ('die_bat', "a bat-chassised foe dies — dynamic cue: 'die_' + chassis id"),
    ('die_skeleton', "a skeleton-chassised foe dies (dynamic cue)"),
    ('die_mushroom', "a mushroom-chassised foe dies (dynamic cue)"),
    ('die_orc', "an orc-chassised foe / elite dies (dynamic cue)"),
    ('boss_die', "a boss dies ([SEC-09.4])"),
    ('archer', "the Archer's volley fires ([SEC-07.3])"),
    ('king', "the King's rally fires ([SEC-07.3])"),
    ('mage', "the Mage's spell fires ([SEC-07.3])"),
    ('engi', "the Engineer's bomb fires ([SEC-07.3])"),
]
for k, t in TRIGGERS:
    A(f'     {k:<15} {kb(len(AUD[k])):<11} {t}')
A('')
A('  4. HOW A CUE PLAYS (runtime — [SEC-10] AudioSys)')
A('     AudioSys.play(key, volume) → the effects channel, pooled and re-pitched')
A('     per call; AudioSys.music(key) → the music channel, crossfaded. The four')
A("     death cues are composed at runtime as 'die_' + the chassis id — a new")
A('     chassis needs a matching die_<id> key or the cue is skipped silently.')
A('')
A(BAR_L)
A(f'     Generated by scripts/make_asset_inventory.py at {VER} — regenerate after')
A('     any pack change. The Dev-RPT0 plan moves the pack source to files +')
A('     manifest so GameForge can swap audio no-code too.')
A(BAR_L)
open('tools/Docs/Game Audio Inventory.txt', 'w').write('\n'.join(L) + '\n')
print(f'audio inventory: {len(L)} lines ({len(AUD)} cues)')
