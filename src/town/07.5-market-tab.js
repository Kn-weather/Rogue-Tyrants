  // [SEC-07.5] MARKET & ECONOMY · JS MARKET TAB · fighter market tab + ledger
  /* ---------- MARKET ---------- */
  tabMarket() {
    const m = ensureMarket();
    const port = m.fighters.reduce((s, f) => s + f.owned * f.price, 0);
    const rankOf = f => [...m.fighters].sort((a, b) => b.price - a.price).indexOf(f) + 1;
    return `
    <div class="fade-in" style="max-width:900px;margin:0 auto;">
      <div class="mkt-panel">
        <div class="mp-title"><span>${gi('chart')} FIGHTER MARKET — TAVERN BRAWL STOCKS</span>
          <span class="text-[10px] font-mono2" style="color:{{theme.colors.muted}};">Ticks every ${MARKET_TICK}s</span></div>
        <div class="text-[11px] text-stone-500 mt-1">Back shares in pit brawlers. Bouts pay purses to shareholders; prices swing with wins and losses.</div>
        <div class="grid grid-cols-3 gap-2 mt-3">
          <div class="mkt-tile"><div class="mt-label">Wallet</div><div class="mt-value" style="color:{{theme.colors.gold_soft}};">${fmt(Meta.wallet)}</div></div>
          <div class="mkt-tile"><div class="mt-label">Portfolio</div><div class="mt-value" style="color:{{theme.colors.mana}};">${fmt(port)}</div></div>
          <div class="mkt-tile"><div class="mt-label">Next bout</div><div class="mt-value" style="color:{{theme.colors.coin}};" id="mkt-bout-t">${Math.ceil((m.nextBoutAt - now()) / 1000)}s</div></div>
        </div>
      </div>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 mt-3" id="mkt-rows">
        ${m.fighters.map((f, i) => this.marketRow(f, i, rankOf(f))).join('')}
      </div>
      <div class="mkt-wire mt-3">
        <div class="mw-title">${gi('book', 'gi-12')} Tavern Brawl Wire</div>
        <div class="flex flex-col gap-0.5 text-[11px]" id="mkt-log">${m.log.slice(0, 4).map(l => `<div>${l}</div>`).join('')}</div>
      </div>
    </div>`;
  },
  marketRow(f, i, rank) {
    const last = f.hist.length > 1 ? f.price - f.hist[f.hist.length - 2] : 0;
    const chg = f.hist.length > 1 ? (f.price / f.hist[0] - 1) * 100 : 0;
    const badge = rank <= 2 ? 'top' : rank <= 4 ? 'mid' : 'low';
    const arrow = last > 0 ? '▲' : last < 0 ? '▼' : '—';
    return `<div class="mkt-card ${f.owned > 0 ? 'held' : ''}">
      <div class="flex items-center justify-between gap-2">
        <div class="min-w-0">
          <div class="flex items-center gap-1.5">
            <span class="font-bold text-[12px] text-stone-100 truncate">${FDEF[f.id].name}</span>
            <span class="rank-badge ${badge}">#${rank}</span>
            ${f.streak > 1 ? `<span class="text-[9px] font-bold flex items-center" style="color:{{theme.colors.damage}};">${gi('flame', 'gi-12')}${f.streak}</span>` : ''}
          </div>
          <div class="text-[10px] text-stone-500 mt-0.5">${f.wins}W–${f.losses}L · Price <strong class="font-mono2" style="color:{{theme.colors.gold_soft}};">${fmt(f.price)}</strong>
            <span class="${last >= 0 ? 'up' : 'down'}">${arrow} ${Math.abs(chg).toFixed(1)}%</span></div>
        </div>
        <canvas class="spark" width="80" height="22" data-spark="${i}"></canvas>
      </div>
      ${f.owned > 0 ? `<div class="flex items-center justify-between text-[10px] text-stone-400 pt-1.5 mt-1.5" style="border-top:1px solid {{theme.colors.gold_frame@1e}};">
        <span>Holding: <strong class="text-sky-300 font-mono2">${f.owned} sh</strong></span>
        <span class="font-mono2 font-bold ${last >= 0 ? 'up' : 'down'}">≈ ${fmt(f.owned * f.price)}</span></div>` : ''}
      <div class="flex items-center gap-1.5 mt-2">
        <button class="btn btn-xs btn-mk-buy flex-1" data-mbuy="${i}" ${Meta.wallet >= f.price ? '' : 'disabled'}>BUY 1 · ${fmt(f.price)}</button>
        <button class="btn btn-xs btn-mk-sell" data-msell="${i}" ${f.owned > 0 ? '' : 'disabled'}>SELL</button>
      </div>
    </div>`;
  },
  mountMarket() {
    const m = ensureMarket();
    const draw = () => {
      m.fighters.forEach((f, i) => {
        const c = document.querySelector(`[data-spark="${i}"]`);
        if (!c) return;
        const g = c.getContext('2d');
        const W = c.width, H = c.height;
        g.clearRect(0, 0, W, H);
        const hist = f.hist.slice(-24);
        const min = Math.min(...hist), max = Math.max(...hist);
        g.strokeStyle = f.price >= hist[0] ? '{{theme.colors.heal}}' : '{{theme.colors.damage}}';
        g.lineWidth = 1; g.beginPath();
        hist.forEach((p, j) => {
          const x = j / (hist.length - 1 || 1) * (W - 2) + 1;
          const y = (H - 3) - (p - min) / (max - min || 1) * (H - 6);
          j ? g.lineTo(x, y) : g.moveTo(x, y);
        });
        g.stroke();
      });
    };
    draw();
    document.querySelectorAll('[data-mbuy]').forEach(b => b.onclick = () => {
      const f = m.fighters[+b.dataset.mbuy];
      if (Meta.wallet < f.price) { this.toast('Not enough gold for that stake.', 'danger'); return; }
      Meta.wallet -= f.price; f.owned++;
      AudioSys.play('upgrade'); this.townHeader(); this.renderTab('market');
    });
    document.querySelectorAll('[data-msell]').forEach(b => b.onclick = () => {
      const f = m.fighters[+b.dataset.msell];
      if (f.owned <= 0) return;
      f.owned--; Meta.wallet += Math.round(f.price * 0.98);
      AudioSys.play('gold'); this.townHeader(); this.renderTab('market');
    });
    window._marketDraw = draw;
  },

