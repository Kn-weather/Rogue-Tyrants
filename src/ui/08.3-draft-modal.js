  // [SEC-08.3] UPGRADES & BOONS · JS DRAFT MODAL · augment draft modal
  /* ---------- DRAFT modal ---------- */
  draft(rerolled) {
    const r = Run;
    const offered = rerolled || rollDraft();   // PT4: owned boons stay in the pool — they stack
    this._draftOffer = offered;
    const rerollCost = 12 * r.floor;
    const html = `
      <div class="p-5" style="width:600px;">
        <div class="font-display text-center" style="font-size:17px;color:{{theme.colors.prismatic_soft}};letter-spacing:.12em;">✦ ELDRITCH BOON DRAFT ✦</div>
        <div class="text-center text-[11px] text-stone-400 mt-1">The slain Tyrant's power condenses. Take <b>one</b> boon.</div>
        <div class="flex justify-center flex-wrap gap-4 mt-4">
          ${offered.map((a, i) => {
            const ownedN = r.augments.filter(x => x === a.id).length;
            return `
            <div class="draft-card ${a.tier}" data-draft="${i}">
              <span class="ribbon" style="background:${a.tier === 'iron' ? '{{theme.colors.slate}}' : a.tier === 'gold' ? 'var(--gold-deep)' : '{{theme.colors.prismatic_deep}}'};">${a.tier === 'iron' ? 'Iron' : a.tier === 'gold' ? 'Gold' : 'Prismatic'}</span>
              <div class="text-[22px] flex justify-center">${a.tier === 'iron' ? gi('dagger', 'gi-22') : a.tier === 'gold' ? gi('gem', 'gi-22') : gi('crystal', 'gi-22')}</div>
              <div class="font-display mt-1" style="font-size:13px;color:var(--gold-soft);">${a.name}</div>
              <div class="text-[11px] text-stone-300 mt-2 leading-snug">${a.desc}</div>
              ${ownedN ? `<div class="text-[9px] mt-2 font-mono2" style="color:{{theme.colors.mana}};">OWNED ×${ownedN} · stacks</div>` : ''}
            </div>`;
          }).join('')}
        </div>
        <div class="flex justify-center gap-3 mt-5">
          <button class="btn btn-ghost btn-sm" id="draft-reroll">${gi('d20')} Reroll — ${fmt(rerollCost)} gold</button>
        </div>
      </div>`;
    this.openModal(html);
    document.querySelectorAll('[data-draft]').forEach(el => el.onclick = () => {
      const a = this._draftOffer[+el.dataset.draft];
      r.augments.push(a.id);
      if (a.id === 'resolve') { recalcRun(); r.hero.hp = r.hero.max; }
      if (a.id === 'necro') {   // PT2: the boon wakes the Phantom — buying it at the merchant stands it up
        r.allies.necro.lvl = augCount('necro');
        if (r.raid.petsUnlocked && r.raid.petsUnlocked.phantom) { assignSlot('necro'); initAllyCombat('necro', r.allies.necro.lvl); UI.raid(); }
        else UI.toast(`${gi('ghost')} The {{pets.phantom.name}} stirs — unlock it at the Dungeon Merchant.`, 'pris');
      }
      if (a.id === 'multiclass') { r.stats.STR += 2; r.stats.DEX += 2; r.stats.CON += 2; r.stats.CHA += 2; }
      if (a.id === 'titan') r.stats.STR += 4;
      recalcRun();
      checkAttrMilestones(heroLevel(r));   /* PT1.6: a boon that lifts the hero past an unbanked even level pays attribute points on the spot */
      logBoon(a, r.augments.filter(x => x === a.id).length);   /* PT1.5: canonical boon entry — name, effect, stack count */
      AudioSys.play('upgrade');
      this.closeModal(); this.hud();
      Coach.advance(3);
      setTimeout(() => { if (Run) UI.merchant(); }, 350);
    });
    document.getElementById('draft-reroll').onclick = () => {
      if (r.gold < rerollCost) { this.toast('Not enough gold to reroll.', 'danger'); return; }
      r.gold -= rerollCost; this.hud();
      this.draft();
    };
    Coach.advance(3);
  },

