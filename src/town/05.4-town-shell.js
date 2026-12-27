  // [SEC-05.4] TOWN & GUILD · JS TOWN UI · town shell + rail tabs
  /* ---------- TOWN ---------- */
  town(tab) {
    document.getElementById('town').classList.add('open');
    document.getElementById('town').classList.remove('peek');
    document.getElementById('hud').style.display = 'none';
    this.closeModal();
    this.renderTab(tab || this._lastTownTab);
    AudioSys.music('music_menu');
    this.townHeader();
    syncMenuBar(); layoutMenuBar();   /* PT3: menu bar hides behind the full town rail */
  },
  townHeader() {
    document.getElementById('town-gold').textContent = fmt(Meta.wallet);
    document.getElementById('town-renown').textContent = fmt(Meta.renown);
  },
  renderTab(tab) {
    this._lastTownTab = tab;
    document.querySelectorAll('.tn-tab').forEach(t => t.classList.toggle('on', t.dataset.tab === tab));
    const body = document.getElementById('tn-body');
    const fn = { descend: this.tabDescend, forge: this.tabForge, tavern: this.tabTavern,
                 market: this.tabMarket, ventures: this.tabVentures, records: this.tabRecords,
                 settings: this.tabSettings }[tab];
    body.innerHTML = fn ? fn.call(this) : '';
    body.scrollTop = 0;
    if (tab === 'market') this.mountMarket();
    if (tab === 'settings') this.mountSettings();
    if (tab === 'tavern') this.mountTavern();
  },

  tabDescend() {
    const perksOn = Object.entries(Meta.perks).filter(([k, v]) => v).map(([k]) => PERKS.find(p => p.id === k).icon + ' ' + PERKS.find(p => p.id === k).name);
    const buffs = Meta.nextRunBuffs.map(b => { const d = TOWN_BUFFS[typeof b === 'string' ? b : b.id] || b; return `<span class="buff-chip">${d.icon} ${d.name} — ${d.desc} (first minutes)</span>`; }).join(' ');
    /* PT1.1: a live raid behind a town peek is as resumable as a parked
       snapshot — the Delve tab must never offer a progress-destroying fresh
       DESCEND while the raid waits (the [SEC-16] handler resumes it). */
    const live = !this._snapshot && Run && !Run.endedBy ? Run : null;
    const resume = this._snapshot ? `
      <div class="mt-4 p-3 rounded-lg flex items-center justify-between" style="background:#0c4a6e33;border:1px solid #0284c766;">
        <div class="text-[12px]"><b class="text-sky-300">Delve in progress</b> — resume at <b>Floor ${this._snapshot.floor}</b> with ${fmt(this._snapshot.gold)} gold.</div>
        <div class="flex gap-2"><button class="btn btn-sm" id="abandon-run">Abandon</button></div>
      </div>`
      : live ? `
      <div class="mt-4 p-3 rounded-lg flex items-center justify-between" style="background:#0c4a6e33;border:1px solid #0284c766;">
        <div class="text-[12px]"><b class="text-sky-300">The raid waits behind you</b> — resume at <b>Floor ${live.floor}</b> · Phase ${Math.min(live.phase, 10)}/10 with ${fmt(live.gold)} gold.</div>
      </div>` : '';
    return `
    <div class="fade-in" style="max-width:560px;margin:0 auto;">
      <div class="font-display text-center" style="font-size:26px;color:var(--gold-soft);letter-spacing:.08em;">THE GUILD TAVERN</div>
      <div class="text-center text-[11px] text-stone-500 mt-1">at the mouth of the Tyrant's depths · ${GAME.version}</div>
      <div class="mt-5 p-4 rounded-xl text-center" style="background:linear-gradient(180deg,#241a10,#151009);border:1px solid rgba({{theme.colors.gold_deep|rgb}},0.27);">
        <div class="text-[13px] text-stone-300">Gold pouch: <b class="text-amber-200 font-mono2">${fmt(Meta.wallet)}</b> ·
          Renown: <b class="text-amber-200 font-mono2">${fmt(Meta.renown)}</b> · Best floor: <b class="text-red-300 font-mono2">${Meta.stats.bestFloor || 1}</b></div>
        <div class="flex flex-wrap justify-center gap-1.5 mt-3">${perksOn.map(p => `<span class="aug-chip aug-gold">${p}</span>`).join('') || '<span class="text-[11px] text-stone-500">No renown perks yet — fall heroically, then visit the Forge.</span>'}</div>
        ${buffs ? `<div class="mt-3 text-[11px] text-emerald-300">Tavern luck on your side:</div><div class="flex flex-wrap justify-center gap-1.5 mt-1">${buffs}</div>` : ''}
      </div>
      ${resume}
      <div class="text-center mt-6">
        <button class="btn btn-gold" id="btn-descend" style="font-size:17px;padding:14px 38px;font-family:'{{theme.fonts.display}}',serif;letter-spacing:.1em;">
          ${(this._snapshot || live) ? gi('swords') + ' RESUME THE DELVE' : gi('swords') + ' DESCEND'}</button>
        <div class="text-[11px] text-stone-500 mt-2">Runs are saved between floors. Death banks Renown &amp; part of your gold.</div>
        <button class="btn btn-ghost btn-sm mt-3" id="btn-howto">${gi('book')} How to play</button>
      </div>
    </div>`;
  },

  tabForge() {
    return `
    <div class="fade-in" style="max-width:720px;margin:0 auto;">
      <div class="tn-title font-display">${gi('anvil')} FORGE OF RENOWN</div>
      <div class="text-[11px] text-stone-500 mb-3">Permanent power, bought with Renown. Survives every death. You hold <b class="text-amber-200 font-mono2">${fmt(Meta.renown)}</b> ${gi('trophy')}</div>
      <div class="grid grid-cols-2 gap-2">
        ${PERKS.map(p => {
          const rank = Meta.perks[p.id] || 0, maxed = rank >= p.ranks;
          const cost = Math.round(p.cost * Math.pow(1.6, rank));
          const afford = Meta.renown >= cost && !maxed;
          return `<div class="perk-card ${maxed ? 'maxed' : ''}">
            <div class="flex items-center gap-2">
              <span class="text-[18px]">${p.icon}</span>
              <div class="flex-1"><div class="text-[12px] font-semibold">${p.name}</div>
              <div class="text-[10px] text-stone-400">${p.desc}</div></div>
              <div>${Array.from({length: p.ranks}, (_, i) => `<span class="rank-dot ${i < rank ? 'on' : ''}"></span>`).join('')}</div>
            </div>
            <div class="mt-2 text-right">
              ${maxed ? '<span class="text-[10px] text-emerald-400 font-bold">MASTERED</span>'
                : `<button class="btn ${afford ? 'btn-gold' : ''} btn-sm" data-perk="${p.id}" ${afford ? '' : 'disabled'}>${gi('trophy')} ${fmt(cost)}</button>`}
            </div></div>`;
        }).join('')}
      </div>
    </div>`;
  },

  mountForge() {},

