#!/usr/bin/env python3
"""v26.12.23-PT3 builder — the 3D-rotation reskin patch.

Runs on top of the PT2 build (run pt2_patch.py first — this script asserts it):
  1. hero floor-anchor fix: the Basic hero frames carry 12px of transparent heel
     padding, so his feet landed 8px below the wall/floor junction (y=204 vs 197);
     drawHero now compensates and plants him on the same line as everyone else
  2. allies get REAL frame-sequenced animations (they used to be single 2D frames
     with a 1px fake bob). Every ally is reskinned from tools/Character/3D packs
     in their native east rotation:
       Oathbound Knight ....... Holy_Templar        (idle + walk-lunge attack)
       Silverstorm Sentinel ... Silverstorm_Frost_Defender (idle + Icespear_Lunge)
       Crimson Cleric ......... Crimson_Cleric      (idle + cast-rise attack)
       Oathbreaker Seraph ..... Crimson_Oathbreaker_Seraph (idle + cast attack)
       Gothic Grenadier ....... Gothic_Beastmaster  (idle + windup/throw attack)
       Pet .................... Shadow_Phantom east (idle + pulse attack)
     The ally animation clocks now actually tick (PT2 froze them mid-attack).
  3. enemies + boss reskinned with west-facing 3D rotations (no runtime mirror
     anymore), with real walk cycles while advancing and synthesized hurt/death
     sequences:
       bat -> Abyssal_Creature flyer · skeleton -> Shadow_Phantom
       mushroom -> Gothic_Warbeast · orc -> Mutated_Warbrute
       boss -> Minotaur-Chieftain (sliced from its 8-direction sprite sheets)
  4. new ice-shard projectile for the Sentinel, crimson arcane bolt for the Seraph
Idempotent: exits 0 without touching anything if the patch is already applied.
"""
import json, base64, io, os, sys, hashlib
from PIL import Image

LANCZOS = Image.LANCZOS
ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
D3 = os.path.join(ROOT, 'tools', 'Character', '3D')
HTML = os.path.join(ROOT, 'index.html')

# Pixel hashes from the first verified build (guard against art corruption):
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

# ── 1. sprites ──────────────────────────────────────────────────────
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

# — Oathbreaker Seraph: idle 6 + cast attack 6 (different wing poses + rise) —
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

# — Pet (Shadow Phantom, east): idle 6 + pulse attack 8 —
pet_frames = pack_frames('Shadow_Phantom', 'Idle', 'east')
for i, im in enumerate(sample(pet_frames, 6), 1):
    sprites[f'pet_idle_{i}'] = datauri(place(im, 34, 20, pad_x=6))
for i, im in enumerate(sample(pet_frames[5:], 8), 1):
    dy = -2 if 3 <= i <= 6 else 0
    sprites[f'pet_attack_{i}'] = datauri(place(im, 34, 20, pad_x=6, dy=dy))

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
    return [im.crop((c * cell_w, row * 256, (c + 1) * cell_w, (row + 1) * 256)) for c in range(cols)]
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
            # elongated crystal: tip at right, tail streaks at left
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

# ── 2. patch index.html ─────────────────────────────────────────
src = open(HTML, encoding='utf-8').read()
if "version: 'v26.12.23-PT3'" in src:
    print('PT3 already applied - nothing to do.')
    sys.exit(0)
assert "version: 'v26.12.23-PT2'" in src, 'PT2 build not detected — run pt2_patch.py first'

# swap the ASSETS sprite blob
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
    if k.startswith(('archer_', 'king_', 'bard_', 'mage_', 'engi_',
                     'bat_', 'skeleton_', 'mushroom_', 'orc_', 'boss_', 'bolt')):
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

# 1. hero floor anchor: 12px heel padding in the Basic hero frames -> lift 8px
rep("const x = WORLD.heroX - img.width / 2, y = WORLD.groundY - img.height;\n  ctx.save();",
    "const x = WORLD.heroX - img.width / 2, y = WORLD.groundY - img.height - 8;   /* PT3: 12px heel pad in the hero art */\n  ctx.save();",
    'hero feet anchor')

# 2. enemy base anim: real walk cycle while advancing
rep("const base = e.type + (dying ? '_death' : (e.hurtT > 0 ? '_hurt' : '_idle'));",
    "const base = e.type + (dying ? '_death' : (e.hurtT > 0 ? '_hurt' : ((e.state === 'walk' && ANIMS[e.type + '_walk']) ? '_walk' : '_idle')));",
    'enemy walk anim')

# 3. drop the runtime mirror — all foes now ship in their native west rotation
rep("""  /* foes advance right→left, but the skeleton/orc art faces right (the template flips
     those at spawn) — mirror horizontally so they march facing the hero. The boss art
     already faces left, so mirroring him would send him in backwards. The mirror pivots
     on the sprite's own centre (not e.x) so the lunge offset above keeps pointing at the hero */
  if (e.type !== 'boss') {
    const cx = x + w / 2;
    ctx.translate(cx, 0); ctx.scale(-1, 1); ctx.translate(-cx, 0);
  }
  ctx.drawImage(img, x, y, w, h);""",
    """  /* PT3: every foe is embedded in its native west-facing rotation (the 3D-style
     packs ship 8 directions), so no runtime mirroring is needed anymore */
  ctx.drawImage(img, x, y, w, h);""",
    'remove enemy mirror')

# 4. ally animation clocks tick (PT2 left them frozen mid-attack)
rep("""function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  // Archer — arrow every 1.4s""",
    """function updateAllies(dt) {
  const r = Run, a = r.allies, c = r.calc;
  const front = r.enemies.filter(e => !e.dead).sort((x, y) => x.x - y.x)[0];
  // every ally's animation clock ticks with the fight (PT3)
  for (const k of ['archer', 'king', 'cleric', 'mage', 'engineer', 'necro']) a[k].animT += dt;
  // Sentinel — ice shard every 1.4s""",
    'ally animT ticking')

# 5. pet swing triggers its attack anim now
rep("""      a.necro.cd = 1.8;
      const dmg = Math.max(1, Math.round(6 * c.allyDmg));""",
    """      a.necro.cd = 1.8; a.necro.animT = 0;
      const dmg = Math.max(1, Math.round(6 * c.allyDmg));""",
    'pet attack trigger')

# 6. (sentinel's ice-shard projectile + origin edits live in 11b, after the formation move)

# 7. seraph bolt goes crimson
rep("""      if (ar.spr === 'bolt') {   // arcane splash
        spark(tgt.x, tgt.y - 30, '#7dd3fc', 8);""",
    """      if (ar.spr === 'bolt') {   // sanguine splash
        spark(tgt.x, tgt.y - 30, '#fb7185', 8);""",
    'bolt splash color')
rep("if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba(125,211,252,0.35)');",
    "if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba(251,113,133,0.35)');",
    'bolt glow color')

# 8. boss renders 1:1 now (the minotaur art is embedded at final size)
rep("    summonT: 8, enraged: false, scale: 1.45,",
    "    summonT: 8, enraged: false, scale: 1.0,   /* PT3: boss art embedded at final size */",
    'boss scale')

# 9. roster names follow the new art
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

rep("""      { k:'archer',    icon:'🏹', name:'Archer',    lvl:r.allies.archer.lvl,    cd:r.allies.archer.cd,    max:1.4 },
      { k:'cleric',    icon:'🎵', name:'Bard',      lvl:r.allies.cleric.lvl,    cd:r.allies.cleric.cd,    max:5 },
      { k:'mage',      icon:'🪄', name:'Archmage',  lvl:r.allies.mage.lvl,      cd:r.allies.mage.cd,      max:2.2 },
      { k:'engineer',  icon:'💣', name:'Engineer',  lvl:r.allies.engineer.lvl,  cd:r.allies.engineer.cd,  max:3.5 },
      { k:'king',      icon:'🛡️', name:'Knight',    lvl:r.allies.king.lvl,      cd:r.allies.king.cd,      max:2.6 },
      { k:'necro',     icon:'💀', name:'Pet',       lvl:r.allies.necro.lvl,     cd:r.allies.necro.cd,     max:1.8 },""",
    """      { k:'archer',    icon:'❄️', name:'Sentinel',  lvl:r.allies.archer.lvl,    cd:r.allies.archer.cd,    max:1.4 },
      { k:'cleric',    icon:'✨', name:'Cleric',    lvl:r.allies.cleric.lvl,    cd:r.allies.cleric.cd,    max:5 },
      { k:'mage',      icon:'🪄', name:'Seraph',    lvl:r.allies.mage.lvl,      cd:r.allies.mage.cd,      max:2.2 },
      { k:'engineer',  icon:'💣', name:'Grenadier', lvl:r.allies.engineer.lvl,  cd:r.allies.engineer.cd,  max:3.5 },
      { k:'king',      icon:'🛡️', name:'Knight',    lvl:r.allies.king.lvl,      cd:r.allies.king.cd,      max:2.6 },
      { k:'necro',     icon:'👻', name:'Pet',       lvl:r.allies.necro.lvl,     cd:r.allies.necro.cd,     max:1.8 },""",
    'ally rail names')

rep("""  bat:      { name:'Dire Bat',        hp:(f,p)=> 9 + 3*f + 2*p, dmg:f=> 2 + f,      spd:90, atk:1.1, gold:1, tier:1 },
  skeleton: { name:'Rattling Skeleton',hp:(f,p)=>16 + 5*f + 3*p, dmg:f=> 4 + f,     spd:55, atk:1.9, gold:1, tier:1 },
  mushroom: { name:'Gravecap Brute',  hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 6 + f,     spd:34, atk:2.4, gold:2, tier:2 },
  orc:      { name:'Pit Orc',         hp:(f,p)=>38 + 11*f + 5*p,dmg:f=> 9 + 2*f,   spd:42, atk:2.1, gold:3, tier:2 },""",
    """  bat:      { name:'Abyssal Creep',   hp:(f,p)=> 9 + 3*f + 2*p, dmg:f=> 2 + f,      spd:90, atk:1.1, gold:1, tier:1 },
  skeleton: { name:'Shadow Phantom',  hp:(f,p)=>16 + 5*f + 3*p, dmg:f=> 4 + f,     spd:55, atk:1.9, gold:1, tier:1 },
  mushroom: { name:'Gothic Warbeast', hp:(f,p)=>26 + 8*f + 4*p, dmg:f=> 6 + f,     spd:34, atk:2.4, gold:2, tier:2 },
  orc:      { name:'Mutated Warbrute',hp:(f,p)=>38 + 11*f + 5*p,dmg:f=> 9 + 2*f,   spd:42, atk:2.1, gold:3, tier:2 },""",
    'FOES names')

# 10. flavor text follows the art
rep("logLine(`💣 The Dwarf Engineer's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');",
    "logLine(`💣 The Gothic Grenadier's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');",
    'grenadier log')
rep("logLine(`🦇 The Tyrant shrieks — bats pour from the dark!`, 'text-red-300');",
    "logLine(`👁️ The Tyrant shrieks — abyssal creeps pour from the dark!`, 'text-red-300');",
    'boss summon log')
rep("<li>Hire allies: the <b>Archer</b> shoots, the <b>Bard</b> heals, the <b>Archmage</b> blasts, the <b>Engineer</b> bombs, and the <b>Knight</b> slams everything near him.</li>",
    "<li>Hire allies: the <b>Sentinel</b> spears, the <b>Cleric</b> heals, the <b>Seraph</b> blasts, the <b>Grenadier</b> bombs, and the <b>Knight</b> slams everything near him.</li>",
    'help modal allies line')
rep("{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Bard healing +100%, +10 shield each floor.' },",
    "{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Cleric healing +100%, +10 shield each floor.' },",
    'heartsurg desc')

# 11. drawAllies: PT3 formation — backline drawn first so overlapping wings read as depth,
#     pet is a Shadow Phantom now (no more sepia recolor hack), everyone feet-on-floor
rep("""function drawAllies() {
  const r = Run; if (!r) return;
  const a = r.allies;
  // King in front
  if (a.king.lvl > 0) {
    const anim = a.king.animT < 0.5 ? 'king_attack' : 'king_idle';
    const img = frameOf(anim, a.king.animT < 0.5 ? a.king.animT : bgT) || SPR.king_idle_1;
    if (img) ctx.drawImage(img, 200 - img.width / 2, WORLD.groundY - img.height);
  }
  // Archer behind hero
  if (a.archer.lvl > 0) {
    const img = frameOf(a.archer.animT < 0.4 ? 'archer_attack' : 'archer_idle', a.archer.animT < 0.4 ? a.archer.animT : bgT) || SPR.archer_idle_1;
    if (img) { ctx.save(); ctx.drawImage(img, 72 - img.width / 2, WORLD.groundY - img.height); ctx.restore(); }
  }
  // Bard far behind (lute in hand)
  if (a.cleric.lvl > 0) {
    const img = frameOf(a.cleric.animT < 0.4 ? 'bard_attack' : 'bard_idle', a.cleric.animT < 0.4 ? a.cleric.animT : bgT) || SPR.bard_idle_1;
    if (img) ctx.drawImage(img, 12 - img.width / 2, WORLD.groundY - img.height);
  }
  // Archmage behind the hero
  if (a.mage.lvl > 0) {
    const img = frameOf(a.mage.animT < 0.35 ? 'mage_attack' : 'mage_idle', a.mage.animT < 0.35 ? a.mage.animT : bgT) || SPR.mage_idle_1;
    if (img) ctx.drawImage(img, 98 - img.width / 2, WORLD.groundY - img.height);
  }
  // Dwarf Engineer on the backline
  if (a.engineer.lvl > 0) {
    const img = frameOf(a.engineer.animT < 0.5 ? 'engi_attack' : 'engi_idle', a.engineer.animT < 0.5 ? a.engineer.animT : bgT) || SPR.engi_idle_1;
    if (img) ctx.drawImage(img, 40 - img.width / 2, WORLD.groundY - img.height);
  }
  // Necromancy pet skeleton
  if (a.necro.lvl > 0) {
    const img = frameOf('skeleton_idle', bgT) || SPR.skeleton_idle_1;
    if (img) {
      ctx.save(); ctx.filter = 'sepia(0.5) hue-rotate(60deg) brightness(0.9)';
      ctx.drawImage(img, 258 - img.width / 2, WORLD.groundY - img.height);
      ctx.filter = 'none'; ctx.restore();
    }
  }
}""",
    """function drawAllies() {
  const r = Run; if (!r) return;
  const a = r.allies;
  /* PT3 formation — backline painted first so wide wings/spear sweeps that touch a
     neighbour read as depth, never as a cut-out. Everyone's feet sit on the floor
     junction line (20px heel pad in every embedded canvas). */
  // Oathbreaker Seraph behind the hero
  if (a.mage.lvl > 0) {
    const img = frameOf(a.mage.animT < 0.35 ? 'mage_attack' : 'mage_idle', a.mage.animT < 0.35 ? a.mage.animT : bgT) || SPR.mage_idle_1;
    if (img) ctx.drawImage(img, 106 - img.width / 2, WORLD.groundY - img.height);
  }
  // Crimson Cleric far behind
  if (a.cleric.lvl > 0) {
    const img = frameOf(a.cleric.animT < 0.4 ? 'bard_attack' : 'bard_idle', a.cleric.animT < 0.4 ? a.cleric.animT : bgT) || SPR.bard_idle_1;
    if (img) ctx.drawImage(img, 16 - img.width / 2, WORLD.groundY - img.height);
  }
  // Gothic Grenadier on the backline
  if (a.engineer.lvl > 0) {
    const img = frameOf(a.engineer.animT < 0.5 ? 'engi_attack' : 'engi_idle', a.engineer.animT < 0.5 ? a.engineer.animT : bgT) || SPR.engi_idle_1;
    if (img) ctx.drawImage(img, 46 - img.width / 2, WORLD.groundY - img.height);
  }
  // Silverstorm Sentinel behind the hero
  if (a.archer.lvl > 0) {
    const img = frameOf(a.archer.animT < 0.4 ? 'archer_attack' : 'archer_idle', a.archer.animT < 0.4 ? a.archer.animT : bgT) || SPR.archer_idle_1;
    if (img) ctx.drawImage(img, 78 - img.width / 2, WORLD.groundY - img.height);
  }
  // Oathbound Knight holds the front line
  if (a.king.lvl > 0) {
    const anim = a.king.animT < 0.5 ? 'king_attack' : 'king_idle';
    const img = frameOf(anim, a.king.animT < 0.5 ? a.king.animT : bgT) || SPR.king_idle_1;
    if (img) ctx.drawImage(img, 200 - img.width / 2, WORLD.groundY - img.height);
  }
  // Necromancy pet — a shadow phantom
  if (a.necro.lvl > 0) {
    const img = frameOf(a.necro.animT < 0.5 ? 'pet_attack' : 'pet_idle', a.necro.animT < 0.5 ? a.necro.animT : bgT) || SPR.pet_idle_1;
    if (img) ctx.drawImage(img, 256 - img.width / 2, WORLD.groundY - img.height);
  }
}""",
    'drawAllies PT3 formation')

# 11b. projectile / effect origins follow the new formation
rep("r.arrows.push({ x: 72, y: WORLD.groundY - 44, tx: front, dmg, speed: 330 });",
    "r.arrows.push({ x: 78, y: WORLD.groundY - 44, tx: front, dmg, speed: 330, spr: 'shard' });",
    'sentinel shard')
rep("r.arrows.push({ x: 98, y: WORLD.groundY - 52, tx: front, dmg, speed: 400, spr: 'bolt' });",
    "r.arrows.push({ x: 106, y: WORLD.groundY - 52, tx: front, dmg, speed: 400, spr: 'bolt' });",
    'seraph bolt origin')
rep("r.bombs.push({ x: 40, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: 40, fromY: WORLD.groundY - 54, lastX: 560 });",
    "r.bombs.push({ x: 46, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: 46, fromY: WORLD.groundY - 54, lastX: 560 });",
    'grenadier bomb origin')
rep("healOrb(12, WORLD.groundY - 40);",
    "healOrb(16, WORLD.groundY - 40);",
    'cleric heal orb origin')

# 12. ANIMS: new frame counts/fps for the 3D sets
rep("""  skeleton_idle: ['skeleton_idle', 4, 6],
  skeleton_hurt: ['skeleton_hurt', 3, 12, 2],
  skeleton_death:['skeleton_death', 4, 7],
  orc_idle:      ['orc_idle', 4, 6],
  orc_hurt:      ['orc_hurt', 3, 12],
  orc_death:     ['orc_death', 4, 7],
  mushroom_idle: ['mushroom_idle', 4, 6],
  mushroom_hurt: ['mushroom_hurt', 3, 12],
  mushroom_death:['mushroom_death', 4, 7],
  bat_idle:      ['bat_idle', 8, 10],
  bat_hurt:      ['bat_hurt', 3, 12],
  bat_death:     ['bat_death', 4, 8],
  boss_idle:     ['boss_idle', 4, 6],
  boss_hurt:     ['boss_hurt', 3, 10],
  boss_death:    ['boss_death', 6, 6],
  archer_idle:   ['archer_idle', 8, 7],
  archer_attack: ['archer_attack', 10, 16],
  king_idle:     ['king_idle', 18, 10],
  king_attack:   ['king_attack', 30, 22],
  bard_idle:     ['bard_idle', 6, 7],
  bard_attack:   ['bard_attack', 6, 12],
  mage_idle:     ['mage_idle', 6, 7],
  mage_attack:   ['mage_attack', 6, 12],
  engi_idle:     ['engi_idle', 6, 7],
  engi_attack:   ['engi_attack', 8, 10],""",
    """  skeleton_idle: ['skeleton_idle', 4, 6],
  skeleton_hurt: ['skeleton_hurt', 3, 12, 1],
  skeleton_death:['skeleton_death', 4, 7],
  orc_idle:      ['orc_idle', 4, 6],
  orc_walk:      ['orc_walk', 6, 10],
  orc_hurt:      ['orc_hurt', 3, 12],
  orc_death:     ['orc_death', 4, 7],
  mushroom_idle: ['mushroom_idle', 4, 6],
  mushroom_walk: ['mushroom_walk', 6, 10],
  mushroom_hurt: ['mushroom_hurt', 3, 12],
  mushroom_death:['mushroom_death', 4, 7],
  bat_idle:      ['bat_idle', 8, 10],
  bat_hurt:      ['bat_hurt', 3, 12],
  bat_death:     ['bat_death', 4, 8],
  boss_idle:     ['boss_idle', 4, 6],
  boss_walk:     ['boss_walk', 6, 10],
  boss_hurt:     ['boss_hurt', 3, 10],
  boss_death:    ['boss_death', 6, 6],
  archer_idle:   ['archer_idle', 8, 7],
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
  pet_attack:    ['pet_attack', 8, 14],""",
    'ANIMS table')

# 13. SPRITE_KEYS pushes reflect the new families (list is documentation-only)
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
SPRITE_KEYS.push('bolt', 'bomb', 'shard');""",
    'SPRITE_KEYS pushes')

# 14. version strings
rep("version: 'v26.12.23-PT2',", "version: 'v26.12.23-PT3',", 'GAME.version')

for old, new, what in edits:
    n = src.count(old)
    assert n == 1, f'APPLY {what}: {n} matches'
    src = src.replace(old, new)
    print(f'ok: {what}')

n_ver = src.count('v26.12.23-PT2')
assert n_ver == 2, f'expected 2 remaining PT2 strings, found {n_ver}'
src = src.replace('v26.12.23-PT2', 'v26.12.23-PT3')
print('ok: header + banner version strings')

open(HTML, 'w', encoding='utf-8').write(src)
print(f'index.html: {os.path.getsize(HTML)} bytes')

# ── 3. verification ─────────────────────────────────────────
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
print('PT3 build OK')
