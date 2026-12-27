  // [SEC-09.5] MONSTERS & COMBAT · JS RUN END · run end + death screens
  /* ---------- RUN END modal ---------- */
  runEnd(reason, reward) {
    const r = Run;
    const death = reason === 'death';
    const html = `
      <div class="p-6 text-center" style="width:480px;">
        <div class="font-display" style="font-size:22px;color:${death ? '{{theme.colors.damage}}' : 'var(--gold-soft)'};">
          ${death ? gi('skull') + ' YOU HAVE FALLEN' : gi('tent') + ' TACTICAL RETREAT'}</div>
        <div class="text-[12px] text-stone-400 mt-1">${death
          ? `The depths claim another hero. The Tyrants grow bolder…`
          : `You bank your winnings and live to delve again.`}</div>
        <div class="grid grid-cols-2 gap-2 mt-4 text-left">
          ${[['Floor reached', r.floor], ['Foes slain', r.kills], ['Critical hits', r.crits], ['Fumbles', r.fumbles],
             ['Best combo', '×' + r.bestCombo], ['Tyrants felled', r.bossKills], ['Gold on hand', fmt(r.gold)], ['Run time', Math.round((now() - r.startedAt) / 1000) + 's']]
            .map(([k, v]) => `<div class="stat4 flex justify-between"><span class="text-stone-500">${k}</span><b>${v}</b></div>`).join('')}
        </div>
        <div class="mt-4 p-3 rounded-lg" style="background:rgba({{theme.colors.gold_deep|rgb}},0.09);border:1px solid rgba({{theme.colors.gold_deep|rgb}},0.33);">
          <div class="text-[11px] text-stone-400">RECOVERED TO THE GUILD TAVERN</div>
          <div class="flex justify-center gap-6 mt-1">
            <div><span class="wb-gold" style="font-size:19px;">+${fmt(reward.renownGain)}</span> <span class="text-[10px] text-amber-200">${gi('trophy')} RENOWN</span></div>
            <div><span class="wb-gold" style="font-size:19px;">+${fmt(reward.walletGain)}</span> <span class="text-[10px] text-amber-200">${gi('coin')} GOLD ${Math.round(reward.keepPct * 100)}% kept</span></div>
          </div>
        </div>
        <button class="btn btn-gold mt-5" id="re-town">${gi('beer')} Return to the Guild Tavern</button>
      </div>`;
    this.openModal(html);
    Coach.advance(4);
    document.getElementById('re-town').onclick = () => {
      Run = null; this.closeModal(); this.town(); syncMenuBar(); layoutMenuBar();
    };
  },

