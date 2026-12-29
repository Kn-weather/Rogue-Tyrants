  // [SEC-07.4] MARKET & GEAR SHOP · JS · between-floor merchant modal
  /* ---------- MERCHANT modal (between floors) ---------- */
  merchant() {
    const r = Run;
    /* PT2: COMPANIONS — pets are bought here, each behind its own unlock requirement */
    const petCards = Object.values(PETS).map(d => {
      const unlocked = !!(r.raid.petsUnlocked && r.raid.petsUnlocked[d.id]);
      const reqMet = unlocked || petReqMet(d.id);
      const afford = r.gold >= d.cost;
      const face = (d.id === 'golem') ? ASSETS.sprites.golem_idle_1 : (d.id === 'wolf' ? ASSETS.sprites.wolf_idle_1 : ASSETS.sprites.pet_idle_1);
      return `<div class="pet-u-card ${unlocked ? 'owned' : ''} ${!reqMet ? 'locked' : ''}">
        <img class="pet-u-face" src="${face}" alt="">
        <div class="text-[11px] font-semibold text-stone-100">${d.icon} ${d.name}</div>
        <div class="text-[9px] text-stone-400 leading-snug">${d.tag}</div>
        <div class="pet-u-req">${unlocked ? 'UNLOCKED' : 'Requires: ' + d.reqTxt}</div>
        ${unlocked
          ? `<div class="text-[9px] text-emerald-400 font-bold">FIGHTS IN THE RAID</div>`
          : `<button class="btn ${afford && reqMet ? 'btn-gold' : ''} btn-sm" data-petbuy="${d.id}" ${afford && reqMet ? '' : 'disabled'}>${gi('coin')} ${fmt(d.cost)}</button>`}
      </div>`;
    }).join('');
    const rows = Object.entries(SHOP).map(([id, s]) => {
      const lv = r.shop[id] || 0;
      const cost = shopCost(id, r);
      const afford = r.gold >= cost;
      const isAlly = !!s.ally;
      const owned = isAlly && r.allies[s.ally].lvl > 0;
      const desc = isAlly
        ? (owned ? `${s.per}  (Lv${r.allies[s.ally].lvl})` : `Hire this ally`)
        : s.desc(lv);
      return `<div class="shop-card ${afford ? '' : 'cant'}" data-shop="${id}">
        <div class="flex items-start gap-2">
          <div class="text-[20px]">${s.icon}</div>
          <div class="flex-1 min-w-0">
            <div class="text-[12px] font-semibold text-stone-100">${s.name}${!isAlly && lv ? ` <span class="font-mono2 text-amber-300">Lv${lv}</span>` : ''}</div>
            <div class="text-[10px] text-stone-400">${desc}</div>
          </div>
          <button class="btn ${afford ? 'btn-gold' : ''} btn-sm" data-buy="${id}" ${afford ? '' : 'disabled'}>
            <span class="font-mono2">${fmt(cost)}</span>
          </button>
        </div></div>`;
    }).join('');
    const html = `
      <div class="p-5" style="width:640px;">
        <div class="flex items-center justify-between">
          <div class="font-display" style="font-size:16px;color:var(--gold-soft);">${gi('pickhammer')} THE DUNGEON MERCHANT</div>
          <div class="gold-pill"><img src="${ASSETS.sprites.gold_icon}"><span class="font-mono2" id="mkt-gold">${fmt(r.gold)}</span></div>
        </div>
        <div class="text-[11px] text-stone-400 mt-1 mb-3">Between floors. Stock up — the depths only get meaner.</div>
        ${r.hero.dead ? `<div class="text-[11px] text-fuchsia-300 mb-2">${gi('heal')} The {{characters.hero.name}} has fallen — a living {{characters.cleric.role}} will raise them at the start of Floor ${r.floor + 1} (costs ALL of the {{characters.cleric.role}}'s mana).</div>` : ''}
        <div class="grid grid-cols-2 gap-2">${rows}</div>
        <div class="flex items-center gap-2 mt-3 mb-1">
          <div class="font-display" style="font-size:12px;color:#bef264;letter-spacing:.12em;">COMPANIONS</div>
          <div class="text-[9.5px] text-stone-500">One active companion per raid — unlock it here, then summon & swap at its slot.</div>
        </div>
        <div class="grid grid-cols-3 gap-2">${petCards}</div>
        <div class="flex justify-between items-center mt-5">
          <button class="btn btn-blood btn-sm" id="mkt-retreat">${gi('flag')} Retreat to Town (bank your haul)</button>
          <button class="btn btn-gold" id="mkt-descend">${r.hero.dead ? gi('down') + ' Descend — the {{characters.cleric.role}} will raise the {{characters.hero.name}}' : gi('down') + ` Descend to Floor ${r.floor + 1}`}</button>
        </div>
      </div>`;
    this.openModal(html);
    const refresh = () => { document.getElementById('mkt-gold').textContent = fmt(r.gold); this.merchant(); };
    document.querySelectorAll('[data-buy]').forEach(b => b.onclick = () => {
      const id = b.dataset.buy, s = SHOP[id];
      const cost = shopCost(id, r);
      if (r.gold < cost) return;
      r.gold -= cost;
      if (s.ally) {
        r.allies[s.ally].lvl++;
        r.shop[id] = (r.shop[id] || 0) + 1;
        if (r.allies[s.ally].lvl === 1) assignSlot(s.ally);
        initAllyCombat(s.ally, r.allies[s.ally].lvl);
        logLine(`${s.icon} <b>${s.name}</b> ${r.allies[s.ally].lvl === 1 ? `joins the raid at slot ${r.raid.order.indexOf(s.ally) + 1}!` : 'levels up!'}`, 'text-sky-300');
        checkFullParty();   /* PT1.10: the last hire can complete the company */
      } else {
        r.shop[id] = (r.shop[id] || 0) + 1;
        if (id === 'guard') { recalcRun(); r.hero.hp = Math.min(r.hero.max, r.hero.hp + 15); }
        logLine(`${s.icon} ${s.name} → Lv${r.shop[id]}.`, 'text-stone-300');
      }
      recalcRun(); AudioSys.play('upgrade'); this.hud();
      refresh();
      Coach.advance(2);
    });
    document.querySelectorAll('[data-petbuy]').forEach(b => b.onclick = () => {
      const id = b.dataset.petbuy, d = PETS[id];
      if (!petReqMet(id)) { this.toast('That companion is not yet willing to answer.', 'info'); return; }
      if (r.gold < d.cost) { this.toast('Not enough gold for that companion.', 'danger'); return; }
      r.gold -= d.cost;
      r.raid.petsUnlocked[id] = true;
      summonPet(id, true);
      logLine(`${d.icon} <b>${d.name}</b> answers the call — raid slot ${r.raid.order.indexOf('necro') + 1}. ${d.tag}.`, 'text-lime-300');
      AudioSys.play('upgrade', 1.2);
      this.hud(); refresh();
    });
    document.getElementById('mkt-retreat').onclick = () => runEnd('retreat');
    document.getElementById('mkt-retreat').onclick = () => runEnd('retreat');
    document.getElementById('mkt-descend').onclick = () => {
      r.floor++; r.phase = 1; r.phaseKills = 0; r.enemies = []; r.queue = [];
      Bg.enter(r.floor);   // biome band change → banner + re-lit depths
      reviveParty();        // PT5: floor rest + Cleric resurrection (100% mana) — the fallen only rise if the Cleric lives
      // coins keep flying & magnet to the hero on the next floor
      if (r.augments.includes('heartsurg')) r.hero.shield += 10 * augCount('heartsurg');
      if (r.augments.includes('deck')) { const dg = 45 * r.floor * augCount('deck'); r.gold += dg; addFloat(WORLD.heroX, WORLD.groundY - 90, `+${dg} gold`, 'var(--gold-soft)', false, 1, 10); }
      r.snapshotOk = true;
      saveGame(true);
      this.closeModal(); this.hud();
      beginPhase();
      logLine(`${gi('down')} <b>You descend to Floor ${r.floor}.</b>`, 'text-sky-300');
      if (r.floor >= 50) awardAchv('floor_50');   /* PT1.10: the mid-depths milestone, announced with the descend */
    };
    Coach.advance(2);
  },

