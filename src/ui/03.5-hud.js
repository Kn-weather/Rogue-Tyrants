// [SEC-03.5] HUD & LAYOUT · JS · menu bar, HUD render, toasts
/* ═════════════════ PT3 MENU BAR ═════════════════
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
    /* DEV-PT0.2 — a REAL-user click (isTrusted) that arrives while the bar is
       collapsed but not yet expanded (a touch tap or a keyboard press — a
       real mouse is hovering it, so :hover is set and the click falls
       through) only EXPANDS it; the handle is a disclosure tab, not a
       button. Once open, clicks act; synthetic clicks (the harness's
       sword.click()) always act, never expand. */
    if (e.isTrusted && bar.classList.contains('collapsed') && !bar.classList.contains('open') && !bar.matches(':hover')) {
      bar.classList.add('open');
      return;
    }
    const btn = e.target.closest('.mb-btn'); if (!btn) return;
    const id = btn.dataset.mb;
    if (id === 'mute') return menuMute();
    if (id === 'options') return UI.runSettings();
    if (id === 'delve') {
      /* PT2 fix: with a town PEEK open over a live raid the sword RESUMES the
         raid (the peek pane promises exactly that) — it never retreats and
         never starts a second delve. */
      const peekOpen = document.getElementById('town').classList.contains('peek');
      if (peekOpen && Run && !Run.endedBy) return menuPeekClose();
      const inRun = Run && !Run.endedBy;
      if (inRun) return menuRetreat();          // in-run the slot is RETREAT
      return startRun(UI._snapshot || null);      // in town it is DELVE
    }
    menuTownPeek(id);                             // forge/tavern/market/guild/records
  });
  /* DEV-PT0.2 — a click anywhere outside the bar re-collapses a sticky
     expansion (the .open the first tap raised). */
  document.addEventListener('click', e => {
    const b = document.getElementById('menu-bar');
    if (b && b.classList.contains('open') && !e.target.closest('#menu-bar')) b.classList.remove('open');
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
  /* DEV-PT0.2 — the Delve menu-bar fix: portrait, the full town and a dead
     run still hide the bar by design, but a thin LEFT MARGIN no longer does.
     On ≤16:9 desktop geometries (1920×1080, 1440×900, 1366×768…) the letter-
     boxed stage leaves 0 px of margin and the old rule vanished the bar
     mid-delve — no Retreat, Mute, Options or town peeks at all. Now a live
     run or peek COLLAPSES it to a slim flush-left handle (the delve slot,
     {{layout.hud.menu_bar_collapse_width_px}} px) instead: hover or a first
     click expands the compact form, a click outside re-collapses it. */
  if (portrait || townFull || !inRunOrPeek) { bar.classList.add('hidden'); bar.classList.remove('collapsed', 'open'); return; }
  bar.classList.remove('hidden');
  bar.classList.toggle('collapsed', leftSpace < {{layout.hud.menu_bar_min_margin_px}});
  if (!bar.classList.contains('collapsed')) bar.classList.remove('open');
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
/* ═════════════════ PT1.5 SHARED TAP TOOLTIP ═════════════════
   The plan requires tooltip interaction on desktop AND mobile — but the
   native title attribute never fires on touch, so the buff/boon surfaces
   no longer rely on it. One delegated listener serves every [data-logtip]
   element (log entries, buff chips, boon chips — the attribute is
   data-LOGTIP because the menu bar's own data-tip hover hints are a
   different mechanism and must stay untouched): click or tap shows a
   small fixed-position card with the canonical description; the next
   click anywhere (or 5 s of quiet) dismisses it. Capture phase + a stop
   so, e.g., tapping a boon chip inside the flyout never toggles the
   pill closed underneath the reader's finger. */
let _tapTip = null, _tapTipT = 0;
function hideTapTip() { if (_tapTip) { _tapTip.remove(); _tapTip = null; } }
function showTapTip(el) {
  hideTapTip();
  const tip = document.createElement('div');
  tip.className = 'tap-tip';
  tip.innerHTML = el.dataset.logtip;
  document.body.appendChild(tip);
  const r = el.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
  let x = r.left + r.width / 2 - tw / 2;
  x = Math.max(8, Math.min(window.innerWidth - tw - 8, x));
  let y = r.top - th - 8;                     /* prefer above the element */
  if (y < 8) y = Math.min(window.innerHeight - th - 8, r.bottom + 8);
  tip.style.left = Math.round(x) + 'px'; tip.style.top = Math.round(y) + 'px';
  _tapTip = tip;
  clearTimeout(_tapTipT);
  _tapTipT = setTimeout(hideTapTip, 5000);
}
document.addEventListener('click', e => {
  const el = e.target && e.target.closest ? e.target.closest('[data-logtip]') : null;
  if (el) { e.stopPropagation(); showTapTip(el); }
  else hideTapTip();
}, true);

const UI = {
  modalOpen: false, _veil: null, retreatArmed: false, _lastTownTab: 'descend', _paused: false,
  pauseRun(on) { this._paused = !!on; },

  /* ---------- HUD ---------- */
  hud() {
    const r = Run; if (!r) return;
    /* PT4: the top bar is the whole party's pooled HP */
    let hpT = 0, maxT = 0;
    for (const m of memberList()) { hpT += Math.max(0, m.hp); maxT += m.max; }
    const hpPct = maxT > 0 ? clamp(hpT / maxT, 0, 1) : 0;
    document.getElementById('hp-fill').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-ghost').style.transform = `scaleX(${hpPct})`;
    document.getElementById('hp-text').textContent = `${Math.ceil(hpT)}/${Math.round(maxT)}`;
    const sc = document.getElementById('shield-chip');
    sc.style.display = r.hero.shield > 0 ? 'block' : 'none';
    sc.innerHTML = gi('shield') + ' ' + r.hero.shield;
    document.getElementById('gold-num').textContent = fmt(r.gold);
    document.getElementById('floor-tag').textContent = `FLOOR ${r.floor} · PHASE ${Math.min(r.phase, 10)}/10`;
    const bName = (typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.cur().name.toUpperCase() : '';
    document.getElementById('depth-tag').textContent = `${bName} · BEST · FLOOR ${Meta.stats.bestFloor || 1}`;
    // phase pips
    const pips = document.getElementById('phase-pips');
    if (pips.dataset.phase !== String(r.phase)) {
      pips.dataset.phase = String(r.phase);
      pips.innerHTML = Array.from({length: 10}, (_, i) =>
        `<span class="pip ${i + 1 === 10 ? 'boss' : ''} ${i + 1 < r.phase ? 'done' : ''}"></span>`).join('');
    }
    // buffs row
    const br = document.getElementById('buff-row');
    /* PT1.5: title → data-logtip — the shared tooltip answers a tap on mobile
       too, and now names the buff (the chip itself may ellipsize) */
    br.innerHTML = r.buffs.map(b => {
      const left = Math.max(0, Math.ceil((b.until - now()) / 1000));
      const bad = CURSES[b.id];
      return `<span class="buff-chip ${bad ? 'bad' : ''}" data-logtip="${b.name} — ${b.desc || ''}${left ? ` · ${left}s left` : ''}">${b.icon || gi('sparkle')} ${b.name}${left ? ' ' + left + 's' : ''}</span>`;
    }).join('');
    // aug chips — PT4: duplicates stack into one pill with ×N · PT5: pills live in the left sidebar
    const row = document.getElementById('boon-row');
    if (!row) return;
    const augCounts = {};
    for (const id of r.augments) augCounts[id] = (augCounts[id] || 0) + 1;
    const ids = Object.keys(augCounts);
    const chips = ids.map(id => {
      const a = augById(id);
      const n = augCounts[id];
      return `<span class="aug-chip aug-${a.tier === 'pris' ? 'pris' : a.tier}" data-logtip="${a.name} — ${a.desc}${n > 1 ? ` · stacks ×${n}` : ''}">${a.name}${n > 1 ? `<span class="aug-x">×${n}</span>` : ''}</span>`;   /* PT1.5: data-logtip — tappable on mobile */
    }).join('');
    row.innerHTML = ids.length
      ? `<div id="boon-pill" title="Eldritch Boons — open to read your drafted powers">${gi('sparkle')} ELDRITCH BOONS <span class="bp-count">×${r.augments.length}</span>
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
    }
    // raid party frame
    this.raid();
    this.syncPotionDock();   /* PT1.9: the satchel counts live with the HUD */
    layoutAugDock();   // PT2: keep the boon dock glued to the space outside the arena
  },
  /* PT1.9 — the raid satchel dock (top of the log tray): two flasks, live
     counts, gray-out at zero, one-time flash on a landing drop. The buttons
     carry a native title (desktop hover) rather than data-logtip: the shared
     tap-tooltip engine consumes taps on [data-logtip] surfaces, and a flask
     tap must DRINK — the canonical description rides on the pickup log lines
     instead (they are data-logtip), and a zero-benefit use is refused aloud. */
  syncPotionDock(pulse) {
    const dock = document.getElementById('potion-dock');
    if (!dock) return;
    const r = Run;
    for (const kind of ['hp', 'mp']) {
      const btn = dock.querySelector('[data-pt="' + kind + '"]');
      if (!btn) continue;
      const def = POTION_DEFS[kind];
      const n = (r && r.inv) ? (r.inv[kind] || 0) : 0;
      btn.innerHTML = `${gi(def.icon)}<span class="pt-n">x${n}</span>`;
      btn.classList.toggle('off', n <= 0);
      btn.title = def.tip();
      if (pulse && n > 0) { btn.classList.remove('flash'); void btn.offsetWidth; btn.classList.add('flash'); }
    }
    if (!dock._init) {
      dock._init = true;
      dock.addEventListener('click', ev => {
        const btn = ev.target.closest('[data-pt]');
        if (!btn || btn.classList.contains('off')) return;
        usePotion(btn.dataset.pt);
      });
    }
  },
  raid() {   // PT5: horizontal party HUD beside the event log — portraits, bars, DPS, abilities
    const r = Run; if (!r) return;
    const rail = document.getElementById('party-hud');
    if (!rail) return;
    let html = '';
    for (let s = 6; s >= 0; s--) html += this.raidCard(r, s);   // PT2: mirror the standing order — slot 7 (back) leftmost like on the field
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
    if (!id) return `<div class="ph-card empty" data-slot="${s}" data-s="${slotNum}" title="Slot ${slotNum} — empty (drag a member here)"></div>`;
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
      abBtn = `<div class="ph-ab hero" title="Quick taps swing on the press; hold past {{balance.charge_attack.arm_ms}} ms and the {{characters.hero.name}} raises his blade — release to unleash up to +200% damage at full charge, then a ${heroChargeCd()}s cooldown (base 90s; level &amp; boons trim it, Battle Fervor ticks it 2×).">${r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY'}</div>`;
    } else if (id === 'necro') {
      abBtn = m.dead
        ? `<div class="ph-ab${(m.summonCd || 0) > 0 ? ' off' : ''}" data-psumm="1" title="Re-summon the fallen companion (30s cooldown)">${(m.summonCd || 0) > 0 ? Math.ceil(m.summonCd) + 's' : gi('paw') + ' SUMMON'}</div>`
        : `<div class="ph-ab${spCd > 0 || manaLow ? ' off' : ''}" data-ab="necro" title="${sp.name}: ${sp.desc} — ${abilityCd(id, m)}s cooldown (base 90s; level & boons trim it)">${spCd > 0 ? Math.ceil(spCd) + 's' : (manaLow ? ' mana' : sp.icon)}</div>
           <div class="ph-swap${(!r.raid.petSwapCd || r.raid.petSwapCd <= 0) && petsAvailable().length > 1 ? '' : ' off'}" data-pswap="1" title="Swap companion (living pets only — 12s cooldown)">${gi('swap')}</div>`;
    } else if (sp) {
      abBtn = `<div class="ph-ab${spCd > 0 || manaLow || dead ? ' off' : ''}" data-ab="${id}" title="${sp.name}: ${sp.desc} — ${abilityCd(id, m)}s cooldown (base 90s; level & boons trim it)">${spCd > 0 ? Math.ceil(spCd) + 's' : (manaLow ? ' mana' : sp.icon)}</div>`;
    }
    return `<div class="ph-card${dead ? ' fallen' : ''}${(m.hurtT || 0) > 0 ? ' hurt' : ''}" data-rc="${id}" data-slot="${s}" title="${petName} — raid slot ${slotNum} · hold & drag to a new slot">
      <div class="ph-top">
        <img class="ph-face" data-bust="${(id === 'hero') ? 'player_idle_1' : (id === 'king') ? 'king_idle_1' : (id === 'archer') ? 'archer_idle_1' : (id === 'cleric') ? 'bard_idle_1' : (id === 'mage') ? 'mage_idle_1' : (id === 'engineer') ? 'engi_idle_1' : (id === 'necro') ? ((Run.raid.petType === 'golem') ? 'golem_idle_1' : (Run.raid.petType === 'wolf' ? 'wolf_idle_1' : 'pet_idle_1')) : ''}" src="${portrait}" alt="">
        <div class="ph-arrows">
          <div class="pa-btn${s >= 6 ? ' off' : ''}" data-mv="${id}" data-dir="1" title="Toward the back (slot 7)">◀</div>
          <div class="pa-btn${s <= 0 ? ' off' : ''}" data-mv="${id}" data-dir="-1" title="Toward the front (slot 1)">▶</div>
        </div>
      </div>
      <div class="ph-name"><b>${petName}</b><span class="ph-lvl">L${lvl}</span><span class="ph-slot">S${slotNum}</span></div>
      <div class="ph-bars">
        <div class="rb"><div class="rb-hp" style="transform:scaleX(${hpP})"></div></div>
        <div class="rb"><div class="rb-mp" style="transform:scaleX(${mpP})"></div></div>
      </div>
      <div class="ph-meta">
        <span style="color:{{theme.colors.wound}}">${Math.ceil(hp)}</span>
        <span style="color:{{theme.colors.mana}}">${Math.round(m.mana || 0)}</span>
        <span style="color:${isHealer ? '{{theme.colors.heal}}' : '{{theme.colors.coin}}'}">${dead ? gi('skull') : stat.toFixed(0) + ' ' + statLb}</span>
      </div>
      ${abBtn}
    </div>`;
  },
  /* PT3 bug fix: ally icons were full-body sprites squeezed into a square box,
     which clipped the heads off. Each portrait now renders a head-and-shoulders
     BUST (top ~52% of the sprite, centered on the head) — the face fills the box
     and nothing is cut off. Cached per sprite so it renders once. */
  _bustCache: {},
  /* PT2 fix: side-profile sprites keep their head far from the canvas center
     (the wolf faces right, head at x44-66 of 79) — a center-anchored bust crop
     beheaded it. Anchors are the measured head-center x per sprite; any
     sprite not listed keeps the old canvas-center crop. */
  BUST_HEAD_ANCHOR: { wolf_idle_1: 55 },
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
      const cx = (this.BUST_HEAD_ANCHOR[key] != null) ? this.BUST_HEAD_ANCHOR[key] : iw / 2;
      const boxW = Math.min(iw, Math.round(bustH * (48 / 48)));   // square bust window
      const sx = Math.max(0, Math.min(iw - boxW, Math.round(cx - boxW / 2)));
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
        meta[2].innerHTML = dead ? gi('skull') : stat.toFixed(0) + ' ' + (isHealer ? 'HPS' : 'DPS');
      }
      /* PT5: live ability-button state */
      const ab = card.querySelector('.ph-ab');
      if (ab) {
        if (id === 'hero') {
          ab.innerHTML = r.hero.chargeCd > 0 ? Math.ceil(r.hero.chargeCd) + 's' : gi('lightning') + ' READY';
          ab.title = `Hold click/touch — the {{characters.hero.name}} raises his blade; release to swipe. Up to +200% damage — then a ${heroChargeCd()}s cooldown (base 90s; level & boons trim it, Battle Fervor ticks it 2×).`;
          ab.classList.toggle('off', r.hero.chargeCd > 0 || r.hero.dead);
        } else if (id === 'necro') {
          const mm = r.allies.necro;
          if (mm.dead) {
            ab.innerHTML = (mm.summonCd || 0) > 0 ? Math.ceil(mm.summonCd) + 's' : gi('paw') + ' SUMMON';
            ab.classList.toggle('off', (mm.summonCd || 0) > 0);
          } else {
            const sp = SPECIALS.necro;
            const cd = mm.spCd || 0, low = (mm.mana || 0) < sp.mana;
            ab.innerHTML = cd > 0 ? Math.ceil(cd) + 's' : (low ? ' mana' : sp.icon);
            ab.classList.toggle('off', cd > 0 || low);
          }
          const sw = card.querySelector('.ph-swap');
          if (sw) sw.classList.toggle('off', mm.dead || (r.raid.petSwapCd || 0) > 0 || petsAvailable().length < 2);
        } else {
          const sp = SPECIALS[id]; if (!sp) continue;
          const cd = m.spCd || 0, low = (m.mana || 0) < sp.mana;
          ab.innerHTML = cd > 0 ? Math.ceil(cd) + 's' : (low ? ' mana' : sp.icon);
          ab.classList.toggle('off', cd > 0 || low || dead);
        }
      }
    }
  },
  runSettings() {   // PT5: in-run quick settings — full options live in the town Options tab
    const s = Meta.settings;
    const html = `
      <div class="p-5" style="width:360px;">
        <div class="font-display text-[15px] text-amber-200">${gi('gears')} QUICK SETTINGS</div>
        <div class="mt-3 flex flex-col gap-2">
          ${[['master','Master'],['music','Music'],['sfx','Effects']].map(([k, label]) => `
            <div class="flex items-center gap-3">
              <div class="text-[11px] w-16 text-stone-400">${label}</div>
              <input type="range" min="0" max="1" step="0.05" value="${s[k]}" data-vol="${k}" class="flex-1">
              <span class="font-mono2 text-[10px] w-8 text-right" id="qvol-${k}">${Math.round(s[k] * 100)}%</span>
            </div>`).join('')}
        </div>
        <div class="mt-3 pt-3" style="border-top:1px solid {{theme.colors.gold_frame@22}};">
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
        <div class="text-center mt-3"><button class="btn btn-gold btn-sm" id="qset-ok">Back to the fight</button></div>
      </div>`;
    this.openModal(html, true);
    document.querySelectorAll('[data-vol]').forEach(inp => inp.oninput = () => {
      Meta.settings[inp.dataset.vol] = +inp.value;
      document.getElementById('qvol-' + inp.dataset.vol).textContent = Math.round(inp.value * 100) + '%';
      AudioSys.applyVolumes(); AudioSys.play('gold', 0.8);
    });
    document.getElementById('qset-copy').onclick = async () => {
      const str = exportSave();
      document.getElementById('qset-savestr').value = str;
      try { await navigator.clipboard.writeText(str); this.toast('Save string copied to clipboard.', 'success'); }
      catch (e) { document.getElementById('qset-savestr').select(); this.toast('Clipboard blocked — string selected; copy it manually.', 'info'); }
    };
    document.getElementById('qset-exp').onclick = () => downloadSave();
    document.getElementById('qset-imp').onclick = e => {
      /* PT1 Phase 2: importing mid-run replaces the current game — arm first. */
      const b = e.currentTarget, v = document.getElementById('qset-savestr').value;
      const runLive = Run && !Run.endedBy;
      if (runLive && !b.dataset.armed) {
        b.dataset.armed = '1'; b.innerHTML = `${gi('warning')} Sure?`;
        this.toast('Import replaces your current run. Click Import again to confirm.', 'warning');
        setTimeout(() => { delete b.dataset.armed; b.innerHTML = `${gi('upload')} Import`; }, 2600);
        return;
      }
      delete b.dataset.armed; b.innerHTML = `${gi('upload')} Import`;
      if (v.trim()) { if (importSave(v)) setTimeout(() => this.closeModal(), 350); }
      else this.toast('Paste a save string into the box first.', 'info');
    };
    document.getElementById('qset-file').onchange = e => {
      const f = e.target.files && e.target.files[0]; if (!f) return;
      /* PT1 Phase 2: same mid-run confirm as the Import button; the pre-import
         backup in importSave() still protects a confirmed replace.           */
      if (Run && !Run.endedBy && !e.target.dataset.armed) {
        e.target.dataset.armed = '1'; e.target.value = '';
        this.toast('A save file import would replace your current run — pick the file again to confirm.', 'warning');
        setTimeout(() => { delete e.target.dataset.armed; }, 2600);
        return;
      }
      delete e.target.dataset.armed;
      const rd = new FileReader();
      rd.onload = () => { if (importSave(String(rd.result))) setTimeout(() => this.closeModal(), 350); };
      rd.readAsText(f);
    };
    document.getElementById('qset-ok').onclick = () => this.closeModal();
  },
  tickHud() {  // cheap, per-frame
    const r = Run; if (!r) return;
    this.raidTick();
    const cf = document.getElementById('combo-fill'), cn = document.getElementById('combo-num');
    if (r.combo > 0) {
      cf.style.transform = `scaleX(${clamp(r.comboT / r.calc.comboWindow, 0, 1)})`;
      cn.textContent = '×' + r.combo;
    } else { cf.style.transform = 'scaleX(0)'; cn.textContent = '×0'; }
  },
  goldPulse() {
    const g = document.getElementById('gold-pill');
    g.classList.remove('pulse'); void g.offsetWidth; g.classList.add('pulse');
  },
  hurtFlash() {
    const v = document.getElementById('hurt-vignette');
    v.style.opacity = 0.9;
    requestAnimationFrame(() => requestAnimationFrame(() => { v.style.opacity = 0; }));
  },
  bossBanner(floor, zone, major) {
    const b = document.createElement('div');
    b.className = 'banner-boss' + (zone ? ' zone' : (major ? ' major' : ''));
    const bn = bossNameOf(floor);
    b.textContent = zone
      ? `— ZONE BOSS · ${bn.toUpperCase()} —`
      : (major ? `— MAJOR BOSS · ${bn.toUpperCase()} —` : `— THE TYRANT OF FLOOR ${floor} —`);
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), zone ? 3300 : 2700);
  },
  zoneClearedBanner() {   // PT4: shown after the wave-20 Zone Boss falls, before the new level map
    const b = document.createElement('div');
    b.className = 'banner-zone';
    const zname = (typeof Bg !== 'undefined' && Bg.idx >= 0) ? Bg.cur().name : 'The depths';
    b.innerHTML = `<div class="bz-name">— ZONE CLEARED —</div>
      <div class="bz-sub">${zname} conquered · the next level awaits</div>`;
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), 3400);
    if (typeof AudioSys !== 'undefined') AudioSys.play('upgrade', 1.2);
  },
  biomeBanner(biome) {
    const b = document.createElement('div');
    b.className = 'banner-biome';
    b.innerHTML = `<div class="bb-name">— ${biome.name.toUpperCase()} —</div>
      <div class="bb-sub">${biome.sub}</div>`;
    document.getElementById('frame').appendChild(b);
    setTimeout(() => b.remove(), 3300);
  },

  /* ---------- toasts & log ---------- */
  toast(msg, kind) {
    const t = document.createElement('div');
    t.className = 'toast ' + (kind || '');
    t.innerHTML = msg;
    const root = document.getElementById('toast-root');
    root.appendChild(t);
    while (root.children.length > 4) root.firstChild.remove();
    setTimeout(() => { t.style.transition = 'opacity .4s'; t.style.opacity = 0; setTimeout(() => t.remove(), 420); }, 3400);
  },
