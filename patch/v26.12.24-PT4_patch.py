#!/usr/bin/env python3
"""v26.12.24-PT1 builder — the PT3 merge + Raid/Party/UI/gameplay overhaul.

Runs on the current working-tree index.html (PT2 build + the PT4 raid-party
work-in-progress: 7-slot raid, zone boss, stacked pills, pooled HP bar):
  1. SPRITES: regenerates the full PT3 3D-rotation reskin (allies, foes, boss,
     projectiles — verified against pt3_hashes.json) and adds the new PT5
     companion packs: Dire Wolf (Wolf, east) and Stone Golem
     (Construct_Golem, east). Idempotent.
  2. ASSETS swap: removes the 166 legacy 2D-patch sprite keys, embeds the
     PT3 set + wolf/golem families.
  3. CODE: applies the PT3 code edits (adapted to the PT4-raid code) plus the
     new spec — see the edit list below for the full feature set.
  4. PWA: data-URI manifest + embedded icons (installable on Chrome/Edge/
     Android/iOS; the game is a single offline file).
  5. Writes index.html with every version surface bumped to v26.12.24-PT1.

Feature summary of the code edits:
  - Raid failure: the Hero's death no longer ends the run instantly — the
    party fights on; the raid fails only if no living Cleric can raise the
    Hero at the start of the next floor (or if the whole party wipes).
  - Cleric resurrection at floor transition: revives ALL fallen party members
    for 100% of the Cleric's mana; the Cleric cannot heal again until the
    mana bar is back at 100%.
  - Pets: Dire Wolf (Hero), Stone Golem (Grenadier), Shadow Phantom
    (Necromancy boon). One active companion; swap (living pets only) and
    re-summon (dead pets, 30s cd) are separate operations; pets never
    auto-revive between floors.
  - Special abilities + cooldowns for every class (Shield Wall, Arrow Rain,
    Mass Mend, Arcane Nova, Cluster Bomb, Companion Surge).
  - Hero charged attack: hold mouse/touch to charge, release to strike
    (up to +200% damage, widened crit range, 3s cooldown).
  - Engineer + Pet auto-target chests when no foes remain.
  - Horizontal WoW-style party HUD next to the event log (portraits, HP/mana
    bars, DPS/HPS, ability buttons with cooldowns).
  - Left sidebar: mute, retreat, quick settings, stacked augment pills.
  - Boss ground-contact fix (feet on the lit floor edge), Zone Boss AND new
    mid-zone Major Boss with per-biome names, biome-specific foe mixes.
  - Tavern: new Three-Card Dragon minigame. Market ledger polish.

Idempotent: exits 0 without touching anything if the patch is applied.
"""
import json, base64, io, os, sys, hashlib
from PIL import Image, ImageDraw

LANCZOS = Image.LANCZOS
ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
D3 = os.path.join(ROOT, 'tools', 'Character', '3D')
HTML = os.path.join(ROOT, 'index.html')
VER = 'v26.12.24-PT1'
PIXEL_HASHES = json.load(open(os.path.join(ROOT, 'pt3_hashes.json'))) if os.path.exists(os.path.join(ROOT, 'pt3_hashes.json')) else {}

def datauri(im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def load(p):
    return Image.open(p).convert('RGBA')

def pack_frames(pack, anim, direction):
    p = os.path.join(D3, pack, 'Animations', anim, direction)
    files = sorted(f for f in os.listdir(p) if f.endswith('.png'))
    return [load(os.path.join(p, f)) for f in files]

def wolf_frames(anim):
    p = os.path.join(D3, 'Wolf', anim)
    files = sorted((f for f in os.listdir(p) if f.endswith('.png')), key=lambda f: int(f.split('.')[0]))
    return [load(os.path.join(p, f)) for f in files]

def sample(frames, count):
    n = len(frames)
    idxs = [round(i * (n - 1) / (count - 1)) for i in range(count)] if count > 1 else [0]
    return [frames[i] for i in idxs]

def place(src, target_h, pad_bottom, pad_x=4, dx=0, dy=0):
    """Scale content to target_h, feet at (canvas_h - pad_bottom); canvas bottom-anchored."""
    b = src.getbbox()
    content = src.crop(b)
    cw, chh = content.size
    s = target_h / chh
    w = max(1, round(cw * s))
    scaled = content.resize((w, target_h), LANCZOS)
    cv = Image.new('RGBA', (w + 2 * pad_x, target_h + pad_bottom), (0, 0, 0, 0))
    cv.paste(scaled, (pad_x + dx, dy), scaled)
    return cv

# ═══ 1. sprites ═══════════════════════════════════════════════════════
sprites = {}

# — Oathbound Knight (Holy Templar): idle 12 + walk-lunge attack 12 —
for i, im in enumerate(sample(pack_frames('Holy_Templar', 'Idle', 'east'), 12), 1):
    sprites[f'king_idle_{i}'] = datauri(place(im, 48, 20))
for i, im in enumerate(sample(pack_frames('Holy_Templar', 'Walk', 'east'), 12), 1):
    dx = round(min(i, 9) * 12 / 9)          # ramp the charge, hold at 12px
    sprites[f'king_attack_{i}'] = datauri(place(im, 48, 20, pad_x=16, dx=dx))

# — Silverstorm Sentinel: idle 8 + REAL Icespear_Lunge attack 10 —
for i, im in enumerate(sample(pack_frames('Silverstorm_Frost_Defender', 'Idle', 'east'), 8), 1):
    sprites[f'archer_idle_{i}'] = datauri(place(im, 44, 20))
for i, im in enumerate(sample(pack_frames('Silverstorm_Frost_Defender', 'Icespear_Lunge', 'east'), 10), 1):
    sprites[f'archer_attack_{i}'] = datauri(place(im, 44, 20, pad_x=10))

# — Crimson Cleric: idle 6 + cast-rise attack 6 —
cleric_frames = pack_frames('Crimson_Cleric', 'Idle', 'east')
for i, im in enumerate(sample(cleric_frames, 6), 1):
    sprites[f'bard_idle_{i}'] = datauri(place(im, 42, 20))
for i, im in enumerate(sample(cleric_frames[3:], 6), 1):
    dy = -1 if 2 <= i <= 4 else 0
    sprites[f'bard_attack_{i}'] = datauri(place(im, 42, 20, pad_x=6, dy=dy))

# — Oathbreaker Seraph: idle 6 + cast attack 6 —
seraph_frames = pack_frames('Crimson_Oathbreaker_Seraph', 'Idle', 'east')
for i, im in enumerate(sample(seraph_frames, 6), 1):
    sprites[f'mage_idle_{i}'] = datauri(place(im, 44, 20, pad_x=8))
for i, im in enumerate(sample(seraph_frames[8:], 6), 1):
    dy = -1 if 2 <= i <= 4 else 0
    sprites[f'mage_attack_{i}'] = datauri(place(im, 44, 20, pad_x=8, dy=dy))

# — Gothic Grenadier: idle 6 + windup/throw attack 8 —
engi_frames = pack_frames('Gothic_Beastmaster', 'Idle', 'east')
for i, im in enumerate(sample(engi_frames, 6), 1):
    sprites[f'engi_idle_{i}'] = datauri(place(im, 44, 20, pad_x=6))
for i, im in enumerate(sample(engi_frames[4:], 8), 1):
    dx = -2 if 2 <= i <= 4 else (3 if i in (5, 6) else 0)
    sprites[f'engi_attack_{i}'] = datauri(place(im, 44, 20, pad_x=12, dx=dx))

# — Shadow Phantom pet (east): idle 6 + pulse attack 8 —
pet_frames = pack_frames('Shadow_Phantom', 'Idle', 'east')
for i, im in enumerate(sample(pet_frames, 6), 1):
    sprites[f'pet_idle_{i}'] = datauri(place(im, 34, 20, pad_x=6))
for i, im in enumerate(sample(pet_frames[5:], 8), 1):
    dy = -2 if 3 <= i <= 6 else 0
    sprites[f'pet_attack_{i}'] = datauri(place(im, 34, 20, pad_x=6, dy=dy))

# — PT5: Dire Wolf companion (Hero's pet, native east-facing) —
wolf_idle = wolf_frames('idle')
wolf_atk = wolf_frames('attack1')
for i, im in enumerate(sample(wolf_idle, 6), 1):
    dy = -1 if i in (3, 4) else 0                     # breathing bob
    sprites[f'wolf_idle_{i}'] = datauri(place(im, 36, 20, pad_x=8, dy=dy))
for i, im in enumerate(sample(wolf_atk, 8), 1):
    dx = round(min(i, 5) * 10 / 5)                    # pounce ramp
    sprites[f'wolf_attack_{i}'] = datauri(place(im, 36, 20, pad_x=16, dx=dx))

# — PT5: Stone Golem companion (Grenadier's pet, east rotation; static pack
#   so idle = gentle bob, attack = guard lunge) —
golem_src = load(os.path.join(D3, 'Construct_Golem', 'Animated_Stone_Golem', 'rotations', 'east.png'))
GOLEM_BOB = [0, -1, -2, -2, -1, 0]
for i in range(6):
    sprites[f'golem_idle_{i + 1}'] = datauri(place(golem_src, 44, 20, pad_x=10, dy=GOLEM_BOB[i]))
GOLEM_LUNGE = [0, 2, 5, 8, 5, 2]
for i in range(6):
    sprites[f'golem_attack_{i + 1}'] = datauri(place(golem_src, 44, 20, pad_x=14, dx=GOLEM_LUNGE[i], dy=-1 if i in (2, 3) else 0))

# — enemies: west-facing rotations, feet pad 6 (lands on y=196 like the old 2D foes) —

def hurt_tint(im, k):
    """Blend toward an angry red, strength k in 0..2."""
    f = 0.38 + 0.22 * k
    r, g, b, a = im.split()
    r = r.point(lambda v: round(v * (1 - f) + 255 * f))
    g = g.point(lambda v: round(v * (1 - f) + 40 * f))
    b = b.point(lambda v: round(v * (1 - f) + 40 * f))
    return Image.merge('RGBA', (r, g, b, a))

def death_seq(canvas, n, sink=6, fade_to=0.5):
    """Collapse into the floor: content sinks `sink` px and fades."""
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

def enemy_set(key, frames, target_h, idle_n, walk_frames=None, walk_n=0,
              hurt_n=3, death_n=4, pad=6):
    for i, im in enumerate(sample(frames, idle_n), 1):
        sprites[f'{key}_idle_{i}'] = datauri(place(im, target_h, pad))
    if walk_frames:
        for i, im in enumerate(sample(walk_frames, walk_n), 1):
            sprites[f'{key}_walk_{i}'] = datauri(place(im, target_h, pad))
    base = place(sample(frames, idle_n)[0], target_h, pad)
    for k in range(hurt_n):
        sprites[f'{key}_hurt_{k + 1}'] = datauri(hurt_tint(base, k))
    for i, im in enumerate(death_seq(base, death_n), 1):
        sprites[f'{key}_death_{i}'] = datauri(im)

# skeleton -> Shadow Phantom (glides, no walk cycle)
enemy_set('skeleton', pack_frames('Shadow_Phantom', 'Idle', 'west'), 38, 4)
# mushroom -> Gothic Warbeast
enemy_set('mushroom', pack_frames('Gothic_Warbeast', 'Idle', 'west'), 44, 4,
          pack_frames('Gothic_Warbeast', 'Walk', 'west'), 6)
# orc -> Mutated Warbrute
enemy_set('orc', pack_frames('Mutated_Warbrute', 'Idle', 'west'), 48, 4,
          pack_frames('Mutated_Warbrute', 'Walk', 'west'), 6)

# bat -> Abyssal Creep: single west rotation, synthesized float/attack frames
bat_src = load(os.path.join(D3, 'Abyssal_Creature', 'rotations', 'west.png'))
for i in range(8):
    bob = [0, 1, 2, 2, 1, 0, -1, -1][i]
    ang = [-4, -2, 0, 2, 4, 2, 0, -2][i]
    im = bat_src.rotate(ang, resample=Image.BICUBIC, expand=False)
    sprites[f'bat_idle_{i + 1}'] = datauri(place(im, 30, 6, pad_x=8, dy=bob))
bat_base = place(bat_src, 30, 6, pad_x=8)
for k in range(3):
    sprites[f'bat_hurt_{k + 1}'] = datauri(hurt_tint(bat_base, k))
for i, im in enumerate(death_seq(bat_base, 4, sink=8), 1):
    sprites[f'bat_death_{i}'] = datauri(im)

# boss -> Minotaur Chieftain, row 2 (west) of its sprite sheets
MINO = os.path.join(D3, 'Minotaur-Chieftain', 'SpriteSheets', 'no-shadow')
def mino_cells(sheet, row, cell_w=256):
    im = load(sheet)
    cols = im.width // cell_w
    return [im.crop((c * cell_w, row * 256, (c + 1) * cell_w, row * 256 + 256)) for c in range(cols)]
mino_idle = mino_cells(os.path.join(MINO, 'idle', 'idle_spritesheet.png'), 2)
mino_walk = mino_cells(os.path.join(MINO, 'walk', 'walk_spritesheet.png'), 2)
# 93px content — the boss renders 1:1 (spawnBoss scale dropped from 1.45 to 1.0)
enemy_set('boss', mino_idle, 93, 4, mino_walk, 6, hurt_n=3, death_n=6, pad=6)

# — projectiles: ice shard (Sentinel) + crimson bolt (Seraph) —
def make_shard():
    im = Image.new('RGBA', (18, 6), (0, 0, 0, 0))
    px = im.load()
    for x in range(18):
        for y in range(6):
            if y in (2, 3) and 2 <= x <= 15:
                core = (224, 247, 255) if y == 2 else (150, 222, 255)
                px[x, y] = (*core, 255)
    for x, y, c in [(16, 1, (200, 240, 255)), (16, 4, (200, 240, 255)),
                    (17, 2, (240, 250, 255)), (17, 3, (240, 250, 255)),
                    (0, 2, (110, 190, 240)), (0, 3, (110, 190, 240)),
                    (1, 1, (140, 205, 245)), (1, 4, (140, 205, 245))]:
        px[x, y] = (*c, 220)
    return im

def make_bolt():
    im = Image.new('RGBA', (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y in range(12):
        for x in range(12):
            d = ((x - 6) ** 2 + (y - 6) ** 2) ** 0.5
            if d <= 2.0:   px[x, y] = (255, 235, 240, 255)
            elif d <= 3.6: px[x, y] = (252, 128, 148, 235)
            elif d <= 4.9: px[x, y] = (225, 55, 90, 150)
    return im

sprites['shard'] = datauri(make_shard())
sprites['bolt'] = datauri(make_bolt())

# ═══ 2. PWA icons (embedded — installable single-file app) ═══════════
def make_icon(size):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size
    # warm-bronze radial backdrop
    for r in range(s // 2, 0, -1):
        t = r / (s / 2)
        col = (int(46 + (1 - t) * 22), int(34 + (1 - t) * 12), int(20 + (1 - t) * 6), 255)
        d.ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=col)
    # gold d20 hexagon
    cx, cy, R = s / 2, s / 2, s * 0.40
    pts = [(cx + R * __import__('math').cos(__import__('math').radians(60 * i - 90)),
            cy + R * __import__('math').sin(__import__('math').radians(60 * i - 90))) for i in range(6)]
    d.polygon(pts, fill=(212, 169, 66, 255), outline=(240, 214, 138, 255))
    # facet lines
    m = __import__('math')
    for i in range(6):
        a = m.radians(60 * i - 90)
        d.line([cx + R * m.cos(a), cy + R * m.sin(a), cx, cy], fill=(138, 114, 32, 255), width=max(1, s // 96))
    d.polygon([(cx - R * 0.45, cy + R * 0.28), (cx + R * 0.45, cy + R * 0.28), (cx, cy - R * 0.5)],
              fill=(66, 47, 15, 255))
    return im

icon_192 = datauri(make_icon(192))
icon_512 = datauri(make_icon(512))
icon_180 = datauri(make_icon(180))

# ═══ 3. patch index.html ══════════════════════════════════════════════
src = open(HTML, encoding='utf-8').read()
if f"version: '{VER}'" in src:
    print('PT4 already applied — nothing to do.')
    sys.exit(0)
assert "version: 'v26.12.23-PT2'" in src, 'expected the PT2-based build (with PT4-raid work) as the base'

# — swap the ASSETS sprite blob (same policy as the PT3 builder) —
i = src.find('window.ASSETS = ')
j = src.find('</script>', i)
start = i + len('window.ASSETS = ')
blob = src[start:j]
assert blob.rstrip().endswith(';'), 'unexpected ASSETS blob ending'
A = json.loads(blob.strip().rstrip(';'))
removed = 0
for k in list(A['sprites'].keys()):
    if k.startswith(('player_idle_', 'player_attack_', 'player_move_')):
        continue                                     # Basic hero stays
    if k == 'boss_icon' or k in ('arrow', 'bomb', 'chest_idle', 'chest_hurt', 'chest_destroyed'):
        continue                                     # shared/projectile keys stay
    if k.startswith(('archer_', 'king_', 'bard_', 'mage_', 'engi_', 'pet_',
                     'wolf_', 'golem_',
                     'bat_', 'skeleton_', 'mushroom_', 'orc_', 'boss_', 'bolt', 'shard')):
        del A['sprites'][k]; removed += 1
assert removed == 166, f'expected to remove 166 old sprite keys, removed {removed}'
for k, v in sprites.items():
    A['sprites'][k] = v
new_json = json.dumps(A, separators=(',', ':'))
src = src[:start] + new_json + ';\n' + src[j:]
print(f'sprites: -{removed} +{len(sprites)}')

edits = []
def rep(old, new, what):
    src_count = src.count(old)
    assert src_count == 1, f'{what}: found {src_count} occurrences (expected 1)'
    edits.append((old, new, what))

# ═══ 4. code edits ════════════════════════════════════════════════════

# — 4.1 head: version banner + PWA metas + manifest —
rep("""<!-- v26.12.23-PT4 · Built on the Idle Clicker Template by Vegetato (assets + balance DNA), reimagined as a Critical Elements roguelite. Standalone game — the original Tavern &amp; Tyrants lives in its own repo.
     PT4: stackable augments (×N pills), wave-20 ZONE BOSS + ZONE CLEARED banner, 7-slot raid party
     (HP/mana/DPS cards, arrows to re-position, foes fight slot by slot, party-total HP bar),
     and biome decor fix — no candles/torches past floor 20. -->""",
    f"""<!-- {VER} · Built on the Idle Clicker Template by Vegetato (assets + balance DNA), reimagined as a Critical Elements roguelite. Standalone game — the original Tavern &amp; Tyrants lives in its own repo.
     This build merges the PT3 3D-rotation reskin with the raid-party overhaul:
     7-slot raid party (HP/mana/DPS cards, arrows, foes fight slot by slot, party-total HP bar),
     stackable augments (×N pills, left sidebar), wave-20 ZONE BOSS + ZONE CLEARED banner + mid-zone
     MAJOR BOSS, Cleric resurrection + raid-failure rules, swappable pets (Dire Wolf / Stone Golem /
     Shadow Phantom), per-class special abilities, hero charged attack (hold &amp; release),
     auto chest-bombing, horizontal party HUD beside the event log, boss ground-contact fix,
     biome-specific foe mixes, installable PWA, Three-Card Dragon tavern game. -->""",
    'head banner')

rep("""<meta name="theme-color" content="#09090b" />
<title>Critical Elements: Rogue Tyrants</title>""",
    f"""<meta name="theme-color" content="#09090b" />
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Rogue Tyrants">
<title>Critical Elements: Rogue Tyrants</title>""",
    'PWA metas')

_manifest = {
    "name": "Critical Elements: Rogue Tyrants",
    "short_name": "Rogue Tyrants",
    "description": "A D&D roguelite clicker — roll the d20, delve the Tyrants' depths, draft eldritch boons, and grow your Guild Tavern between runs.",
    "start_url": ".",
    "scope": ".",
    "display": "standalone",
    "orientation": "landscape",
    "background_color": "#080604",
    "theme_color": "#09090b",
    "icons": [
        {"src": icon_192, "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": icon_512, "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": icon_512, "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
_man_uri = 'data:application/manifest+json;base64,' + base64.b64encode(
    json.dumps(_manifest, separators=(',', ':')).encode()).decode()
rep("""<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">""",
    f"""<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;900&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="manifest" href="{_man_uri}">
<link rel="icon" href="{icon_192}">
<link rel="apple-touch-icon" href="{icon_180}">""",
    'PWA manifest + icons')

# — 4.2 head: HUD DOM — left sidebar, horizontal party HUD —
rep("""    <div class="hud-bar" style="position:absolute;right:1.6%;top:24%;padding:5px;display:flex;flex-direction:column;gap:4px;align-items:stretch;">
      <button class="btn btn-ghost btn-sm" id="btn-retreat" style="width:100%;">🏳️ Retreat</button>
      <button class="btn btn-ghost btn-xs" id="btn-sound" style="width:100%;">🔊</button>
    </div>""",
    """    <!-- PT5 left sidebar: mute, retreat, quick settings, stacked augment pills -->
    <div id="hud-side">
      <button class="btn btn-ghost btn-xs" id="btn-sound" title="Mute / unmute">🔊</button>
      <button class="btn btn-ghost btn-xs" id="btn-retreat" title="Retreat to town (banks your haul)">🏳️</button>
      <button class="btn btn-ghost btn-xs" id="btn-rsettings" title="Quick settings">⚙️</button>
      <div id="aug-col"></div>
    </div>""",
    'left sidebar DOM')

rep("""    <div style="position:absolute;right:1.6%;bottom:2.4%;" class="flex flex-col gap-1.5" id="ally-rail"></div>

    <div style="position:absolute;left:50%;bottom:9%;transform:translateX(-50%);" class="flex gap-1.5 flex-wrap justify-center max-w-[70%]" id="aug-row"></div>""",
    """    <!-- PT5: horizontal WoW-style party HUD, right of the event log -->
    <div id="party-hud"></div>""",
    'party HUD DOM')

# — 4.3 head: CSS for the new HUD (inserted before the closing portrait media-query block) —
rep("""  /* ---------- portrait / tall screens: escape the 16:9 letterbox ---------- */""",
    """  /* ---------- PT5: left sidebar (mute/retreat/settings/augments) ---------- */
  #hud-side{position:absolute;left:1.6%;top:16.5%;display:flex;flex-direction:column;gap:5px;align-items:stretch;
    width:38px;z-index:6;}
  #hud-side .btn{width:38px;height:34px;padding:0;font-size:14px;}
  #aug-col{display:flex;flex-direction:column;gap:3px;align-items:flex-start;max-width:120px;}
  #aug-col .aug-chip{font-size:8.5px;padding:1.5px 6px;}

  /* ---------- PT5: horizontal party HUD (right of the event log) ---------- */
  #party-hud{position:absolute;left:max(23%, calc(1.6% + 312px));right:1.6%;bottom:2.2%;display:flex;gap:4px;
    align-items:flex-end;align-content:flex-end;flex-wrap:wrap;z-index:6;max-height:170px;}
  .ph-card{width:66px;padding:3px 4px 3px;border-radius:.45rem;position:relative;
    background:linear-gradient(180deg,#1e1710f0,#130e08f0);border:1px solid #c9a13b26;font-size:10px;
    transition:border-color .12s;}
  .ph-card.empty{width:12px;min-height:20px;border:1px dashed #c9a13b22;background:#120c0666;}
  .ph-card.fallen{opacity:.42;filter:grayscale(.85);}
  .ph-card.hurt{border-color:#ef4444aa;box-shadow:0 0 10px #dc262655;}
  .ph-top{display:flex;align-items:flex-start;gap:2px;}
  .ph-face{width:22px;height:22px;image-rendering:pixelated;border-radius:4px;border:1px solid #8a722066;
    background:#0f0b06;object-fit:cover;}
  .ph-arrows{display:flex;flex-direction:column;gap:1px;margin-left:auto;flex-shrink:0;}
  .pa-btn{width:14px;height:10px;line-height:8px;text-align:center;font-size:7px;color:#c9a13b;background:#1c150ecc;
    border:1px solid #8a722055;border-radius:3px;cursor:pointer;user-select:none;}
  .pa-btn:hover{color:#f0d68a;background:#8a722044;}
  .pa-btn.off{opacity:.22;cursor:default;pointer-events:none;}
  .ph-name{display:flex;align-items:baseline;gap:3px;margin-top:1px;white-space:nowrap;overflow:hidden;}
  .ph-name b{font-size:8px;color:#e7dabe;letter-spacing:.02em;overflow:hidden;text-overflow:ellipsis;}
  .ph-lvl{font-family:'JetBrains Mono',monospace;color:#7dd3fc;font-size:7px;}
  .ph-slot{font-family:'JetBrains Mono',monospace;color:#8a7220;font-size:6.5px;margin-left:auto;letter-spacing:.06em;}
  .ph-bars{margin-top:2px;display:flex;flex-direction:column;gap:1.5px;}
  .ph-meta{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:7px;
    color:#a8a29e;margin-top:1px;gap:2px;white-space:nowrap;}
  .ph-ab{margin-top:2.5px;height:16px;border-radius:4px;display:flex;align-items:center;justify-content:center;
    font-size:9px;cursor:pointer;color:#f0d68a;background:linear-gradient(180deg,#8a7220,#5c4712);
    border:1px solid #e8c86e55;font-family:'JetBrains Mono',monospace;font-weight:700;
    box-shadow:inset 0 1px 0 #f6e2a033;user-select:none;transition:filter .12s;}
  .ph-ab:hover{filter:brightness(1.2);}
  .ph-ab:active{transform:translateY(1px);}
  .ph-ab.off{background:linear-gradient(180deg,#3a3226,#211b12);color:#8a8272;border-color:#57503f55;cursor:default;}
  .ph-ab.hero{background:linear-gradient(180deg,#b45309,#7c2d12);border-color:#fbbf2466;}
  .ph-swap{position:absolute;top:2px;right:-1px;width:14px;height:12px;line-height:10px;text-align:center;
    font-size:8px;color:#c9a13b;background:#1c150ecc;border:1px solid #8a722055;border-radius:3px;cursor:pointer;}
  .ph-swap:hover{color:#f0d68a;background:#8a722044;}
  .ph-swap.off{opacity:.22;cursor:default;pointer-events:none;}
  .banner-boss.major{color:#fed7aa;font-size:23px;text-shadow:0 0 26px #ea580c, 0 0 44px #d4a94266, 0 2px 4px #000;}

  /* ---------- PT5: market ledger polish ---------- */
  .mkt-row{grid-template-columns:1.7fr 1fr .8fr .9fr 1fr;border-left:3px solid #8a722077;
    background:linear-gradient(180deg,#1e1710,#130e08);}
  .mkt-row:hover{border-left-color:#d4a942;}
  .mkt-row b{color:#f0d68a;letter-spacing:.03em;}

  /* ---------- PT5: three-card dragon ---------- */
  .dcard{width:56px;height:56px;border-radius:9px;cursor:pointer;background:linear-gradient(180deg,#1e1710,#0f0b06);
    border:1px solid #c9a13b3d;display:flex;align-items:center;justify-content:center;
    box-shadow:inset 0 0 8px #00000099, inset 0 1px 0 #d4a94218;transition:border-color .12s;}
  .dcard:hover{border-color:#d4a942;}
  .dface{font-size:26px;}
  .dcard.win{border-color:#e8c86e;box-shadow:0 0 18px #d4a94288;animation:winflash .5s 3;}
  .dcard.lose{border-color:#7f1d1d;box-shadow:0 0 14px #dc262677;}

  /* touch: hold-to-charge must not scroll/zoom the page */
  #cv{touch-action:none;}

  /* ---------- portrait / tall screens: escape the 16:9 letterbox ---------- */""",
    'PT5 CSS block')

rep("""  .coach{position:absolute;bottom:12%;left:50%;transform:translateX(-50%);z-index:60;max-width:340px;""",
    """  .coach{position:absolute;bottom:26%;left:50%;transform:translateX(-50%);z-index:60;max-width:340px;""",
    'coach clears the party HUD')

rep("""    /* combat HUD: keep the panels tidy around the letterboxed battle strip */
    #log-box{max-width:46vw;}
    #log-lines{width:auto !important;min-width:0;}
    .ally-card{width:104px;}
    .raid-card{width:122px;}
    .raid-title{font-size:8.5px;}""",
    """    /* combat HUD: keep the panels tidy around the letterboxed battle strip */
    #log-box{max-width:44vw;}
    #log-lines{width:auto !important;min-width:0;}
    #hud-side{left:1%;top:20%;width:34px;gap:4px;}
    #hud-side .btn{width:34px;height:30px;}
    #aug-col{max-width:34vw;}
    #aug-col .aug-chip{font-size:7.5px;padding:1px 4px;}
    #party-hud{left:2%;right:2%;bottom:1.4%;max-height:26vh;gap:3px;}
    .ph-card{width:58px;}
    .ph-face{width:18px;height:18px;}
    .ph-ab{height:18px;font-size:10px;}""",
    'portrait HUD CSS')

# — 4.4 roster names (PT3) + biome foe mixes + biome boss names —
rep("""  archer:    { name:'Elven Archer',    icon:'🏹', base:60,  unlock:30, per:'+3 arrow damage', ally:'archer' },
  cleric:    { name:'Wandering Bard',   icon:'🎵', base:130, unlock:25, per:'+2 healing',      ally:'cleric' },
  mage:      { name:'Court Archmage',   icon:'🪄', base:170, unlock:45, per:'+5 bolt damage',  ally:'mage' },
  engineer:  { name:'Dwarf Engineer',   icon:'💣', base:200, unlock:55, per:'+6 bomb damage',  ally:'engineer' },
  king:      { name:'Oathbound Knight', icon:'🛡️', base:240, unlock:70, per:'+8 slam damage',  ally:'king' },""",
    """  archer:    { name:'Silverstorm Sentinel', icon:'❄️', base:60,  unlock:30, per:'+3 shard damage', ally:'archer' },
  cleric:    { name:'Crimson Cleric',       icon:'✨', base:130, unlock:25, per:'+2 healing',      ally:'cleric' },
  mage:      { name:'Oathbreaker Seraph',   icon:'🪄', base:170, unlock:45, per:'+5 bolt damage',  ally:'mage' },
  engineer:  { name:'Gothic Grenadier',     icon:'💣', base:200, unlock:55, per:'+6 bomb damage',  ally:'engineer' },
  king:      { name:'Oathbound Knight',     icon:'🛡️', base:240, unlock:70, per:'+8 slam damage',  ally:'king' },""",
    'SHOP roster names')

rep("""  bat:      { name:'Dire Bat',        hp:(f,p)=> 9 + 3*f + 2*p, dmg:f=> 2 + f,      spd:90, atk:1.1, gold:1, tier:1 },
  skeleton: { name:'Rattling Skeleton',hp:(f,p)=>16 + 5*f + 3*p, dmg:f=> 4 + f,     spd:55, atk:1.9, gold:1, tier:1 },
  mushroom: { name:'Gravecap Brute',  hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 6 + f,     spd:34, atk:2.4, gold:2, tier:2 },
  orc:      { name:'Pit Orc',         hp:(f,p)=>38 + 11*f + 5*p,dmg:f=> 9 + 2*f,   spd:42, atk:2.1, gold:3, tier:2 },""",
    """  bat:      { name:'Abyssal Creep',   hp:(f,p)=> 9 + 3*f + 2*p, dmg:f=> 2 + f,      spd:90, atk:1.1, gold:1, tier:1 },
  skeleton: { name:'Shadow Phantom',  hp:(f,p)=>16 + 5*f + 3*p, dmg:f=> 4 + f,     spd:55, atk:1.9, gold:1, tier:1 },
  mushroom: { name:'Gothic Warbeast', hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 6 + f,     spd:34, atk:2.4, gold:2, tier:2 },
  orc:      { name:'Mutated Warbrute',hp:(f,p)=>38 + 11*f + 5*p,dmg:f=> 9 + 2*f,   spd:42, atk:2.1, gold:3, tier:2 },
};
/* PT5: biome-specific foe mixes — each depth band fields its own roster and
   flavor-names the shared foe bodies, and every biome has its OWN boss pair. */
const BIOME_FOES = [
  { pool:['skeleton','bat','skeleton','orc','mushroom'], names:{} },
  { pool:['mushroom','mushroom','skeleton','bat'],       names:{ mushroom:'Sporeback Brute', skeleton:'Rotshambler', bat:'Sporebat' } },
  { pool:['bat','skeleton','orc','bat'],                 names:{ bat:'Frost Bat', skeleton:'Rime Phantom', orc:'Jotunn Brute' } },
  { pool:['orc','mushroom','bat','orc'],                 names:{ orc:'Forgeborn Brute', mushroom:'Cinder Warbeast', bat:'Ember Wisp' } },
  { pool:['skeleton','bat','orc','skeleton'],            names:{ skeleton:'Void Echo', bat:'Null Wisp', orc:'Rift Warbrute' } },
  { pool:['skeleton','skeleton','orc','mushroom'],       names:{ skeleton:'Bone Courtier', orc:'Abyss Warden', mushroom:'Deep Warbeast' } },
];
const BIOME_BOSSES = [
  { major:'The Gate Warden',   zone:'Tyrant of the Sunless Gate' },
  { major:'The Spore Monarch', zone:'Fungal Colossus' },
  { major:'The Rimeward',      zone:'Hoarfrost Tyrant' },
  { major:'The Kiln Marshal',  zone:'Forge Tyrant' },
  { major:'The Null Herald',   zone:'Void Tyrant' },
  { major:'The First Tyrant',  zone:'Abyssal Sovereign' },
];
function foeNameOf(type) {
  const bi = (typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.idx : 0;
  const bf = BIOME_FOES[Math.min(bi, BIOME_FOES.length - 1)] || {};
  return (bf.names && bf.names[type]) || (FOES[type] ? FOES[type].name : type);
}
function bossNameOf(floor) {
  const bi = Math.min(Math.floor((floor - 1) / 20), BIOME_BOSSES.length - 1);
  const bb = BIOME_BOSSES[Math.max(0, bi)] || {};
  return (floor % 20 === 0) ? (bb.zone || 'Zone Boss') : (floor % 20 === 10 ? (bb.major || 'Major Boss') : `Floor ${floor} Tyrant`);""",
    'FOES + biome rosters')

rep("{ id:'necro',    tier:'gold', name:'Necromancy 101',      desc:'A skeleton pet swings beside you (6 dmg).' },",
    "{ id:'necro',    tier:'gold', name:'Necromancy 101',      desc:'Unlocks the Shadow Phantom companion (swap pets at the companion slot).' },",
    'necromancy desc')
rep("{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Bard healing +100%, +10 shield each floor.' },",
    "{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Cleric healing +100%, +10 shield each floor.' },",
    'heartsurg desc')

# — 4.5 run state: hero charge/death fields, pet slot —
rep("    hero: { hp:0, max:0, shield:0, stunUntil:0, anim:'idle', animT:0, hurtT:0, mana:0, manaMax:60, dpsWin:0, hpsWin:0 },",
    "    hero: { hp:0, max:0, shield:0, stunUntil:0, anim:'idle', animT:0, hurtT:0, mana:0, manaMax:60, dpsWin:0, hpsWin:0,\n            dead:false, charging:false, charge:0, chargeCd:0 },",
    'hero fields')

rep("    raid: { order: [null, null, 'hero', null, null, null, null] },",
    "    raid: { order: [null, null, 'hero', null, null, null, null], petType: null, petSwapCd: 0 },",
    'raid pet slot')

rep("""  syncHeroX();
  Bg.enter(r.floor, true);   // biome init (silent — banners fire on band changes)""",
    """  syncHeroX();
  if (!(opts && opts.snapshot)) summonPet('wolf', true);   // PT5: the Hero's companion answers the call
  Bg.enter(r.floor, true);   // biome init (silent — banners fire on band changes)""",
    'newRun pet summon')

# — 4.6 boss Y anchor: feet on the lit floor edge (was 195 — boss floated) —
rep("const WORLD = { groundY: 216, enemyY: 202, bossY: 195, chestY: 188, heroX: 128, spawnX: 660 };",
    "const WORLD = { groundY: 216, enemyY: 202, bossY: 202, chestY: 188, heroX: 128, spawnX: 660 };   /* PT5: boss feet join the foes on the lit floor edge (bossY was 195 — he floated) */",
    'boss ground contact')

# — 4.7 raid roles + the pet/ability engine —
rep("""const RAID_ROLES = {
  hero:     { icon:'⚔️', name:'Hero' },
  necro:    { icon:'💀', name:'Pet' },
  king:     { icon:'🛡️', name:'Knight' },
  archer:   { icon:'🏹', name:'Archer' },
  mage:     { icon:'🪄', name:'Archmage' },
  engineer: { icon:'💣', name:'Engineer' },
  cleric:   { icon:'🎵', name:'Healer' },
};""",
    """const RAID_ROLES = {
  hero:     { icon:'⚔️', name:'Hero' },
  necro:    { icon:'🐾', name:'Pet' },
  king:     { icon:'🛡️', name:'Knight' },
  archer:   { icon:'❄️', name:'Sentinel' },
  mage:     { icon:'🪄', name:'Seraph' },
  engineer: { icon:'💣', name:'Grenadier' },
  cleric:   { icon:'✨', name:'Cleric' },
};
/* ═══ PT5 PETS — one active companion per raid, owned by party members ═══
   The companion slot (raid slot 1 by default) holds ONE pet at a time.
   Dire Wolf: the Hero's offensive hound. Stone Golem: the Grenadier's
   guardian. Shadow Phantom: the Necromancy boon's spectre.
   Swapping is a LIVING-pet operation; reviving a defeated pet is a
   separate, cooldown-gated re-summon — so swapping can never bypass death.
   Pets do NOT auto-revive between floors. */
const PETS = {
  wolf:    { id:'wolf',    name:'Dire Wolf',      icon:'🐺', spr:'wolf',  owner:'hero',
             hpB:80, hpP:22, dmgB:13, dmgP:4, atkCd:1.15, mana:8,  tag:'offense · fast single-target bites' },
  golem:   { id:'golem',   name:'Stone Golem',    icon:'🗿', spr:'golem', owner:'engineer',
             hpB:170, hpP:46, dmgB:7,  dmgP:2, atkCd:2.1,  mana:6,  tag:'defense · soaks the front line' },
  phantom: { id:'phantom', name:'Shadow Phantom', icon:'👻', spr:'pet',   owner:null,
             hpB:45, hpP:12, dmgB:6,  dmgP:3, atkCd:1.8,  mana:10, tag:'spectre · steady pressure' },
};
const SPECIALS = {
  king:     { name:'Shield Wall',    icon:'🛡️', cd:30, mana:30, desc:'−50% party damage taken for 6s' },
  archer:   { name:'Arrow Rain',     icon:'🏹', cd:18, mana:30, desc:'a volley strikes every foe on the field' },
  cleric:   { name:'Mass Mend',      icon:'✨', cd:25, mana:30, desc:'heals the whole party at once' },
  mage:     { name:'Arcane Nova',    icon:'💥', cd:20, mana:30, desc:'a crimson detonation on the front rank' },
  engineer: { name:'Cluster Bomb',   icon:'💣', cd:22, mana:30, desc:'a double-strength bomb, wide blast' },
  necro:    { name:'Companion Surge',icon:'🐾', cd:16, mana:20, desc:'the pet unleashes a frenzied strike (re-summons when fallen)' },
};
function petDef() { return PETS[(Run && Run.raid && Run.raid.petType) || 'wolf'] || PETS.wolf; }
function petLvlOf() {
  const t = Run.raid.petType;
  if (t === 'golem') return Math.max(1, Run.allies.engineer.lvl);
  if (t === 'phantom') return Math.max(1, augCount('necro'));
  return Math.max(1, heroLevel(Run));
}
function petsAvailable() {   // owned & owner standing → summonable
  const out = [];
  if (Run.hero.hp > 0 && !Run.hero.dead) out.push('wolf');
  const eng = Run.allies.engineer;
  if (eng.lvl > 0 && !eng.dead && eng.hp > 0) out.push('golem');
  if (augCount('necro') > 0) out.push('phantom');
  return out;
}
function summonPet(type, silent) {
  const r = Run; if (!r || !type || !PETS[type]) return false;
  const m = r.allies.necro;
  r.raid.petType = type;
  m.lvl = petLvlOf();
  const d = PETS[type];
  m.max = d.hpB + d.hpP * (m.lvl - 1) + 4 * r.floor;
  m.hp = m.max; m.dead = false;
  m.manaMax = 60 + 20 * m.lvl; m.mana = m.manaMax;
  m.cd = 0; if (!m.spCd) m.spCd = 0;
  assignSlot('necro');
  if (!silent) {
    logLine(`${d.icon} <b>${d.name}</b> answers the call — ${d.tag}.`, 'text-lime-300');
    AudioSys.play('upgrade', 1.25);
  }
  if (typeof UI !== 'undefined' && UI.raid) UI.raid();
  return true;
}
function swapPet(dir) {   // cycle available pets; LIVING pet only (never bypasses death)
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const m = r.allies.necro;
  if (m.lvl <= 0) return;
  if (m.dead) { UI.toast('The companion has fallen — re-summon it first.', 'danger'); return; }
  if (r.raid.petSwapCd > 0) { UI.toast('The companion slot needs a moment (' + Math.ceil(r.raid.petSwapCd) + 's).', 'info'); return; }
  const av = petsAvailable(); if (av.length < 2) return;
  const i = av.indexOf(r.raid.petType);
  const next = av[(i + dir + av.length) % av.length];
  summonPet(next);
  r.raid.petSwapCd = 12;
}
function resummonPet() {   // revive the defeated companion (separate from swapping)
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  const m = r.allies.necro;
  if (m.lvl <= 0 || !m.dead) return;
  if ((m.summonCd || 0) > 0) { UI.toast('The whistle is still echoing (' + Math.ceil(m.summonCd) + 's).', 'info'); return; }
  summonPet(r.raid.petType);
  m.summonCd = 30;
  logLine(`🐾 <b>${petDef().name}</b> is called back from the beyond!`, 'text-lime-300');
  AudioSys.play('upgrade', 1.15);
}
function triggerSpecial(id) {
  const r = Run; if (!r || UI.modalOpen || r.endedBy) return;
  if (id === 'necro' && r.allies.necro.dead) { resummonPet(); UI.raid(); return; }   // the pet's button doubles as its re-summon
  const m = (id === 'hero') ? r.hero : r.allies[id];
  const sp = SPECIALS[id];
  if (!m || !sp || m.dead || (m.spCd || 0) > 0) return;
  if (id !== 'necro' && m.lvl <= 0) return;
  if ((m.mana || 0) < sp.mana) { UI.toast(`${sp.name} — not enough mana.`, 'info'); return; }
  const c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  const noTarget = () => { m.mana += sp.mana; m.spCd = 0; UI.toast('No foes in sight.', 'info'); return; };
  m.mana -= sp.mana; m.spCd = sp.cd;
  if (id === 'king') {            // Shield Wall: the party takes half damage for 6s
    r.buffs.push({ id:'wall', name:'Shield Wall', icon:'🛡️', desc:'party takes −50% damage', foeDmg:0.5, until: now() + 6000 });
    recalcRun();
    logLine(`🛡️ <b>SHIELD WALL!</b> The Knight plants his oath — the party takes half damage.`, 'text-sky-300');
    r.shake = 5;
  } else if (id === 'archer') {   // Arrow Rain: every foe on the field
    if (!front) return noTarget();
    let hits = 0;
    for (const e of r.enemies) if (!e.dead) {
      const dmg = Math.max(2, Math.round((9 + 4 * (m.lvl - 1)) * 1.5 * c.allyDmg));
      dealDamage(e, dmg, false, null); m.dpsWin += dmg; hits++;
      spark(e.x, e.y - 40, '#bae6fd', 8);
    }
    logLine(`🏹 <b>ARROW RAIN!</b> ${hits} foe${hits === 1 ? '' : 's'} raked by silver shards.`, 'text-sky-300');
    r.shake = 4; AudioSys.play('archer', 0.8);
  } else if (id === 'cleric') {   // Mass Mend: the whole party
    let healed = 0;
    for (const mm of memberList()) if (!mm.dead && mm.hp < mm.max) healed += healMember(mm, Math.round((10 + 3 * (m.lvl - 1)) * c.clericMult + 2 * r.floor));
    m.hpsWin += healed;
    healOrb(slotXOf('cleric') || 28, WORLD.groundY - 40);
    logLine(`✨ <b>MASS MEND!</b> The party is stitched back together (+${healed}).`, 'text-emerald-300');
    AudioSys.play('gold', 1.05);
  } else if (id === 'mage') {     // Arcane Nova: detonation on the front rank
    if (!front) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2.5 * c.allyDmg));
    shockwave(front.x, WORLD.groundY - 12);
    spark(front.x, front.y - 40, '#fb7185', 14);
    let hits = 0;
    for (const e of r.enemies) if (!e.dead && Math.abs(e.x - front.x) < 110) { dealDamage(e, dmg, false, null); m.dpsWin += dmg; hits++; }
    r.shake = 7; AudioSys.play('mage', 0.75);
    logLine(`💥 <b>ARCANE NOVA!</b> ${hits} foe${hits === 1 ? '' : 's'} caught in crimson fire.`, 'text-fuchsia-300');
  } else if (id === 'engineer') { // Cluster Bomb: double charge, wide blast
    if (!front) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2 * c.allyDmg));
    const ex = slotXOf('engineer') || 40;
    r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', radius: 100 });
    AudioSys.play('engi', 0.88);
    logLine(`💣 <b>CLUSTER BOMB!</b> A double charge arcs toward the horde.`, 'text-amber-300');
  } else if (id === 'necro') {    // Companion Surge: frenzied strike
    const tgt = front || ((r.chest && !r.chest.dead && !r.chest.breaking) ? r.chest : null);
    if (!tgt) return noTarget();
    const d = petDef();
    const dmg = Math.max(2, Math.round((d.dmgB + d.dmgP * (m.lvl - 1)) * 3 * c.allyDmg));
    m.animT = 0; m.lungeT = 0.3;
    if (tgt === r.chest) { hitChest(); spark(tgt.x, tgt.y - 26, '#a3e635', 10); }
    else { dealDamage(tgt, dmg, false, null); m.dpsWin += dmg; spark(tgt.x, tgt.y - 30, '#a3e635', 10); }
    logLine(`🐾 <b>${d.name.toUpperCase()} SURGE!</b> A frenzied strike lands.`, 'text-lime-300');
    AudioSys.play('swing', 1.2);
  }
  UI.raid(); UI.hud();
}""",
    'roles + pet/ability engine')

# — 4.8 pet-aware combat init + snapshot/serialize —
rep("""function initAllyCombat(k, lvl) {
  const m = Run.allies[k];
  const fresh = !m.max;                      // first time standing up (hp starts at 0 in newRun)
  m.max = ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (lvl - 1) + 6 * Run.floor;
  if (m.dead || fresh || m.hp === undefined || m.hp <= 0 || m.hp > m.max) m.hp = m.max;
  m.dead = false;
  m.manaMax = 60 + 20 * lvl;
  if (m.mana === undefined || m.mana > m.manaMax) m.mana = m.manaMax;
  if (!m.dpsWin) m.dpsWin = 0;
  if (!m.hpsWin) m.hpsWin = 0;
}""",
    """function initAllyCombat(k, lvl) {
  const m = Run.allies[k];
  const fresh = !m.max;                      // first time standing up (hp starts at 0 in newRun)
  if (k === 'necro') {                       // PT5: companions carry their own per-type stats
    const d = PETS[Run.raid.petType] || PETS.wolf;
    m.max = d.hpB + d.hpP * (lvl - 1) + 4 * Run.floor;
    if (fresh || m.hp === undefined || m.hp <= 0 || m.hp > m.max) m.hp = m.max;
    m.dead = false;
    m.manaMax = 60 + 20 * lvl;
    if (m.mana === undefined || m.mana > m.manaMax) m.mana = m.manaMax;
    if (!m.dpsWin) m.dpsWin = 0;
    if (!m.hpsWin) m.hpsWin = 0;
    return;
  }
  m.max = ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (lvl - 1) + 6 * Run.floor;
  if (m.dead || fresh || m.hp === undefined || m.hp <= 0 || m.hp > m.max) m.hp = m.max;
  m.dead = false;
  m.manaMax = 60 + 20 * lvl;
  if (m.mana === undefined || m.mana > m.manaMax) m.mana = m.manaMax;
  if (!m.spCd) m.spCd = 0;
  if (!m.dpsWin) m.dpsWin = 0;
  if (!m.hpsWin) m.hpsWin = 0;
}""",
    'initAllyCombat pet stats')

rep("""  for (const a of ['archer','king','cleric','mage','engineer']) r.allies[a].lvl = (s.allies && s.allies[a]) || 0;
  r.allies.necro.lvl = augCount('necro');
  // PT4: raid layout + per-ally combat state""",
    """  for (const a of ['archer','king','cleric','mage','engineer']) r.allies[a].lvl = (s.allies && s.allies[a]) || 0;
  // PT5: companion slot — saved pet type; legacy Necromancy runs keep their phantom
  r.raid.petType = s.petType || (augCount('necro') ? 'phantom' : 'wolf');
  r.allies.necro.lvl = s.petType ? 1 : augCount('necro');
  // PT4: raid layout + per-ally combat state""",
    'applySnapshot pet')

rep("    raidOrder: r.raid.order.slice(), allyState, heroMana: r.hero.mana || 0,",
    "    raidOrder: r.raid.order.slice(), allyState, heroMana: r.hero.mana || 0, petType: r.raid.petType || null,",
    'serializeRun pet')

# — 4.9 phases & spawning: biome foe pools, Major Boss —
rep("""  if (isBoss) {
    comp = [{ type: 'boss' }];
    const zone = r.floor % 20 === 0;          // PT4: the wave-20 boss is the Zone Boss
    UI.bossBanner(r.floor, zone);
    if (zone) logLine(`💀 <b>THE ZONE BOSS of ${Bg.cur().name} awakens — slay it to clear the zone!</b>`, 'text-amber-300');
    AudioSys.play('boss_roar', zone ? 1 : 0.9);
  } else {
    const n = 1 + Math.min(2, Math.floor((r.phase + r.floor) / 7));
    let pool = ['skeleton', 'bat'];
    if (r.floor >= 2) pool.push('mushroom', 'skeleton');
    if (r.floor >= 3) pool.push('orc');
    if (r.floor >= 5) pool.push('orc', 'mushroom');
    for (let i = 0; i < n; i++) {""",
    """  if (isBoss) {
    comp = [{ type: 'boss' }];
    const zone = r.floor % 20 === 0;          // PT4: the wave-20 boss is the Zone Boss
    const major = r.floor % 20 === 10;        // PT5: the mid-zone milestone is the Major Boss
    UI.bossBanner(r.floor, zone, major);
    if (zone) logLine(`💀 <b>THE ZONE BOSS of ${Bg.cur().name} awakens — slay it to clear the zone!</b>`, 'text-amber-300');
    else if (major) logLine(`⚔️ <b>THE MAJOR BOSS of ${Bg.cur().name} blocks the way down!</b>`, 'text-orange-300');
    AudioSys.play('boss_roar', zone ? 1 : 0.9);
  } else {
    const n = 1 + Math.min(2, Math.floor((r.phase + r.floor) / 7));
    /* PT5: each biome fields its own foe mix — the depths change roster with face.
       The old floor gates (mushrooms ≥2, orcs ≥3) still soften the early floors. */
    const bi = Bg.biomeOf(r.floor);
    let pool = (BIOME_FOES[bi] && BIOME_FOES[bi].pool) || ['skeleton', 'bat'];
    pool = pool.filter(t => (t === 'orc' ? r.floor >= 3 : (t === 'mushroom' ? r.floor >= 2 : true)));
    if (r.floor >= 5) pool = pool.concat(pool.slice(0, 2));
    for (let i = 0; i < n; i++) {""",
    'beginPhase bosses + biome pool')

rep("""function spawnBoss() {
  const r = Run;
  const zone = r.floor % 20 === 0;            // PT4: zone-final boss — bigger, meaner, double gold
  const hp = Math.round((130 + 55 * (r.floor - 1)) * (1 + 0.12 * (r.floor - 1)) * (zone ? 1.75 : 1));
  r.enemies.push({
    type:'boss', x: WORLD.spawnX, y: WORLD.bossY, hp, max: hp,
    state:'walk', animT:0, hurtT:0, tele:0, dead:false, deathT:0, fly:false,
    summonT: 8, enraged: false, scale: zone ? 1.75 : 1.45, zone,
  });
}""",
    """function spawnBoss() {
  const r = Run;
  const zone = r.floor % 20 === 0;            // PT4: zone-final boss — bigger, meaner, double gold
  const major = r.floor % 20 === 10;          // PT5: mid-zone Major Boss — a distinct menace
  const hp = Math.round((130 + 55 * (r.floor - 1)) * (1 + 0.12 * (r.floor - 1)) * (zone ? 1.75 : (major ? 1.4 : 1)));
  r.enemies.push({
    type:'boss', x: WORLD.spawnX, y: WORLD.bossY, hp, max: hp,
    state:'walk', animT:0, hurtT:0, tele:0, dead:false, deathT:0, fly:false,
    summonT: major ? 6 : 8, enraged: false,
    scale: zone ? 1.75 : (major ? 1.35 : 1.0),   /* PT3: boss art is embedded at final size */
    zone, major, bname: bossNameOf(r.floor),
  });
}""",
    'spawnBoss major + scale')

rep("""    const total = Math.round((15 + 12 * r.floor) * r.calc.goldMult * (e.zone ? 2 : 1));
    spawnCoinsBurst(total, e.x, e.y - 20, true);
    if (e.zone) {   // PT4: zone boss down → ZONE CLEARED before the new level map
      logLine(`👑 <b>THE ZONE BOSS FALLS — ${Bg.cur().name} is cleared!</b> +${fmt(total)} gold.`, 'text-amber-300');
      UI.zoneClearedBanner();
      floorCleared(2400);
    } else {
      logLine(`👑 <b>The Floor ${r.floor} Tyrant falls!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
      floorCleared(1300);
    }
    return;""",
    """    const total = Math.round((15 + 12 * r.floor) * r.calc.goldMult * (e.zone ? 2 : (e.major ? 1.5 : 1)));
    spawnCoinsBurst(total, e.x, e.y - 20, true);
    if (e.zone) {   // PT4: zone boss down → ZONE CLEARED before the new level map
      logLine(`👑 <b>${(e.bname || 'THE ZONE BOSS').toUpperCase()} FALLS — ${Bg.cur().name} is cleared!</b> +${fmt(total)} gold.`, 'text-amber-300');
      UI.zoneClearedBanner();
      floorCleared(2400);
    } else if (e.major) {   // PT5: mid-zone Major Boss bounty
      logLine(`⚔️ <b>${(e.bname || 'THE MAJOR BOSS').toUpperCase()} falls!</b> +${fmt(total)} gold scattered.`, 'text-orange-300');
      floorCleared(1700);
    } else {
      logLine(`👑 <b>The Floor ${r.floor} Tyrant falls!</b> +${fmt(total)} gold scattered.`, 'text-amber-300');
      floorCleared(1300);
    }
    return;""",
    'killEnemy bosses')

# — 4.10 raid failure + resurrection core —
rep("""function floorCleared(delay) {
  const r = Run;
  r.phase = 11;
  logLine(`⚔️ <b>Floor ${r.floor} cleared!</b> An Eldritch Boon awaits…`, 'text-fuchsia-300');
  setTimeout(() => {
    if (!Run) return;
    collectCoins();   // bank any coins still bouncing before the draft pauses the world
    UI.draft();
  }, delay || 1300);
}""",
    """function floorCleared(delay) {
  const r = Run;
  r.phase = 11;
  /* PT5 raid-failure rule: clearing the floor is not enough — the Hero must be
     standing, or a living Cleric must be on hand to raise them at the next floor. */
  if (r.hero.dead) {
    const cleric = r.allies.cleric;
    const saved = cleric && cleric.lvl > 0 && !cleric.dead && cleric.hp > 0;
    if (!saved) {
      logLine(`☠️ <b>The floor falls silent… but the Hero is dead and no Cleric stands to raise them.</b> The raid is lost.`, 'text-red-400');
      setTimeout(() => { if (Run) runEnd('death'); }, (delay || 1300) + 700);
      return;
    }
    logLine(`✨ <b>Floor ${r.floor} cleared.</b> The Cleric kneels by the fallen Hero — they will rise at the next floor.`, 'text-fuchsia-300');
  } else {
    logLine(`⚔️ <b>Floor ${r.floor} cleared!</b> An Eldritch Boon awaits…`, 'text-fuchsia-300');
  }
  setTimeout(() => {
    if (!Run) return;
    collectCoins();   // bank any coins still bouncing before the draft pauses the world
    UI.draft();
  }, delay || 1300);
}""",
    'floorCleared failure check')

rep("""  UI.hud();
  if (r.hero.hp <= 0) {
    r.hero.hp = 0;
    runEnd('death');
  }
}""",
    """  UI.hud();
  if (r.hero.hp <= 0 && !r.hero.dead) {   // PT5: the Hero falls — but the raid may yet carry on
    r.hero.hp = 0; r.hero.dead = true; r.hero.charging = false; r.hero.charge = 0;
    const cleric = r.allies.cleric;
    const saved = cleric && cleric.lvl > 0 && !cleric.dead && cleric.hp > 0;
    logLine(saved
      ? `☠️ <b>THE HERO FALLS!</b> The line must hold — a living Cleric can raise them at the next floor.`
      : `☠️ <b>THE HERO FALLS!</b> With no living Cleric, this delve is lost…`, 'text-red-400');
    UI.toast(`☠️ The Hero has fallen${saved ? ' — protect the Cleric!' : '!'}`, 'danger');
    AudioSys.play('boss_die', 0.85);
    r.shake = 10;
  }
}""",
    'damageHero death rules')

rep("  if (r.hero.stunUntil > t || r.clickThrottle > 0 || !target || target.dead) return;",
    "  if (r.hero.dead || r.hero.stunUntil > t || r.clickThrottle > 0 || !target || target.dead) return;",
    'heroAttack dead gate')

rep("""function healHero(amount) {
  const r = Run;
  if (r.hero.hp >= r.hero.max) return;""",
    """function healHero(amount) {
  const r = Run;
  if (r.hero.dead || r.hero.hp >= r.hero.max) return;   // PT5: the fallen stay fallen until the Cleric raises them""",
    'healHero dead gate')

rep("""function reviveParty() {  // short rest on descend: fallen allies rejoin, others bind wounds
  const r = Run;
  for (const k of ALLY_KEYS) {
    const m = r.allies[k]; if (m.lvl <= 0) continue;
    m.max = ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (m.lvl - 1) + 6 * r.floor;
    if (m.dead) {
      m.dead = false; m.hp = m.max;
      logLine(`${RAID_ROLES[k].icon} <b>${RAID_ROLES[k].name}</b> is patched up and rejoins the line!`, 'text-sky-300');
    } else m.hp = Math.min(m.max, m.hp + Math.round(m.max * 0.5));
    m.manaMax = 60 + 20 * m.lvl; m.mana = m.manaMax;
  }
}""",
    """function reviveParty() {
  /* PT5 floor transition — the living bind wounds; the fallen STAY fallen.
     Resurrection belongs to the Cleric alone: at the start of the next floor a
     living Cleric raises every fallen party member for 100% of their mana, and
     cannot heal again until the mana bar climbs back to full. Pets are never
     raised this way — a defeated companion must be re-summoned at its slot. */
  const r = Run;
  for (const k of ALLY_KEYS) {
    const m = r.allies[k]; if (m.lvl <= 0) continue;
    m.max = (k === 'necro')
      ? ((PETS[r.raid.petType] || PETS.wolf).hpB + (PETS[r.raid.petType] || PETS.wolf).hpP * (m.lvl - 1) + 4 * r.floor)
      : (ALLY_BASE_HP[k] + ALLY_HP_PER[k] * (m.lvl - 1) + 6 * r.floor);
    if (!m.dead) m.hp = Math.min(m.max, m.hp + Math.round(m.max * 0.5));
    m.manaMax = 60 + 20 * m.lvl;
    m.mana = Math.min(m.manaMax, m.mana || 0);   // mana persists across floors (no free refill)
  }
  const cl = r.allies.cleric;
  if (cl && cl.lvl > 0 && !cl.dead && cl.hp > 0) {
    const fallen = [];
    if (r.hero.dead) fallen.push('hero');
    for (const k of ALLY_KEYS) if (k !== 'cleric' && k !== 'necro' && r.allies[k].lvl > 0 && r.allies[k].dead) fallen.push(k);
    if (fallen.length) {
      for (const f of fallen) {
        if (f === 'hero') { r.hero.dead = false; r.hero.hp = r.hero.max; }
        else { r.allies[f].dead = false; r.allies[f].hp = r.allies[f].max; }
      }
      cl.mana = 0; cl.resLock = true;   // 100% mana spent; no healing until the bar is full again
      logLine(`✨ <b>The Crimson Cleric RAISES THE FALLEN</b> — ${fallen.map(id => RAID_ROLES[id].name).join(', ')} stand again! The Cleric's mana is fully spent.`, 'text-fuchsia-300');
      UI.toast(`✨ The Cleric resurrects ${fallen.length > 1 ? 'the fallen' : RAID_ROLES[fallen[0]].name} — mana drained!`, 'pris');
      AudioSys.play('upgrade', 1.1);
    }
  }
}""",
    'reviveParty resurrection')

# — 4.11 updateRun: charge ticking, wipe check, mana-debt release —
rep("""  // hero anim
  r.hero.animT += dt;
  if (r.hero.anim === 'attack' && r.hero.animT > 0.55) { r.hero.anim = 'idle'; r.hero.animT = 0; }
  if (r.hero.hurtT > 0) r.hero.hurtT -= dt;""",
    """  // hero anim
  r.hero.animT += dt;
  if (r.hero.anim === 'attack' && r.hero.animT > 0.55) { r.hero.anim = 'idle'; r.hero.animT = 0; }
  if (r.hero.hurtT > 0) r.hero.hurtT -= dt;
  // PT5: charged attack — hold to charge (1.2s to full), release to strike
  if (r.hero.charging) {
    if (r.hero.stunUntil > now()) { r.hero.charging = false; r.hero.charge = 0; }
    else r.hero.charge = Math.min(1, r.hero.charge + dt / 1.2);
  }
  r.hero.chargeCd = Math.max(0, r.hero.chargeCd - dt);""",
    'updateRun charge')

rep("""  for (const k of ALLY_KEYS) {
    const m = r.allies[k];
    if (m.lvl <= 0 || m.dead) continue;
    m.mana = Math.min(m.manaMax || 60, (m.mana || 0) + 7 * dt);
    m.dpsWin = (m.dpsWin || 0) * winDecay;
    m.hpsWin = (m.hpsWin || 0) * winDecay;
    if (m.hurtT > 0) m.hurtT -= dt;
  }""",
    """  for (const k of ALLY_KEYS) {
    const m = r.allies[k];
    if (m.lvl <= 0 || m.dead) continue;
    m.mana = Math.min(m.manaMax || 60, (m.mana || 0) + 7 * dt);
    m.dpsWin = (m.dpsWin || 0) * winDecay;
    m.hpsWin = (m.hpsWin || 0) * winDecay;
    if (m.hurtT > 0) m.hurtT -= dt;
    if (m.lungeT > 0) m.lungeT -= dt;
    if (m.resLock && m.mana >= m.manaMax) {   // PT5: resurrection mana-debt repaid — healing resumes
      m.resLock = false;
      logLine(`✨ The Cleric's mana is whole again — healing resumes.`, 'text-emerald-300');
    }
  }""",
    'updateRun resLock')

rep("""  updateEnemies(dt);
  updateAllies(dt);
  updateCoins(dt);""",
    """  updateEnemies(dt);
  updateAllies(dt);
  // PT5: if the Hero AND every ally have fallen, nobody can clear the floor — end now
  if (r.hero.dead && !r.endedBy && !ALLY_KEYS.some(k => r.allies[k].lvl > 0 && !r.allies[k].dead && r.allies[k].hp > 0)) {
    runEnd('death');
    return;
  }
  updateCoins(dt);""",
    'updateRun wipe check')

# — 4.12 updateAllies: anim clocks, chest targeting, cleric heal-lock, pet engine —
rep("""function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  const ok = k => a[k].lvl > 0 && !a[k].dead;   // hired & standing
  // Archer — arrow every 1.4s (8 mana)""",
    """function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  const chest = (r.chest && !r.chest.dead && !r.chest.breaking) ? r.chest : null;   // PT5: auto chest work
  const ok = k => a[k].lvl > 0 && !a[k].dead;   // hired & standing
  // every ally's animation clock ticks with the fight (the PT2 freeze, fixed)
  for (const k of ALLY_KEYS) a[k].animT += dt;
  // PT5: special-ability cooldowns + pet timers
  for (const k of ALLY_KEYS) if ((a[k].spCd || 0) > 0) a[k].spCd = Math.max(0, a[k].spCd - dt);
  if ((a.necro.summonCd || 0) > 0) a.necro.summonCd = Math.max(0, a.necro.summonCd - dt);
  if ((r.raid.petSwapCd || 0) > 0) r.raid.petSwapCd = Math.max(0, r.raid.petSwapCd - dt);
  // Sentinel — ice shard every 1.4s (8 mana)""",
    'updateAllies header')

rep("      r.arrows.push({ x: slotXOf('archer') || 72, y: WORLD.groundY - 44, tx: front, dmg, speed: 330, src: 'archer' });",
    "      r.arrows.push({ x: slotXOf('archer') || 72, y: WORLD.groundY - 44, tx: front, dmg, speed: 330, src: 'archer', spr: 'shard' });",
    'sentinel shard sprite')

rep("""  // Healer — mends the most wounded member every 5s (24 mana)
  if (ok('cleric')) {
    a.cleric.cd -= dt;
    if (a.cleric.cd <= 0 && a.cleric.mana >= 24) {""",
    """  // Cleric — mends the most wounded member every 5s (24 mana).
  // PT5: while the resurrection mana-debt lasts (mana below 100% after raising
  // the fallen), the Cleric will NOT heal — triage waits for a full mana bar.
  if (ok('cleric')) {
    a.cleric.cd -= dt;
    if (a.cleric.cd <= 0 && a.cleric.mana >= 24 && !a.cleric.resLock) {""",
    'cleric heal-lock')

rep("""  // Dwarf Engineer — lobbed bomb every 3.5s, area blast (22 mana)
  if (ok('engineer') && front) {""",
    """  // Gothic Grenadier — lobbed bomb every 3.5s, area blast (22 mana).
  // PT5: with no foes left, the Grenadier bombs chests open automatically.
  if (ok('engineer') && (front || chest)) {""",
    'grenadier chest gate')

rep("      r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer' });",
    "      r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front || chest, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', txChest: !front && !!chest, radius: 64 });",
    'grenadier bomb chest')

rep("""      const hit = r.enemies.filter(e => !e.dead && Math.abs(e.x - ix) < 64);
      for (const e of hit) { dealDamage(e, bm.dmg, false, null); if (bm.src && r.allies[bm.src]) r.allies[bm.src].dpsWin += bm.dmg; }
      logLine(`💣 The Dwarf Engineer's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');""",
    """      const rad = bm.radius || 64;
      const hit = r.enemies.filter(e => !e.dead && Math.abs(e.x - ix) < rad);
      for (const e of hit) { dealDamage(e, bm.dmg, false, null); if (bm.src && r.allies[bm.src]) r.allies[bm.src].dpsWin += bm.dmg; }
      if (bm.txChest && r.chest && !r.chest.dead) { hitChest(); hitChest(); }   // PT5: bombs crack chests open
      logLine(`💣 The Gothic Grenadier's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');""",
    'bomb detonation + chest')

rep("""  // Necromancy pet — swings at the front line (10 mana; stacks with each Necromancy pick)
  if (ok('necro') && front && front.x < 480) {
    a.necro.cd -= dt * c.allySpeed;
    if (a.necro.cd <= 0 && a.necro.mana >= 10) {
      a.necro.cd = 1.8; a.necro.mana -= 10;
      const dmg = Math.max(1, Math.round((6 + 3 * (a.necro.lvl - 1)) * c.allyDmg));
      dealDamage(front, dmg, false, null);
      a.necro.dpsWin += dmg;
      spark(front.x, front.y - 26, '#a3e635', 4);
    }
  }""",
    """  // Companion pet — swings at the front line with its own per-type stats.
  // PT5: with the field clear of foes, the pet turns on chests too.
  if (ok('necro')) {
    const d = petDef();
    const tgt = (front && front.x < 480) ? front : (front ? null : chest);
    if (tgt) {
      a.necro.cd -= dt * c.allySpeed;
      if (a.necro.cd <= 0 && a.necro.mana >= d.mana) {
        a.necro.cd = d.atkCd; a.necro.mana -= d.mana; a.necro.animT = 0; a.necro.lungeT = 0.25;
        const dmg = Math.max(1, Math.round((d.dmgB + d.dmgP * (a.necro.lvl - 1)) * c.allyDmg));
        if (tgt === chest) { hitChest(); spark(chest.x, chest.y - 26, '#a3e635', 5); }
        else { dealDamage(tgt, dmg, false, null); a.necro.dpsWin += dmg; spark(tgt.x, tgt.y - 26, '#a3e635', 5); }
      }
    }
  }""",
    'pet auto-attack')

rep("logLine(`🦇 The Tyrant shrieks — bats pour from the dark!`, 'text-red-300');",
    "logLine(`👁️ The Tyrant shrieks — abyssal creeps pour from the dark!`, 'text-red-300');",
    'boss summon log')

# — 4.13 input: hold-to-charge —
rep("""function handleTap(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  // golden d20
  if (Run.gd20 && Math.hypot(Run.gd20.x - x, Run.gd20.y - y) < 24) { clickGD20(); return; }
  // chest
  if (Run.chest && !Run.chest.dead && Math.abs(x - Run.chest.x) < 32 && y > Run.chest.y - 60) { hitChest(); return; }
  // enemies: topmost hit (prefer the front-most alive whose bbox contains point)
  let best = null;
  for (const e of Run.enemies) {
    if (e.dead) continue;
    const w = (e.scale || 1) * 36;
    if (Math.abs(x - e.x) < w && y > e.y - 86 * (e.scale || 1) && y < e.y + 4) {
      if (!best || e.x < best.x) best = e;
    }
  }
  if (best) { heroAttack(best); return; }
  // fallback: strike the front-most foe
  const front = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
  if (front) heroAttack(front);
}
cv.addEventListener('mousedown', ev => { const p = canvasPoint(ev); handleTap(p.x, p.y); });
cv.addEventListener('touchstart', ev => {
  ev.preventDefault();
  const t = ev.touches[0]; const p = canvasPoint(t); handleTap(p.x, p.y);
}, { passive: false });""",
    """function targetAt(x, y) {   // golden d20 > chest > front-most foe under the cursor
  const r = Run;
  if (r.gd20 && Math.hypot(r.gd20.x - x, r.gd20.y - y) < 24) return { gd: true };
  if (r.chest && !r.chest.dead && Math.abs(x - r.chest.x) < 32 && y > r.chest.y - 60) return { chest: true };
  let best = null;
  for (const e of r.enemies) {
    if (e.dead) continue;
    const w = (e.scale || 1) * 36;
    if (Math.abs(x - e.x) < w && y > e.y - 86 * (e.scale || 1) && y < e.y + 4) {
      if (!best || e.x < best.x) best = e;
    }
  }
  if (best) return { foe: best };
  return null;
}
function handleTap(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  const t = targetAt(x, y);
  if (t && t.gd) { clickGD20(); return; }
  if (t && t.chest) { hitChest(); return; }
  const front = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
  if (t && t.foe) heroAttack(t.foe);
  else if (front) heroAttack(front);   // fallback: strike the front-most foe
}
/* PT5: charged attack — press & hold to charge, release to unleash.
   Quick taps (<240ms) stay plain attacks; charging widens the crit range and
   multiplies damage up to +200%. Works with mouse AND touch (press & hold). */
let _press = null;
function pressStart(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  if (Run.hero.dead) return;
  const t = targetAt(x, y);
  if (t && (t.gd || t.chest)) { handleTap(x, y); return; }   // interactives fire instantly
  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }
  _press = { t0: now(), x, y, foe: (t && t.foe) || null };
  Run.hero.charging = true; Run.hero.charge = 0;
}
function pressEnd() {
  if (!Run || !_press) return;
  const held = now() - _press.t0, ch = Run.hero.charge;
  const foe = _press.foe && !_press.foe.dead ? _press.foe : null;
  _press = null;
  Run.hero.charging = false;
  if (Run.hero.dead || Run.endedBy || UI.modalOpen) { Run.hero.charge = 0; return; }
  if (held < 240 || ch < 0.12) {          // a quick tap = a plain attack
    const front = foe || Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
    if (front) heroAttack(front);
    Run.hero.charge = 0;
    return;
  }
  chargedAttack(foe || Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0], ch);
  Run.hero.charge = 0;
}
function chargedAttack(target, ch) {
  const r = Run;
  if (!target || target.dead || r.hero.dead) return;
  r.hero.chargeCd = 3; r.hero.anim = 'attack'; r.hero.animT = 0;
  r.clickThrottle = 0.3;
  const roll = d20();
  const critBoost = Math.round(ch * 4);                     // charge widens the crit range
  const isCrit = roll >= r.calc.critT - critBoost;
  const dmg = Math.max(1, Math.round(
    r.calc.clickBase * r.calc.dmgMult * (0.9 + (roll - 1) * 0.033) * (1 + ch * 2) * (isCrit ? r.calc.critDmgMult : 1)
  ));
  dealDamage(target, dmg, isCrit, roll);
  r.hero.dpsWin += dmg;
  if (isCrit) { r.crits++; r.shake = 7; }
  else r.shake = Math.max(r.shake, 3);
  spark(target.x, target.y - 40, '#fde68a', isCrit ? 14 : 8);
  addFloat(WORLD.heroX, WORLD.groundY - 100, `⚡ ${Math.round(ch * 100)}%`, '#fbbf24', false, 0.9, 11);
  logLine(`⚡ <b>Charged strike${isCrit ? ' — CRITICAL!' : '!'}</b> (charge ${Math.round(ch * 100)}%)`, 'text-amber-300');
  AudioSys.play(isCrit ? 'gold' : 'swing', isCrit ? 1.1 : R(0.94, 1.08));
  r.combo++; r.comboT = r.calc.comboWindow; r.bestCombo = Math.max(r.bestCombo, r.combo);
  UI.hud();
}
cv.addEventListener('mousedown', ev => { const p = canvasPoint(ev); pressStart(p.x, p.y); });
window.addEventListener('mouseup', () => pressEnd());
cv.addEventListener('touchstart', ev => {
  ev.preventDefault();
  const t = ev.touches[0]; const p = canvasPoint(t); pressStart(p.x, p.y);
}, { passive: false });
window.addEventListener('touchend', () => pressEnd());
window.addEventListener('touchcancel', () => { if (Run) { Run.hero.charging = false; Run.hero.charge = 0; } _press = null; });""",
    'input charged attack')

# — 4.14 renderer: PT3 anims + pet families + charge ring + boss labels —
rep("const base = e.type + (dying ? '_death' : (e.hurtT > 0 ? '_hurt' : '_idle'));",
    "const base = e.type + (dying ? '_death' : (e.hurtT > 0 ? '_hurt' : ((e.state === 'walk' && ANIMS[e.type + '_walk']) ? '_walk' : '_idle')));",
    'enemy walk anim')

rep("""  /* foes advance right→left, but the skeleton/orc art faces right (the template flips
     those at spawn) — mirror horizontally so they march facing the hero. The boss art
     already faces left, so mirroring him would send him in backwards. The mirror pivots
     on the sprite's own centre (not e.x) so the lunge offset above keeps pointing at the hero */
  if (e.type !== 'boss') {
    const cx = x + w / 2;
    ctx.translate(cx, 0); ctx.scale(-1, 1); ctx.translate(-cx, 0);
  }
  ctx.drawImage(img, x, y, w, h);""",
    """  /* every foe is embedded in its native west-facing rotation (the 3D-style
     packs ship 8 directions), so no runtime mirroring is needed anymore */
  ctx.drawImage(img, x, y, w, h);""",
    'remove enemy mirror')

rep("  if (e.hurtT > 0) ctx.filter = 'brightness(2.6) saturate(0.3)';\n  if (e.type === 'boss' && e.enraged) { ctx.filter = 'brightness(1.35) sepia(0.4) hue-rotate(-40deg)'; }",
    """  if (e.hurtT > 0) ctx.filter = 'brightness(2.6) saturate(0.3)';
  else if (e.type === 'boss' && e.zone) ctx.filter = 'sepia(0.55) hue-rotate(-38deg) saturate(1.6) brightness(1.12)';   /* PT5: the Zone Boss burns gold-crimson */
  else if (e.type === 'boss' && e.major) ctx.filter = 'sepia(0.3) hue-rotate(160deg) saturate(1.45) brightness(1.05)';  /* PT5: the Major Boss glints cold-iron */
  if (e.type === 'boss' && e.enraged) { ctx.filter = 'brightness(1.35) sepia(0.4) hue-rotate(-40deg)'; }""",
    'boss tints')

rep("  const x = WORLD.heroX - img.width / 2, y = WORLD.groundY - img.height;\n  ctx.save();",
    "  const x = WORLD.heroX - img.width / 2, y = WORLD.groundY - img.height - 8;   /* the hero art's 12px heel pad */\n  ctx.save();",
    'hero feet anchor')

rep("  if (stunned) hintPulse(WORLD.heroX, y - 16, '💫');",
    """  if (stunned) hintPulse(WORLD.heroX, y - 16, '💫');
  /* PT5: charged-attack ring — grows and goldens as the hold charges */
  if (r.hero.charging && r.hero.charge > 0.04) {
    const ch = r.hero.charge;
    ctx.save();
    ctx.strokeStyle = ch >= 1 ? '#fde68a' : '#fbbf24';
    ctx.globalAlpha = 0.5 + 0.3 * Math.abs(Math.sin(bgT * 6));
    ctx.lineWidth = 2 + ch * 2;
    ctx.beginPath();
    ctx.arc(WORLD.heroX, WORLD.groundY - 30, 18 + ch * 16, -Math.PI / 2, -Math.PI / 2 + ch * Math.PI * 2);
    ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.font = `700 ${Math.round(9 + ch * 4)}px 'JetBrains Mono', monospace`;
    ctx.textAlign = 'center'; ctx.fillStyle = '#fde68a';
    ctx.fillText(Math.round(ch * 100) + '%', WORLD.heroX, WORLD.groundY - 62 - ch * 6);
    ctx.restore();
  }""",
    'hero charge ring')

rep("""  } else if (id === 'necro') {
    const img = frameOf('skeleton_idle', bgT) || SPR.skeleton_idle_1;
    if (img) {
      ctx.filter = 'sepia(0.5) hue-rotate(60deg) brightness(0.9)';
      ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
    }
  }""",
    """  } else if (id === 'necro') {   // PT5: the active companion — Dire Wolf / Stone Golem / Shadow Phantom
    const fam = (Run.raid.petType === 'golem') ? 'golem' : (Run.raid.petType === 'wolf' ? 'wolf' : 'pet');
    const atk = m.animT < 0.45;
    const img = frameOf(fam + (atk ? '_attack' : '_idle'), atk ? m.animT : bgT) || SPR[fam + '_idle_1'];
    if (img) {
      const dx = (m.lungeT > 0) ? 10 : 0;   // forward lunge while striking
      ctx.drawImage(img, x + dx - img.width / 2, WORLD.groundY - img.height);
    }
  }""",
    'pet draw families')

rep("""      if (ar.spr === 'bolt') {   // arcane splash
        spark(tgt.x, tgt.y - 30, '#7dd3fc', 8);""",
    """      if (ar.spr === 'bolt') {   // sanguine splash
        spark(tgt.x, tgt.y - 30, '#fb7185', 8);""",
    'bolt splash color')
rep("if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba(125,211,252,0.35)');",
    "if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba(251,113,133,0.35)');",
    'bolt glow color')

rep("""  ctx.fillText(b.zone
    ? `ZONE BOSS · ${(Bg.cur().name || '').toUpperCase()}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`
    : `TYRANT OF FLOOR ${Run.floor}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`, x + w / 2, y + h + 9);""",
    """  ctx.fillText(b.zone
    ? `ZONE BOSS · ${(b.bname || Bg.cur().name || '').toUpperCase()}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`
    : (b.major
      ? `MAJOR BOSS · ${(b.bname || '').toUpperCase()}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`
      : `TYRANT OF FLOOR ${Run.floor}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`), x + w / 2, y + h + 9);""",
    'boss bar labels')

rep("""  archer_idle:   ['archer_idle', 8, 7],
  archer_attack: ['archer_attack', 10, 16],
  king_idle:     ['king_idle', 18, 10],
  king_attack:   ['king_attack', 30, 22],
  bard_idle:     ['bard_idle', 6, 7],
  bard_attack:   ['bard_attack', 6, 12],
  mage_idle:     ['mage_idle', 6, 7],
  mage_attack:   ['mage_attack', 6, 12],
  engi_idle:     ['engi_idle', 6, 7],
  engi_attack:   ['engi_attack', 8, 10],""",
    """  archer_idle:   ['archer_idle', 8, 7],
  archer_attack: ['archer_attack', 10, 16],
  king_idle:     ['king_idle', 12, 8],
  king_attack:   ['king_attack', 12, 16],
  bard_idle:     ['bard_idle', 6, 6],
  bard_attack:   ['bard_attack', 6, 10],
  mage_idle:     ['mage_idle', 6, 6],
  mage_attack:   ['mage_attack', 6, 10],
  engi_idle:     ['engi_idle', 6, 7],
  engi_attack:   ['engi_attack', 8, 10],
  pet_idle:      ['pet_idle', 6, 7],
  pet_attack:    ['pet_attack', 8, 14],
  wolf_idle:     ['wolf_idle', 6, 8],
  wolf_attack:   ['wolf_attack', 8, 16],
  golem_idle:    ['golem_idle', 6, 5],
  golem_attack:  ['golem_attack', 6, 10],""",
    'ANIMS counts')

rep("  skeleton_hurt: ['skeleton_hurt', 3, 12, 2],",
    "  skeleton_hurt: ['skeleton_hurt', 3, 12, 1],",
    'skeleton hurt base')

rep("""  orc_idle:      ['orc_idle', 4, 6],
  orc_hurt:      ['orc_hurt', 3, 12],""",
    """  orc_idle:      ['orc_idle', 4, 6],
  orc_walk:      ['orc_walk', 6, 10],
  orc_hurt:      ['orc_hurt', 3, 12],""",
    'ANIMS orc walk')

rep("""  mushroom_idle: ['mushroom_idle', 4, 6],
  mushroom_hurt: ['mushroom_hurt', 3, 12],""",
    """  mushroom_idle: ['mushroom_idle', 4, 6],
  mushroom_walk: ['mushroom_walk', 6, 10],
  mushroom_hurt: ['mushroom_hurt', 3, 12],""",
    'ANIMS mushroom walk')

rep("""  boss_idle:     ['boss_idle', 4, 6],
  boss_hurt:     ['boss_hurt', 3, 10],""",
    """  boss_idle:     ['boss_idle', 4, 6],
  boss_walk:     ['boss_walk', 6, 10],
  boss_hurt:     ['boss_hurt', 3, 10],""",
    'ANIMS boss walk')

rep("""for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('skeleton_idle_' + i);
for (let i = 2; i <= 4;  i++) SPRITE_KEYS.push('skeleton_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('skeleton_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('orc_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('orc_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('orc_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('mushroom_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('mushroom_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('mushroom_death_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('bat_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('bat_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('bat_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('boss_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('boss_hurt_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('boss_death_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('archer_idle_' + i);
for (let i = 1; i <= 10; i++) SPRITE_KEYS.push('archer_attack_' + i);
for (let i = 1; i <= 18; i++) SPRITE_KEYS.push('king_idle_' + i);
for (let i = 1; i <= 30; i++) SPRITE_KEYS.push('king_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('engi_idle_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('engi_attack_' + i);
SPRITE_KEYS.push('bolt', 'bomb');""",
    """for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('skeleton_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('skeleton_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('skeleton_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('orc_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('orc_walk_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('orc_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('orc_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('mushroom_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mushroom_walk_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('mushroom_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('mushroom_death_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('bat_idle_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('bat_hurt_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('bat_death_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('boss_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('boss_walk_' + i);
for (let i = 1; i <= 3;  i++) SPRITE_KEYS.push('boss_hurt_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('boss_death_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('archer_idle_' + i);
for (let i = 1; i <= 10; i++) SPRITE_KEYS.push('archer_attack_' + i);
for (let i = 1; i <= 12; i++) SPRITE_KEYS.push('king_idle_' + i);
for (let i = 1; i <= 12; i++) SPRITE_KEYS.push('king_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('engi_idle_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('engi_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('pet_idle_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('pet_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('wolf_idle_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('wolf_attack_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('golem_idle_' + i);
for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('golem_attack_' + i);
SPRITE_KEYS.push('bolt', 'bomb', 'shard');""",
    'SPRITE_KEYS families')

# — 4.15 UI: augments to sidebar, boss banner, party HUD rewrite —
rep("""    // aug chips — PT4: duplicates stack into one pill with ×N
    const ar = document.getElementById('aug-row');""",
    """    // aug chips — PT4: duplicates stack into one pill with ×N · PT5: pills live in the left sidebar
    const ar = document.getElementById('aug-col');""",
    'hud aug column')

rep("""  bossBanner(floor, zone) {
    const b = document.createElement('div');
    b.className = 'banner-boss' + (zone ? ' zone' : '');
    b.textContent = zone
      ? `— ZONE BOSS · ${((typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.cur().name : 'THE DEPTHS').toUpperCase()} —`
      : `— THE TYRANT OF FLOOR ${floor} —`;
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), zone ? 3300 : 2700);
  },""",
    """  bossBanner(floor, zone, major) {
    const b = document.createElement('div');
    b.className = 'banner-boss' + (zone ? ' zone' : (major ? ' major' : ''));
    const bn = bossNameOf(floor);
    b.textContent = zone
      ? `— ZONE BOSS · ${bn.toUpperCase()} —`
      : (major ? `— MAJOR BOSS · ${bn.toUpperCase()} —` : `— THE TYRANT OF FLOOR ${floor} —`);
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), zone ? 3300 : 2700);
  },""",
    'boss banner major')

rep("""  raid() {   // PT4: the 7-slot raid party frame — ▲▼ arrows re-position members
    const r = Run; if (!r) return;
    const rail = document.getElementById('ally-rail');
    let html = `<div class="raid-title">⚔ RAID PARTY · SLOT 1 = FRONT</div>`;
    for (let s = 0; s < 7; s++) html += this.raidCard(r, s);
    const unhired = ['king','archer','mage','engineer','cleric'].filter(k => r.allies[k].lvl <= 0);
    if (r.allies.necro.lvl <= 0) unhired.push('necro');
    if (unhired.length) html += `<div class="raid-unhired">${unhired.map(k =>
      `<span class="ruh" title="${RAID_ROLES[k].name} — not hired (buy at the Merchant / draft Necromancy 101)">${RAID_ROLES[k].icon}</span>`).join('')}</div>`;
    rail.innerHTML = html;
    rail.querySelectorAll('[data-mv]').forEach(el => el.onclick = ev => {
      ev.stopPropagation();
      if (el.classList.contains('off')) return;
      moveMember(el.dataset.mv, parseInt(el.dataset.dir, 10));
    });
  },
  raidCard(r, s) {
    const id = r.raid.order[s];
    const slotNum = s + 1;
    if (!id) return `<div class="raid-card empty">SLOT ${slotNum} — EMPTY</div>`;
    const m = (id === 'hero') ? r.hero : r.allies[id];
    const role = RAID_ROLES[id];
    const lvl = (id === 'hero') ? heroLevel(r) : m.lvl;
    const dead = m.dead || (id === 'hero' && m.hp <= 0);
    const hp = Math.max(0, m.hp || 0), mx = m.max || 1;
    const hpP = clamp(hp / mx, 0, 1);
    const mpP = clamp((m.mana || 0) / (m.manaMax || 1), 0, 1);
    const isHealer = id === 'cleric';
    const stat = isHealer ? (m.hpsWin || 0) / 5 : (m.dpsWin || 0) / 5;
    const statLb = isHealer ? 'HPS' : 'DPS';
    return `<div class="raid-card${dead ? ' fallen' : ''}${(m.hurtT || 0) > 0 ? ' hurt' : ''}" data-rc="${id}">
      <div class="raid-head">
        <div class="raid-arrows">
          <div class="ra-btn${s <= 0 ? ' off' : ''}" data-mv="${id}" data-dir="-1" title="Move toward the front (slot 1)">▲</div>
          <div class="ra-btn${s >= 6 ? ' off' : ''}" data-mv="${id}" data-dir="1" title="Move toward the back (slot 7)">▼</div>
        </div>
        <span style="font-size:12px;line-height:1">${role.icon}</span>
        <b style="font-size:9.5px;color:#e7dabe">${role.name}</b>
        <span class="font-mono2" style="color:#7dd3fc;font-size:8.5px">Lv${lvl}</span>
        <span style="margin-left:auto;font-size:7.5px;color:#8a7220;letter-spacing:.06em">S${slotNum}</span>
      </div>
      <div class="raid-bars">
        <div class="rb"><div class="rb-hp" style="transform:scaleX(${hpP})"></div></div>
        <div class="rb"><div class="rb-mp" style="transform:scaleX(${mpP})"></div></div>
      </div>
      <div class="raid-meta">
        <span style="color:#fca5a5">${Math.ceil(hp)}/${Math.round(mx)}</span>
        <span style="color:#7dd3fc">${Math.round(m.mana || 0)}/${Math.round(m.manaMax || 0)}</span>
        <span style="color:${isHealer ? '#4ade80' : '#fbbf24'}">${dead ? 'FALLEN' : stat.toFixed(1) + ' ' + statLb}</span>
      </div>
    </div>`;
  },
  raidTick() {  // cheap per-frame bar refresh (no innerHTML rebuild)
    const r = Run; if (!r) return;
    const rail = document.getElementById('ally-rail');
    if (!rail || !rail.querySelector('.raid-card[data-rc]')) { if (document.getElementById('hud').style.display !== 'none') this.raid(); return; }
    for (let s = 0; s < 7; s++) {
      const id = r.raid.order[s]; if (!id) continue;
      const card = rail.querySelector(`.raid-card[data-rc="${id}"]`);
      if (!card) continue;
      const m = (id === 'hero') ? r.hero : r.allies[id];
      if (!m) continue;
      const dead = m.dead || (id === 'hero' && m.hp <= 0);
      const hpP = clamp(Math.max(0, m.hp || 0) / (m.max || 1), 0, 1);
      const mpP = clamp((m.mana || 0) / (m.manaMax || 1), 0, 1);
      const hpEl = card.querySelector('.rb-hp'), mpEl = card.querySelector('.rb-mp');
      if (hpEl) hpEl.style.transform = `scaleX(${hpP})`;
      if (mpEl) mpEl.style.transform = `scaleX(${mpP})`;
      card.classList.toggle('fallen', !!dead);
      card.classList.toggle('hurt', (m.hurtT || 0) > 0);
      const meta = card.querySelectorAll('.raid-meta span');
      if (meta.length >= 3) {
        meta[0].textContent = `${Math.ceil(Math.max(0, m.hp || 0))}/${Math.round(m.max || 0)}`;
        meta[1].textContent = `${Math.round(m.mana || 0)}/${Math.round(m.manaMax || 0)}`;
        const isHealer = id === 'cleric';
        const stat = isHealer ? (m.hpsWin || 0) / 5 : (m.dpsWin || 0) / 5;
        meta[2].textContent = dead ? 'FALLEN' : stat.toFixed(1) + ' ' + (isHealer ? 'HPS' : 'DPS');
      }
    }
  },""",
    """  raid() {   // PT5: horizontal party HUD beside the event log — portraits, bars, DPS, abilities
    const r = Run; if (!r) return;
    const rail = document.getElementById('party-hud');
    if (!rail) return;
    let html = '';
    for (let s = 0; s < 7; s++) html += this.raidCard(r, s);
    rail.innerHTML = html;
    rail.querySelectorAll('[data-mv]').forEach(el => el.onclick = ev => {
      ev.stopPropagation();
      if (el.classList.contains('off')) return;
      moveMember(el.dataset.mv, parseInt(el.dataset.dir, 10));
    });
    rail.querySelectorAll('[data-ab]').forEach(el => el.onclick = ev => {
      ev.stopPropagation();
      triggerSpecial(el.dataset.ab);
    });
    rail.querySelectorAll('[data-pswap]').forEach(el => el.onclick = ev => {
      ev.stopPropagation();
      swapPet(parseInt(el.dataset.pswap, 10));
    });
    rail.querySelectorAll('[data-psumm]').forEach(el => el.onclick = ev => {
      ev.stopPropagation();
      if (el.classList.contains('off')) return;
      resummonPet();
    });
  },
  raidCard(r, s) {
    const id = r.raid.order[s];
    const slotNum = s + 1;
    if (!id) return `<div class="ph-card empty" title="Slot ${slotNum} — empty"></div>`;
    const m = (id === 'hero') ? r.hero : r.allies[id];
    const role = RAID_ROLES[id];
    const lvl = (id === 'hero') ? heroLevel(r) : m.lvl;
    const dead = m.dead || (id === 'hero' && m.hp <= 0);
    const hp = Math.max(0, m.hp || 0), mx = m.max || 1;
    const hpP = clamp(hp / mx, 0, 1);
    const mpP = clamp((m.mana || 0) / (m.manaMax || 1), 0, 1);
    const isHealer = id === 'cleric';
    const stat = isHealer ? (m.hpsWin || 0) / 5 : (m.dpsWin || 0) / 5;
    const statLb = isHealer ? 'HPS' : 'DPS';
    const petName = (id === 'necro') ? petDef().name : role.name;
    const portrait = this.portraitOf(id);
    const sp = SPECIALS[id];
    const spCd = m.spCd || 0;
    const manaLow = sp && (m.mana || 0) < sp.mana;
    let abBtn = '';
    if (id === 'hero') {   // the Hero's charged attack: hold & release, no button
      abBtn = `<div class="ph-ab hero" title="Hold click/touch to charge the attack, release to strike. Cooldown afterwards.">${r.hero.chargeCd > 0 ? '⚡ ' + Math.ceil(r.hero.chargeCd) + 's' : '⚡ READY'}</div>`;
    } else if (id === 'necro') {
      abBtn = m.dead
        ? `<div class="ph-ab${(m.summonCd || 0) > 0 ? ' off' : ''}" data-psumm="1" title="Re-summon the fallen companion (30s cooldown)">${(m.summonCd || 0) > 0 ? '🐾 ' + Math.ceil(m.summonCd) + 's' : '🐾 SUMMON'}</div>`
        : `<div class="ph-ab${spCd > 0 || manaLow ? ' off' : ''}" data-ab="necro" title="${sp.name}: ${sp.desc}">${spCd > 0 ? Math.ceil(spCd) + 's' : (manaLow ? ' mana' : sp.icon)}</div>
           <div class="ph-swap${(!r.raid.petSwapCd || r.raid.petSwapCd <= 0) && petsAvailable().length > 1 ? '' : ' off'}" data-pswap="1" title="Swap companion (living pets only — 12s cooldown)">⇄</div>`;
    } else if (sp) {
      abBtn = `<div class="ph-ab${spCd > 0 || manaLow || dead ? ' off' : ''}" data-ab="${id}" title="${sp.name}: ${sp.desc}">${spCd > 0 ? Math.ceil(spCd) + 's' : (manaLow ? ' mana' : sp.icon)}</div>`;
    }
    return `<div class="ph-card${dead ? ' fallen' : ''}${(m.hurtT || 0) > 0 ? ' hurt' : ''}" data-rc="${id}" title="${petName} — raid slot ${slotNum}">
      <div class="ph-top">
        <img class="ph-face" src="${portrait}" alt="">
        <div class="ph-arrows">
          <div class="pa-btn${s <= 0 ? ' off' : ''}" data-mv="${id}" data-dir="-1" title="Move toward the front (slot 1)">▲</div>
          <div class="pa-btn${s >= 6 ? ' off' : ''}" data-mv="${id}" data-dir="1" title="Move toward the back (slot 7)">▼</div>
        </div>
      </div>
      <div class="ph-name"><b>${petName}</b><span class="ph-lvl">L${lvl}</span><span class="ph-slot">S${slotNum}</span></div>
      <div class="ph-bars">
        <div class="rb"><div class="rb-hp" style="transform:scaleX(${hpP})"></div></div>
        <div class="rb"><div class="rb-mp" style="transform:scaleX(${mpP})"></div></div>
      </div>
      <div class="ph-meta">
        <span style="color:#fca5a5">${Math.ceil(hp)}</span>
        <span style="color:#7dd3fc">${Math.round(m.mana || 0)}</span>
        <span style="color:${isHealer ? '#4ade80' : '#fbbf24'}">${dead ? '✝' : stat.toFixed(0) + ' ' + statLb}</span>
      </div>
      ${abBtn}
    </div>`;
  },
  portraitOf(id) {
    const s = ASSETS.sprites;
    if (id === 'hero') return s.player_idle_1 || s.gold_icon;
    if (id === 'king') return s.king_idle_1 || s.gold_icon;
    if (id === 'archer') return s.archer_idle_1 || s.gold_icon;
    if (id === 'cleric') return s.bard_idle_1 || s.gold_icon;
    if (id === 'mage') return s.mage_idle_1 || s.gold_icon;
    if (id === 'engineer') return s.engi_idle_1 || s.gold_icon;
    if (id === 'necro') return s[(Run.raid.petType === 'golem') ? 'golem_idle_1' : (Run.raid.petType === 'wolf' ? 'wolf_idle_1' : 'pet_idle_1')] || s.pet_idle_1 || s.gold_icon;
    return s.gold_icon;
  },
  raidTick() {  // cheap per-frame bar refresh (no innerHTML rebuild)
    const r = Run; if (!r) return;
    const rail = document.getElementById('party-hud');
    if (!rail || !rail.querySelector('.ph-card[data-rc]')) { if (document.getElementById('hud').style.display !== 'none') this.raid(); return; }
    for (let s = 0; s < 7; s++) {
      const id = r.raid.order[s]; if (!id) continue;
      const card = rail.querySelector(`.ph-card[data-rc="${id}"]`);
      if (!card) continue;
      const m = (id === 'hero') ? r.hero : r.allies[id];
      if (!m) continue;
      const dead = m.dead || (id === 'hero' && m.hp <= 0);
      const hpP = clamp(Math.max(0, m.hp || 0) / (m.max || 1), 0, 1);
      const mpP = clamp((m.mana || 0) / (m.manaMax || 1), 0, 1);
      const hpEl = card.querySelector('.rb-hp'), mpEl = card.querySelector('.rb-mp');
      if (hpEl) hpEl.style.transform = `scaleX(${hpP})`;
      if (mpEl) mpEl.style.transform = `scaleX(${mpP})`;
      card.classList.toggle('fallen', !!dead);
      card.classList.toggle('hurt', (m.hurtT || 0) > 0);
      const meta = card.querySelectorAll('.ph-meta span');
      if (meta.length >= 3) {
        meta[0].textContent = `${Math.ceil(Math.max(0, m.hp || 0))}`;
        meta[1].textContent = `${Math.round(m.mana || 0)}`;
        const isHealer = id === 'cleric';
        const stat = isHealer ? (m.hpsWin || 0) / 5 : (m.dpsWin || 0) / 5;
        meta[2].textContent = dead ? '✝' : stat.toFixed(0) + ' ' + (isHealer ? 'HPS' : 'DPS');
      }
      /* PT5: live ability-button state */
      const ab = card.querySelector('.ph-ab');
      if (ab) {
        if (id === 'hero') {
          ab.textContent = r.hero.chargeCd > 0 ? '⚡ ' + Math.ceil(r.hero.chargeCd) + 's' : '⚡ READY';
          ab.classList.toggle('off', r.hero.chargeCd > 0 || r.hero.dead);
        } else if (id === 'necro') {
          const mm = r.allies.necro;
          if (mm.dead) {
            ab.textContent = (mm.summonCd || 0) > 0 ? '🐾 ' + Math.ceil(mm.summonCd) + 's' : '🐾 SUMMON';
            ab.classList.toggle('off', (mm.summonCd || 0) > 0);
          } else {
            const sp = SPECIALS.necro;
            const cd = mm.spCd || 0, low = (mm.mana || 0) < sp.mana;
            ab.textContent = cd > 0 ? Math.ceil(cd) + 's' : (low ? ' mana' : sp.icon);
            ab.classList.toggle('off', cd > 0 || low);
          }
          const sw = card.querySelector('.ph-swap');
          if (sw) sw.classList.toggle('off', mm.dead || (r.raid.petSwapCd || 0) > 0 || petsAvailable().length < 2);
        } else {
          const sp = SPECIALS[id]; if (!sp) continue;
          const cd = m.spCd || 0, low = (m.mana || 0) < sp.mana;
          ab.textContent = cd > 0 ? Math.ceil(cd) + 's' : (low ? ' mana' : sp.icon);
          ab.classList.toggle('off', cd > 0 || low || dead);
        }
      }
    }
  },
  runSettings() {   // PT5: in-run quick settings — full options live in the town Options tab
    const s = Meta.settings;
    const html = `
      <div class="p-5" style="width:360px;">
        <div class="font-display text-[15px] text-amber-200">⚙️ QUICK SETTINGS</div>
        <div class="mt-3 flex flex-col gap-2">
          ${[['master','Master'],['music','Music'],['sfx','Effects']].map(([k, label]) => `
            <div class="flex items-center gap-3">
              <div class="text-[11px] w-16 text-stone-400">${label}</div>
              <input type="range" min="0" max="1" step="0.05" value="${s[k]}" data-vol="${k}" class="flex-1">
              <span class="font-mono2 text-[10px] w-8 text-right" id="qvol-${k}">${Math.round(s[k] * 100)}%</span>
            </div>`).join('')}
        </div>
        <div class="text-[10px] text-stone-500 mt-3">Full options (tutorial, saves) live in the town Options tab.</div>
        <div class="text-center mt-3"><button class="btn btn-gold btn-sm" id="qset-ok">Back to the fight</button></div>
      </div>`;
    this.openModal(html, true);
    document.querySelectorAll('[data-vol]').forEach(inp => inp.oninput = () => {
      Meta.settings[inp.dataset.vol] = +inp.value;
      document.getElementById('qvol-' + inp.dataset.vol).textContent = Math.round(inp.value * 100) + '%';
      AudioSys.applyVolumes(); AudioSys.play('gold', 0.8);
    });
    document.getElementById('qset-ok').onclick = () => this.closeModal();
  },""",
    'party HUD + runSettings')

# — 4.16 merchant: resurrection notice; tavern: Three-Card Dragon; help text —
rep("""        <div class="text-[11px] text-stone-400 mt-1 mb-3">Between floors. Stock up — the depths only get meaner.</div>""",
    """        <div class="text-[11px] text-stone-400 mt-1 mb-3">Between floors. Stock up — the depths only get meaner.</div>
        ${r.hero.dead ? `<div class="text-[11px] text-fuchsia-300 mb-2">✨ The Hero has fallen — a living Cleric will raise them at the start of Floor ${r.floor + 1} (costs ALL of the Cleric's mana).</div>` : ''}""",
    'merchant resurrection notice')

rep("""          <button class="btn btn-gold" id="mkt-descend">⬇️ Descend to Floor ${r.floor + 1}</button>""",
    """          <button class="btn btn-gold" id="mkt-descend">${r.hero.dead ? '⬇️ Descend — the Cleric will raise the Hero' : `⬇️ Descend to Floor ${r.floor + 1}`}</button>""",
    'merchant descend label')

rep("""      r.floor++; r.phase = 1; r.phaseKills = 0; r.enemies = []; r.queue = [];
      Bg.enter(r.floor);   // biome band change → banner + re-lit depths
      reviveParty();        // PT4: short rest — fallen allies rejoin the raid line""",
    """      r.floor++; r.phase = 1; r.phaseKills = 0; r.enemies = []; r.queue = [];
      Bg.enter(r.floor);   // biome band change → banner + re-lit depths
      reviveParty();        // PT5: floor rest + Cleric resurrection (100% mana) — the fallen only rise if the Cleric lives""",
    'descend handler comment')

rep("""        <div class="p-4 rounded-xl" style="background:#1b1410;border:1px solid #ffffff14;">
          <div class="font-display text-[14px] text-amber-200">🎲 d20 DUEL — vs the Keeper</div>""",
    """        <div class="p-4 rounded-xl" style="background:#1b1410;border:1px solid #ffffff14;">
          <div class="font-display text-[14px] text-amber-200">🃏 THREE-CARD DRAGON — follow the wyrm</div>
          <div class="text-[11px] text-stone-400 mt-1">Three cards, one dragon, quick hands. Find it and the wager pays 2.2×.</div>
          <div class="flex items-center justify-between mt-3">
            <div class="text-[11px] text-stone-400">Bet:</div>
            <div class="flex gap-1">${[25, 100, 250].map(v => `<button class="btn btn-xs dragon-bet" data-bet="${v}">${v}</button>`).join('')}</div>
            <div class="font-mono2 text-[11px] text-amber-200" id="dragon-bet-label">25</div>
          </div>
          <div class="flex justify-center gap-3 mt-3" id="dragon-cards">
            ${[0, 1, 2].map(i => `<div class="dcard" data-dragon="${i}"><div class="dface">🂠</div></div>`).join('')}
          </div>
          <div class="text-center mt-2"><button class="btn btn-gold" id="dragon-deal">DEAL</button></div>
          <div class="text-[11px] mt-2 text-stone-400 text-center" id="dragon-msg">The dealer shuffles, eyes gleaming.</div>
        </div>
        <div class="p-4 rounded-xl" style="background:#1b1410;border:1px solid #ffffff14;">
          <div class="font-display text-[14px] text-amber-200">🎲 d20 DUEL — vs the Keeper</div>""",
    'three-card dragon HTML')

rep("""  mountTavern() {
    let slotBet = 25, duelBet = 25, duelMode = 'classic';""",
    """  mountTavern() {
    let slotBet = 25, duelBet = 25, duelMode = 'classic';
    /* PT5: Three-Card Dragon — DEAL shuffles, then pick the card hiding the dragon (2.2×) */
    let dragonBet = 25, dragonBusy = false, dragonDealt = false, dragonIdx = 0;
    const dragonReveal = (pickIdx) => {
      dragonBusy = false; dragonDealt = false;
      const msg = document.getElementById('dragon-msg');
      document.querySelectorAll('.dcard').forEach((el, i) => {
        el.querySelector('.dface').textContent = (i === dragonIdx) ? '🐉' : '🂠';
        el.classList.toggle('win', i === dragonIdx);
        el.classList.toggle('lose', i === pickIdx && i !== dragonIdx);
      });
      if (pickIdx === dragonIdx) {
        const payout = Math.round(dragonBet * 2.2);
        Meta.wallet += payout; Meta.tavernStats.won += payout; Meta.tavernStats.biggest = Math.max(Meta.tavernStats.biggest, payout);
        msg.innerHTML = `<b class="text-emerald-400">The dragon! +${fmt(payout)} gold.</b>`;
        AudioSys.play('gold', 1.15); this.toast(`🃏 Dragon found! +${fmt(payout)} gold.`, 'success');
        this.grantTownBuff('lucky');
      } else {
        msg.innerHTML = `<b class="text-red-400">Just bones…</b> the dragon slips away.`;
        AudioSys.play('swing', 0.6);
      }
      this.townHeader(); saveGame(false);
      setTimeout(() => { document.querySelectorAll('.dcard').forEach(el => { el.classList.remove('win', 'lose'); el.querySelector('.dface').textContent = '🂠'; }); }, 1600);
    };
    document.querySelectorAll('.dragon-bet').forEach(b => b.onclick = () => {
      dragonBet = +b.dataset.bet; document.getElementById('dragon-bet-label').textContent = dragonBet;
    });
    document.querySelectorAll('.dcard').forEach(c => c.onclick = () => {
      if (dragonBusy || !dragonDealt) return;
      dragonBusy = true;
      AudioSys.play('swing', 1.1);
      dragonReveal(parseInt(c.dataset.dragon, 10));
    });
    document.getElementById('dragon-deal').onclick = () => {
      if (dragonBusy || dragonDealt) return;
      if (Meta.wallet < dragonBet) { this.toast('The purse is too light for the dealer.', 'danger'); return; }
      dragonBusy = true; dragonDealt = true;
      Meta.wallet -= dragonBet; Meta.tavernStats.wagered += dragonBet;
      this.townHeader();
      const msg = document.getElementById('dragon-msg');
      msg.textContent = 'Watch the wyrm…';
      dragonIdx = RI(0, 2);
      let shuffles = 0;
      const faces = document.querySelectorAll('.dface');
      const iv = setInterval(() => {
        faces.forEach(f => { f.textContent = pick(['🂠', '🂡', '🂢']); });
        if (++shuffles > 7) {
          clearInterval(iv);
          faces.forEach(f => f.textContent = '🂠');
          msg.textContent = 'Which card hides the dragon?';
          dragonBusy = false;
        }
      }, 110);
    };""",
    'three-card dragon logic')

rep("""          <li>Hire allies: the <b>Archer</b> shoots, the <b>Bard</b> heals, the <b>Archmage</b> blasts, the <b>Engineer</b> bombs, and the <b>Knight</b> slams everything near him.</li>""",
    """          <li>Raid with a party of five plus a companion: the <b>Knight</b> (Shield Wall), <b>Sentinel</b> (Arrow Rain), <b>Cleric</b> (Mass Mend &amp; resurrection), <b>Seraph</b> (Arcane Nova), <b>Grenadier</b> (Cluster Bomb, bombs chests) — and swap pets (Dire Wolf / Stone Golem / Shadow Phantom) with the ⇄ on the pet card.</li>
          <li><b>Hold</b> your click or touch to <b>charge the Hero's strike</b>, release to unleash — up to +200% damage and a wider crit range. Taps stay quick attacks.</li>
          <li>Foes fight the raid line <b>slot by slot</b> — move members with ▲▼. If the Hero falls, the party fights on: a living <b>Cleric raises the fallen at the next floor</b> for 100% of their mana. No Cleric standing? The raid is lost.</li>""",
    'help modal raid line')

rep("          <li><b>Death ends the run</b> — but Renown and part of your gold persist in the Guild Tavern forever.</li>",
    "          <li><b>The raid fails only if the Hero dies with no living Cleric</b> — Renown and part of your gold persist in the Guild Tavern forever.</li>",
    'help modal death line')

# — 4.17 in-run settings button + version strings —
rep("""document.getElementById('btn-sound').onclick = () => {
  const s = Meta.settings;
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; document.getElementById('btn-sound').textContent = '🔇'; }
  else { s.master = s._lastMaster || 1; document.getElementById('btn-sound').textContent = '🔊'; }
  AudioSys.applyVolumes();
};""",
    """document.getElementById('btn-sound').onclick = () => {
  const s = Meta.settings;
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; document.getElementById('btn-sound').textContent = '🔇'; }
  else { s.master = s._lastMaster || 1; document.getElementById('btn-sound').textContent = '🔊'; }
  AudioSys.applyVolumes();
};
document.getElementById('btn-rsettings').onclick = () => UI.runSettings();""",
    'quick settings button')

# ═══ 5. apply + write ═════════════════════════════════════════════════
for (old, new, what) in edits:
    n = src.count(old)
    assert n == 1, f'APPLY {what}: {n} matches'
    src = src.replace(old, new)
    print(f'ok: {what}')

n_ver = src.count('v26.12.23-PT2')
assert n_ver == 2, f'expected 2 remaining PT2 strings, found {n_ver}'
src = src.replace('v26.12.23-PT2', VER)
print('ok: header + banner version strings')

assert src.count(VER) >= 3, 'version surfaces missing'
for marker in ['party-hud', 'hud-side', 'summonPet', 'triggerSpecial', 'chargedAttack',
               'BIOME_FOES', 'BIOME_BOSSES', 'resLock', 'dragon-deal', 'rel="manifest"']:
    assert marker in src, f'marker missing: {marker}'

open(HTML, 'w', encoding='utf-8').write(src)
print(f'index.html: {os.path.getsize(HTML)} bytes')

# ═══ 6. verification: sprite pixel hashes ═════════════════════════════
bad = []
for k, v in sprites.items():
    im = Image.open(io.BytesIO(base64.b64decode(v.split(',', 1)[1]))).convert('RGBA')
    got = hashlib.sha256(im.tobytes()).hexdigest()[:16]
    if k in PIXEL_HASHES and got != PIXEL_HASHES[k]:
        bad.append((k, PIXEL_HASHES[k], got))
if bad:
    for k, e, g in bad[:10]:
        print(f'PIXEL MISMATCH {k}: expected {e} got {g}')
    sys.exit(1)
print(f'sprites generated: {len(sprites)}; pixel hashes: {sum(1 for k in sprites if k in PIXEL_HASHES)}/{len(sprites)} verified')
print('PT4 build OK')
