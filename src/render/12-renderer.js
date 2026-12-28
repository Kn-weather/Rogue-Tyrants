// [SEC-12] RENDERER & BIOMES · JS · canvas draw, biome bands
/* ═════════════════ RENDERER ═══════════════ */
const SPR = {};        // key -> Image
const SPRITE_KEYS = [
  'moon_bg','clouds','buildings','level','tiled_floor','smoke',
  'level_band1','level_band2','level_band3','level_band4','level_band5',
  'flame_1','flame_2','flame_3','flame_4','flame_5','flame_6',
  'candle_1','candle_2','candle_3','candle_4','candle_5','candle_6',
  'gold_1','gold_2','gold_3','gold_4','gold_bag','arrow',
  'gold_icon','boss_icon','hp_bar','hp_bar_bg','small_bar',
  'chest_idle','chest_hurt','chest_destroyed',
];
for (let i = 1; i <= 15; i++) SPRITE_KEYS.push('player_idle_' + i);
for (let i = 1; i <= 22; i++) SPRITE_KEYS.push('player_attack_' + i);
for (let i = 1; i <= 8;  i++) SPRITE_KEYS.push('player_move_' + i);
for (let i = 1; i <= 4;  i++) SPRITE_KEYS.push('skeleton_idle_' + i);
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
/* PT1.8 — the per-biome foe sets (16px pixel rosters: idle 4 / hurt 3 / death 4),
   the full-strip sets (idle 6 / walk 6 / hurt 3 / death 6) and the eleven new
   dedicated boss models (idle 4 / walk 6 / hurt 3 / death 6, the boss shape). */
for (const p of ['myc','cadaver','sporebat','rimeye','icegolem','balor','cimp','felem',
                 'wskull','nwisp','dspawn','stroll','thound',
                 'shriek','cyclops','pyro','owatcher','ettin']) {
  for (let i = 1; i <= 4; i++) SPRITE_KEYS.push(p + '_idle_' + i);
  for (let i = 1; i <= 3; i++) SPRITE_KEYS.push(p + '_hurt_' + i);
  for (let i = 1; i <= 4; i++) SPRITE_KEYS.push(p + '_death_' + i);
}
for (const p of ['frosts','dbones','vamp']) {
  for (let i = 1; i <= 6; i++) SPRITE_KEYS.push(p + '_idle_' + i);
  for (let i = 1; i <= 6; i++) SPRITE_KEYS.push(p + '_walk_' + i);
  for (let i = 1; i <= 3; i++) SPRITE_KEYS.push(p + '_hurt_' + i);
  for (let i = 1; i <= 6; i++) SPRITE_KEYS.push(p + '_death_' + i);
}
for (const p of ['bmaj1','bmaj2','bmaj3','bmaj4','bmaj5','bmaj6',
                 'bzone2','bzone3','bzone4','bzone5','bzone6']) {
  for (let i = 1; i <= 4; i++) SPRITE_KEYS.push(p + '_idle_' + i);
  for (let i = 1; i <= 6; i++) SPRITE_KEYS.push(p + '_walk_' + i);
  for (let i = 1; i <= 3; i++) SPRITE_KEYS.push(p + '_hurt_' + i);
  for (let i = 1; i <= 6; i++) SPRITE_KEYS.push(p + '_death_' + i);
}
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
SPRITE_KEYS.push('bolt', 'bomb', 'shard');

function loadSprites(cb) {
  const keys = Object.keys(ASSETS.sprites || {});
  let left = keys.length;
  if (!left) { cb(); return; }
  for (const k of keys) {
    const im = new Image();
    im.onload = () => { if (--left === 0) cb(); };
    im.onerror = () => { console.warn('sprite fail', k); if (--left === 0) cb(); };
    im.src = ASSETS.sprites[k];
    SPR[k] = im;
  }
}

/* animation metadata: [prefix, frames, fps, zeroBased?] */
const ANIMS = {
  player_idle:   ['player_idle', 15, 7],
  player_attack: ['player_attack', 13, 26, 10],   // template ships frames 10–22
  player_move:   ['player_move', 8, 10],
  skeleton_idle: ['skeleton_idle', 4, 6],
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
  pet_attack:    ['pet_attack', 8, 14],
  wolf_idle:     ['wolf_idle', 6, 8],
  wolf_attack:   ['wolf_attack', 8, 16],
  golem_idle:    ['golem_idle', 6, 5],
  golem_attack:  ['golem_attack', 6, 10],
  flame:         ['flame', 6, 11],
  candle:        ['candle', 6, 8],
};
/* PT1.8 — the biome rosters, the elite champions and the dedicated boss
   models, built in place (same shapes as the families above):
     pixel rosters .... idle 4 / hurt 3 / death 4   (walk falls back to idle,
                        exactly like the skeleton/bat chassis always has)
     full-strip sets .. idle 6 / walk 6 / hurt 3 / death 6 (real frames)
     boss models ...... idle 4 / walk 6 / hurt 3 / death 6 (the boss shape) */
for (const p of ['myc','cadaver','sporebat','rimeye','icegolem','balor','cimp','felem',
                 'wskull','nwisp','dspawn','stroll','thound',
                 'shriek','cyclops','pyro','owatcher','ettin']) {
  ANIMS[p + '_idle'] = [p + '_idle', 4, 6];
  ANIMS[p + '_hurt'] = [p + '_hurt', 3, 12];
  ANIMS[p + '_death'] = [p + '_death', 4, 7];
}
for (const p of ['frosts','dbones','vamp']) {
  ANIMS[p + '_idle'] = [p + '_idle', 6, 6];
  ANIMS[p + '_walk'] = [p + '_walk', 6, 10];
  ANIMS[p + '_hurt'] = [p + '_hurt', 3, 12];
  ANIMS[p + '_death'] = [p + '_death', 6, 7];
}
for (const p of ['bmaj1','bmaj2','bmaj3','bmaj4','bmaj5','bmaj6',
                 'bzone2','bzone3','bzone4','bzone5','bzone6']) {
  ANIMS[p + '_idle'] = [p + '_idle', 4, 6];
  ANIMS[p + '_walk'] = [p + '_walk', 6, 10];
  ANIMS[p + '_hurt'] = [p + '_hurt', 3, 10];
  ANIMS[p + '_death'] = [p + '_death', 6, 6];
}
function frameOf(animName, t) {
  const a = ANIMS[animName];
  const frameCount = a[1], fps = a[2], off = a[3] || 1;
  const i = Math.floor(t * fps) % frameCount;
  return SPR[`${a[0]}_${i + off}`];
}

const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
ctx.imageSmoothingEnabled = false;

let bgT = 0;
/* torches & candles placed on the level art's wall fixtures (template instance coords, 110px art offset) */
const TORCHES = [{ x: 490, y: 100 }];   /* PT3: left torch removed — it clipped the Gate's window */
const CANDLES = [{ x: 188, y: 96 }, { x: 318, y: 152 }, { x: 544, y: 109 }];

/* ═══════════ BIOMES — the depth changes face every 20 floors ═══════════
   Each band has its own hand-built level art (level_band1..5, generated
   in the template's assets/UI/Level.png style) — original template art for
   floors 1–20, then fungal / frozen / ember / void / abyss art. Torchlight,
   weather particles and vignette still re-lit per biome. The composed level
   is pre-rendered once per biome into an offscreen canvas. */
const BIOMES = [
  { name: 'The Sunless Gate',   sub: 'Floors 1–20 · torchlit stone',
    art: null,
    tint: 'rgba(28,18,8,0.10)',
    torch: 'rgba(255,150,50,0.16)', candle: 'rgba(255,190,90,0.13)',
    vign: 'rgba(0,0,20,0.52)', fx: null, fxColor: '' },
  { name: 'The Fungal Hollows', sub: 'Floors 21–40 · spore-choked dark',
    art: 'level_band1',
    tint: 'rgba(10,36,20,0.08)',
    torch: 'rgba(150,255,160,0.15)', candle: 'rgba(190,255,200,0.12)',
    vign: 'rgba(0,18,6,0.55)', fx: 'spores', fxColor: '#9fef7f' },
  { name: 'The Frozen Hollows', sub: 'Floors 41–60 · the cold that hunts',
    art: 'level_band2',
    tint: 'rgba(24,48,84,0.08)',
    torch: 'rgba(160,205,255,0.16)', candle: 'rgba(200,230,255,0.13)',
    vign: 'rgba(0,8,28,0.55)', fx: 'snow', fxColor: '#e8f2ff' },
  { name: 'The Ember Halls',    sub: 'Floors 61–80 · the forge-tyrants’ kiln',
    art: 'level_band3',
    tint: 'rgba(84,26,10,0.08)',
    torch: 'rgba(255,95,40,0.19)', candle: 'rgba(255,160,80,0.15)',
    vign: 'rgba(22,2,0,0.55)', fx: 'embers', fxColor: '#ffb45e' },
  { name: 'The Void Sanctum',   sub: 'Floors 81–100 · where light forgets',
    art: 'level_band4',
    tint: 'rgba(40,20,64,0.10)',
    torch: 'rgba(190,120,255,0.17)', candle: 'rgba(220,180,255,0.13)',
    vign: 'rgba(10,0,26,0.58)', fx: 'motes', fxColor: '#b98cff' },
  { name: 'The Abyssal Court',  sub: 'Floors 101+ · throne of the first Tyrant',
    art: 'level_band5',
    tint: 'rgba(8,3,16,0.22)',
    torch: 'rgba(150,90,255,0.15)', candle: 'rgba(180,140,255,0.12)',
    vign: 'rgba(4,0,12,0.62)', fx: 'motes', fxColor: '#8f6bd8' },
];
const Bg = {
  idx: -1, canvas: null, _vin: null, fade: 0, fx: [], fxT: 0,
  biomeOf(floor) {
    const idx = Math.min(Math.floor((floor - 1) / 20), BIOMES.length - 1);
    return idx;
  },
  cur() { return BIOMES[Math.max(0, Math.min(this.idx, BIOMES.length - 1))]; },
  enter(floor, silent) {
    const idx = this.biomeOf(floor);
    if (idx === this.idx) return;
    const first = this.idx < 0;
    this.idx = idx;
    this.rebuild();
    this.fx = [];
    if (!first) this.fade = 1;                      // fade-through-black on change
    if (!silent && !first) {
      const b = BIOMES[idx];
      if (typeof UI !== 'undefined' && UI.biomeBanner) UI.biomeBanner(b);
      if (typeof logLine === 'function' && Run && !Run.endedBy)
        logLine(`${gi('sunbeams')} You cross into <b>${b.name}</b> — ${b.sub}.`, 'text-amber-200');
      if (typeof AudioSys !== 'undefined') AudioSys.play('boss_roar', 0.5);
    }
  },
  rebuild() {
    const b = this.cur();
    const art = (b.art && SPR[b.art]) ? SPR[b.art] : SPR.level;
    if (!this.canvas) { this.canvas = document.createElement('canvas'); this.canvas.width = 640; this.canvas.height = 360; }
    const c2 = this.canvas.getContext('2d');
    c2.imageSmoothingEnabled = false;
    c2.clearRect(0, 0, {{layout.stage.w}}, {{layout.stage.h}});
    c2.drawImage(art, -110, 0);                       // per-band level art
    // subtle unifying wash + vertical gradient for depth
    c2.fillStyle = b.tint;
    c2.fillRect(0, 0, {{layout.stage.w}}, {{layout.stage.h}});
    const g = c2.createLinearGradient(0, 0, 0, {{layout.stage.h}});
    g.addColorStop(0, 'rgba({{theme.colors.black|rgb}},0.34)');
    g.addColorStop(0.55, 'rgba({{theme.colors.black|rgb}},0)');
    g.addColorStop(1, 'rgba({{theme.colors.black|rgb}},0.42)');
    c2.fillStyle = g;
    c2.fillRect(0, 0, {{layout.stage.w}}, {{layout.stage.h}});
    this._vin = null; // rebuild vignette cache for the new biome
  },
  updateFX(dt) {
    const b = this.cur();
    if (!b.fx) { this.fx = []; return; }
    this.fxT -= dt;
    if (this.fxT <= 0 && this.fx.length < 46) {
      this.fxT = R(0.05, 0.16);
      if (b.fx === 'spores')
        this.fx.push({ x: R(0, {{layout.stage.w}}), y: R(150, 358), vx: R(-6, 6), vy: R(-14, -4), r: R(1, 2.2), life: R(3, 7), ph: R(0, 6.28) });
      else if (b.fx === 'snow')
        this.fx.push({ x: R(-20, {{layout.stage.w}}), y: -6, vx: R(-14, 6), vy: R(26, 46), r: R(1, 2), life: R(7, 12), ph: R(0, 6.28) });
      else if (b.fx === 'embers')
        this.fx.push({ x: R(0, {{layout.stage.w}}), y: R(180, 358), vx: R(-10, 10), vy: R(-34, -14), r: R(1, 2), life: R(1.5, 3.5), ph: R(0, 6.28) });
      else // motes
        this.fx.push({ x: R(0, {{layout.stage.w}}), y: R(40, 300), vx: R(-5, 5), vy: R(-4, 4), r: R(1, 1.8), life: R(4, 9), ph: R(0, 6.28) });
    }
    for (const p of this.fx) {
      p.life -= dt; p.ph += dt;
      p.x += (p.vx + Math.sin(p.ph * 1.4) * 5) * dt;
      p.y += p.vy * dt;
    }
    this.fx = this.fx.filter(p => p.life > 0 && p.y > -12 && p.y < 372);
  },
  drawFX() {
    const b = this.cur();
    if (!b.fx) return;
    ctx.fillStyle = b.fxColor;
    for (const p of this.fx) {
      ctx.globalAlpha = clamp(p.life / 1.6, 0.12, 0.75);
      ctx.fillRect(p.x - p.r / 2, p.y - p.r / 2, p.r, p.r);
    }
    ctx.globalAlpha = 1;
  },
};

function render(dt) {
  bgT += dt;
  const r = Run;
  ctx.save();
  if (r && r.shake > 0) ctx.translate(R(-r.shake, r.shake), R(-r.shake / 2, r.shake / 2));

  /* — background: the biome's own level art (pre-rendered offscreen) — */
  if (Bg.canvas) ctx.drawImage(Bg.canvas, 0, 0);
  else if (SPR.level) ctx.drawImage(SPR.level, -110, 0);

  /* — torches & candles are fixtures of the Sunless Gate art only (floors 1–20).
     The deeper biomes carry their own level art — no stray candles past wave 20. — */
  const b = Bg.cur();
  const legacyDecor = Bg.idx === 0;
  if (legacyDecor) {
    for (const t of TORCHES) { const f = frameOf('flame', bgT); if (f) ctx.drawImage(f, t.x, t.y); }
    for (const c of CANDLES) { const f = frameOf('candle', bgT); if (f) ctx.drawImage(f, c.x, c.y); }
  }

  /* — chest — */
  if (r && r.chest) {
    const ch = r.chest;
    const img = ch.breaking > 0 ? SPR.chest_destroyed : (ch.hurtT > 0 ? SPR.chest_hurt : SPR.chest_idle);
    if (img) ctx.drawImage(img, ch.x - 26, ch.y - 56);
    if (!ch.dead && ch.hurtT <= 0 && ch.breaking <= 0) hintPulse(ch.x, ch.y - 70, 'money');
  }
  /* — coins (settled first, flying above actors) — */
  if (r) {
    for (const c of r.coins) if (c.settled) drawCoin(c);
    /* — enemies (rightmost drawn first, left in front) — */
    const foes = [...r.enemies].sort((a, b) => b.x - a.x);
    for (const e of foes) drawEnemy(e);
    /* — PT4 party: back slots drawn first so the front line overlaps on top — */
    drawParty();
    for (const c of r.coins) if (!c.settled) drawCoin(c);
    /* — arrows & bolts (sprite tip points right: rotate to the travel angle) — */
    for (const ar of r.arrows) {
      const spr = SPR[ar.spr || 'arrow'] || SPR.arrow;
      if (ar.done || !spr) continue;
      if (ar.spr === 'bolt') glow(ar.x, ar.y, 14, 'rgba({{theme.colors.rose|rgb}},0.35)');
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
    }
    /* — golden d20 — */
    if (r.gd20) drawGD20(r.gd20);
    /* — particles — */
    for (const p of r.parts) {
      if (p.ring) {
        ctx.strokeStyle = p.color; ctx.globalAlpha = Math.max(0, p.life / 0.4);
        ctx.lineWidth = 3; ctx.beginPath();
        ctx.arc(p.x, p.y, p.maxr * (1 - p.life / 0.4), 0, Math.PI * 2); ctx.stroke();
        ctx.globalAlpha = 1;
      } else {
        ctx.fillStyle = p.color; ctx.globalAlpha = clamp(p.life * 2.2, 0, 1);
        ctx.fillRect(p.x - p.r / 2, p.y - p.r / 2, p.r, p.r);
        ctx.globalAlpha = 1;
      }
    }
    /* — damage floats — */
    for (const f of r.floats) {
      const scale = f.crit ? clamp(1.55 - f.t * 1.5, 1, 1.55) : 1;
      ctx.save();
      ctx.globalAlpha = clamp(f.life * 2, 0, 1);
      ctx.font = `700 ${Math.round((f.size || 10) * scale)}px '{{theme.fonts.mono}}', monospace`;
      ctx.textAlign = 'center';
      ctx.lineWidth = 3; ctx.strokeStyle = '{{theme.colors.black@cc}}';
      if (f.icon && ICONS[f.icon] && ICONS[f.icon].complete) {   // PT2: a small icon rides ahead of the number
        const iw = 11 * scale;
        ctx.drawImage(ICONS[f.icon], f.x - ctx.measureText(f.text).width / 2 - iw - 2, f.y - iw + 1, iw, iw);
      }
      ctx.strokeText(f.text, f.x, f.y);
      ctx.fillStyle = f.color; ctx.fillText(f.text, f.x, f.y);
      ctx.restore();
      f.t += dt;
    }
    /* — boss HP bar — */
    const boss = r.enemies.find(e => e.type === 'boss' && !e.dead);
    if (boss && !r.endedBy) drawBossBar(boss);
  }

  /* — light glows (additive, biome-tinted; old-biome fixtures only on floors 1–20) — */
  ctx.globalCompositeOperation = 'lighter';
  if (legacyDecor) {
    for (const t of TORCHES) glow(t.x + 20, t.y + 40, 80 + Math.sin(bgT * 7 + t.x) * 8, (b && b.torch) || 'rgba(255,150,50,0.16)');
    for (const c of CANDLES) glow(c.x + 3, c.y + 8, 44 + Math.sin(bgT * 5 + c.x) * 5, (b && b.candle) || 'rgba(255,190,90,0.13)');
  }
  if (r && r.gd20) glow(r.gd20.x, r.gd20.y, 46, 'rgba(255,215,80,0.35)');
  ctx.globalCompositeOperation = 'source-over';

  /* — biome weather (spores / snow / embers / void motes) — */
  Bg.updateFX(dt);
  Bg.drawFX();

  /* — vignette (per biome) — */
  ctx.fillStyle = vignetteCache();
  ctx.fillRect(0, 0, {{layout.stage.w}}, {{layout.stage.h}});

  /* — biome transition fade-through-black — */
  if (Bg.fade > 0) {
    Bg.fade = Math.max(0, Bg.fade - dt * 1.6);
    ctx.fillStyle = `rgba({{theme.colors.black|rgb}},${(Bg.fade * Bg.fade).toFixed(3)})`;
    ctx.fillRect(0, 0, {{layout.stage.w}}, {{layout.stage.h}});
  }
  ctx.restore();
}

function drawCoin(c) {
  const f = Math.floor(c.t * 9) % 4;
  const img = SPR[c.tier.spr === 'gold_bag' ? 'gold_bag' : 'gold_' + (f + 1)] || SPR.gold_1;
  const bob = c.settled ? Math.sin(c.t * 3 + c.x) * 1.5 : 0;
  ctx.drawImage(img, c.x - img.width / 2, c.y - img.height + bob);
}
function drawEnemy(e) {
  const dying = e.dead;
  /* PT1.8: the biome's dedicated model — `sprite` overrides the chassis
     prefix (per-biome foes, elite champions, dedicated boss models); the
     chassis keys remain the fallback (the Sunless Gate's original bodies). */
  const sk = e.sprite || e.type;
  /* PT1.3: the Mimic wears the chest's own art — idle/hurt/destroyed — a
     blood-tinted chest that walks; no new asset needed by design. */
  const img = (e.type === 'mimic')
    ? (dying ? SPR.chest_destroyed : (e.hurtT > 0 ? SPR.chest_hurt : SPR.chest_idle))
    : (frameOf(sk + (dying ? '_death' : (e.hurtT > 0 ? '_hurt' : ((e.state === 'walk' && ANIMS[sk + '_walk']) ? '_walk' : '_idle'))), dying ? e.deathT : e.animT) || SPR[sk + '_idle_1']);
  if (!img) return;
  const scale = e.scale || 1;
  const w = img.width * scale, h = img.height * scale;
  let x = e.x - w / 2, y = e.y - h;
  if (e.fly && !dying) y -= 48 + Math.sin(e.wob) * 9;
  if (e.lungeT > 0) x -= 8;
  ctx.save();
  if (dying) { ctx.globalAlpha = clamp(1 - e.deathT / 0.85, 0, 1); }
  if (e.hurtT > 0) ctx.filter = 'brightness(2.6) saturate(0.3)';
  else if (e.type === 'mimic') ctx.filter = 'sepia(0.42) hue-rotate(-28deg) saturate(1.5) brightness(1.06)';   /* PT1.3: a chest gone wrong — the blood-tint tell */
  /* PT1.8: the milestone bosses wear DEDICATED per-biome models — the PT5
     identity tints (gold-crimson Zone, cold-iron Major) are retired with the
     recoloring they stood in for. Only the enrage flash remains: a state
     cue, not an identity. */
  if (e.type === 'boss' && e.enraged) ctx.filter = 'brightness(1.3)';
  if (e.type === 'mimic' && !dying) {   /* PT1.3: the lumbering rock of a thing that should not move */
    ctx.translate(e.x, e.y); ctx.rotate(Math.sin(e.animT * 7) * 0.09); ctx.translate(-e.x, -e.y);
  }
  // anchor shadow for flying foes
  if (e.fly && !dying) {
    ctx.save(); ctx.globalAlpha = 0.3; ctx.fillStyle = '#000';
    ctx.beginPath(); ctx.ellipse(e.x, WORLD.enemyY + 2, 16, 4, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  }
  /* PT1.8: the elite champion's aura — the biome's own fx color pooling at
     its feet (the per-biome effects palette), breathing with a slow pulse. */
  if (e.elite && !dying) {
    ctx.save();
    ctx.globalAlpha = 0.28 + 0.14 * Math.abs(Math.sin(bgT * 3));
    ctx.fillStyle = Bg.cur().fxColor || '{{theme.colors.gold}}';
    ctx.beginPath(); ctx.ellipse(e.x, e.y + 2, Math.max(18, Math.round(w * 0.55)), 6, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  /* every foe is embedded in its native west-facing rotation (the 3D-style
     packs ship 8 directions), so no runtime mirroring is needed anymore */
  ctx.drawImage(img, x, y, w, h);
  ctx.filter = 'none';
  // telegraph flash
  if (e.state === 'attack' && !dying) {
    const f = FOES[e.type];
    const rate = e.type === 'boss' ? (e.enraged ? 1.2 : 2.0) : (f ? f.atk : 2);
    if (e.tele > rate * 0.72 && Math.floor(e.tele * 12) % 2 === 0) {
      ctx.globalAlpha = 0.35; ctx.fillStyle = '{{theme.colors.blood}}';
      ctx.fillRect(x - 3, y - 3, w + 6, h + 6); ctx.globalAlpha = 1;
    }
  }
  ctx.restore();
  // HP bar (hidden while the sprite is still entering from offscreen)
  if (!dying && e.x < 624) {
    const bw = Math.round(56 * scale), bh = 5;
    const bx = e.x - bw / 2, by = y - 13;
    // dark plate + frame so the bar reads against torch glow
    // PT1.8: the elite champion's bar wears the gold trim
    ctx.fillStyle = e.elite ? '{{theme.colors.gold@cc}}' : '{{theme.colors.black@b0}}'; ctx.fillRect(bx - 1.5, by - 1.5, bw + 3, bh + 3);
    ctx.fillStyle = '{{theme.colors.slate}}'; ctx.fillRect(bx, by, bw, bh);
    const pctv = clamp(e.hp / e.max, 0, 1);
    if (pctv > 0) {
      ctx.fillStyle = '{{theme.colors.blood_bright}}'; ctx.fillRect(bx + 1, by + 1, Math.max(1, (bw - 2) * pctv), bh - 2);
      ctx.fillStyle = '{{theme.colors.wound}}'; ctx.fillRect(bx + 1, by + 1, Math.max(1, (bw - 2) * pctv), 1);
    }
  }
}
function drawHero() {
  const r = Run; if (!r) return;
  const stunned = r.hero.stunUntil > now();
  /* PT2: while the strike is CHARGED the Hero holds the sword-raised pose
     (attack frame 4 — the apex of the wind-up) and trembles with power;
     releasing resumes the baked swipe-down from that exact frame. */
  const charging = r.hero.charging && r.hero.charge > 0.06;
  const img = charging
    ? (SPR.player_attack_13 || SPR.player_attack_10 || SPR.player_idle_1)
    : (frameOf(r.hero.anim === 'attack' ? 'player_attack' : 'player_idle', r.hero.animT) || SPR.player_idle_1);
  if (!img) return;
  const x = WORLD.heroX - img.width / 2, y = WORLD.groundY - img.height - 8;   /* the hero art's 12px heel pad */
  const bob = (!charging && r.hero.anim !== 'attack') ? Math.sin(bgT * 2.6) * 1.3 : 0;   /* PT2: a living idle — the hero breathes */
  const tremble = charging ? Math.sin(bgT * 34) * r.hero.charge * 1.4 : 0;
  ctx.save();
  if (charging) ctx.filter = 'brightness(' + (1 + r.hero.charge * 0.55).toFixed(2) + ')';
  if (r.hero.hurtT > 0) ctx.filter = 'brightness(2.2) saturate(0.5)';
  if (stunned) ctx.filter = 'saturate(0.2) brightness(0.8)';
  ctx.drawImage(img, x + tremble, y + bob);
  ctx.filter = 'none';
  ctx.restore();
  if (stunned) hintPulse(WORLD.heroX, y - 16, 'dizzy');
  /* PT1.2: the hold telegraph — from 200 ms into a hold (charge ready) a
     faint ring grows toward the charge threshold, so the press is
     acknowledged and the player can see the charge approaching; taps quicker
     than 200 ms see nothing at all (rapid clicking stays visually clean). */
  if (_press && !r.hero.charging && r.hero.chargeCd <= 0 && !stunned && !r.hero.dead
      && r.hero.chargeState === 'pressed') {
    const held = now() - _press.t0;
    const p = Math.max(0, Math.min(1, (held - 200) / (CHARGE_ARM_MS - 200)));
    if (p > 0) {
      ctx.save();
      ctx.strokeStyle = '{{theme.colors.coin}}';
      ctx.globalAlpha = 0.28 * p;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.arc(WORLD.heroX, WORLD.groundY - 30, 12 + 8 * p, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
  }
  /* PT5: charged-attack ring — grows and goldens as the hold charges.
     PT1.2: at full charge a second pulsing halo ring and the MAX! flare —
     the clear full-charge indicator the plan requires. */
  if (r.hero.charging && r.hero.charge > 0.04) {
    const ch = r.hero.charge;
    const full = ch >= 1;
    ctx.save();
    ctx.strokeStyle = full ? '{{theme.colors.gold_glow}}' : '{{theme.colors.coin}}';
    ctx.globalAlpha = 0.5 + 0.3 * Math.abs(Math.sin(bgT * 6));
    ctx.lineWidth = 2 + ch * 2;
    ctx.beginPath();
    ctx.arc(WORLD.heroX, WORLD.groundY - 30, 18 + ch * 16, -Math.PI / 2, -Math.PI / 2 + ch * Math.PI * 2);
    ctx.stroke();
    if (full) {   /* the full-charge halo — unmistakable */
      ctx.globalAlpha = 0.35 + 0.25 * Math.abs(Math.sin(bgT * 9));
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(WORLD.heroX, WORLD.groundY - 30, 40 + Math.sin(bgT * 10) * 3, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    ctx.font = `700 ${Math.round(9 + ch * 4)}px '{{theme.fonts.mono}}', monospace`;
    ctx.textAlign = 'center'; ctx.fillStyle = '{{theme.colors.gold_glow}}';
    ctx.fillText(full ? 'MAX!' : Math.round(ch * 100) + '%', WORLD.heroX, WORLD.groundY - 62 - ch * 6);
    ctx.restore();
  }
  // attack slash arc — PT2: tracks the actual swipe-down (attack frames 8–10) for taps AND charged releases
  if (r.hero.anim === 'attack') {
    const ap = r.hero.animT - 8 / 26;
    if (ap >= 0 && ap < 0.18) {
      const p = ap / 0.18;
      ctx.save(); ctx.strokeStyle = '{{theme.colors.white}}'; ctx.globalAlpha = 1 - p; ctx.lineWidth = 3;
      ctx.beginPath();
      const cx = WORLD.heroX + 12, cy = WORLD.groundY - 34;
      ctx.arc(cx, cy, 26, -1.2 + p * 2.4, 0.4 + p * 2.4);
      ctx.stroke(); ctx.restore();
    }
  }
}
/* PT4: the party stands in raid slots — slot 7 (back) drawn first, slot 1 (front) on top */
function drawParty() {
  const r = Run; if (!r) return;
  const o = r.raid.order;
  for (let s = 6; s >= 0; s--) {
    const id = o[s]; if (!id) continue;
    if (id === 'hero') { drawHero(); continue; }
    const m = r.allies[id];
    if (!m || m.lvl <= 0 || m.dead) continue;
    drawAllyAt(id, m, SLOT_X[s]);
  }
}
function drawAllyAt(id, m, x) {
  ctx.save();
  if (m.hurtT > 0) ctx.filter = 'brightness(2.2) saturate(0.5)';
  if (id === 'king') {
    const anim = m.animT < 0.5 ? 'king_attack' : 'king_idle';
    const img = frameOf(anim, m.animT < 0.5 ? m.animT : bgT) || SPR.king_idle_1;
    if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
  } else if (id === 'archer') {
    const img = frameOf(m.animT < 0.4 ? 'archer_attack' : 'archer_idle', m.animT < 0.4 ? m.animT : bgT) || SPR.archer_idle_1;
    if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
  } else if (id === 'cleric') {
    const img = frameOf(m.animT < 0.4 ? 'bard_attack' : 'bard_idle', m.animT < 0.4 ? m.animT : bgT) || SPR.bard_idle_1;
    if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
  } else if (id === 'mage') {
    const img = frameOf(m.animT < 0.35 ? 'mage_attack' : 'mage_idle', m.animT < 0.35 ? m.animT : bgT) || SPR.mage_idle_1;
    if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
  } else if (id === 'engineer') {
    const img = frameOf(m.animT < 0.5 ? 'engi_attack' : 'engi_idle', m.animT < 0.5 ? m.animT : bgT) || SPR.engi_idle_1;
    if (img) ctx.drawImage(img, x - img.width / 2, WORLD.groundY - img.height);
  } else if (id === 'necro') {   // PT5: the active companion — Dire Wolf / Stone Golem / Shadow Phantom
    const fam = (Run.raid.petType === 'golem') ? 'golem' : (Run.raid.petType === 'wolf' ? 'wolf' : 'pet');
    const atk = m.animT < 0.45;
    const img = frameOf(fam + (atk ? '_attack' : '_idle'), atk ? m.animT : bgT) || SPR[fam + '_idle_1'];
    if (img) {
      const dx = (m.lungeT > 0) ? 10 : 0;   // forward lunge while striking
      ctx.drawImage(img, x + dx - img.width / 2, WORLD.groundY - img.height);
    }
  }
  ctx.filter = 'none';
  ctx.restore();
}
function drawGD20(g) {
  /* PT2: reskinned to the Tavern & Tyrants golden d20 — an icosahedron seen
     from a corner: six shaded faces around a bright front face, the 20
     engraved, all drawn as vectors so it stays crisp at any zoom. */
  ctx.save();
  ctx.translate(g.x, g.y);
  ctx.rotate(Math.sin(bgT * 2) * 0.15);
  const s = 1 + Math.sin(bgT * 2.6) * 0.05;
  const sc = v => v * 0.36 * s;   // the 100-unit reference die → ~36px on the 640×360 stage
  /* PT3 bug fix: the die used to hang down-right of its anchor, so the '20' sat
     left of center. The whole reference frame is now offset so the anchor IS the
     die's centroid — the wobble pivot, halo and label all spin about the center. */
  const CX = 50, CY = 50;                       // reference-unit centroid
  const scx = v => (v - CX) * 0.36 * s;         // centered mapping
  const scy = v => (v - CY) * 0.36 * s;
  const P = [[50, 0], [93.3, 25], [93.3, 75], [50, 100], [6.7, 75], [6.7, 25]];
  const poly = (pts, fill) => {
    ctx.beginPath();
    pts.forEach((p, i) => i ? ctx.lineTo(scx(p[0]), scy(p[1])) : ctx.moveTo(scx(p[0]), scy(p[1])));
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
  };
  const halo = ctx.createRadialGradient(0, 0, 2, 0, 0, 42);
  halo.addColorStop(0, 'rgba({{theme.colors.coin|rgb}},0.55)');
  halo.addColorStop(0.55, 'rgba({{theme.colors.ember|rgb}},0.22)');
  halo.addColorStop(1, 'rgba({{theme.colors.ember|rgb}},0)');
  ctx.fillStyle = halo; ctx.fillRect(-42, -42, 84, 84);
  const grad = (a, b, c0, c1) => {
    const gr = ctx.createLinearGradient(scx(P[a][0]), scy(P[a][1]), scx(P[b][0]), scy(P[b][1]));
    gr.addColorStop(0, c0); gr.addColorStop(1, c1); return gr;
  };
  poly([P[0], P[5], P[4]], grad(0, 4, '{{theme.colors.die_bright}}', '{{theme.colors.die_shade}}'));   // left face
  poly([P[0], P[1], P[2]], grad(0, 2, '{{theme.colors.gold_glow}}', '{{theme.colors.die_dim}}'));   // right face
  poly([P[5], P[4], P[3]], grad(5, 3, '{{theme.colors.die_mid}}', '{{theme.colors.die_deep}}'));   // left lower
  poly([P[1], P[2], P[3]], grad(1, 3, '{{theme.colors.die_mid}}', '{{theme.colors.die_deep}}'));   // right lower
  poly([P[4], P[2], P[3]], grad(4, 3, '{{theme.colors.die_shade}}', '{{theme.colors.die_dark}}'));   // bottom
  const front = ctx.createRadialGradient(scx(50), scy(28), 2, scx(50), scy(62), sc(62));
  front.addColorStop(0, '{{theme.colors.die_gleam}}'); front.addColorStop(0.45, '{{theme.colors.coin}}'); front.addColorStop(1, '{{theme.colors.die_mid}}');
  poly([P[0], P[2], P[4]], front);                              // front face
  ctx.strokeStyle = 'rgba({{theme.colors.die_base|rgb}},0.6)'; ctx.lineWidth = 0.8;
  ctx.beginPath();
  ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(6.7), scy(75));
  ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(93.3), scy(75));
  ctx.moveTo(scx(6.7), scy(75)); ctx.lineTo(scx(93.3), scy(75));
  ctx.moveTo(scx(50), scy(100)); ctx.lineTo(scx(6.7), scy(25));
  ctx.moveTo(scx(50), scy(100)); ctx.lineTo(scx(93.3), scy(25));
  ctx.stroke();
  ctx.strokeStyle = '{{theme.colors.die_edge}}'; ctx.lineWidth = 1.4;
  ctx.beginPath();
  P.forEach((p, i) => i ? ctx.lineTo(scx(p[0]), scy(p[1])) : ctx.moveTo(scx(p[0]), scy(p[1])));
  ctx.closePath(); ctx.stroke();
  ctx.strokeStyle = 'rgba({{theme.colors.ivory|rgb}},0.55)'; ctx.lineWidth = 0.7;
  ctx.beginPath(); ctx.moveTo(scx(50), scy(0)); ctx.lineTo(scx(93.3), scy(25)); ctx.lineTo(scx(93.3), scy(75)); ctx.stroke();
  poly([[50, 10], [83, 68], [17, 68]], 'rgba(60,20,0,0.28)');    // engraved shade
  /* the 20 rides the front face's centroid: the front triangle's center of
     gravity sits at ((50+93.3+6.7)/3, (0+75+75)/3) = (50, 50) reference units */
  ctx.font = "900 12px '{{theme.fonts.display}}', serif"; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = 3; ctx.strokeStyle = '{{theme.colors.die_dark}}';
  ctx.strokeText('20', 0, 0);
  ctx.fillStyle = '#fff'; ctx.fillText('20', 0, 0);
  ctx.restore();
}
function drawBossBar(b) {
  const w = 300, h = 10, x = 170, y = 8;
  ctx.fillStyle = '{{theme.colors.black@aa}}'; ctx.fillRect(x - 3, y - 3, w + 6, h + 6);
  ctx.drawImage(SPR.hp_bar_bg || dummyBar(), x, y, w, h);
  const pctv = clamp(b.hp / b.max, 0, 1);
  if (pctv > 0) ctx.drawImage(SPR.hp_bar || dummyBar(), 0, 0, 100, 7, x + 1, y + 1, (w - 2) * pctv, h - 2);
  ctx.font = "700 9px '{{theme.fonts.mono}}', monospace"; ctx.textAlign = 'center';
  ctx.fillStyle = '{{theme.colors.wound_pale}}';
  ctx.fillText(b.zone
    ? `ZONE BOSS · ${(b.bname || Bg.cur().name || '').toUpperCase()}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`
    : (b.major
      ? `MAJOR BOSS · ${(b.bname || '').toUpperCase()}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`
      : `TYRANT OF FLOOR ${Run.floor}  ·  ${fmt(Math.max(0, b.hp))} / ${fmt(b.max)}`), x + w / 2, y + h + 9);
}
let _dummyBar = null;
function dummyBar() {
  if (!_dummyBar) { _dummyBar = document.createElement('canvas'); _dummyBar.width = 100; _dummyBar.height = 7; }
  return _dummyBar;
}
function glow(x, y, r, color) {
  const g = ctx.createRadialGradient(x, y, 4, x, y, r);
  g.addColorStop(0, color); g.addColorStop(1, 'rgba({{theme.colors.black|rgb}},0)');
  ctx.fillStyle = g;
  ctx.fillRect(x - r, y - r, r * 2, r * 2);
}
let _vin = null;
function vignetteCache() {
  const b = Bg.cur();
  const edge = (b && b.vign) || 'rgba(0,0,20,0.52)';
  if (!_vin || _vin._edge !== edge) {
    _vin = ctx.createRadialGradient(320, 180, 200, 320, 180, 430);
    _vin._edge = edge;
    _vin.addColorStop(0, 'rgba({{theme.colors.black|rgb}},0)');
    _vin.addColorStop(1, edge);
  }
  return _vin;
}
function hintPulse(x, y, glyph) {   // PT2: game-icons.net pulses (canvas Image), text fallback
  const im = ICONS[glyph];
  ctx.save();
  ctx.globalAlpha = 0.55 + Math.sin(bgT * 5) * 0.35;
  if (im && im.complete && im.naturalWidth) {
    const s = 13 + Math.sin(bgT * 5) * 1.5;
    ctx.drawImage(im, x - s / 2, y - s + Math.sin(bgT * 4) * 2, s, s);
  } else {
    ctx.font = "12px sans-serif"; ctx.textAlign = 'center';
    ctx.fillText(glyph, x, y + Math.sin(bgT * 4) * 2);
  }
  ctx.restore();
}


/* PT2: the augment pills live OUTSIDE the arena — docked into the unused
   background space around the canvas (page letterbox in landscape; the bands
   above/below the battle strip in portrait). Only when the window is exactly
   16:9 with no background screen at all does it hug the arena's right edge. */
/* PT3: the boons pill lives inside the raid info frame (renderBoons), so the
   floating dock and its resize choreography are gone. The menu bar now owns the
   left background screen (see the MENU BAR section). */
function layoutAugDock() {}   // retired — kept as a no-op for old call sites
window.addEventListener('resize', () => { layoutMenuBar(); });

