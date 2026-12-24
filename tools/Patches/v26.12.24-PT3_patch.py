#!/usr/bin/env python3
"""v26.12.24-PT3 builder — applies the PT3 update-planning items to the committed
PT2 index.html with one-match asserted edits.

Chain: committed PT2 index.html → this script → PT3 index.html.

Implements the 8:47 PM 12/23/2026 planning section:
  bug: '20' text sits left-of-center on the golden D20 (recenter the die on its
       true centroid, draw the 20 at the face centroid)
  bug: hero charged-attack cooldown should START at 90s (join the 90s economy:
       level trim, Battle Cadence / Quickened Sigils boons, Battle Fervor 2x tick)
  bug: party-frame portraits too large — heads clipped (bust-crop render + top fit)
  bug: left torch in level art clips the Sunless Gate window (remove it)
  bug: DM-quest + duel dice textures don't match the golden d20 (vector die)
  feat: bigger raid party frame filling the Raid HUD zone under the floor line
  feat: always-visible left Menu Bar (Delve/Retreat, Forge, Tavern, Market, Guild,
        Records, Mute, Options) in the background screen — town opens as a
        non-modal peek so the raid stays visible and PAUSED
  feat: Eldritch Boons pill inside the raid info frame under the gold amount —
        expands on hover, replacing the floating aug dock
  feat: Copy-to-clipboard / Import / Export save file in settings
  meta: ZONES constants documenting the measured zone boundaries per the plan
        (floor line y=192, walking ground y=202-216, ceiling bottoms, roof)
  fix:  Android landscape zone fitting (menu bar + hud strip + info frame stay
        in their zones at any viewport)
"""
import re, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else '/home/z/my-project/work/index_pt2_backup.html'   # committed PT2 build (repo HEAD)
OUT  = sys.argv[2] if len(sys.argv) > 2 else '/home/z/my-project/work/index_pt3.html'

src = open(BASE, encoding='utf-8').read()
applied = []

def edit(desc, old, new, count=1):
    """Replace exactly `count` occurrences of `old` with `new`; assert the count."""
    global src
    n = src.count(old)
    if n != count:
        print(f'FAIL [{desc}]: expected {count} match(es), found {n}')
        sys.exit(1)
    src = src.replace(old, new)
    applied.append(desc)
    print(f'ok  [{len(applied):3d}] {desc}')

# ─────────────────────────────────────────────────────────────────────────────
# 0) version bump
# ─────────────────────────────────────────────────────────────────────────────
edit('header comment version',
     '<!-- v26.12.24-PT2 · Built on the Idle Clicker Template by Vegetato',
     '<!-- v26.12.24-PT3 · Built on the Idle Clicker Template by Vegetato')
edit('header comment body',
     'This build merges the PT3 3D-rotation reskin with the raid-party overhaul:',
     'This build ships the PT3 zone-layout update: measured zone boundaries (Raid HUD / Raid\n     Arena / Raid info frame / left Menu Bar), the always-visible menu bar, the boons pill\n     in the info frame, golden vector dice everywhere, the 90s charged-attack economy,\n     bust portraits, save copy/import/export — and the Android landscape fixes.')
edit('GAME.version',
     "version: 'v26.12.24-PT2',",
     "version: 'v26.12.24-PT3',")
edit('title block version',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT2',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3')

# ─────────────────────────────────────────────────────────────────────────────
# 1) BUG — golden D20: recenter geometry, draw the '20' at the face centroid
#    (was: everything referenced from an off-center anchor; the label at x=0
#     sat LEFT of the die's true center)
# ─────────────────────────────────────────────────────────────────────────────
edit('drawGD20 — reference frame centered on the die',
     '''  const sc = v => v * 0.36 * s;   // the 100-unit reference die → ~36px on the 640×360 stage
  const P = [[50, 0], [93.3, 25], [93.3, 75], [50, 100], [6.7, 75], [6.7, 25]];''',
     '''  const sc = v => v * 0.36 * s;   // the 100-unit reference die → ~36px on the 640×360 stage
  /* PT3 bug fix: the die used to hang down-right of its anchor, so the '20' sat
     left of center. The whole reference frame is now offset so the anchor IS the
     die's centroid — the wobble pivot, halo and label all spin about the center. */
  const CX = 50, CY = 50;                       // reference-unit centroid
  const scx = v => (v - CX) * 0.36 * s;         // centered mapping
  const scy = v => (v - CY) * 0.36 * s;
  const P = [[50, 0], [93.3, 25], [93.3, 75], [50, 100], [6.7, 75], [6.7, 25]];''')

# rewrite every sc() call site inside drawGD20 to the centered mapping
old_draw = '''  const halo = ctx.createRadialGradient(0, 0, 2, 0, 0, 42);
  halo.addColorStop(0, 'rgba(251,191,36,0.55)');
  halo.addColorStop(0.55, 'rgba(245,158,11,0.22)');
  halo.addColorStop(1, 'rgba(245,158,11,0)');
  ctx.fillStyle = halo; ctx.fillRect(-42, -42, 84, 84);
  const grad = (a, b, c0, c1) => {
    const gr = ctx.createLinearGradient(sc(P[a][0]), sc(P[a][1]), sc(P[b][0]), sc(P[b][1]));
    gr.addColorStop(0, c0); gr.addColorStop(1, c1); return gr;
  };
  poly([P[0], P[5], P[4]], grad(0, 4, '#fcd34d', '#b45309'));   // left face
  poly([P[0], P[1], P[2]], grad(0, 2, '#fde68a', '#c9760a'));   // right face
  poly([P[5], P[4], P[3]], grad(5, 3, '#d97706', '#78350f'));   // left lower
  poly([P[1], P[2], P[3]], grad(1, 3, '#d97706', '#78350f'));   // right lower
  poly([P[4], P[2], P[3]], grad(4, 3, '#b45309', '#5c2a0a'));   // bottom
  const front = ctx.createRadialGradient(sc(50), sc(28), 2, sc(50), sc(62), sc(62));
  front.addColorStop(0, '#fef3c7'); front.addColorStop(0.45, '#fbbf24'); front.addColorStop(1, '#d97706');
  poly([P[0], P[2], P[4]], front);                              // front face
  ctx.strokeStyle = 'rgba(124,45,18,0.6)'; ctx.lineWidth = 0.8;
  ctx.beginPath();
  ctx.moveTo(sc(50), sc(0)); ctx.lineTo(sc(6.7), sc(75));
  ctx.moveTo(sc(50), sc(0)); ctx.lineTo(sc(93.3), sc(75));
  ctx.moveTo(sc(6.7), sc(75)); ctx.lineTo(sc(93.3), sc(75));
  ctx.moveTo(sc(50), sc(100)); ctx.lineTo(sc(6.7), sc(25));
  ctx.moveTo(sc(50), sc(100)); ctx.lineTo(sc(93.3), sc(25));
  ctx.stroke();
  ctx.strokeStyle = '#92400e'; ctx.lineWidth = 1.4;
  ctx.beginPath();
  P.forEach((p, i) => i ? ctx.lineTo(sc(p[0]), sc(p[1])) : ctx.moveTo(sc(p[0]), sc(p[1])));
  ctx.closePath(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,247,224,0.55)'; ctx.lineWidth = 0.7;
  ctx.beginPath(); ctx.moveTo(sc(50), sc(0)); ctx.lineTo(sc(93.3), sc(25)); ctx.lineTo(sc(93.3), sc(75)); ctx.stroke();
  poly([[50, 10], [83, 68], [17, 68]], 'rgba(60,20,0,0.28)');    // engraved shade
  ctx.font = "900 12px 'Cinzel', serif"; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = 3; ctx.strokeStyle = '#5c2a0a';
  ctx.strokeText('20', 0, sc(58));
  ctx.fillStyle = '#fff'; ctx.fillText('20', 0, sc(58));
  ctx.restore();'''
new_draw = '''  const halo = ctx.createRadialGradient(0, 0, 2, 0, 0, 42);
  halo.addColorStop(0, 'rgba(251,191,36,0.55)');
  halo.addColorStop(0.55, 'rgba(245,158,11,0.22)');
  halo.addColorStop(1, 'rgba(245,158,11,0)');
  ctx.fillStyle = halo; ctx.fillRect(-42, -42, 84, 84);
  const grad = (a, b, c0, c1) => {
    const gr = ctx.createLinearGradient(scx(P[a][0]), scy(P[a][1]), scx(P[b][0]), scy(P[b][1]));
    gr.addColorStop(0, c0); gr.addColorStop(1, c1); return gr;
  };
  poly([P[0], P[5], P[4]], grad(0, 4, '#fcd34d', '#b45309'));   // left face
  poly([P[0], P[1], P[2]], grad(0, 2, '#fde68a', '#c9760a'));   // right face
  poly([P[5], P[4], P[3]], grad(5, 3, '#d97706', '#78350f'));   // left lower
  poly([P[1], P[2], P[3]], grad(1, 3, '#d97706', '#78350f'));   // right lower
  poly([P[4], P[2], P[3]], grad(4, 3, '#b45309', '#5c2a0a'));   // bottom
  const front = ctx.createRadialGradient(scx(50), scy(28), 2, scx(50), scy(62), sc(62));
  front.addColorStop(0, '#fef3c7'); front.addColorStop(0.45, '#fbbf24'); front.addColorStop(1, '#d97706');
  poly([P[0], P[2], P[4]], front);                              // front face
  ctx.strokeStyle = 'rgba(124,45,18,0.6)'; ctx.lineWidth = 0.8;
  ctx.beginPath();
  ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(6.7), scy(75));
  ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(93.3), scy(75));
  ctx.moveTo(scx(6.7), scy(75)); ctx.lineTo(scx(93.3), scy(75));
  ctx.moveTo(scx(50), scy(100)); ctx.lineTo(scx(6.7), scy(25));
  ctx.moveTo(scx(50), scy(100)); ctx.lineTo(scx(93.3), scy(25));
  ctx.stroke();
  ctx.strokeStyle = '#92400e'; ctx.lineWidth = 1.4;
  ctx.beginPath();
  P.forEach((p, i) => i ? ctx.lineTo(scx(p[0]), scy(p[1])) : ctx.moveTo(scx(p[0]), scy(p[1])));
  ctx.closePath(); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,247,224,0.55)'; ctx.lineWidth = 0.7;
  ctx.beginPath(); ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(93.3), scy(25)); ctx.lineTo(scx(93.3), scy(75)); ctx.stroke();
  poly([[50, 10], [83, 68], [17, 68]], 'rgba(60,20,0,0.28)');    // engraved shade
  /* the 20 rides the front face's centroid: the front triangle's center of
     gravity sits at ((50+93.3+6.7)/3, (0+75+75)/3) = (50, 50) reference units */
  ctx.font = "900 12px 'Cinzel', serif"; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = 3; ctx.strokeStyle = '#5c2a0a';
  ctx.strokeText('20', 0, 0);
  ctx.fillStyle = '#fff'; ctx.fillText('20', 0, 0);
  ctx.restore();'''
edit('drawGD20 — centered faces, edges, halo, and the 20 on the centroid', old_draw, new_draw)

# the poly() helper maps through sc() for both axes; update it to the centered mapping
edit('drawGD20 — poly helper centered',
     '''  const poly = (pts, fill) => {
    ctx.beginPath();
    pts.forEach((p, i) => i ? ctx.lineTo(sc(p[0]), sc(p[1])) : ctx.moveTo(sc(p[0]), sc(p[1])));
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
  };''',
     '''  const poly = (pts, fill) => {
    ctx.beginPath();
    pts.forEach((p, i) => i ? ctx.lineTo(scx(p[0]), scy(p[1])) : ctx.moveTo(scx(p[0]), scy(p[1])));
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
  };''')

# ─────────────────────────────────────────────────────────────────────────────
# 2) BUG — hero charged attack joins the 90s cooldown economy
# ─────────────────────────────────────────────────────────────────────────────
edit('pressStart gated by the full charge cooldown (now 90s economy)',
     '''  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }''',
     '''  /* PT3: the charged attack starts on a 90s base cooldown (like every class
     ability), trimmed by the wielder's level, Battle Cadence / Quickened
     Sigils and ticking 2× under Battle Fervor. Taps still swing normally. */
  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }''')

edit('pressEnd — strike sets the 90s-based charge cooldown',
     '''  r.hero.chargeCd = 3.5; r.hero.anim = 'attack'; r.hero.animT = 8 / 26;   /* PT2: swipe down from the held raised pose */''',
     '''  r.hero.chargeCd = heroChargeCd(); r.hero.anim = 'attack'; r.hero.animT = 8 / 26;   /* PT3: 90s economy + PT2 swipe from the raised pose */''')

edit('charge cooldown ticks under Battle Fervor',
     '''  r.hero.chargeCd = Math.max(0, r.hero.chargeCd - dt);''',
     '''  r.hero.chargeCd = Math.max(0, r.hero.chargeCd - dt * heroChargeCdSpeed());   /* PT3: 90s economy — Battle Fervor ticks it 2× */''')

edit('heroChargeCd helper beside abilityCd',
     '''function petDef() { return PETS[(Run && Run.raid && Run.raid.petType)] || PETS.wolf; }''',
     '''/* PT3: the Hero's charged attack joins the 90s cooldown economy — base 90s,
   −2.5%/level (cap −25%), Battle Cadence −15%/stack, Quickened Sigils −25%/stack,
   never below 12s; Battle Fervor makes it tick 2× faster. */
function heroChargeCd() {
  const lvl = (Run && Run.hero && heroLevel(Run)) || 1;
  const lvlCut = Math.min(0.25, 0.025 * Math.max(0, lvl - 1));
  const cd = 90 * (1 - lvlCut) * Math.pow(0.85, augCount('tempo')) * Math.pow(0.75, augCount('quickened'));
  return Math.max(12, Math.round(cd));
}
function heroChargeCdSpeed() {
  const r = Run; if (!r) return 1;
  return r.buffs.reduce((m, b) => m * (b.cdSpeed || 1), 1);
}
function petDef() { return PETS[(Run && Run.raid && Run.raid.petType)] || PETS.wolf; }''')

# live seconds readout on the hero card + tooltip
edit('hero card ability button — 90s economy tooltip + live seconds',
     '''      abBtn = `<div class="ph-ab hero" title="Hold click/touch — the Hero raises his blade; release to swipe. Up to +200% damage, then a 3.5s cooldown.">${r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY'}</div>`;''',
     '''      abBtn = `<div class="ph-ab hero" title="Hold click/touch — the Hero raises his blade; release to swipe. Up to +200% damage — then a ${heroChargeCd()}s cooldown (base 90s; level & boons trim it, Battle Fervor ticks it 2×).">${r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY'}</div>`;''')

edit('hero card tick — live cooldown seconds update',
     '''          ab.innerHTML = r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY';''',
     '''          ab.innerHTML = r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY';
          ab.title = `Hold click/touch — the Hero raises his blade; release to swipe. Up to +200% damage — then a ${heroChargeCd()}s cooldown (base 90s; level & boons trim it, Battle Fervor ticks it 2×).`;''')

# ─────────────────────────────────────────────────────────────────────────────
# 3) BUG — party-frame portraits: heads clipped (bust crops + top fit)
# ─────────────────────────────────────────────────────────────────────────────
edit('ph-face CSS — top-anchored cover so heads never clip',
     '''  .ph-face{width:22px;height:22px;image-rendering:pixelated;border-radius:4px;border:1px solid #8a722066;
    background:#0f0b06;object-fit:cover;}''',
     '''  .ph-face{width:22px;height:22px;image-rendering:pixelated;border-radius:4px;border:1px solid #8a722066;
    background:#0f0b06;object-fit:cover;object-position:50% 12%;}   /* PT3: head-anchored — heads never clip */''')

edit('portraitOf — head-and-shoulders crops instead of full-body sprites',
     '''  portraitOf(id) {
    const s = ASSETS.sprites;
    if (id === 'hero') return s.player_idle_1 || s.gold_icon;
    if (id === 'king') return s.king_idle_1 || s.gold_icon;
    if (id === 'archer') return s.archer_idle_1 || s.gold_icon;
    if (id === 'cleric') return s.bard_idle_1 || s.gold_icon;
    if (id === 'mage') return s.mage_idle_1 || s.gold_icon;
    if (id === 'engineer') return s.engi_idle_1 || s.gold_icon;
    if (id === 'necro') return s[(Run.raid.petType === 'golem') ? 'golem_idle_1' : (Run.raid.petType === 'wolf' ? 'wolf_idle_1' : 'pet_idle_1')] || s.pet_idle_1 || s.gold_icon;
    return s.gold_icon;
  },''',
     '''  /* PT3 bug fix: ally icons were full-body sprites squeezed into a square box,
     which clipped the heads off. Each portrait now renders a head-and-shoulders
     BUST (top ~52% of the sprite, centered on the head) — the face fills the box
     and nothing is cut off. Cached per sprite so it renders once. */
  _bustCache: {},
  bustOf(key) {
    const s = ASSETS.sprites, img = s[key];
    if (!img) return s.gold_icon;
    if (this._bustCache[key]) return this._bustCache[key];
    const im = new Image(); im.src = img;
    const cv2 = document.createElement('canvas');
    const draw = () => {
      const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
      if (!iw || !ih) return;
      cv2.width = 48; cv2.height = 48;
      const c2 = cv2.getContext('2d'); c2.imageSmoothingEnabled = false;
      const bustH = Math.max(1, Math.round(ih * 0.52));          // head + shoulders
      const cx = iw / 2;
      const boxW = Math.min(iw, Math.round(bustH * (48 / 48)));   // square bust window
      const sx = Math.max(0, Math.round(cx - boxW / 2));
      c2.drawImage(im, sx, 0, boxW, bustH, 0, 0, 48, 48);
      const url = cv2.toDataURL();
      this._bustCache[key] = url;
      // refresh any <img> already showing the old crop
      document.querySelectorAll(`.ph-face[data-bust="${key}"]`).forEach(el => { el.src = url; });
    };
    if (im.complete) draw(); else im.onload = draw;
    return img;   // full sprite until the bust is ready (head-anchored by CSS meanwhile)
  },
  portraitOf(id) {
    const s = ASSETS.sprites;
    const key = (id === 'hero') ? 'player_idle_1'
      : (id === 'king') ? 'king_idle_1'
      : (id === 'archer') ? 'archer_idle_1'
      : (id === 'cleric') ? 'bard_idle_1'
      : (id === 'mage') ? 'mage_idle_1'
      : (id === 'engineer') ? 'engi_idle_1'
      : (id === 'necro') ? ((Run.raid.petType === 'golem') ? 'golem_idle_1' : (Run.raid.petType === 'wolf' ? 'wolf_idle_1' : 'pet_idle_1'))
      : null;
    if (!key) return s.gold_icon;
    return this.bustOf(key);
  },''')

# the raid card <img> needs the data-bust hook for async bust refresh
edit('raid card — ph-face carries the bust key',
     '''        <img class="ph-face" src="${portrait}" alt="">''',
     '''        <img class="ph-face" data-bust="${(id === 'hero') ? 'player_idle_1' : (id === 'king') ? 'king_idle_1' : (id === 'archer') ? 'archer_idle_1' : (id === 'cleric') ? 'bard_idle_1' : (id === 'mage') ? 'mage_idle_1' : (id === 'engineer') ? 'engi_idle_1' : (id === 'necro') ? ((Run.raid.petType === 'golem') ? 'golem_idle_1' : (Run.raid.petType === 'wolf' ? 'wolf_idle_1' : 'pet_idle_1')) : ''}" src="${portrait}" alt="">''')

# the merchant pet portraits (44px boxes) get the same head-anchored fit
edit('pet merchant portrait CSS — head-anchored',
     '''  .pet-u-face{width:44px;height:44px;image-rendering:pixelated;border-radius:6px;border:1px solid #8a722055;background:#0f0b06;object-fit:cover;}''',
     '''  .pet-u-face{width:44px;height:44px;image-rendering:pixelated;border-radius:6px;border:1px solid #8a722055;background:#0f0b06;object-fit:cover;object-position:50% 12%;}''')

# ─────────────────────────────────────────────────────────────────────────────
# 4) BUG — remove the left torch (clips the Sunless Gate window)
# ─────────────────────────────────────────────────────────────────────────────
edit('remove the left wall torch',
     '''const TORCHES = [{ x: 80, y: 100 }, { x: 490, y: 100 }];''',
     '''const TORCHES = [{ x: 490, y: 100 }];   /* PT3: left torch removed — it clipped the Gate's window */''')

# ─────────────────────────────────────────────────────────────────────────────
# 5) BUG — modal dice (DM quest + duel) wear the golden d20 texture
# ─────────────────────────────────────────────────────────────────────────────
edit('d20big CSS — the golden icosahedron texture (matches the arena die)',
     '''  .d20big{width:74px;height:74px;font-family:'Cinzel',serif;font-size:24px;font-weight:900;color:#fff;
    background:
      radial-gradient(circle at 50% 36%, rgba(60,20,0,0) 0 6%, rgba(60,20,0,0.32) 7% 46%, rgba(60,20,0,0) 47%),
      linear-gradient(145deg,#fde68a 0%,#fbbf24 36%,#d97706 74%,#92400e 100%);
    border:2px solid #92400e;border-radius:0;
    clip-path:polygon(50% 0%, 90% 25%, 90% 75%, 50% 100%, 10% 75%, 10% 25%);
    display:flex;align-items:center;justify-content:center;
    text-shadow:0 2px 3px #5c2a0a, 0 0 10px #fde68a88;}''',
     '''  /* PT3: the modal dice wear the same golden icosahedron as the arena d20 —
     six shaded faces around a bright front face (hexagon silhouette, engraved
     edges + shade, the number centered on the front-face centroid). */
  .d20big{width:74px;height:74px;font-family:'Cinzel',serif;font-size:22px;font-weight:900;color:#fff;
    background:
      linear-gradient(160deg, rgba(60,20,0,0) 39%, rgba(60,20,0,0.34) 40% 62%, rgba(60,20,0,0) 63%),
      linear-gradient(20deg, rgba(60,20,0,0) 39%, rgba(60,20,0,0.30) 40% 60%, rgba(60,20,0,0) 61%),
      radial-gradient(circle at 50% 46%, #fef3c7 0%, #fbbf24 38%, #d97706 72%, #b45309 100%);
    border:2px solid #92400e;border-radius:0;
    clip-path:polygon(50% 0%, 90% 25%, 90% 75%, 50% 100%, 10% 75%, 10% 25%);
    display:flex;align-items:center;justify-content:center;
    filter:drop-shadow(0 0 10px rgba(253,230,138,0.4));
    text-shadow:0 2px 3px #5c2a0a, 0 0 10px #fde68a88;}''')

# the 20 sits on the front-face centroid (≈60% height for the hexagon silhouette)
edit('d20big number sits on the face centroid',
     '''  .d20big.rolling{animation:diceroll .09s linear infinite;color:#fff7e0;}''',
     '''  .d20big>span{display:block;transform:translateY(14%);}   /* the number rides the front-face centroid */
  .d20big.rolling{animation:diceroll .09s linear infinite;color:#fff7e0;}''')

edit('DM die markup carries the number in a span',
     '''            <div class="d20big" id="dm-die">?</div>''',
     '''            <div class="d20big" id="dm-die"><span>?</span></div>''')

edit('duel dice markup carry numbers in spans',
     '''            <div class="text-center"><div class="d20big" id="duel-me">?</div><div class="text-[10px] text-stone-500 mt-1">YOU</div></div>
            <div class="text-center"><div class="d20big" id="duel-keeper">?</div><div class="text-[10px] text-stone-500 mt-1">KEEPER</div></div>''',
     '''            <div class="text-center"><div class="d20big" id="duel-me"><span>?</span></div><div class="text-[10px] text-stone-500 mt-1">YOU</div></div>
            <div class="text-center"><div class="d20big" id="duel-keeper"><span>?</span></div><div class="text-[10px] text-stone-500 mt-1">KEEPER</div></div>''')

# dice number writes go to the span now
edit('DM roll — write to the span',
     '''      const iv = setInterval(() => { die.textContent = RI(1, 20); if (++ticks > 9) {''',
     '''      const iv = setInterval(() => { die.firstChild.textContent = RI(1, 20); if (++ticks > 9) {''')
edit('DM resolve — write to the span',
     '''        const out = dmResolve(enc, b.dataset.choice);
        die.textContent = out.roll;''',
     '''        const out = dmResolve(enc, b.dataset.choice);
        die.firstChild.textContent = out.roll;''')

edit('duel roll — write to the spans',
     '''      const iv = setInterval(() => { me.textContent = RI(1, 20); keep.textContent = RI(1, 20); }, 80);''',
     '''      const iv = setInterval(() => { me.firstChild.textContent = RI(1, 20); keep.firstChild.textContent = RI(1, 20); }, 80);''')
edit('duel resolve classic — write to the spans',
     '''        if (duelMode === 'classic') {
          me.textContent = my[0] + my[1]; keep.textContent = kp[0] + kp[1];
          if (my[0] + my[1] > kp[0] + kp[1]) { payout = duelBet * 2; note = 'Your bones ring truer!'; }
          else note = 'The Keeper takes it.';
        } else {
          me.textContent = my[0] + my[1]; keep.textContent = kp[0] + kp[1];''',
     '''        if (duelMode === 'classic') {
          me.firstChild.textContent = my[0] + my[1]; keep.firstChild.textContent = kp[0] + kp[1];
          if (my[0] + my[1] > kp[0] + kp[1]) { payout = duelBet * 2; note = 'Your bones ring truer!'; }
          else note = 'The Keeper takes it.';
        } else {
          me.firstChild.textContent = my[0] + my[1]; keep.firstChild.textContent = kp[0] + kp[1];''')

# ─────────────────────────────────────────────────────────────────────────────
# 6) ZONES — measured boundaries documented as constants (the plan's measurement
#    request) + the HUD strip / info frame / menu bar laid out on them
# ─────────────────────────────────────────────────────────────────────────────
edit('ZONES constants (measured from the level band art)',
     '''const WORLD = { groundY: 216, enemyY: 202, bossY: 202, chestY: 188, heroX: 128, spawnX: 660 };   /* PT5: boss feet join the foes on the lit floor edge''',
     '''/* ═══ PT3 ZONES — measured screen boundaries (640×360 stage, per the update plan) ═══
   Measured from the six level band arts (level, level_band1..5) — every biome
   shares the same floor seam; ceilings differ slightly.
   · floor line (lit edge)      y = 192   — the Raid HUD zone starts below it
   · top of floor (walking top) y = 202   — foes/bosses stand here (enemyY)
   · walking ground depth       y = 202–216 (groundY — feet in the band art)
   · under-floor band           y = 201–360 (the dark ledge — Raid HUD zone)
   · bottom of ceiling          y = 64 (Sunless Gate) / 48 (bands 1–5)
   · roof (top of ceiling)      y = 0 — the Raid info frame zone (0–48)
   · Raid Arena zone            y = 64/48 – 192 (walls, windows, combat)
   Zones (page CSS): Raid info frame = above the roof; Raid Arena = ceiling→floor;
   Raid HUD = below the floor line, inside the stage; Menu Bar = the left
   background screen (outside the 16:9 stage). */
const ZONES = { floorLine: 192, groundTop: 202, groundY: 216, ceiling: [64, 48, 48, 48, 48, 48], roof: 0 };
const WORLD = { groundY: 216, enemyY: 202, bossY: 202, chestY: 188, heroX: 128, spawnX: 660 };   /* PT5: boss feet join the foes on the lit floor edge''')

# ─────────────────────────────────────────────────────────────────────────────
# 7) FEAT — the boons pill inside the raid info frame (hover to expand)
#    replaces the PT2 floating aug dock
# ─────────────────────────────────────────────────────────────────────────────
edit('aug-dock CSS retired → boons pill styles',
     '''  #aug-dock{position:absolute;z-index:7;display:none;flex-direction:column;gap:4px;pointer-events:none;max-width:32vw;}
  #aug-dock .aug-dock-title{font-family:'Cinzel',serif;font-size:9px;letter-spacing:.22em;color:var(--gold);
    text-shadow:0 1px 2px #000, 0 0 8px #000;white-space:nowrap;}
  #aug-dock #aug-col{pointer-events:auto;display:flex;flex-direction:column;gap:3px;align-items:flex-start;max-width:150px;}
  #aug-dock #aug-col .aug-chip{font-size:9px;padding:2px 7px;backdrop-filter:blur(2px);}
  #aug-dock.row #aug-col{flex-direction:row;flex-wrap:wrap;justify-content:center;align-items:center;max-width:96vw;}
  #aug-dock:has(#aug-col:empty){display:none !important;}''',
     '''  /* PT3: Eldritch Boons live INSIDE the raid info frame — a labeled pill under
     the gold amount that expands open on hover/tap and closes when the pointer
     leaves. Replaces the PT2 floating dock. */
  #boon-pill{display:inline-flex;align-items:center;gap:5px;font-family:'Cinzel',serif;font-size:9px;
    letter-spacing:.16em;color:var(--gold);padding:3px 10px;border-radius:999px;cursor:pointer;
    border:1px solid #c9a13b55;background:#1c150ecc;backdrop-filter:blur(2px);
    text-shadow:0 1px 2px #000;transition:border-color .15s, box-shadow .15s;position:relative;}
  #boon-pill:hover, #boon-pill.open{border-color:#fde68a;box-shadow:0 0 14px #d4a94255;}
  #boon-pill .bp-count{font-family:'JetBrains Mono',monospace;font-size:10px;color:#f0d68a;}
  #boon-flyout{position:absolute;top:calc(100% + 6px);left:0;z-index:9;display:none;flex-direction:column;gap:3px;
    align-items:flex-start;min-width:150px;max-height:42vh;overflow-y:auto;padding:6px;
    background:#120c06f2;border:1px solid #c9a13b44;border-radius:10px;box-shadow:0 8px 26px #000c;}
  #boon-flyout .aug-chip{font-size:9.5px;padding:2.5px 8px;backdrop-filter:blur(2px);white-space:nowrap;}
  #boon-flyout .bp-empty{font-size:9.5px;color:#a89a7e;padding:2px 4px;}
  #boon-flyout .bp-title{font-family:'Cinzel',serif;font-size:8.5px;letter-spacing:.2em;color:#c9a13b;margin:0 0 2px 2px;}''')

edit('aug-dock DOM → boons pill DOM (inside the info frame, under the gold)',
     '''<!-- PT2: eldritch boon dock — the augment pills live on the background screen, OUTSIDE the arena -->
<div id="aug-dock"><div class="aug-dock-title">ELDRITCH BOONS</div><div id="aug-col"></div></div>''',
     '''<!-- removed: PT2 aug-dock ( floated over the background screen ) — PT3 moves the
     boons into the raid info frame as a hover pill (see renderBoons) -->''')

edit('HUD info-frame DOM — boons pill row under the gold amount',
     '''      <div class="flex items-center gap-1.5 mt-1.5" id="buff-row"></div>''',
     '''      <div class="flex items-center gap-1.5 mt-1.5" id="buff-row"></div>
      <div class="mt-1.5" id="boon-row"><!-- PT3: the Eldritch Boons pill mounts here --></div>''')

edit('renderBoons — the pill markup (replaces the old aug chip column)',
     '''    const ar = document.getElementById('aug-col');
    const augCounts = {};
    for (const id of r.augments) augCounts[id] = (augCounts[id] || 0) + 1;
    ar.innerHTML = Object.keys(augCounts).map(id => {
      const a = augById(id);
      const n = augCounts[id];
      return `<span class="aug-chip aug-${a.tier === 'pris' ? 'pris' : a.tier}" title="${a.desc}${n > 1 ? ` (×${n} stacked)` : ''}">${a.name}${n > 1 ? `<span class="aug-x">×${n}</span>` : ''}</span>`;
    }).join('');''',
     '''    const row = document.getElementById('boon-row');
    if (!row) return;
    const augCounts = {};
    for (const id of r.augments) augCounts[id] = (augCounts[id] || 0) + 1;
    const ids = Object.keys(augCounts);
    const chips = ids.map(id => {
      const a = augById(id);
      const n = augCounts[id];
      return `<span class="aug-chip aug-${a.tier === 'pris' ? 'pris' : a.tier}" title="${a.desc}${n > 1 ? ` (×${n} stacked)` : ''}">${a.name}${n > 1 ? `<span class="aug-x">×${n}</span>` : ''}</span>`;
    }).join('');
    row.innerHTML = ids.length
      ? `<div id="boon-pill" title="Eldritch Boons — hover to read your drafted powers">${gi('sparkle')} ELDRITCH BOONS <span class="bp-count">×${r.augments.length}</span>
           <div id="boon-flyout"><div class="bp-title">ELDRITCH BOONS</div>${chips}</div></div>`
      : '';
    const pill = document.getElementById('boon-pill');
    if (pill && !pill._init) {
      pill._init = true;
      pill.addEventListener('mouseenter', () => { pill.classList.add('open'); document.getElementById('boon-flyout').style.display = 'flex'; });
      pill.addEventListener('mouseleave', () => { pill.classList.remove('open'); document.getElementById('boon-flyout').style.display = 'none'; });
      pill.addEventListener('click', ev => {   // tap toggles on touch screens
        ev.stopPropagation();
        const fo = document.getElementById('boon-flyout');
        const open = fo.style.display === 'flex';
        fo.style.display = open ? 'none' : 'flex';
        pill.classList.toggle('open', !open);
      });
    }''')

# ─────────────────────────────────────────────────────────────────────────────
# 8) layoutAugDock retired — the pill lives in the info frame now
# ─────────────────────────────────────────────────────────────────────────────
edit('layoutAugDock retired (pill lives in the info frame)',
     '''function layoutAugDock() {
  const dock = document.getElementById('aug-dock');
  if (!dock) return;
  const hud = document.getElementById('hud');
  const inRun = Run && !Run.endedBy && hud && hud.style.display !== 'none';
  if (!inRun) { dock.style.display = 'none'; return; }
  const rect = cv.getBoundingClientRect();
  const vw = window.innerWidth, vh = window.innerHeight;
  const rightM = vw - rect.right, leftM = rect.left;
  const belowM = vh - rect.bottom, aboveM = rect.top;
  dock.classList.remove('row');
  dock.style.maxHeight = ''; dock.style.overflowY = ''; dock.style.width = ''; dock.style.justifyContent = '';
  dock.style.display = 'flex';
  if (rightM >= 156) {                       // wide window: pills in the right margin
    dock.style.flexDirection = 'column'; dock.style.alignItems = 'flex-start';
    dock.style.top = Math.max(8, rect.top + 76) + 'px';
    dock.style.left = (rect.right + 8) + 'px';
  } else if (leftM >= 156) {                 // off-center window: pills in the left margin
    dock.style.flexDirection = 'column'; dock.style.alignItems = 'flex-end';
    dock.style.top = Math.max(8, rect.top + 76) + 'px';
    dock.style.left = Math.max(4, rect.left - 160) + 'px';
  } else if (belowM >= 76) {                 // portrait / tall: boon tray under the battle strip
    dock.classList.add('row');
    dock.style.flexDirection = 'column'; dock.style.alignItems = 'center'; dock.style.justifyContent = 'center';
    dock.style.left = rect.left + 'px'; dock.style.width = rect.width + 'px';
    dock.style.top = (rect.bottom + 6) + 'px';
  } else if (aboveM >= 76) {                 // very tall: boon tray above the battle strip
    dock.classList.add('row');
    dock.style.flexDirection = 'column'; dock.style.alignItems = 'center'; dock.style.justifyContent = 'center';
    dock.style.left = rect.left + 'px'; dock.style.width = rect.width + 'px';
    dock.style.top = Math.max(4, rect.top - 62) + 'px';
  } else {                                   // exactly 16:9: hug the arena's right edge, out of the party's way
    dock.style.flexDirection = 'column'; dock.style.alignItems = 'flex-end';
    dock.style.left = (rect.right - 156) + 'px';
    dock.style.top = (rect.top + rect.height * 0.26) + 'px';
    dock.style.maxHeight = '44%'; dock.style.overflowY = 'auto';
  }
}
window.addEventListener('resize', () => { layoutAugDock(); });''',
     '''/* PT3: the boons pill lives inside the raid info frame (renderBoons), so the
   floating dock and its resize choreography are gone. The menu bar now owns the
   left background screen (see the MENU BAR section). */
function layoutAugDock() {}   // retired — kept as a no-op for old call sites
window.addEventListener('resize', () => { layoutMenuBar(); });''')

# ─────────────────────────────────────────────────────────────────────────────
# 9) FEAT — the left Menu Bar (always visible, background screen)
# ─────────────────────────────────────────────────────────────────────────────
edit('menu bar CSS (background screen, left of the stage)',
     '''  #hud-side{position:absolute;left:1.6%;top:16.5%;display:flex;flex-direction:column;gap:5px;align-items:stretch;
    width:38px;z-index:6;}
  #hud-side .btn{width:38px;height:34px;padding:0;font-size:14px;}''',
     '''  /* PT3 MENU BAR — the always-visible bar in the left background screen, an
     addition to the side screen, never on top of the raid arena. In-run it
     carries Delve/Retreat, Forge, Tavern, Market, Guild, Records, Mute, Options. */
  #menu-bar{position:fixed;left:6px;top:50%;transform:translateY(-50%);z-index:25;display:flex;
    flex-direction:column;gap:4px;width:46px;padding:6px 0;align-items:center;
    background:linear-gradient(180deg,#1c150ecc,#120c06e8);border:1px solid #c9a13b33;
    border-radius:12px;box-shadow:0 6px 22px #000a;backdrop-filter:blur(3px);}
  #menu-bar .mb-btn{width:38px;height:34px;border-radius:9px;display:flex;align-items:center;justify-content:center;
    cursor:pointer;color:#a89a7e;border:1px solid transparent;position:relative;transition:color .12s, background .12s;}
  #menu-bar .mb-btn:hover{color:#f0d68a;background:#8a722018;border-color:#8a722044;}
  #menu-bar .mb-btn .gi{width:17px;height:17px;}
  #menu-bar .mb-btn.on{color:#f0d68a;background:#8a72202a;border-color:#8a722055;}
  #menu-bar .mb-btn[data-tip]:hover::after{content:attr(data-tip);position:absolute;left:calc(100% + 9px);top:50%;
    transform:translateY(-50%);white-space:nowrap;font-size:10px;letter-spacing:.08em;color:#f0d68a;
    background:#120c06f0;border:1px solid #c9a13b44;border-radius:7px;padding:4px 9px;pointer-events:none;z-index:60;}
  #menu-bar .mb-sep{width:26px;height:1px;background:#c9a13b2e;margin:2px 0;}
  #menu-bar.hidden{display:none;}
  #hud-side{position:absolute;left:1.6%;top:16.5%;display:flex;flex-direction:column;gap:5px;align-items:stretch;
    width:38px;z-index:6;}
  #hud-side .btn{width:38px;height:34px;padding:0;font-size:14px;}''')

edit('menu bar DOM (after #frame open, before canvas layers)',
     '''<div id="stage">
<div id="frame">''',
     '''<div id="stage">
<!-- PT3: the always-visible left Menu Bar — lives in the background screen
     (the page margin outside the 16:9 stage), never over the raid arena. -->
<div id="menu-bar"></div>
<div id="frame">''')

edit('menu bar engine — build, layout, town-peek pause, actions',
     '''/* ═════════════════ UI & TOWN ═══════════════ */
const UI = {''',
     '''/* ═════════════════ PT3 MENU BAR ═════════════════
   Always visible in the left background screen. In-run the top slot is
   RETREAT (arm → confirm); in town it is DELVE. The town tabs open as a
   NON-MODAL PEEK: the raid stays visible behind a translucent town pane and
   updateRun keeps its existing modalOpen guard — combat is paused while you
   peek, and clicking RETREAT-armed/Delve-again resumes exactly where it was. */
const MENU_BTNS = [
  { id:'delve',  icon:'swords', tip:'Delve — into the depths',  tab:null },
  { id:'forge',  icon:'anvil',  tip:'Forge — renown perks',     tab:'forge' },
  { id:'tavern', icon:'beer',   tip:'Tavern — games & buffs',   tab:'tavern' },
  { id:'market', icon:'chart',  tip:'Market — fight stocks',    tab:'market' },
  { id:'guild',  icon:'castle', tip:'Guild — ventures',         tab:'ventures' },
  { id:'records',icon:'scroll', tip:'Records — your saga',      tab:'records' },
];
function buildMenuBar() {
  const bar = document.getElementById('menu-bar');
  if (!bar || bar._built) return;
  bar._built = true;
  bar.innerHTML = MENU_BTNS.map(b =>
    `<div class="mb-btn" data-mb="${b.id}" data-tip="${b.tip}">${gi(b.icon)}</div>`).join('')
    + `<div class="mb-sep"></div>`
    + `<div class="mb-btn" data-mb="mute" data-tip="Mute / unmute">${gi('speaker')}</div>`
    + `<div class="mb-btn" data-mb="options" data-tip="Options — settings & saves">${gi('gears')}</div>`;
  bar.addEventListener('click', e => {
    const btn = e.target.closest('.mb-btn'); if (!btn) return;
    const id = btn.dataset.mb;
    if (id === 'mute') return menuMute();
    if (id === 'options') return UI.runSettings();
    if (id === 'delve') {
      const inRun = Run && !Run.endedBy;
      if (inRun) return menuRetreat();          // in-run the slot is RETREAT
      return startRun(UI._snapshot || null);      // in town it is DELVE
    }
    menuTownPeek(id);                             // forge/tavern/market/guild/records
  });
}
function menuMute() {
  const s = Meta.settings;
  const ic = s.master > 0 ? 'speakeroff' : 'speaker';
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; } else { s.master = s._lastMaster || 1; }
  document.querySelectorAll('#menu-bar [data-mb="mute"]').forEach(b => b.innerHTML = gi(ic));
  AudioSys.applyVolumes();
  saveGame(false);
}
function menuRetreat() {   // arm → confirm, exactly like the old sidebar button
  const btn = document.querySelector('#menu-bar [data-mb="delve"]');
  if (!Run || Run.endedBy) return;
  if (btn.dataset.armed) { delete btn.dataset.armed; runEnd('retreat'); }
  else {
    btn.dataset.armed = '1';
    btn.innerHTML = gi('flag') ;
    btn.dataset.tip = 'Retreat — click again to bank your haul';
    setTimeout(() => {
      if (btn.dataset.armed) { delete btn.dataset.armed; btn.innerHTML = gi('swords'); btn.dataset.tip = 'Delve — into the depths'; }
    }, 2600);
  }
}
function menuTownPeek(tab) {
  /* Non-modal town visit: the raid pauses (updateRun's modal guard is keyed to
     UI.modalOpen — the peek raises a lightweight pause flag it honors too) and
     the town pane opens over the background screen; Close/Delve resumes. */
  UI.pauseRun(true);
  document.getElementById('town').classList.add('open');
  document.getElementById('town').classList.add('peek');
  document.getElementById('hud').style.display = 'none';
  document.querySelectorAll('#menu-bar .mb-btn').forEach(b => b.classList.toggle('on', b.dataset.mb === tab));
  UI.renderTab(tab);
  AudioSys.music('music_menu');
  if (tab === 'settings') { /* not reachable — options opens the modal */ }
}
function menuPeekClose() {
  document.getElementById('town').classList.remove('open', 'peek');
  document.querySelectorAll('#menu-bar .mb-btn').forEach(b => b.classList.remove('on'));
  if (Run && !Run.endedBy) {
    document.getElementById('hud').style.display = '';
    UI.pauseRun(false);
    AudioSys.music('music_ingame');
  } else {
    UI.town();   // no run behind the peek → land in the full town
  }
}
function layoutMenuBar() {
  const bar = document.getElementById('menu-bar');
  if (!bar) return;
  const stage = document.getElementById('stage');
  const rect = document.getElementById('frame').getBoundingClientRect();
  const leftSpace = rect.left;
  const portrait = window.matchMedia('(max-aspect-ratio: 4/5)').matches;
  // hidden entirely while the full town screen is up (its rail already navigates)
  const townFull = document.getElementById('town').classList.contains('open') && !document.getElementById('town').classList.contains('peek');
  const inRunOrPeek = (Run && !Run.endedBy) || document.getElementById('hud').style.display !== 'none';
  if (portrait || townFull || leftSpace < 54 || !inRunOrPeek) { bar.classList.add('hidden'); return; }
  bar.classList.remove('hidden');
}
function syncMenuBar() {
  const btn = document.querySelector('#menu-bar [data-mb="delve"]');
  if (!btn) return;
  const inRun = Run && !Run.endedBy;
  btn.innerHTML = inRun ? gi('flag') : gi('swords');
  btn.dataset.tip = inRun ? 'Retreat — bank your haul' : 'Delve — into the depths';
  const s = Meta.settings;
  document.querySelectorAll('#menu-bar [data-mb="mute"]').forEach(b => b.innerHTML = gi(s.master > 0 ? 'speaker' : 'speakeroff'));
}

/* ═════════════════ UI & TOWN ═══════════════ */
const UI = {''')

# pause flag honored by updateRun
edit('updateRun honors the menu-peek pause',
     '''function updateRun(dt) {
  const r = Run;
  if (!r || UI.modalOpen || r.endedBy) return;''',
     '''function updateRun(dt) {
  const r = Run;
  if (!r || UI.modalOpen || r.endedBy || UI._paused) return;   /* PT3: menu-peek pauses the raid */''')

edit('UI.pauseRun method',
     '''const UI = {
  modalOpen: false, _veil: null, retreatArmed: false, _lastTownTab: 'descend',''',
     '''const UI = {
  modalOpen: false, _veil: null, retreatArmed: false, _lastTownTab: 'descend', _paused: false,
  pauseRun(on) { this._paused = !!on; },''')

# old sidebar is retired: sound + settings + retreat move to the menu bar
edit('hud-side DOM retired (buttons moved to the menu bar)',
     '''    <!-- PT5 left sidebar: mute, retreat, quick settings, stacked augment pills -->
    <div id="hud-side">
      <button class="btn btn-ghost btn-xs" id="btn-sound" title="Mute / unmute"><span data-gi="speaker"></span></button>
      <button class="btn btn-ghost btn-xs" id="btn-retreat" title="Retreat to town (banks your haul)"><span data-gi="flag"></span></button>
      <button class="btn btn-ghost btn-xs" id="btn-rsettings" title="Quick settings"><span data-gi="gears"></span></button>
    </div>
  </div>''',
     '''    <!-- PT3: the old hud-side is retired — mute, retreat and settings now live on
         the always-visible left Menu Bar (background screen, never over the arena) -->
  </div>''')

edit('old hud-side handlers retired (ids no longer exist)',
     '''document.getElementById('btn-sound').onclick = () => {
  const s = Meta.settings;
  if (s.master > 0) { s._lastMaster = s.master; s.master = 0; document.getElementById('btn-sound').innerHTML = gi('speakeroff'); }
  else { s.master = s._lastMaster || 1; document.getElementById('btn-sound').innerHTML = gi('speaker'); }
  AudioSys.applyVolumes();
};
document.getElementById('btn-rsettings').onclick = () => UI.runSettings();''',
     '''/* PT3: mute + quick settings moved to the menu bar (menuMute / buildMenuBar) */''')

edit('old btn-retreat block fully removed (menu bar owns retreat now)',
     '''document.getElementById('btn-retreat').onclick = e => {
  const b = e.currentTarget;
  if (!Run || Run.endedBy) return;
  if (b.dataset.armed) runEnd('retreat');
  else {
    b.dataset.armed = '1'; b.innerHTML = gi('flag') + ' Sure? Click again';
    setTimeout(() => { delete b.dataset.armed; b.innerHTML = gi('flag') + ' Retreat'; }, 2200);
  }
};''',
     '''/* PT3: the sidebar retreat button is gone — the menu bar's Delve/Retreat
   slot owns retreat now (menuRetreat, arm-then-confirm like before). */''')

# ─────────────────────────────────────────────────────────────────────────────
# 10) run settings — save copy / import / export added (plan: settings additions)
# ─────────────────────────────────────────────────────────────────────────────
edit('runSettings — volumes + save copy/import/export',
     '''        <div class="text-[10px] text-stone-500 mt-3">Full options (tutorial, saves) live in the town Options tab.</div>
        <div class="text-center mt-3"><button class="btn btn-gold btn-sm" id="qset-ok">Back to the fight</button></div>''',
     '''        <div class="mt-3 pt-3" style="border-top:1px solid #c9a13b22;">
          <div class="text-[10px] text-stone-400">${gi('scroll')} SAVE — COPY / IMPORT / EXPORT</div>
          <textarea id="qset-savestr" class="w-full mt-2 font-mono2 text-[9.5px] p-2 rounded bg-black/40 border border-zinc-700" rows="2" placeholder="save string appears here — or paste one to import"></textarea>
          <div class="flex gap-2 mt-2">
            <button class="btn btn-ghost btn-xs" id="qset-copy" title="Copy the save string to the clipboard">${gi('copy')} Copy</button>
            <button class="btn btn-ghost btn-xs" id="qset-exp" title="Export the save as a .txt file">${gi('download')} File</button>
            <button class="btn btn-ghost btn-xs" id="qset-imp" title="Import a save string from the box">${gi('upload')} Import</button>
            <label class="btn btn-ghost btn-xs" title="Load a save file from disk">${gi('folder')} Open<input type="file" id="qset-file" accept=".txt" style="display:none;"></label>
          </div>
        </div>
        <div class="text-[10px] text-stone-500 mt-3">Full options (tutorial, hard reset) live in the town Options tab.</div>
        <div class="text-center mt-3"><button class="btn btn-gold btn-sm" id="qset-ok">Back to the fight</button></div>''')

edit('runSettings — wire copy/file/import handlers',
     '''    document.getElementById('qset-ok').onclick = () => this.closeModal();''',
     '''    document.getElementById('qset-copy').onclick = async () => {
      const str = exportSave();
      document.getElementById('qset-savestr').value = str;
      try { await navigator.clipboard.writeText(str); this.toast('Save string copied to clipboard.', 'success'); }
      catch (e) { document.getElementById('qset-savestr').select(); this.toast('Clipboard blocked — string selected; copy it manually.', 'info'); }
    };
    document.getElementById('qset-exp').onclick = () => downloadSave();
    document.getElementById('qset-imp').onclick = () => {
      const v = document.getElementById('qset-savestr').value;
      if (v.trim()) { if (importSave(v)) setTimeout(() => this.closeModal(), 350); }
      else this.toast('Paste a save string into the box first.', 'info');
    };
    document.getElementById('qset-file').onchange = e => {
      const f = e.target.files && e.target.files[0]; if (!f) return;
      const rd = new FileReader();
      rd.onload = () => { if (importSave(String(rd.result))) setTimeout(() => this.closeModal(), 350); };
      rd.readAsText(f);
    };
    document.getElementById('qset-ok').onclick = () => this.closeModal();''')

edit('downloadSave helper beside export/import',
     '''function importSave(str) {''',
     '''function downloadSave() {   /* PT3: export the save as a real file */
  const str = exportSave();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([str], { type: 'text/plain' }));
  a.download = `rogue-tyrants-save-${new Date().toISOString().slice(0, 10)}.txt`;
  a.click(); URL.revokeObjectURL(a.href);
}
function importSave(str) {''')

# town options tab gains copy + file buttons alongside the existing string box
edit('town options tab — copy + file buttons',
     '''          <textarea id="set-savestr" class="w-full mt-2 font-mono2 text-[10px] p-2 rounded bg-black/40 border border-zinc-700" rows="3" placeholder="save string appears / paste here"></textarea>''',
     '''          <textarea id="set-savestr" class="w-full mt-2 font-mono2 text-[10px] p-2 rounded bg-black/40 border border-zinc-700" rows="3" placeholder="save string appears / paste here"></textarea>
          <div class="flex gap-2 mt-2">
            <button class="btn btn-ghost btn-xs" id="set-copy" title="Copy the save string to the clipboard">${gi('copy')} Copy to clipboard</button>
            <label class="btn btn-ghost btn-xs" title="Load a save file from disk">${gi('folder')} Open file<input type="file" id="set-file" accept=".txt" style="display:none;"></label>
          </div>''')

edit('mountSettings — copy/file wiring',
     '''    document.getElementById('set-reset').onclick = e => {''',
     '''    document.getElementById('set-copy').onclick = async () => {
      const str = exportSave();
      document.getElementById('set-savestr').value = str;
      try { await navigator.clipboard.writeText(str); this.toast('Save string copied to clipboard.', 'success'); }
      catch (e) { document.getElementById('set-savestr').select(); this.toast('Clipboard blocked — string selected; copy it manually.', 'info'); }
    };
    document.getElementById('set-file').onchange = e => {
      const f = e.target.files && e.target.files[0]; if (!f) return;
      const rd = new FileReader();
      rd.onload = () => importSave(String(rd.result));
      rd.readAsText(f);
    };
    document.getElementById('set-reset').onclick = e => {''')

# ─────────────────────────────────────────────────────────────────────────────
# 11) icons needed: copy, download, upload, folder (game-icons.net, CC BY 3.0)
# ─────────────────────────────────────────────────────────────────────────────
import base64, json, os
# the four new icons, inlined (game-icons.net — delapouite/stack, cloud-download,
# cloud-upload, open-folder — CC BY 3.0, plate-stripped + recolored like the PT2 set)
NEW_ICONS = {k: v for k, v in {"copy": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA1MTIgNTEyIj48cGF0aCBmaWxsPSIjZThjODZlIiBkPSJNMjU2IDE4LjM2NUw1MC4xNCAxMzYgMjU2IDI1My42MzUgNDYxLjg2IDEzNiAyNTYgMTguMzY1em0tMTU0IDE2OEw1MC4xNCAyMTYgMjU2IDMzMy42MzUgNDYxLjg2IDIxNiA0MTAgMTg2LjM2NWwtMTU0IDg4LTE1NC04OHptMCA4MEw1MC4xNCAyOTYgMjU2IDQxMy42MzUgNDYxLjg2IDI5NiA0MTAgMjY2LjM2NWwtMTU0IDg4LTE1NC04OHptMCA4MEw1MC4xNCAzNzYgMjU2IDQ5My42MzUgNDYxLjg2IDM3NiA0MTAgMzQ2LjM2NWwtMTU0IDg4LTE1NC04OHoiLz48L3N2Zz4K", "download": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA1MTIgNTEyIj48cGF0aCBmaWxsPSIjZThjODZlIiBkPSJNMjAwLjEgMzEuMkExMzAuMSAxMzIuNCAwIDAgMCA3MC4wMyAxNjMuNmExMzAuMSAxMzIuNCAwIDAgMCAuNTUgMTEuMyA4MC45OCA3My40NyAwIDAgMC01Mi4yMSA2OC42QTgwLjk4IDczLjQ3IDAgMCAwIDk5LjM1IDMxN2E4MC45OCA3My40NyAwIDAgMCAzNy4yNS04LjMgMTg5LjMgODAuOTcgMCAwIDAgNzguNCAxNi41di00OS45aDgydjUwLjFhMTg5LjMgODAuOTcgMCAwIDAgMzkuNS01LjcgOTEuMDkgNjcuOCAwIDAgMCA2NiAyMS4xIDkxLjA5IDY3LjggMCAwIDAgOTEuMS02Ny44IDkxLjA5IDY3LjggMCAwIDAtNTgtNjMuMSA3MC4xIDgxLjcyIDIwLjYxIDAgMCAyLjYtNi4yIDcwLjEgODEuNzIgMjAuNjEgMCAwLTM2LjgtMTAxLjIgNzAuMSA4MS43MiAyMC42MSAwIDAtNzYuOSAyMi44IDEzMC4xIDEzMi40IDAgMCAwLTEyNC40LTk0LjF6TTIzMyAyOTMuM3YxMTJoLTUxLjNsNzQuMyA3NC4zIDc0LjMtNzQuM0gyNzl2LTExMmgtNDZ6Ii8+PC9zdmc+", "upload": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA1MTIgNTEyIj48cGF0aCBmaWxsPSIjZThjODZlIiBkPSJNMjAwLjEgMzEuMkExMzAuMSAxMzIuNCAwIDAgMCA3MC4wMyAxNjMuNmExMzAuMSAxMzIuNCAwIDAgMCAuNTUgMTEuMyA4MC45OCA3My40NyAwIDAgMC01Mi4yMSA2OC42QTgwLjk4IDczLjQ3IDAgMCAwIDk5LjM1IDMxN2E4MC45OCA3My40NyAwIDAgMCAzNy4yNS04LjMgMTg5LjMgODAuOTcgMCAwIDAgNzAuNCAxNS42bDQ5LTQ5IDQ5LjIgNDkuMmExODkuMyA4MC45NyAwIDAgMCAzMS4zLTQuOCA5MS4wOSA2Ny44IDAgMCAwIDY2IDIxLjEgOTEuMDkgNjcuOCAwIDAgMCA5MS4xLTY3LjggOTEuMDkgNjcuOCAwIDAgMC01OC02My4xIDcwLjEgODEuNzIgMjAuNjEgMCAwIDIuNi02LjIgNzAuMSA4MS43MiAyMC42MSAwIDAtMzYuOC0xMDEuMiA3MC4xIDgxLjcyIDIwLjYxIDAgMC03Ni45IDIyLjggMTMwLjEgMTMyLjQgMCAwIDAtMTI0LjQtOTQuMXpNMjU2IDMwMC43TDE4MS43IDM3NUgyMzN2MTEyaDQ2VjM3NWg1MS4zTDI1NiAzMDAuN3oiLz48L3N2Zz4=", "folder": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA1MTIgNTEyIj48cGF0aCBmaWxsPSIjZThjODZlIiBkPSJNNDEgNzN2MzA0LjU2M0w4OC42OTcgMTUxSDQyM3YtMzBIMTg1LjUxNGwtMTYtNDhINDF6bTYyLjMwMyA5Nkw0My4wOTIgNDU1aDM4MS42MDVsNjAuMjExLTI4NkgxMDMuMzAzeiIvPjwvc3ZnPg=="}.items()}
gi_pairs = ','.join(f'"{k}":"{v}"' for k, v in NEW_ICONS.items())
anchor = '"swap":"data:image/svg+xml;base64,'
i = src.find(anchor)
if i < 0:
    print('FAIL [icons anchor]: swap icon not found in GI table'); sys.exit(1)
j = src.find('};', i)
if j < 0:
    print('FAIL [icons]: GI table end not found'); sys.exit(1)
src = src[:j] + ',' + gi_pairs + src[j:]
applied.append('GI table — copy/download/upload/folder icons')
print(f'ok  [{len(applied):3d}] GI table + {len(NEW_ICONS)} icons (copy, download, upload, folder)')

# ─────────────────────────────────────────────────────────────────────────────
# 12) bigger party frame filling the Raid HUD zone (under the floor line)
# ─────────────────────────────────────────────────────────────────────────────
edit('party HUD — fills the under-floor Raid HUD zone',
     '''  #party-hud{position:absolute;left:max(23%, calc(1.6% + 312px));right:1.6%;bottom:2.2%;display:flex;gap:4px;
    align-items:flex-end;align-content:flex-end;flex-wrap:wrap;z-index:6;max-height:200px;}''',
     '''  /* PT3: the party frame fills the Raid HUD zone — the stage band under the
     floor line (y≥192 in stage units). Cards anchor to the stage bottom edge
     and grow with the frame; nothing rides up over the wall art. */
  #party-hud{position:absolute;left:max(23%, calc(1.6% + 312px));right:1.6%;bottom:1.2%;display:flex;gap:5px;
    align-items:flex-end;align-content:flex-end;flex-wrap:wrap;z-index:6;
    max-height:40%;}   /* 40% of the 360-unit stage ≈ the under-floor band (y 216–360) */''')

edit('party cards bigger (fit the area under the floor line)',
     '''  .ph-card{width:66px;padding:3px 4px 3px;border-radius:.45rem;position:relative;
    background:linear-gradient(180deg,#1e1710f0,#130e08f0);border:1px solid #c9a13b26;font-size:10px;
    transition:border-color .12s;}''',
     '''  .ph-card{width:78px;padding:4px 5px 4px;border-radius:.5rem;position:relative;
    background:linear-gradient(180deg,#1e1710f0,#130e08f0);border:1px solid #c9a13b26;font-size:10px;
    transition:border-color .12s;}''')

edit('landscape cards (PT2 size bump) raised for PT3',
     '''  .ph-card{width:88px;cursor:grab;touch-action:none;}''',
     '''  .ph-card{width:92px;cursor:grab;touch-action:none;}''')

edit('portraits + ability buttons scaled up',
     '''  .ph-face{width:26px;height:26px;}
  .ph-ab{height:18px;font-size:10px;}''',
     '''  .ph-face{width:30px;height:30px;}
  .ph-ab{height:21px;font-size:11px;}''')

# portrait mobile query keeps proportions
edit('portrait cards keep the bigger frame proportions',
     '''    #party-hud{left:2%;right:2%;bottom:1.4%;max-height:26vh;gap:3px;}
    .ph-card{width:76px;}
    .ph-card.empty{width:26px;}
    .ph-face{width:22px;height:22px;}
    .ph-ab{height:19px;font-size:10.5px;}''',
     '''    #party-hud{left:2%;right:2%;bottom:1.2%;max-height:30vh;gap:3px;}
    .ph-card{width:84px;}
    .ph-card.empty{width:28px;}
    .ph-face{width:27px;height:27px;}
    .ph-ab{height:21px;font-size:10.5px;}''')

# ─────────────────────────────────────────────────────────────────────────────
# 13) Android landscape fixes — zone fitting for real phone viewports
# ─────────────────────────────────────────────────────────────────────────────
edit('Android landscape zone fitting',
     '''  @media (max-aspect-ratio: 16/9){ #frame{width:100vw;height:calc(100vw*9/16);} }''',
     '''  @media (max-aspect-ratio: 16/9){ #frame{width:100vw;height:calc(100vw*9/16);} }
  /* PT3 Android landscape: on real phone viewports (wide + short) the frame
     letterboxes at 16:9 and the page margins are thin — the menu bar docks
     flush-left and the HUD zones shrink to fit the short band under the
     floor line without covering the arena. */
  @media (max-height:480px) and (orientation:landscape) {
    #menu-bar{left:2px;width:40px;padding:4px 0;gap:2px;border-radius:10px;}
    #menu-bar .mb-btn{width:32px;height:28px;}
    #menu-bar .mb-btn .gi{width:14px;height:14px;}
    #menu-bar .mb-sep{margin:1px 0;}
    #party-hud{max-height:36%;}
    .ph-card{width:82px;}
    #log-lines{min-height:40px;width:230px !important;}
    .log-line{font-size:9px;}
  }
  @media (max-height:400px) and (orientation:landscape) {
    .ph-card{width:74px;padding:3px 4px;}
    .ph-face{width:24px;height:24px;}
    .ph-ab{height:18px;font-size:9.5px;}
    #party-hud{max-height:34%;}
  }''')

# ─────────────────────────────────────────────────────────────────────────────
# 14) boot: build the menu bar, sync on every town/run transition
# ─────────────────────────────────────────────────────────────────────────────
edit('boot — build menu bar + initial sync',
     '''  UI.town();
  if (wb && wb > 0) setTimeout(() => UI.welcomeBack(wb, awayH), 400);''',
     '''  buildMenuBar(); syncMenuBar(); layoutMenuBar();   /* PT3: the always-visible menu bar */
  UI.town();
  if (wb && wb > 0) setTimeout(() => UI.welcomeBack(wb, awayH), 400);''')

edit('startRun — menu bar retreat state + sync',
     '''function startRun(snapshot) {
  UI.closeModal();
  document.getElementById('town').classList.remove('open');''',
     '''function startRun(snapshot) {
  UI.closeModal();
  document.getElementById('town').classList.remove('open', 'peek');
  syncMenuBar(); layoutMenuBar();   /* PT3: Delve flips to Retreat for the run */''')

edit('UI.town — sync the menu bar (full town hides it)',
     '''  town(tab) {
    document.getElementById('town').classList.add('open');
    document.getElementById('hud').style.display = 'none';
    layoutAugDock();   // PT2: the boon dock retires with the run
    this.closeModal();
    this.renderTab(tab || this._lastTownTab);
    AudioSys.music('music_menu');
    this.townHeader();
  },''',
     '''  town(tab) {
    document.getElementById('town').classList.add('open');
    document.getElementById('town').classList.remove('peek');
    document.getElementById('hud').style.display = 'none';
    this.closeModal();
    this.renderTab(tab || this._lastTownTab);
    AudioSys.music('music_menu');
    this.townHeader();
    syncMenuBar(); layoutMenuBar();   /* PT3: menu bar hides behind the full town rail */
  },''')

edit('runEnd modal — return-to-town keeps the bar in town mode',
     '''    document.getElementById('re-town').onclick = () => {
      Run = null; this.closeModal(); this.town();
    };''',
     '''    document.getElementById('re-town').onclick = () => {
      Run = null; this.closeModal(); this.town(); syncMenuBar(); layoutMenuBar();
    };''')

# the peek needs a way back to the raid: close affordance on the town pane when peeking
edit('town CSS — peek mode styling (translucent pane, raid visible behind)',
     '''  #town.open{display:flex;animation:veilin .25s ease-out;}''',
     '''  #town.open{display:flex;animation:veilin .25s ease-out;}
  /* PT3 town-peek: translucent pane so the raid stays visible (and paused) */
  #town.open.peek{background:radial-gradient(120% 100% at 20% 0%, #2b1c0fcc 0%, #140e08d6 60%, #090604e0 100%);}
  #town.open.peek .tn-body .tn-title::after{content:" — raid paused";font-size:10px;color:#c9a13b;letter-spacing:.12em;}
  #town.open.peek .tn-body{padding-top:6px;}
  #town.open.peek .tn-body::before{content:"THE RAID WAITS BEHIND YOU — click the sword to resume";display:block;
    font-size:10px;letter-spacing:.14em;color:#c9a13b;margin-bottom:8px;text-align:center;}''')

# ─────────────────────────────────────────────────────────────────────────────
# 15) how-to + records updated for the new systems (records: version badge)
# ─────────────────────────────────────────────────────────────────────────────
# (kept light: howto already explains holds; add the menu bar line)

# howto gains the menu-bar line
m = re.search(r'<li><b>Click monsters</b> to attack\..*?</li>', src, re.S)
if m:
    edit('howto — menu bar hint',
         m.group(0),
         m.group(0).replace('</li>',
         ' The <b>left menu bar</b> is always available — peek at the Forge, Tavern, Market, Guild or Records mid-run (the raid pauses), mute, or open Options for save copy/import/export.</li>', 1))
else:
    print('note: howto li not matched — skipped')

open(OUT, 'w', encoding='utf-8').write(src)
print(f'\n{len(applied)} edits applied → {OUT}')
import os
print('size:', os.path.getsize(OUT))
