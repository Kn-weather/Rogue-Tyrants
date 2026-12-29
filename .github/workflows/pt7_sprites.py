#!/usr/bin/env python3
"""v26.12.28-PT7 sprite generator — PT1.8 biome-specific monsters and bosses.

Deterministic build-history patch builder (the pt3_patch.py lineage): regenerates
the PT1.8 sprite additions and rewrites src/assets/13-assets.js in place.
Rerunnable: the sprite blocks are keyed, so a second run is byte-stable.

Sources (all from tools/Character — the approved model library):
  - 3D packs (west rotation) for the 11 new dedicated boss models:
      majors   : Crimsoncrest_Warbrute, Plague_Alchemist*, Construct_Golem*,
                 Azure_Ember_Wraith*, Abyssal_Necromancer*, Minotaur_Warbeast
      zones    : Crimson_Parasitic_Horror, Icecrown_Imperial_Runeguard,
                 Bloodforge_Abomination, Mutated_Abyssal_Guardian,
                 Infernal_Gothic_Templar
      (* static single-rotation packs — idle/walk are bob-synthesized, the
        pt3 bat technique)
      The Sunless Gate's zone boss keeps the existing `boss_*` Minotaur
      Chieftain art (it is now dedicated to that biome).
  - 2D packs (16x16, 4 frames) for the per-biome standard foes of biomes 2-6
      and the 16x16 elites (4x = 64px champion renders).
  - Enemy_Animations_Set (32px cells, full anim strips) for the frost
      skeleton standard foe and the vampire elite (real walk/hurt/death).

Every frame is embedded feet-anchored (pad_bottom 6) like the shipped foes,
hurt/death frames are synthesized with the pt3 formulas (hurt_tint/death_seq)
except where the source ships real ones, and the 3D renders are
palette-quantized (128 colors animated / 64 static) to keep the pack lean.
"""
import base64, io, json, os, sys
from PIL import Image

LANCZOS, NEAREST = Image.LANCZOS, Image.NEAREST
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D3 = os.path.join(ROOT, 'tools', 'Character', '3D')
D2 = os.path.join(ROOT, 'tools', 'Character', '2D')
EAS = os.path.join(D2, 'Enemy_Animations_Set')
ASSETS_JS = os.path.join(ROOT, 'src', 'assets', '13-assets.js')

# ── shared pipeline (pt3 lineage) ────────────────────────────────────

def datauri(im, quant=None):
    if quant:
        im = im.quantize(colors=quant, method=Image.FASTOCTREE)
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def load(p):
    return Image.open(p).convert('RGBA')

def pack_frames(pack, anim, direction='west'):
    p = os.path.join(D3, pack, 'Animations', anim, direction)
    if not os.path.isdir(p):
        p = os.path.join(D3, pack, anim, direction)      # Werewolf-style layout
    files = sorted(f for f in os.listdir(p) if f.endswith('.png'))
    return [load(os.path.join(p, f)) for f in files]

def sample(frames, count):
    n = len(frames)
    if count >= n:
        return list(frames)
    idxs = [round(i * (n - 1) / (count - 1)) for i in range(count)]
    return [frames[i] for i in idxs]

def place(src, target_h, pad_bottom, pad_x=4, dx=0, dy=0):
    """Scale content to target_h (LANCZOS), feet at (canvas_h - pad_bottom)."""
    b = src.getbbox()
    content = src.crop(b)
    cw, chh = content.size
    s = target_h / chh
    w = max(1, round(cw * s))
    scaled = content.resize((w, target_h), LANCZOS)
    cv = Image.new('RGBA', (w + 2 * pad_x, target_h + pad_bottom), (0, 0, 0, 0))
    cv.paste(scaled, (pad_x + dx, dy), scaled)
    return cv

def place_px(cell, scale, pad_bottom=6, pad_x=4):
    """Pixel-art placement: integer NEAREST scale of the cell content."""
    b = cell.getbbox()
    content = cell.crop(b)
    w, h = content.size
    scaled = content.resize((w * scale, h * scale), NEAREST)
    cv = Image.new('RGBA', (w * scale + 2 * pad_x, h * scale + pad_bottom), (0, 0, 0, 0))
    cv.paste(scaled, (pad_x, 0), scaled)
    return cv

def hurt_tint(im, k):
    """Blend toward an angry red, strength k in 0..2 (the pt3 formula)."""
    f = 0.38 + 0.22 * k
    r, g, b, a = im.split()
    r = r.point(lambda v: round(v * (1 - f) + 255 * f))
    g = g.point(lambda v: round(v * (1 - f) + 40 * f))
    b = b.point(lambda v: round(v * (1 - f) + 40 * f))
    return Image.merge('RGBA', (r, g, b, a))

def death_seq(canvas, n, sink=6, fade_to=0.5):
    """Collapse into the floor: content sinks `sink` px and fades (pt3 formula)."""
    b = canvas.getbbox()
    content = canvas.crop(b)
    outs = []
    for i in range(n):
        p = (i + 1) / n
        alpha = round(255 * (1 - (1 - fade_to) * p))
        x0, y0 = b[0], b[1]
        dy = round(sink * p)
        cv = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        cv.paste(content, (x0, y0 + dy), content)
        a = cv.split()[3].point(lambda v: round(v * alpha / 255))
        cv.putalpha(a)
        outs.append(cv)
    return outs

sprites = {}
manifest = {}

# ── 1. standard foes — 16x16 packs, integer scale, idle 4 + synth hurt/death ──

def foe2d(key, rel, scale):
    src = load(os.path.join(D2, rel))
    cells = [src.crop((i * 16, 0, (i + 1) * 16, 16)) for i in range(4)]
    placed = [place_px(c, scale) for c in cells]
    for i, cv in enumerate(placed, 1):
        sprites[f'{key}_idle_{i}'] = datauri(cv)
    base = placed[0]
    for k in range(3):
        sprites[f'{key}_hurt_{k + 1}'] = datauri(hurt_tint(base, k))
    for i, im in enumerate(death_seq(base, 4), 1):
        sprites[f'{key}_death_{i}'] = datauri(im)
    manifest[f'{key} (2D x{scale})'] = 11

# biome 2 — Fungal Hollows
foe2d('myc',     'Fungal Myconid/FungalMyconid.png',      3)   # Sporeback Brute
foe2d('cadaver', 'Bound Cadaver/BoundCadaver.png',        2)   # Rotshambler
foe2d('sporebat','Vampire Bat/VampireBat.png',            2)   # Sporebat
# biome 3 — Frozen Hollows
foe2d('rimeye',  'Ghastly Eye/GhastlyEye.png',            2)   # Rime Watcher (flyer)
foe2d('icegolem','ice golem/IceGolem.png',                3)   # Jotunn Brute
# biome 4 — Ember Halls
foe2d('balor',   'pit balor/PitBalor.png',                3)   # Forgeborn Brute
foe2d('cimp',    'crimson imp/CrimsonImp.png',            2)   # Cinder Imp
foe2d('felem',   'fire elemental/FireElemental.png',      2)   # Ember Wisp (flyer)
# biome 5 — Void Sanctum
foe2d('wskull',  'warp skull/WarpSkull.png',              2)   # Void Echo
foe2d('nwisp',   'glowing wisp/GlowingWisp.png',          2)   # Null Wisp (flyer)
foe2d('dspawn',  'pointed demonspawn/PointedDemonspawn.png', 3)  # Rift Warbrute
# biome 6 — Abyssal Court
foe2d('stroll',  'Stone Troll/StoneTroll.png',            3)   # Abyss Warden
foe2d('thound',  'Toxic Hound/ToxicHound.png',            3)   # Deep Warbeast

# ── 2. Enemy_Animations_Set foes — real strips: idle/move/hurt/death ──

def eas_cells(strip, prefix):
    cands = [f'enemies-{strip}.png']
    p = os.path.join(EAS, cands[0])
    if not os.path.exists(p):    # the skeleton2 movement strip ships truncated as "_movemen"
        import glob as _g
        hits = _g.glob(os.path.join(EAS, f'enemies-{prefix}_move*.png'))
        assert hits, f'no strip for {prefix} {strip}'
        p = hits[0]
    im = load(p)
    n = im.width // 32
    return [im.crop((i * 32, 0, (i + 1) * 32, 32)) for i in range(n)]

def foe_eas(key, prefix, scale, idle_n=6, walk_n=6, hurt_n=3, death_n=6):
    idle, move, hurt, death = (eas_cells(f'{prefix}_idle', prefix),
                               eas_cells(f'{prefix}_movement', prefix),
                               eas_cells(f'{prefix}_take_damage', prefix),
                               eas_cells(f'{prefix}_death', prefix))
    for i, c in enumerate(sample(idle, idle_n), 1):
        sprites[f'{key}_idle_{i}'] = datauri(place_px(c, scale))
    for i, c in enumerate(sample(move, walk_n), 1):
        sprites[f'{key}_walk_{i}'] = datauri(place_px(c, scale))
    for i, c in enumerate(sample(hurt, hurt_n), 1):
        sprites[f'{key}_hurt_{i}'] = datauri(place_px(c, scale))
    for i, c in enumerate(sample(death, death_n), 1):
        sprites[f'{key}_death_{i}'] = datauri(place_px(c, scale))
    manifest[f'{key} (EAS x{scale})'] = idle_n + walk_n + hurt_n + death_n

foe_eas('frosts', 'skeleton2', 2)      # Rime Phantom — biome 3's standard skeleton
foe_eas('dbones', 'skeleton1', 2)     # Bone Courtier — biome 6's standard skeleton
foe_eas('vamp',   'vampire',   4)      # Nightstalker — biome 1's elite champion

# ── 3. elites — 16x16 champions at 4x (64px) ─────────────────────────

foe2d('shriek',   'Shrieker Mushroom/ShriekerMushroom.png', 4)   # Shrieker Matriarch
foe2d('cyclops',  'Crushing Cyclops/CrushingCyclops.png',   4)   # Hoarfrost Cyclops
foe2d('pyro',     'novice pyromancer/NovicePyromancer.png', 4)   # Kiln Pyromancer
foe2d('owatcher', 'Ocular Watcher/OcularWatcher.png',       4)   # Null Watcher
foe2d('ettin',    'Humongous Ettin/HumongousEttin.png',     4)   # Abyssal Ettin

# ── 4. bosses — 3D west rotations, quantized ─────────────────────────

def boss3d(key, pack, target_h=93, quant=128):
    idle = pack_frames(pack, 'Idle')
    walk = pack_frames(pack, 'Walk')
    for i, im in enumerate(sample(idle, 4), 1):
        sprites[f'{key}_idle_{i}'] = datauri(place(im, target_h, 6), quant)
    for i, im in enumerate(sample(walk, 6), 1):
        sprites[f'{key}_walk_{i}'] = datauri(place(im, target_h, 6), quant)
    base = place(sample(idle, 4)[0], target_h, 6)
    for k in range(3):
        sprites[f'{key}_hurt_{k + 1}'] = datauri(hurt_tint(base, k), quant)
    for i, im in enumerate(death_seq(base, 6), 1):
        sprites[f'{key}_death_{i}'] = datauri(im, quant)
    manifest[f'{key} (3D anim {target_h}px)'] = 19

def boss3d_static(key, rel, target_h=76, quant=64):
    """Single west rotation — bob-synthesized idle/walk (the pt3 bat technique)."""
    src = load(os.path.join(D3, rel))
    for i, dy in enumerate([0, 1, 2, 1], 1):                       # gentle rise
        sprites[f'{key}_idle_{i}'] = datauri(place(src, target_h, 6, dy=dy), quant)
    walk_dy = [0, 2, 3, 2, 0, -1]
    walk_ang = [0, 1.5, 2.0, 1.5, 0, -1.5]
    for i, (dy, ang) in enumerate(zip(walk_dy, walk_ang), 1):      # lurching float
        im = src.rotate(ang, resample=Image.BICUBIC, expand=False)
        sprites[f'{key}_walk_{i}'] = datauri(place(im, target_h, 6, dy=dy), quant)
    base = place(src, target_h, 6)
    for k in range(3):
        sprites[f'{key}_hurt_{k + 1}'] = datauri(hurt_tint(base, k), quant)
    for i, im in enumerate(death_seq(base, 6), 1):
        sprites[f'{key}_death_{i}'] = datauri(im, quant)
    manifest[f'{key} (3D static {target_h}px)'] = 19

# majors (mid-biome milestone, rendered at 1.35x)
boss3d('bmaj1', 'Crimsoncrest_Warbrute', 93)                       # The Gate Warden
boss3d_static('bmaj2', 'Plague_Alchemist/rotations/west.png', 76)  # The Spore Monarch
boss3d_static('bmaj3', 'Construct_Golem/Animated_Stone_Golem/rotations/west.png', 76)  # The Rimeward
boss3d_static('bmaj4', 'Azure_Ember_Wraith/rotations/west.png', 76)  # The Kiln Marshal
boss3d_static('bmaj5', 'Abyssal_Necromancer/rotations/west.png', 76)  # The Null Herald
boss3d('bmaj6', 'Minotaur_Warbeast', 93)                           # The First Tyrant
# zones (biome finale, rendered at 1.75x) — bzone1 keeps the Minotaur Chieftain art
boss3d('bzone2', 'Crimson_Parasitic_Horror', 93)                   # Fungal Colossus
boss3d('bzone3', 'Icecrown_Imperial_Runeguard', 93)                # Hoarfrost Tyrant
boss3d('bzone4', 'Bloodforge_Abomination', 93)                     # Forge Tyrant
boss3d('bzone5', 'Mutated_Abyssal_Guardian', 93)                   # Void Tyrant
boss3d('bzone6', 'Infernal_Gothic_Templar', 93, quant=160)               # Abyssal Sovereign

# ── 5. merge into src/assets/13-assets.js ───────────────────────────

src = open(ASSETS_JS, encoding='utf-8').read()
marker = 'window.ASSETS = '
i = src.find(marker)
assert i >= 0, 'ASSETS blob not found'
start = i + len(marker)
rest = src[start:].rstrip()
assert rest.endswith(';'), 'ASSETS blob terminator not found'
blob = rest[:-1]                                   # the JSON, without the trailing ';'
A = json.loads(blob)
before = len(A['sprites'])

# idempotent: drop any previously generated PT1.8 keys, then re-add
pt18_prefixes = tuple(f'{k}_' for k in
    ['myc', 'cadaver', 'sporebat', 'rimeye', 'frosts', 'icegolem', 'balor', 'cimp',
     'felem', 'wskull', 'nwisp', 'dspawn', 'dbones', 'stroll', 'thound',
     'vamp', 'shriek', 'cyclops', 'pyro', 'owatcher', 'ettin',
     'bmaj1', 'bmaj2', 'bmaj3', 'bmaj4', 'bmaj5', 'bmaj6',
     'bzone2', 'bzone3', 'bzone4', 'bzone5', 'bzone6'])
dropped = [k for k in A['sprites'] if k.startswith(pt18_prefixes)]
for k in dropped:
    del A['sprites'][k]
for k, v in sprites.items():
    A['sprites'][k] = v

new_blob = json.dumps(A, separators=(',', ':'))
tail = ';' + src[start:][len(rest):]                # the original ';' + any trailing whitespace
out = src[:start] + new_blob + tail
open(ASSETS_JS, 'w', encoding='utf-8').write(out)

added_kb = sum(len(v) for v in sprites.values()) / 1024
print(f'sprites: {before - len(dropped)} kept, +{len(sprites)} PT1.8 '
      f'({len(A["sprites"])} total), pack blob {len(new_blob) / 1e6:.2f} MB '
      f'(+{added_kb:.0f} KB)')
for k, n in manifest.items():
    print(f'  {k:28s} {n} frames')
