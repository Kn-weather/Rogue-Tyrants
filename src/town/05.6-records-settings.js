  // [SEC-05.6] TOWN & GUILD · JS RECORDS/SETTINGS · records, settings, welcome back
  /* ---------- RECORDS ---------- */
  /* PT1.10 — the achievement shelf: the eight launch milestones, one unlock
     each, forever. Unlocked slots read gold-lit with the unlock date; locked
     slots stay dimmed but named and DESCRIBED — the pursuit list is visible
     from the first delve. The chassis is the trophy grid's (.tr-slot). */
  achvShelf() {
    const owned = (Meta.achievements || {});
    const list = (typeof ACHIEVEMENTS !== 'undefined') ? ACHIEVEMENTS : [];
    let slots = '';
    for (const a of list) {
      const ts = owned[a.id];
      const date = ts ? new Date(ts).toISOString().slice(0, 10) : '';
      slots += `<div class="tr-slot${ts ? ' owned' : ''}" title="${a.name} — ${a.desc}">
        <span class="tr-ic">${gi(a.icon)}</span>
        <span class="tr-nm">${a.name}</span>
        <span class="tr-sub">${ts ? `${a.desc} · ${date}` : a.desc}</span>
      </div>`;
    }
    const total = list.length, have = Object.keys(owned).length;
    return `<div class="mt-4">
      <div class="font-display text-[13px] text-amber-200 mb-1">${gi('medal')} ACHIEVEMENTS — ${have} / ${total}</div>
      <div class="trophy-grid">${slots}</div>
      <div class="text-[10px] text-zinc-600 mt-1">Milestones of the saga — each unlocks exactly once, forever, and is announced in the combat log.</div>
    </div>`;
  },
  /* PT1.9 — the trophy shelf: twelve slots (Major + Zone Boss of each of the
     six biomes), one claim per boss, forever. Owned slots carry the claim
     date; unclaimed slots read dimmed with the boss's name — the collection
     is visible from the first delve, the kill dates tell the saga. */
  trophyShelf() {
    const owned = (Meta.trophies || {});
    const nBi = (typeof BIOME_BOSSES !== 'undefined') ? BIOME_BOSSES.length : 6;
    let slots = '';
    for (let bi = 0; bi < nBi; bi++) {
      for (const kind of ['major', 'zone']) {
        const ts = owned[trophyKeyOf(kind, bi)];
        const name = (kind === 'major') ? BIOME_BOSSES[bi].major : BIOME_BOSSES[bi].zone;
        const kindLabel = (kind === 'major') ? 'Major Boss' : 'Zone Boss';
        const biome = (typeof BIOMES !== 'undefined' && BIOMES[bi]) ? BIOMES[bi].name : '';
        const date = ts ? new Date(ts).toISOString().slice(0, 10) : 'unclaimed';
        slots += `<div class="tr-slot${ts ? ' owned' : ''}">
          <span class="tr-ic">${gi('trophy')}</span>
          <span class="tr-nm">${name}</span>
          <span class="tr-sub">${kindLabel} · ${biome} · ${date}</span>
        </div>`;
      }
    }
    const total = nBi * 2, have = Object.keys(owned).length;
    return `<div class="mt-4">
      <div class="font-display text-[13px] text-amber-200 mb-1">${gi('trophy')} TROPHY SHELF — ${have} / ${total}</div>
      <div class="trophy-grid">${slots}</div>
      <div class="text-[10px] text-zinc-600 mt-1">Each biome's Major and Zone Boss pays its trophy exactly once — forever, across every delve.</div>
    </div>`;
  },
  tabRecords() {
    const s = Meta.stats;
    return `
    <div class="fade-in" style="max-width:640px;margin:0 auto;">
      <div class="tn-title font-display">${gi('scroll')} RECORDS OF THE GROVE</div>
      ${Meta.legacy.imported ? `<div class="mt-3 p-3 rounded-lg text-[12px]" style="background:rgba({{theme.colors.gold_deep|rgb}},0.13);border:1px solid rgba({{theme.colors.gold_deep|rgb}},0.33);">
        ${gi('castle')} <b>Legacy of the Tavern</b> — your hero from <i>Critical Elements: Tavern &amp; Tyrants</i> answered the call, carrying <b class="text-amber-200 font-mono2">${fmt(Meta.legacy.renown)}</b> Renown.</div>` : ''}
      <div class="grid grid-cols-3 gap-2 mt-3">
        ${[['Runs', s.totalRuns], ['Best floor', s.bestFloor || '—'], ['Foes slain', s.totalKills],
           ['Critical hits', s.totalCrits], ['Fumbles', s.totalFumbles], ['Gold earned', fmt(s.totalGold)],
           ['Renown earned', fmt(s.totalRenown)], ['Legend ×', legendMult().toFixed(2)], ['Version', GAME.version]]
          .map(([k, v]) => `<div class="stat4 flex justify-between"><span class="text-stone-500">${k}</span><b>${v}</b></div>`).join('')}
      </div>
      ${this.achvShelf()}
      ${this.trophyShelf()}
      <div class="mt-4">
        <div class="font-display text-[13px] text-amber-200 mb-1">Recent delves</div>
        <div class="flex flex-col gap-1">
        ${Meta.history.length ? Meta.history.map(h => `
          <div class="stat4 flex justify-between">
            <span>${h.endedBy === 'death' ? gi('skull') : gi('tent')} Floor ${h.floor}</span>
            <span>${h.kills} slain · ${gi('trophy')}${fmt(h.renown)} · ${gi('coin')}${fmt(h.gold)}</span>
          </div>`).join('') : '<div class="text-[11px] text-stone-500">No delves yet. The depths await.</div>'}
        </div>
      </div>
      <div class="mt-4 text-[10px] text-zinc-600 leading-relaxed">
        ${GAME.name} · ${GAME.version}<br>
        Built on the <b>${GAME.templateCredit}</b> (pixel art, audio, upgrade-curve DNA).<br>
        A standalone sibling of <i>Critical Elements: Tavern &amp; Tyrants</i>.
      </div>
    </div>`;
  },

  /* ---------- SETTINGS ---------- */
  tabSettings() {
    const s = Meta.settings;
    return `
    <div class="fade-in" style="max-width:520px;margin:0 auto;">
      <div class="tn-title font-display">${gi('gears')} OPTIONS</div>
      <div class="mt-3 flex flex-col gap-3">
        <div class="perk-card">
          <div class="text-[12px] font-semibold mb-2">${gi('speaker')} Audio</div>
          ${[['master','Master'],['music','Music'],['sfx','Effects']].map(([k, label]) => `
            <div class="flex items-center gap-3 mb-1.5">
              <div class="text-[11px] w-16 text-stone-400">${label}</div>
              <input type="range" min="0" max="1" step="0.05" value="${s[k]}" data-vol="${k}" class="flex-1">
              <span class="font-mono2 text-[10px] w-8 text-right" id="vol-${k}">${Math.round(s[k] * 100)}%</span>
            </div>`).join('')}
        </div>
        <div class="perk-card">
          <div class="text-[12px] font-semibold mb-2">${gi('grad')} Tutorial</div>
          <label class="flex items-center gap-2 text-[11px] text-stone-300 cursor-pointer">
            <input type="checkbox" id="set-tut" ${s.tutorial ? 'checked' : ''}> Show the guide during delves</label>
          <button class="btn btn-ghost btn-xs mt-2" id="set-tutreset">Replay tutorial</button>
        </div>
        <div class="perk-card">
          <div class="text-[12px] font-semibold mb-2">${gi('floppy')} Save</div>
          <div class="flex gap-2"><button class="btn btn-sm" id="set-export">Export save string</button>
          <button class="btn btn-sm" id="set-import">Import save string</button>
          <button class="btn btn-sm" id="set-restore">Restore Backup</button></div>
          <div class="text-[10px] text-zinc-600">PT1: importing first backs up your current save — Restore Backup undoes an import.</div>
          <textarea id="set-savestr" class="w-full mt-2 font-mono2 text-[10px] p-2 rounded bg-black/40 border border-zinc-700" rows="3" placeholder="save string appears / paste here"></textarea>
          <div class="flex gap-2 mt-2">
            <button class="btn btn-ghost btn-xs" id="set-copy" title="Copy the save string to the clipboard">${gi('copy')} Copy to clipboard</button>
            <label class="btn btn-ghost btn-xs" title="Load a save file from disk">${gi('folder')} Open file<input type="file" id="set-file" accept=".txt" style="display:none;"></label>
          </div>
          <button class="btn btn-blood btn-sm mt-2" id="set-reset">${gi('warning')} Hard reset (wipe everything)</button>
        </div>
        <div class="perk-card">
          <div class="text-[12px] font-semibold mb-2">${gi('chart')} Dev — diagnostics &amp; logs</div>
          <div class="flex gap-2 flex-wrap">
            <button class="btn btn-sm" id="dev-console">${gi('scroll')} Dev console</button>
            <button class="btn btn-sm" id="dev-perf">${gi('chart')} ${DEV.perfOn() ? 'Hide' : 'Show'} perf overlay</button>
          </div>
          <div class="text-[10px] text-zinc-600 mt-1">The console logs <b>version</b>, info, warnings and errors — export the log, dump the save, or copy diagnostics (the log + a settings digest). The perf overlay (FPS + memory, plus a friends · foes · coins census) floats slightly transparent over the game — drag it anywhere; it stays through delve and menus until toggled off.</div>
        </div>
        <div class="text-[10px] text-zinc-600">Version badge: <b>${GAME.version}</b> · auto-saves every 10s and between floors.</div>
      </div>
    </div>`;
  },
  /* The dev console ([SEC-17]) — a filterable, exportable view of DEVLOG
     (version / info / warning / error), plus the DEV-PT0.3 pair: a save
     dump beside Export and copy diagnostics (the log + a settings digest,
     one clipboard text — falling back to a file when the clipboard is
     blocked). While open it refreshes itself; the interval steps down
     the moment its panel leaves the DOM, so the closed console costs
     nothing. */
  devConsole() {
    const CLS = { version: 'text-emerald-300', info: 'text-stone-300', warning: 'text-amber-300', error: 'text-red-400' };
    const TAG = { version: 'VERS', info: 'INFO', warning: 'WARN', error: 'ERRO' };
    let filter = 'all';
    const linesBox = () => document.getElementById('devlog-lines');
    const render = () => {
      if (!linesBox()) return;
      const counts = {};
      for (const l of DEVLOG.all()) counts[l.level] = (counts[l.level] || 0) + 1;
      document.getElementById('devlog-counts').textContent =
        `${counts.version || 0}v · ${counts.info || 0}i · ${counts.warning || 0}w · ${counts.error || 0}e`;
      const rows = DEVLOG.all().filter(l => filter === 'all' || l.level === filter).slice(-250).reverse();
      linesBox().innerHTML = rows.length ? rows.map(l =>
        `<div class="font-mono2 text-[10px] leading-relaxed ${CLS[l.level]}"><span class="text-zinc-600">${l.at.slice(11, 19)}</span> <b>${TAG[l.level]}</b> ${l.msg}</div>`).join('')
        : '<div class="text-[11px] text-stone-500">No entries at this level yet.</div>';
    };
    const html = `
      <div class="p-5" style="width:620px;max-width:92vw;">
        <div class="font-display text-[15px] text-amber-200">${gi('scroll')} DEV CONSOLE <span id="devlog-counts" class="text-[10px] text-stone-500 font-mono2"></span></div>
        <div class="flex gap-1 mt-2 flex-wrap">
          ${['all', 'version', 'info', 'warning', 'error'].map(f =>
            `<button class="btn btn-ghost btn-xs" data-devlog-f="${f}">${f === 'all' ? 'All' : f}</button>`).join('')}
          <span class="flex-1"></span>
          <button class="btn btn-ghost btn-xs" id="devlog-export">${gi('download')} Export</button>
          <button class="btn btn-ghost btn-xs" id="devlog-savedump" title="Write the current save to a timestamped .txt — the export string; Open file reads it straight back">${gi('floppy')} Save dump</button>
          <button class="btn btn-ghost btn-xs" id="devlog-diag" title="Copy the whole diagnostics bundle — the settings digest plus every log entry — to the clipboard">${gi('copy')} Copy diagnostics</button>
          <button class="btn btn-ghost btn-xs" id="devlog-clear">${gi('xmark')} Clear</button>
        </div>
        <div id="devlog-lines" class="mt-2 rounded-lg bg-black/50 border border-zinc-700 p-2" style="height:300px;overflow-y:auto;"></div>
        <div class="text-[10px] text-zinc-600 mt-1">${GAME.name} ${GAME.version} — the last 500 entries persist for the session. Export writes a timestamped .txt; Save dump writes the save; Copy diagnostics puts the digest + log on the clipboard.</div>
      </div>`;
    this.openModal(html, true);
    const wire = () => {
      document.querySelectorAll('[data-devlog-f]').forEach(b => b.onclick = () => {
        filter = b.dataset.devlogF;
        document.querySelectorAll('[data-devlog-f]').forEach(x => x.classList.toggle('btn-gold', x === b));
        render();
      });
      document.getElementById('devlog-export').onclick = () => this.devLogExport();
      document.getElementById('devlog-savedump').onclick = () => this.devSaveDump();
      document.getElementById('devlog-diag').onclick = () => this.devDiagCopy();
      document.getElementById('devlog-clear').onclick = () => { DEVLOG.clear(); render(); };
    };
    wire();
    const tick = setInterval(() => {
      if (!linesBox()) { clearInterval(tick); return; }   /* the modal closed: stop refreshing */
      render();
    }, 700);
    render();
  },
  /* The log export ([SEC-17]) — a plain-text file: one line per entry, the
     version banner first, safe even when the log is empty. */
  devLogExport() {
    const text = [`${GAME.name} ${GAME.version} — dev log export`,
                  `exported ${new Date().toISOString()}`, ''].concat(DEVLOG.all().map(l => `${l.at} [${l.level}] ${l.msg}`)).join('\n');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }));
    a.download = `rogue-tyrants-devlog-${new Date().toISOString().replace(/[:T]/g, '-').slice(0, 19)}.txt`;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    DEVLOG.info('log exported: ' + a.download);
    this.toast('Dev log exported.', 'success');
  },
  /* DEV-PT0.3 — the save dump beside Export: the current profile written
     to a real file through the same [SEC-11] path the quick-settings File
     button uses (downloadSave — the export string, timestamped). The file
     is exactly what Settings → Open file reads back: dump → open → import
     round-trips without a text edit in between. */
  devSaveDump() {
    if (typeof downloadSave !== 'function') { DEVLOG.warn('save dump: downloadSave is not on this page.'); this.toast('Save dump unavailable.', 'danger'); return; }
    downloadSave();
    DEVLOG.info('save dumped to file — the export string (importable via Settings → Open file).');
    this.toast('Save written to a timestamped .txt.', 'success');
  },
  /* DEV-PT0.3 — copy diagnostics: one clipboard bundle — the settings digest
     (the runtime census of every settings surface, [SEC-17]) plus the whole
     log under a version banner. A blocked clipboard (headless, older
     browsers, permissions) degrades to the same bundle as a downloaded file
     — the diagnostics always leave the page one way or the other. */
  async devDiagCopy() {
    const text = (typeof devDiagnostics === 'function') ? devDiagnostics() : (GAME.name + ' ' + GAME.version + ' — diagnostics unavailable.');
    let copied = false;
    try { await navigator.clipboard.writeText(text); copied = true; } catch (e) {}
    if (copied) {
      DEVLOG.info(`diagnostics copied to clipboard (${text.length} chars — the settings digest + the log).`);
      this.toast('Diagnostics copied — settings digest + log.', 'success');
    } else {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }));
      a.download = `rogue-tyrants-diagnostics-${new Date().toISOString().replace(/[:T]/g, '-').slice(0, 19)}.txt`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
      DEVLOG.info(`clipboard blocked — diagnostics downloaded instead (${text.length} chars).`);
      this.toast('Clipboard blocked — diagnostics downloaded as a file.', 'info');
    }
  },
  mountSettings() {
    document.querySelectorAll('[data-vol]').forEach(inp => inp.oninput = () => {
      Meta.settings[inp.dataset.vol] = +inp.value;
      document.getElementById('vol-' + inp.dataset.vol).textContent = Math.round(inp.value * 100) + '%';
      AudioSys.applyVolumes(); AudioSys.play('gold', 0.8);
    });
    document.getElementById('set-tut').onchange = e => { Meta.settings.tutorial = e.target.checked; };
    document.getElementById('set-tutreset').onclick = () => { Meta.settings.tutorial = true; Meta.settings.tutorialStep = 0; this.toast('Tutorial will replay next delve.', 'info'); };
    document.getElementById('set-export').onclick = () => { document.getElementById('set-savestr').value = exportSave(); document.getElementById('set-savestr').select(); };
    document.getElementById('set-import').onclick = e => {
      /* PT1 Phase 2: armed two-step when a run is live (retreat/wipe idiom).  */
      const b = e.currentTarget, v = document.getElementById('set-savestr').value;
      if (Run && !Run.endedBy && !b.dataset.armed) {
        b.dataset.armed = '1'; b.textContent = 'Sure? Import replaces the run';
        this.toast('Import replaces your current run. Click again to confirm.', 'warning');
        setTimeout(() => { delete b.dataset.armed; b.textContent = 'Import save string'; }, 2600);
        return;
      }
      delete b.dataset.armed; b.textContent = 'Import save string';
      if (v.trim()) importSave(v);
    };
    document.getElementById('set-restore').onclick = e => {
      /* PT1 Phase 2: restore the pre-import backup (armed, like the wipe).    */
      const b = e.currentTarget;
      if (b.dataset.armed) { delete b.dataset.armed; b.textContent = 'Restore Backup'; restoreBackup(); }
      else {
        b.dataset.armed = '1'; b.textContent = 'Click again to RESTORE';
        setTimeout(() => { delete b.dataset.armed; b.textContent = 'Restore Backup'; }, 2500);
      }
    };
    document.getElementById('set-copy').onclick = async () => {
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
    document.getElementById('dev-console').onclick = () => this.devConsole();
    document.getElementById('dev-perf').onclick = e => {
      DEV.perfToggle();
      e.currentTarget.innerHTML = `${gi('chart')} ${DEV.perfOn() ? 'Hide' : 'Show'} perf overlay`;
    };
    document.getElementById('set-reset').onclick = e => {
      const b = e.target;
      if (b.dataset.armed) { hardReset(); }
      else { b.dataset.armed = '1'; b.innerHTML = `${gi('warning')} Click again to WIPE`; setTimeout(() => { delete b.dataset.armed; b.innerHTML = `${gi('warning')} Hard reset (wipe everything)`; }, 2500); }
    };
  },

  /* ---------- WELCOME BACK ---------- */
  welcomeBack(gold, hours) {
    const html = `
      <div class="p-6 text-center" style="width:400px;">
        <div class="font-display" style="font-size:18px;color:var(--gold-soft);">${gi('beer')} WELCOME BACK, ADVENTURER</div>
        <div class="text-[12px] text-stone-400 mt-2">While you were away (${hours.toFixed(1)}h), the tavern kept the coin flowing:</div>
        <div class="my-4"><span class="wb-gold">+${fmt(gold)}</span> <span class="text-[11px] text-amber-200">${gi('coin')} GOLD</span></div>
        <div class="text-[10px] text-stone-500">Offline earnings cap: ${offlineCapH()}h at ${Math.round(offlineEff() * 100)}% efficiency · income ${goldPerSec().toFixed(1)}/s</div>
        <button class="btn btn-gold mt-4" id="wb-ok">Collect</button>
      </div>`;
    this.openModal(html);
    document.getElementById('wb-ok').onclick = () => {
      Meta.wallet += gold; this.townHeader(); saveGame(false); this.closeModal();
    };
  },

  howto() {
    const html = `
      <div class="p-5" style="width:560px;">
        <div class="font-display text-[15px] text-amber-200">${gi('book')} HOW TO DELVE</div>
        <ol class="text-[12px] text-stone-300 mt-3 space-y-1.5 list-decimal list-inside leading-relaxed">
          <li><b>Click monsters</b> to attack. Every click rolls a d20 — the roll flavors your damage. The <b>left menu bar</b> is always available — peek at the Forge, Tavern, Market, Guild or Records mid-run (the raid pauses), mute, or open Options for save copy/import/export.</li>
          <li><b>Natural 20</b> = critical hit (×5 damage!). <b>Natural 1</b> = fumble: brief stun, combo lost.</li>
          <li><b>10 phases per floor.</b> Phase 10 is the floor's <b>Tyrant</b> — kill it to clear the floor.</li>
          <li>After each Tyrant: take an <b>Eldritch Boon</b> (1 of 3), then shop the <b>Dungeon Merchant</b>.</li>
          <li>Slaying foes scatters <b>gold coins</b> — they bounce, then fly to you. Spend at the merchant.</li>
          <li>Some "chests" bite: a <b>Mimic</b> — a blood-tinted chest that walks — lumbers in with the wave. Slay it to claim the hoard it swallowed (same gold as a chest). Your {{characters.engineer.role}} and companion turn on it automatically once the ordinary foes are down.</li>
          <li><b>Every biome fields its own monsters</b> — the depths change face every 20 floors, each with its own Tyrants: the <b>Major Boss</b> at the biome's midpoint, the <b>Zone Boss</b> at its floor-20 finale (each a dedicated model — no recolored stand-ins). Rarely a wave's first foe rises as the biome's <b>elite champion</b> (gold-trimmed bar, an aura in the biome's own color): tougher, richer, worth the trouble.</li>
          <li><b>Potions &amp; trophies.</b> Bosses drop <b>potions</b> into the raid satchel — the floor Tyrants sometimes, the <b>Major</b> and <b>Zone</b> Bosses always — up to {{balance.inventory.stack_max}} of each per delve. The two flasks above the combat log drink for the whole raid: <b>health</b> restores half of every living member's HP, <b>mana</b> half of their mana. Unused potions are lost when the delve ends — but the <b>trophies</b> are forever: each biome's Major and Zone Boss pays its trophy exactly once, and the shelf lives in <b>Records</b>.</li>
          <li><b>Achievements.</b> The saga's milestones — the first Tyrant felled, biomes cleared, the full company fielded, the {{characters.cleric.role}}'s raise, Floor 50 — unlock <b>exactly once, forever</b>, announced in the combat log and shelved in <b>Records</b> with their dates.</li>
          <li>Raid with a party of five plus a <b>companion</b>: the <b>{{characters.king.role}}</b> ({{specials.king.name}}), <b>{{characters.archer.role}}</b> ({{specials.archer.name}}), <b>{{characters.cleric.role}}</b> ({{specials.cleric.name}} &amp; resurrection), <b>{{characters.mage.role}}</b> ({{specials.mage.name}}), <b>{{characters.engineer.role}}</b> ({{specials.engineer.name}}, bombs chests). <b>Companions are bought at the Dungeon Merchant</b> — {{pets.wolf.name}} ({{characters.hero.name}} L2), {{pets.golem.name}} ({{characters.engineer.role}} L3), {{pets.phantom.name}} ({{characters.hero.name}} L4 + Necromancy) — then summoned &amp; swapped with the ⇄ on the pet card.</li>
          <li><b>Quick taps swing the instant you press.</b> <b>Hold</b> past {{balance.charge_attack.arm_ms}} ms — <b>the {{characters.hero.name}} raises his blade and holds</b> — then release to swipe: up to +200% damage at full charge (the MAX! flare) and a wider crit range. An interrupted hold (stun, tab change) cancels safely.</li>
          <li>Foes fight the raid line <b>slot by slot</b> — move members with ◀ ▶, or <b>click-hold-drag a card</b> to a new slot. If the {{characters.hero.name}} falls, the party fights on: a living <b>{{characters.cleric.role}} raises the fallen at the next floor</b> for 100% of their mana. No {{characters.cleric.role}} standing? The raid is lost.</li>
          <li>Class abilities share a <b>90s base cooldown</b>, trimmed by the wielder's level, the <b>Battle Cadence</b> / <b>Quickened Sigils</b> boons and the <b>Battle Fervor</b> tavern buff. Those are your <b>active</b> abilities — you press the button. <b>Passives</b> (like the {{characters.cleric.role}}'s oath — she raises the fallen at each floor, then heals again only at full mana) trigger on their own when their condition is met.</li>
          <li><b>Mana is the raid's breath.</b> Every ally attack spends it; the bar refills on its own — and <b>faster while hastened</b> (Quickdraw, <b>Action Economy</b>, <b>Battle Hymn</b>): a sped-up unit swings <i>and</i> recovers faster, so attack-speed boons always pay in full. The real mana decisions are the big spends — each class ability costs a chunk of its wielder's bar, the {{characters.cleric.role}}'s resurrection drains hers to zero, and the {{characters.hero.name}}'s crit boons (<b>Crit Fireball</b> splash, <b>Vampiric Essence</b> heal) drink his.</li>
          <li><b>Between phase 9 and the Tyrant</b> the <b>Dungeon Master</b> blocks the corridor — his <b>d20 checks</b> pay loot, buffs and heals when you beat the DC.</li>
          <li><b>Attributes — STR, DEX, CON, CHA</b> (10–20). At your <b>first Dungeon Master meeting</b> you forge the build with <b>8 points</b>; every <b>even hero level</b> first reached pays <b>+1 more</b> (max 20 in a lifetime — not every score can be maxed). STR lifts click damage, DEX the crit range, CON max HP, CHA shop prices — and each check rolls the attribute it names. Spend at the DM's sheet; unspent points wait for his next visit.</li>
          <li>The <b>combat log</b> (bottom-left, with the run clock) narrates the delve: every <b>buff</b> lands with its <b>effect, duration and source</b> and calls out when it <b>wears off</b>; every <b>boon</b> is logged with its <b>effect and stack count</b>. <b>Tap any buff chip or marked log line</b> — desktop or phone — to read exactly what it does.</li>
          <li>A <b>golden d20</b> sometimes drifts by. Click it. Trust me.</li>
          <li><b>The raid fails only if the {{characters.hero.name}} dies with no living {{characters.cleric.role}}</b> — Renown and part of your gold persist in the Guild Tavern forever.</li>
        </ol>
        <div class="text-center mt-4"><button class="btn btn-gold btn-sm" id="ht-ok">To the depths!</button></div>
      </div>`;
    this.openModal(html, true);
    document.getElementById('ht-ok').onclick = () => this.closeModal();
  },
};

