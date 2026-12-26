  // [SEC-05.5] TOWN & GUILD · JS VENTURES · ventures tab, offline income
  /* ---------- VENTURES ---------- */
  tabVentures() {
    const gps = goldPerSec();
    return `
    <div class="fade-in" style="max-width:700px;margin:0 auto;">
      <div class="tn-title font-display">${gi('castle')} GUILD VENTURES</div>
      <div class="text-[11px] text-stone-500 mb-3">Your tavern empire earns gold even while you're away.</div>
      <div class="flex flex-wrap gap-2 mb-3">
        <div class="stat4">Income <b class="text-amber-200">${gps.toFixed(1)} gold/s</b></div>
        <div class="stat4">Legend ×${legendMult().toFixed(2)} <span class="text-stone-500">(${Meta.stats.totalRuns} runs)</span></div>
        <div class="stat4">Offline cap <b>${offlineCapH()}h</b> @ ${Math.round(offlineEff() * 100)}%</div>
      </div>
      <div class="flex flex-col gap-2">
        ${VENTURES.map(v => {
          const lvl = Meta.ventures[v.id] || 0, cost = ventureCost(v, lvl);
          const afford = Meta.wallet >= cost;
          return `<div class="perk-card flex items-center gap-3">
            <span class="text-[20px]">${v.icon}</span>
            <div class="flex-1"><div class="text-[12px] font-semibold">${v.name} ${lvl ? `<span class="font-mono2 text-amber-300">Lv${lvl}</span>` : ''}</div>
            <div class="text-[10px] text-stone-400">${v.desc} · ${v.rate} gold/s per level${lvl ? ` = <b>${(lvl * v.rate).toFixed(1)}/s</b>` : ''}</div></div>
            <button class="btn ${afford ? 'btn-gold' : ''} btn-sm" data-vent="${v.id}" ${afford ? '' : 'disabled'}>${gi('coin')} ${fmt(cost)}</button>
          </div>`;
        }).join('')}
      </div>
    </div>`;
  },

