#!/usr/bin/env python3
"""v26.12.23-PT2 builder — runs inside the repo (GitHub Actions or locally).

Rebuilds index.html with the new raid-member roster:
  1. generates all replacement sprites from tools/Character/2D art
     (Basic hero animations + 5 raid members + bolt/bomb projectiles)
  2. synthesizes the 'mage' and 'engi' SFX
  3. swaps the ASSETS blob and applies the gameplay JS edits (each asserted)
  4. verifies every generated sprite against committed pixel hashes
Idempotent: exits 0 without touching anything if the patch is already applied.
"""
import json, base64, io, os, sys, math, random, struct, wave, hashlib
from PIL import Image

NEAREST = getattr(getattr(Image, 'Resampling', Image), 'NEAREST')
ROOT = os.path.dirname(os.path.abspath(__file__)) or '.'
BASE = os.path.join(ROOT, 'tools', 'Character', '2D')
BH = os.path.join(BASE, 'Basic hero', 'Idle', 'animations')
HTML = os.path.join(ROOT, 'index.html')

def datauri(im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

def load(p):
    return Image.open(p).convert('RGBA')

def sample_frames(folder, count):
    p = os.path.join(BH, folder, 'east')
    files = sorted(f for f in os.listdir(p) if f.endswith('.png'))
    n = len(files)
    idxs = [round(i * (n - 1) / (count - 1)) for i in range(count)] if count > 1 else [0]
    return [load(os.path.join(p, files[i])) for i in idxs]

# ── 1. sprites ──────────────────────────────────────────────────────
sprites = {}

HERO_SCALE = 48 / 117.0
HERO_W = round(168 * HERO_SCALE)
HERO_FEET = round(143 * HERO_SCALE)
HERO_H = HERO_FEET + 20

def hero_frame(src):
    return src.resize((HERO_W, HERO_H), NEAREST)

for i, im in enumerate(sample_frames('Inhale_deeply_by_slowly_expanding_the_chest_and_li', 15), 1):
    sprites[f'player_idle_{i}'] = datauri(hero_frame(im))
for i, im in enumerate(sample_frames('Raise_the_greatsword_high_above_the_head_into_a_wi', 13), 10):
    sprites[f'player_attack_{i}'] = datauri(hero_frame(im))
for i, im in enumerate(sample_frames('Walking', 8), 1):
    sprites[f'player_move_{i}'] = datauri(hero_frame(im))

def ally_frames(char_dir, targets, anims):
    src = load(os.path.join(BASE, char_dir, 'rotations', 'east.png'))
    b = src.getbbox()
    cw, ch = b[2] - b[0], b[3] - b[1]
    content = src.crop(b)
    s = targets / ch
    w, h = round(cw * s), round(ch * s)
    scaled = content.resize((w, h), NEAREST)
    canvas_w, canvas_h = w + 4, h + 20
    for prefix, count, pattern in anims:
        for i in range(count):
            dx, dy = pattern(i, count)
            cv = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))
            cv.paste(scaled, (2 + dx, dy), scaled)
            sprites[f'{prefix}_{i+1}'] = datauri(cv)

def bob8(i, n):    return (0, 1 if 3 <= i <= 5 else 0)
def bow10(i, n):   return (-(1 if i in (3, 4) else 0), 0)
def bob18(i, n):   return (0, 1 if 6 <= i <= 11 else 0)
def lunge30(i, n):
    dx = min(i, 12) if i <= 12 else max(0, 12 - (i - 12))
    return (round(dx * 5 / 12), 0)
def bob6(i, n):    return (0, 1 if 2 <= i <= 4 else 0)
def strum6(i, n):  return (0, 1 if i in (1, 3) else 0)
def cast6(i, n):   return (0, -1 if i in (1, 2, 3) else 0)
def throw8(i, n):  return (-1 if i in (1, 2, 3) else 0, 0)

ally_frames('Elven_Archer', 44, [('archer_idle', 8, bob8), ('archer_attack', 10, bow10)])
ally_frames('Human_Knight_01', 46, [('king_idle', 18, bob18), ('king_attack', 30, lunge30)])
ally_frames('Human_Bard_01', 44, [('bard_idle', 6, bob6), ('bard_attack', 6, strum6)])
ally_frames('Human_Archmage', 44, [('mage_idle', 6, bob6), ('mage_attack', 6, cast6)])
ally_frames('Dwarf_Engineer_01', 38, [('engi_idle', 6, bob6), ('engi_attack', 8, throw8)])

def make_bolt():
    im = Image.new('RGBA', (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y in range(12):
        for x in range(12):
            d = ((x-6)**2 + (y-6)**2) ** 0.5
            if d <= 2.0:   px[x, y] = (255, 255, 255, 255)
            elif d <= 3.6: px[x, y] = (125, 211, 252, 235)
            elif d <= 4.9: px[x, y] = (56, 189, 248, 150)
    return im
def make_bomb():
    im = Image.new('RGBA', (11, 11), (0, 0, 0, 0))
    px = im.load()
    for y in range(11):
        for x in range(11):
            d = ((x-5)**2 + (y-6)**2) ** 0.5
            if d <= 3.2:
                shade = 60 if x < 5 else 40
                hi = (110, 110, 118) if (x in (6, 7) and y in (4, 5)) else (shade, shade, shade + 6)
                px[x, y] = (*hi, 255)
    px[6, 2] = (120, 72, 32, 255); px[7, 1] = (120, 72, 32, 255)
    px[8, 0] = (251, 191, 36, 255)
    return im

sprites['bolt'] = datauri(make_bolt())
sprites['bomb'] = datauri(make_bomb())

# ── 2. audio ────────────────────────────────────────────────────────
SR = 22050
def wav_uri(samples):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b''.join(struct.pack('<h', max(-32767, min(32767, int(s * 32767)))) for s in samples))
    return 'data:audio/wav;base64,' + base64.b64encode(buf.getvalue()).decode()

random.seed(7)
n = int(0.30 * SR); mage = []
for i in range(n):
    t = i / SR; p = t / 0.30
    f = 1400 * (0.23 / (0.23 + p * 1.9)) + 260
    env = math.exp(-p * 7.5) * (1 - math.exp(-i / 40))
    vib = 1 + 0.04 * math.sin(2 * math.pi * 38 * t)
    s = 0.62 * math.sin(2 * math.pi * f * vib * t) * env
    s += 0.22 * math.sin(2 * math.pi * f * 2.02 * t) * env * math.exp(-p * 4)
    s += 0.06 * (random.random() * 2 - 1) * math.exp(-p * 3)
    mage.append(s)
n = int(0.50 * SR); engi = []; lp = 0.0
for i in range(n):
    t = i / SR; p = t / 0.50
    raw = random.random() * 2 - 1
    cutoff = 0.5 * math.exp(-p * 6) + 0.03
    lp += (raw - lp) * min(1, cutoff)
    env = math.exp(-p * 4.2) * (1 - math.exp(-i / 60))
    s = 0.9 * lp * env
    s += 0.55 * math.sin(2 * math.pi * (74 - 30 * p) * t) * math.exp(-p * 3.4)
    if t < 0.06:
        s += 0.18 * (random.random() * 2 - 1) * (t / 0.06)
    engi.append(s)
for arr in (mage, engi):
    peak = max(abs(x) for x in arr)
    for i in range(len(arr)):
        arr[i] = arr[i] / peak * 0.9
audio = {'mage': wav_uri(mage), 'engi': wav_uri(engi)}

# ── 3. patch index.html ─────────────────────────────────────────────
src = open(HTML, encoding='utf-8').read()
if "version: 'v26.12.23-PT2'" in src:
    print('PT2 already applied - nothing to do.')
    sys.exit(0)

i = src.find('window.ASSETS = ')
assert i > 0, 'ASSETS marker not found'
j = src.find('</script>', i)
start = i + len('window.ASSETS = ')
blob = src[start:j]
assert blob.rstrip().endswith(';'), 'unexpected ASSETS blob ending'
A = json.loads(blob.strip().rstrip(';'))
removed = 0
for k in list(A['sprites'].keys()):
    if k.startswith(('player_idle_', 'player_attack_', 'player_move_',
                     'archer_idle_', 'archer_attack_', 'king_idle_', 'king_attack_')):
        del A['sprites'][k]; removed += 1
assert removed == 102, f'expected to remove 102 old sprite keys, removed {removed}'
for k, v in sprites.items():
    A['sprites'][k] = v
A['audio'].update(audio)
new_json = json.dumps(A, separators=(',', ':'))
src = src[:start] + new_json + ';\n' + src[j:]
print(f'sprites: -{removed} +{len(sprites)}; audio: +2')

edits = []
def rep(old, new, what):
    n = src.count(old)
    assert n == 1, f'{what}: found {n} occurrences (expected 1)'
    edits.append((old, new, what))

rep("for (let i = 1; i <= 30; i++) SPRITE_KEYS.push('king_attack_' + i);",
    "for (let i = 1; i <= 30; i++) SPRITE_KEYS.push('king_attack_' + i);\n"
    "for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_idle_' + i);\n"
    "for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('bard_attack_' + i);\n"
    "for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_idle_' + i);\n"
    "for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('mage_attack_' + i);\n"
    "for (let i = 1; i <= 6;  i++) SPRITE_KEYS.push('engi_idle_' + i);\n"
    "for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('engi_attack_' + i);\n"
    "SPRITE_KEYS.push('bolt', 'bomb');",
    'SPRITE_KEYS new sets')

rep("  king_attack:   ['king_attack', 30, 22],",
    "  king_attack:   ['king_attack', 30, 22],\n"
    "  bard_idle:     ['bard_idle', 6, 7],\n"
    "  bard_attack:   ['bard_attack', 6, 12],\n"
    "  mage_idle:     ['mage_idle', 6, 7],\n"
    "  mage_attack:   ['mage_attack', 6, 12],\n"
    "  engi_idle:     ['engi_idle', 6, 7],\n"
    "  engi_attack:   ['engi_attack', 8, 10],",
    'ANIMS new entries')

rep("""  archer:  { name:'Elven Archer',        icon:'🏹', base:60,  unlock:30,  per:'+3 arrow damage',  ally:'archer' },
  cleric:  { name:'Tidecaller Cleric',   icon:'✨', base:130, unlock:25,  per:'+2 healing',       ally:'cleric' },
  king:    { name:'The First Tyrant',    icon:'👑', base:240, unlock:70,  per:'+8 slam damage',   ally:'king' },""",
    """  archer:    { name:'Elven Archer',    icon:'🏹', base:60,  unlock:30, per:'+3 arrow damage', ally:'archer' },
  cleric:    { name:'Wandering Bard',   icon:'🎵', base:130, unlock:25, per:'+2 healing',      ally:'cleric' },
  mage:      { name:'Court Archmage',   icon:'🪄', base:170, unlock:45, per:'+5 bolt damage',  ally:'mage' },
  engineer:  { name:'Dwarf Engineer',   icon:'💣', base:200, unlock:55, per:'+6 bomb damage',  ally:'engineer' },
  king:      { name:'Oathbound Knight', icon:'🛡️', base:240, unlock:70, per:'+8 slam damage',  ally:'king' },""",
    'SHOP roster')

rep("allies: { archer:{lvl:0,cd:0}, king:{lvl:0,cd:0}, cleric:{lvl:0,cd:0}, necro:{lvl:0,cd:0} },",
    "allies: { archer:{lvl:0,cd:0}, king:{lvl:0,cd:0}, cleric:{lvl:0,cd:0}, mage:{lvl:0,cd:0}, engineer:{lvl:0,cd:0}, necro:{lvl:0,cd:0} },",
    'newRun allies')
rep("enemies: [], queue: [], coins: [], arrows: [], parts: [], floats: [],",
    "enemies: [], queue: [], coins: [], arrows: [], bombs: [], parts: [], floats: [],",
    'newRun bombs array')

rep("for (const a of ['archer','king','cleric']) r.allies[a].lvl = (s.allies && s.allies[a]) || 0;",
    "for (const a of ['archer','king','cleric','mage','engineer']) r.allies[a].lvl = (s.allies && s.allies[a]) || 0;",
    'applySnapshot allies list')
rep("allies:{ archer:r.allies.archer.lvl, king:r.allies.king.lvl, cleric:r.allies.cleric.lvl },",
    "allies:{ archer:r.allies.archer.lvl, king:r.allies.king.lvl, cleric:r.allies.cleric.lvl, mage:r.allies.mage.lvl, engineer:r.allies.engineer.lvl },",
    'serializeRun allies')

rep("  // King — slam when a foe is in range", "  // Knight — slam when a foe is in range", 'king comment')
rep("logLine(`👑 The First Tyrant slams — ${near.length} foe${near.length > 1 ? 's' : ''} stagger!`, 'text-stone-300');",
    "logLine(`🛡️ The Oathbound Knight slams — ${near.length} foe${near.length > 1 ? 's' : ''} stagger!`, 'text-stone-300');",
    'knight slam log')
rep("  // Cleric — heal every 5s", "  // Bard — heal every 5s", 'cleric comment')

rep("""  // Necromancy pet — swings at front
  if (a.necro.lvl > 0 && front && front.x < 470) {""",
    """  // Archmage — arcane bolt every 2.2s (splashes nearby foes)
  if (a.mage.lvl > 0 && front) {
    a.mage.cd -= dt * c.allySpeed;
    if (a.mage.cd <= 0) {
      a.mage.cd = 2.2; a.mage.animT = 0;
      const dmg = Math.max(2, Math.round((10 + 5 * (a.mage.lvl - 1)) * c.allyDmg));
      r.arrows.push({ x: 98, y: WORLD.groundY - 52, tx: front, dmg, speed: 400, spr: 'bolt' });
      AudioSys.play('mage', R(0.95, 1.08));
    }
  }
  // Dwarf Engineer — lobbed bomb every 3.5s (area blast)
  if (a.engineer.lvl > 0 && front) {
    a.engineer.cd -= dt * c.allySpeed;
    if (a.engineer.cd <= 0) {
      a.engineer.cd = 3.5; a.engineer.animT = 0;
      const dmg = Math.max(3, Math.round((12 + 6 * (a.engineer.lvl - 1)) * c.allyDmg));
      r.bombs.push({ x: 40, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: 40, fromY: WORLD.groundY - 54, lastX: 560 });
      AudioSys.play('engi', 0.92);
    }
  }
  // Necromancy pet — swings at front
  if (a.necro.lvl > 0 && front && front.x < 470) {""",
    'mage + engineer combat blocks')

rep("""    if (dist < step + 8) {
      ar.done = true; dealDamage(tgt, ar.dmg, false, null);
      addFloat(tgt.x, tgt.y - 70, String(ar.dmg), '#93c5fd', false, 0.6, 9);
    } else { ar.x += dx / dist * step; ar.y += dy / dist * step; ar.ang = Math.atan2(dy, dx); }""",
    """    if (dist < step + 8) {
      ar.done = true; dealDamage(tgt, ar.dmg, false, null);
      addFloat(tgt.x, tgt.y - 70, String(ar.dmg), '#93c5fd', false, 0.6, 9);
      if (ar.spr === 'bolt') {   // arcane splash
        spark(tgt.x, tgt.y - 30, '#7dd3fc', 8);
        for (const e of r.enemies) {
          if (e === tgt || e.dead) continue;
          if (Math.abs(e.x - tgt.x) < 52) dealDamage(e, Math.max(1, Math.round(ar.dmg * 0.5)), false, null);
        }
      }
    } else { ar.x += dx / dist * step; ar.y += dy / dist * step; ar.ang = Math.atan2(dy, dx); }""",
    'bolt splash')

rep("  r.arrows = r.arrows.filter(a2 => !a2.done);\n}",
    """  r.arrows = r.arrows.filter(a2 => !a2.done);
  // bombs arc toward the front rank, then detonate
  for (const bm of r.bombs) {
    if (bm.done) continue;
    const tgt = bm.tx;
    bm.t += dt;
    const p = clamp(bm.t / bm.dur, 0, 1);
    const tx = (tgt && !tgt.dead) ? tgt.x : bm.lastX;
    if (tgt && !tgt.dead) bm.lastX = tgt.x;
    bm.x = bm.fromX + (tx - bm.fromX) * p;
    bm.y = (bm.fromY - 14) + ((WORLD.groundY - 8) - (bm.fromY - 14)) * p - Math.sin(p * Math.PI) * 66;
    if (p >= 1 || (tgt && tgt.dead && p > 0.55)) {
      bm.done = true;
      const ix = bm.x, iy = WORLD.groundY - 10;
      r.shake = Math.max(r.shake, 5);
      shockwave(ix, iy);
      spark(ix, iy - 20, '#fbbf24', 10);
      AudioSys.play('engi', R(0.85, 0.95));
      const hit = r.enemies.filter(e => !e.dead && Math.abs(e.x - ix) < 64);
      for (const e of hit) dealDamage(e, bm.dmg, false, null);
      logLine(`💣 The Dwarf Engineer's bomb blasts ${hit.length} foe${hit.length === 1 ? '' : 's'}!`, 'text-stone-300');
    }
  }
  r.bombs = r.bombs.filter(b2 => !b2.done);
}""",
    'bombs update loop')

rep("""    /* — arrows (sprite tip points right: rotate to the travel angle) — */
    for (const ar of r.arrows) {
      if (ar.done || !SPR.arrow) continue;
      ctx.save(); ctx.translate(ar.x, ar.y); ctx.rotate(ar.ang || 0);
      ctx.drawImage(SPR.arrow, -12, -3.5); ctx.restore();
    }""",
    """    /* — arrows & bolts (sprite tip points right: rotate to the travel angle) — */
    for (const ar of r.arrows) {
      const spr = SPR[ar.spr || 'arrow'] || SPR.arrow;
      if (ar.done || !spr) continue;
      if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba(125,211,252,0.35)');
      ctx.save(); ctx.translate(ar.x, ar.y); ctx.rotate(ar.ang || 0);
      if (ar.spr === 'bolt') ctx.drawImage(spr, -6, -6);
      else ctx.drawImage(spr, -12, -3.5);
      ctx.restore();
    }
    /* — engineer bombs tumble along their arc — */
    for (const bm of r.bombs) {
      if (bm.done || !SPR.bomb) continue;
      ctx.save(); ctx.translate(bm.x, bm.y); ctx.rotate(bm.t * 9);
      ctx.drawImage(SPR.bomb, -5, -5); ctx.restore();
    }""",
    'projectile render')

rep("""  // Cleric far behind (archer sprite, blue-shifted)
  if (a.cleric.lvl > 0) {
    const img = frameOf(a.cleric.animT < 0.4 ? 'archer_attack' : 'archer_idle', a.cleric.animT < 0.4 ? a.cleric.animT : bgT) || SPR.archer_idle_1;
    if (img) {
      ctx.save(); ctx.filter = 'hue-rotate(175deg) saturate(1.4)';
      ctx.drawImage(img, 12 - img.width / 2, WORLD.groundY - img.height);
      ctx.filter = 'none'; ctx.restore();
    }
  }""",
    """  // Bard far behind (lute in hand)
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
  }""",
    'drawAllies bard/mage/engineer')

rep("""    const defs = [
      { k:'archer', icon:'🏹', name:'Archer', lvl:r.allies.archer.lvl, cd:r.allies.archer.cd, max:1.4 },
      { k:'cleric', icon:'✨', name:'Cleric', lvl:r.allies.cleric.lvl, cd:r.allies.cleric.cd, max:5 },
      { k:'king',   icon:'👑', name:'Tyrant', lvl:r.allies.king.lvl, cd:r.allies.king.cd, max:2.6 },
      { k:'necro',  icon:'💀', name:'Pet',    lvl:r.allies.necro.lvl, cd:r.allies.necro.cd, max:1.8 },
    ];""",
    """    const defs = [
      { k:'archer',    icon:'🏹', name:'Archer',    lvl:r.allies.archer.lvl,    cd:r.allies.archer.cd,    max:1.4 },
      { k:'cleric',    icon:'🎵', name:'Bard',      lvl:r.allies.cleric.lvl,    cd:r.allies.cleric.cd,    max:5 },
      { k:'mage',      icon:'🪄', name:'Archmage',  lvl:r.allies.mage.lvl,      cd:r.allies.mage.cd,      max:2.2 },
      { k:'engineer',  icon:'💣', name:'Engineer',  lvl:r.allies.engineer.lvl,  cd:r.allies.engineer.cd,  max:3.5 },
      { k:'king',      icon:'🛡️', name:'Knight',    lvl:r.allies.king.lvl,      cd:r.allies.king.cd,      max:2.6 },
      { k:'necro',     icon:'💀', name:'Pet',       lvl:r.allies.necro.lvl,     cd:r.allies.necro.cd,     max:1.8 },
    ];""",
    'ally rail defs')

rep("<li>Hire allies: the <b>Archer</b> shoots, the <b>Cleric</b> heals, the <b>First Tyrant</b> slams everything near him.</li>",
    "<li>Hire allies: the <b>Archer</b> shoots, the <b>Bard</b> heals, the <b>Archmage</b> blasts, the <b>Engineer</b> bombs, and the <b>Knight</b> slams everything near him.</li>",
    'help modal allies line')
rep("{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Cleric healing +100%, +10 shield each floor.' },",
    "{ id:'heartsurg',tier:'gold', name:'Heart Surge',         desc:'Bard healing +100%, +10 shield each floor.' },",
    'heartsurg desc')
rep("version: 'v26.12.23-PT1',", "version: 'v26.12.23-PT2',", 'GAME.version')

for old, new, what in edits:
    n = src.count(old)
    assert n == 1, f'APPLY {what}: {n} matches'
    src = src.replace(old, new)
    print(f'ok: {what}')

# header comment + source banner (GAME.version already patched above)
n_ver = src.count('v26.12.23-PT1')
assert n_ver == 2, f'expected 2 remaining PT1 strings, found {n_ver}'
src = src.replace('v26.12.23-PT1', 'v26.12.23-PT2')
print('ok: header + banner version strings')

open(HTML, 'w', encoding='utf-8').write(src)
print(f'index.html: {os.path.getsize(HTML)} bytes')

# ── 4. sprite pixel verification (guards against art corruption) ────
PIXEL_HASHES = {"player_idle_1":"c307d2f76cddd25b","player_idle_2":"4038c2d6900fa2ea","player_idle_3":"28e8003de3388c18","player_idle_4":"5c1539de9583c36c","player_idle_5":"e8804519d572a414","player_idle_6":"ea14d90972707fed","player_idle_7":"4419ec0148741da1","player_idle_8":"9a8b68e95f72a637","player_idle_9":"533e2ea33f28a2ac","player_idle_10":"aeb0cffb26f6f2a0","player_idle_11":"656163bb82ed34c0","player_idle_12":"931f864294541e9a","player_idle_13":"70359f0f2227dc35","player_idle_14":"3660cbc85aefde1a","player_idle_15":"8dd603a230ceab64","player_attack_10":"c307d2f76cddd25b","player_attack_11":"5c18d9f4c78c621f","player_attack_12":"9c7563f8cfd0fcd0","player_attack_13":"5415eae60b79bbc6","player_attack_14":"3374db7ffd7d71bf","player_attack_15":"436e7aa04f90cd0b","player_attack_16":"436e7aa04f90cd0b","player_attack_17":"436e7aa04f90cd0b","player_attack_18":"f0bec3b5e82f9346","player_attack_19":"9cd76d73e5920656","player_attack_20":"7d4bfe64b42505e4","player_attack_21":"e38d1aeddb64bd4f","player_attack_22":"b0e837a1528be47f","player_move_1":"c307d2f76cddd25b","player_move_2":"928b6c2fd9b33dfd","player_move_3":"1f63d4273ff21635","player_move_4":"6ff9fc8c2b5c7d78","player_move_5":"f2ebf6464fb4b76e","player_move_6":"be24f6779644e952","player_move_7":"4d7b263e61c02d9d","player_move_8":"b317f73bbb26bfb2","archer_idle_1":"d282658720fb5a50","archer_idle_2":"d282658720fb5a50","archer_idle_3":"d282658720fb5a50","archer_idle_4":"be93138d6bcb60a0","archer_idle_5":"be93138d6bcb60a0","archer_idle_6":"be93138d6bcb60a0","archer_idle_7":"d282658720fb5a50","archer_idle_8":"d282658720fb5a50","archer_attack_1":"d282658720fb5a50","archer_attack_2":"d282658720fb5a50","archer_attack_3":"d282658720fb5a50","archer_attack_4":"d66453669801309e","archer_attack_5":"d66453669801309e","archer_attack_6":"d282658720fb5a50","archer_attack_7":"d282658720fb5a50","archer_attack_8":"d282658720fb5a50","archer_attack_9":"d282658720fb5a50","archer_attack_10":"d282658720fb5a50","king_idle_1":"90d6a0881162013d","king_idle_2":"90d6a0881162013d","king_idle_3":"90d6a0881162013d","king_idle_4":"90d6a0881162013d","king_idle_5":"90d6a0881162013d","king_idle_6":"90d6a0881162013d","king_idle_7":"0ef2bfa5a53ab9a4","king_idle_8":"0ef2bfa5a53ab9a4","king_idle_9":"0ef2bfa5a53ab9a4","king_idle_10":"0ef2bfa5a53ab9a4","king_idle_11":"0ef2bfa5a53ab9a4","king_idle_12":"0ef2bfa5a53ab9a4","king_idle_13":"90d6a0881162013d","king_idle_14":"90d6a0881162013d","king_idle_15":"90d6a0881162013d","king_idle_16":"90d6a0881162013d","king_idle_17":"90d6a0881162013d","king_idle_18":"90d6a0881162013d","king_attack_1":"90d6a0881162013d","king_attack_2":"90d6a0881162013d","king_attack_3":"e70cd7254c7ec750","king_attack_4":"e70cd7254c7ec750","king_attack_5":"2817a877a1df9526","king_attack_6":"2817a877a1df9526","king_attack_7":"2817a877a1df9526","king_attack_8":"550e1be94bf5714b","king_attack_9":"550e1be94bf5714b","king_attack_10":"578368ab5e20b287","king_attack_11":"578368ab5e20b287","king_attack_12":"92dc2682857c2a7b","king_attack_13":"92dc2682857c2a7b","king_attack_14":"92dc2682857c2a7b","king_attack_15":"578368ab5e20b287","king_attack_16":"578368ab5e20b287","king_attack_17":"550e1be94bf5714b","king_attack_18":"550e1be94bf5714b","king_attack_19":"2817a877a1df9526","king_attack_20":"2817a877a1df9526","king_attack_21":"2817a877a1df9526","king_attack_22":"e70cd7254c7ec750","king_attack_23":"e70cd7254c7ec750","king_attack_24":"90d6a0881162013d","king_attack_25":"90d6a0881162013d","king_attack_26":"90d6a0881162013d","king_attack_27":"90d6a0881162013d","king_attack_28":"90d6a0881162013d","king_attack_29":"90d6a0881162013d","king_attack_30":"90d6a0881162013d","bard_idle_1":"b2a593aeea7c76d4","bard_idle_2":"b2a593aeea7c76d4","bard_idle_3":"1cff7b05c7f67b69","bard_idle_4":"1cff7b05c7f67b69","bard_idle_5":"1cff7b05c7f67b69","bard_idle_6":"b2a593aeea7c76d4","bard_attack_1":"b2a593aeea7c76d4","bard_attack_2":"1cff7b05c7f67b69","bard_attack_3":"b2a593aeea7c76d4","bard_attack_4":"1cff7b05c7f67b69","bard_attack_5":"b2a593aeea7c76d4","bard_attack_6":"b2a593aeea7c76d4","mage_idle_1":"32f7c704b97b8acd","mage_idle_2":"32f7c704b97b8acd","mage_idle_3":"8aa993e126105e98","mage_idle_4":"8aa993e126105e98","mage_idle_5":"8aa993e126105e98","mage_idle_6":"32f7c704b97b8acd","mage_attack_1":"32f7c704b97b8acd","mage_attack_2":"96970a57e3740393","mage_attack_3":"96970a57e3740393","mage_attack_4":"96970a57e3740393","mage_attack_5":"32f7c704b97b8acd","mage_attack_6":"32f7c704b97b8acd","engi_idle_1":"73cd0ea8d45923d7","engi_idle_2":"73cd0ea8d45923d7","engi_idle_3":"808f4e0264867162","engi_idle_4":"808f4e0264867162","engi_idle_5":"808f4e0264867162","engi_idle_6":"73cd0ea8d45923d7","engi_attack_1":"73cd0ea8d45923d7","engi_attack_2":"daf4e7b58effbfff","engi_attack_3":"daf4e7b58effbfff","engi_attack_4":"daf4e7b58effbfff","engi_attack_5":"73cd0ea8d45923d7","engi_attack_6":"73cd0ea8d45923d7","engi_attack_7":"73cd0ea8d45923d7","engi_attack_8":"73cd0ea8d45923d7","bolt":"46b795c13bd47370","bomb":"70e750d609c0b19e"}
bad = []
for k, expected in PIXEL_HASHES.items():
    v = A['sprites'][k]
    im = Image.open(io.BytesIO(base64.b64decode(v.split(',', 1)[1]))).convert('RGBA')
    got = hashlib.sha256(im.tobytes()).hexdigest()[:16]
    if got != expected:
        bad.append((k, expected, got))
if bad:
    for k, e, g in bad[:10]:
        print(f'PIXEL MISMATCH {k}: expected {e} got {g}')
    sys.exit(1)
print(f'pixel verification: {len(PIXEL_HASHES)}/{len(PIXEL_HASHES)} sprites exact')
print('PT2 build OK')
