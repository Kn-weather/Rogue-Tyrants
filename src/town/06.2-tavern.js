  // [SEC-06.2] MINIGAMES & GAMBLING · JS TAVERN · tavern duel + dragon game
  /* ---------- TAVERN (gambling) ---------- */
  tabTavern() {
    return `
    <div class="fade-in" style="max-width:700px;margin:0 auto;">
      <div class="tn-title font-display">${gi('d20')} THE LUCKY d20 TAVERN</div>
      <div class="text-[11px] text-stone-500 mb-3">Wager tavern gold. Wins pay out — and grant <b>luck buffs for your next delve</b>.</div>
      <div class="grid grid-cols-1 gap-4">
        <div class="p-4 rounded-xl" style="background:{{theme.colors.tavern_ink}};border:1px solid {{theme.colors.white@14}};">
          <div class="font-display text-[14px] text-amber-200">${gi('slot')} SLOTS OF THE DRUNKEN DRAGON</div>
          <div class="flex items-center justify-between mt-3">
            <div class="text-[11px] text-stone-400">Bet:</div>
            <div class="flex gap-1">${[25, 100, 250, 500].map(v => `<button class="btn btn-xs slot-bet ${''}" data-bet="${v}">${v}</button>`).join('')}</div>
            <div class="font-mono2 text-[11px] text-amber-200" id="slot-bet-label">25</div>
          </div>
          <div class="grid grid-cols-3 gap-2 justify-center mt-3" style="width:200px;margin:0 auto;" id="slot-grid">
            ${Array.from({length: 9}, () => `<div class="reel"><div class="sym">${gi('d20')}</div></div>`).join('')}
          </div>
          <div class="text-center mt-3"><button class="btn btn-gold" id="slot-spin">SPIN</button>
          <div class="payline mt-2">Lines: 3 rows + 2 diagonals · ${gi('d20')} is wild · 3×${gi('d20')} = 100× jackpot</div></div>
        </div>
        <div class="p-4 rounded-xl" style="background:{{theme.colors.tavern_ink}};border:1px solid {{theme.colors.white@14}};">
          <div class="font-display text-[14px] text-amber-200">${gi('jester')} THREE-CARD DRAGON — follow the wyrm</div>
          <div class="text-[11px] text-stone-400 mt-1">Three cards, one dragon, quick hands. Find it and the wager pays 2.2×.</div>
          <div class="flex items-center justify-between mt-3">
            <div class="text-[11px] text-stone-400">Bet:</div>
            <div class="flex gap-1">${[25, 100, 250].map(v => `<button class="btn btn-xs dragon-bet" data-bet="${v}">${v}</button>`).join('')}</div>
            <div class="font-mono2 text-[11px] text-amber-200" id="dragon-bet-label">25</div>
          </div>
          <div class="flex justify-center gap-3 mt-3" id="dragon-cards">
            ${[0, 1, 2].map(i => `<div class="dcard" data-dragon="${i}"><div class="dface">${gi('cards')}</div></div>`).join('')}
          </div>
          <div class="text-center mt-2"><button class="btn btn-gold" id="dragon-deal">DEAL</button></div>
          <div class="text-[11px] mt-2 text-stone-400 text-center" id="dragon-msg">The dealer shuffles, eyes gleaming.</div>
        </div>
        <div class="p-4 rounded-xl" style="background:{{theme.colors.tavern_ink}};border:1px solid {{theme.colors.white@14}};">
          <div class="font-display text-[14px] text-amber-200">${gi('d20')} d20 DUEL — vs the Keeper</div>
          <div class="flex items-center justify-between mt-3">
            <div class="text-[11px] text-stone-400">Bet:</div>
            <div class="flex gap-1">${[25, 100, 250].map(v => `<button class="btn btn-xs duel-bet" data-bet="${v}">${v}</button>`).join('')}</div>
            <div class="font-mono2 text-[11px] text-amber-200" id="duel-bet-label">25</div>
          </div>
          <div class="flex justify-center gap-3 mt-2" id="duel-modes">
            <button class="btn btn-xs" data-mode="classic">Classic · 2d20, win 2×</button>
            <button class="btn btn-xs" data-mode="stakes">High Stakes · nat20 10×, 40+ 3×</button>
          </div>
          <div class="flex justify-center gap-6 mt-4">
            <div class="text-center"><div class="d20big" id="duel-me"><span>?</span>${D20_ART}</div><div class="text-[10px] text-stone-500 mt-1">YOU</div></div>
            <div class="text-center"><div class="d20big" id="duel-keeper"><span>?</span>${D20_ART}</div><div class="text-[10px] text-stone-500 mt-1">KEEPER</div></div>
          </div>
          <div class="text-center mt-3"><button class="btn btn-gold" id="duel-roll">ROLL THE BONES</button>
          <div class="text-[11px] mt-2 text-stone-400" id="duel-msg">The Keeper grins, rattling his cup.</div></div>
        </div>
        <div class="text-[11px] text-stone-500 text-center">Tavern lifetime: wagered ${fmt(Meta.tavernStats.wagered)} · won ${fmt(Meta.tavernStats.won)} · biggest ${fmt(Meta.tavernStats.biggest)}</div>
      </div>
    </div>`;
  },
  mountTavern() {
    let slotBet = 25, duelBet = 25, duelMode = 'classic';
    /* PT5: Three-Card Dragon — DEAL shuffles, then pick the card hiding the dragon (2.2×) */
    let dragonBet = 25, dragonBusy = false, dragonDealt = false, dragonIdx = 0;
    const dragonReveal = (pickIdx) => {
      dragonBusy = false; dragonDealt = false;
      const msg = document.getElementById('dragon-msg');
      document.querySelectorAll('.dcard').forEach((el, i) => {
        el.querySelector('.dface').innerHTML = (i === dragonIdx) ? gi('dragon') : gi('cards');
        el.classList.toggle('win', i === dragonIdx);
        el.classList.toggle('lose', i === pickIdx && i !== dragonIdx);
      });
      if (pickIdx === dragonIdx) {
        const payout = Math.round(dragonBet * 2.2);
        Meta.wallet += payout; Meta.tavernStats.won += payout; Meta.tavernStats.biggest = Math.max(Meta.tavernStats.biggest, payout);
        msg.innerHTML = `<b class="text-emerald-400">The dragon! +${fmt(payout)} gold.</b>`;
        AudioSys.play('gold', 1.15); this.toast(`${gi('jester')} Dragon found! +${fmt(payout)} gold.`, 'success');
        this.grantTownBuff('fervor');   // PT2: the wyrm grants Battle Fervor
      } else {
        msg.innerHTML = `<b class="text-red-400">Just bones…</b> the dragon slips away.`;
        AudioSys.play('swing', 0.6);
      }
      this.townHeader(); saveGame(false);
      setTimeout(() => { document.querySelectorAll('.dcard').forEach(el => { el.classList.remove('win', 'lose'); el.querySelector('.dface').innerHTML = gi('cards'); }); }, 1600);
    };
    document.querySelectorAll('.dragon-bet').forEach(b => b.onclick = () => {
      dragonBet = +b.dataset.bet; document.getElementById('dragon-bet-label').textContent = dragonBet;
    });
    document.querySelectorAll('.dcard').forEach(c => c.onclick = () => {
      if (dragonBusy || !dragonDealt) return;
      dragonBusy = true;
      AudioSys.play('swing', 1.1);
      dragonReveal(parseInt(c.dataset.dragon, 10));
    });
    document.getElementById('dragon-deal').onclick = () => {
      if (dragonBusy || dragonDealt) return;
      if (Meta.wallet < dragonBet) { this.toast('The purse is too light for the dealer.', 'danger'); return; }
      dragonBusy = true; dragonDealt = true;
      Meta.wallet -= dragonBet; Meta.tavernStats.wagered += dragonBet;
      this.townHeader();
      const msg = document.getElementById('dragon-msg');
      msg.textContent = 'Watch the wyrm…';
      dragonIdx = RI(0, 2);
      let shuffles = 0;
      const faces = document.querySelectorAll('.dface');
      const iv = setInterval(() => {
        faces.forEach(f => { f.innerHTML = pick([gi('cards'), gi('cardace'), gi('cardtwo')]); });
        if (++shuffles > 7) {
          clearInterval(iv);
          faces.forEach(f => f.innerHTML = gi('cards'));
          msg.textContent = 'Which card hides the dragon?';
          dragonBusy = false;
        }
      }, 110);
    };
    const SYMS = ['beer','shield','swords','gem','skull','eye','dragon','d20'];   // PT2: game-icons reel symbols
    const PAYS = { beer:2, shield:3, swords:4, gem:6, skull:8, eye:12, dragon:25 };
    document.querySelectorAll('.slot-bet').forEach(b => b.onclick = () => { slotBet = +b.dataset.bet; document.getElementById('slot-bet-label').textContent = slotBet; });
    document.querySelectorAll('.duel-bet').forEach(b => b.onclick = () => { duelBet = +b.dataset.bet; document.getElementById('duel-bet-label').textContent = duelBet; });
    document.querySelectorAll('#duel-modes [data-mode]').forEach(b => b.onclick = () => {
      duelMode = b.dataset.mode;
      document.querySelectorAll('#duel-modes [data-mode]').forEach(x => x.classList.remove('btn-gold'));
      b.classList.add('btn-gold');
    });
    document.getElementById('slot-spin').onclick = () => {
      if (Meta.wallet < slotBet) { this.toast('The Keeper eyes your empty purse.', 'danger'); return; }
      Meta.wallet -= slotBet; Meta.tavernStats.wagered += slotBet; Meta.tavernStats.spins++;
      this.townHeader(); AudioSys.play('upgrade');
      const grid = Array.from({length: 9}, () => pick(SYMS));
      const cells = document.querySelectorAll('#slot-grid .reel .sym');
      cells.forEach(c => c.parentElement.classList.add('spin'));
      let ticks = 0;
      const iv = setInterval(() => {
        cells.forEach(c => c.innerHTML = gi(pick(SYMS)));
        if (++ticks > 11) {
          clearInterval(iv);
          cells.forEach((c, i) => { c.innerHTML = gi(grid[i]); c.parentElement.classList.remove('spin'); });
          // 5 paylines: rows 0,3,6 / diag 0,4,8 / anti-diag 2,4,6
          const lines = [[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6]];
          let payout = 0, winCells = new Set();
          for (const L of lines) {
            const [a, b, c] = L.map(i => grid[i]);
            const wilds = [a, b, c].filter(s => s === 'd20').length;
            const sym = [a, b, c].find(s => s !== 'd20');
            if (wilds === 3) { payout += slotBet * 100; L.forEach(i => winCells.add(i)); }
            else if (sym && (a === sym || a === 'd20') && (b === sym || b === 'd20') && (c === sym || c === 'd20')) {
              payout += slotBet * (PAYS[sym] || 2) * (wilds ? 1.5 : 1); L.forEach(i => winCells.add(i));
            }
          }
          if (payout > 0) {
            Meta.wallet += payout; Meta.tavernStats.won += payout;
            Meta.tavernStats.biggest = Math.max(Meta.tavernStats.biggest, payout);
            document.querySelectorAll('#slot-grid .reel').forEach((el, i) => { if (winCells.has(i)) el.classList.add('win'); });
            AudioSys.play('gold', 1.2);
            this.toast(`${gi('slot')} Winner! +${fmt(payout)} gold.`, 'success');
            if (payout >= slotBet * 5) this.grantTownBuff('frenzy');
          } else { this.toast(`The reels laugh at you. ${gi('skull')}`, 'info'); }
          this.townHeader(); saveGame(false);
        }
      }, 110);
    };
    document.getElementById('duel-roll').onclick = () => {
      if (Meta.wallet < duelBet) { this.toast('Not enough gold for the Keeper.', 'danger'); return; }
      Meta.wallet -= duelBet; Meta.tavernStats.wagered += duelBet; Meta.tavernStats.duels++;
      this.townHeader();
      const me = document.getElementById('duel-me'), keep = document.getElementById('duel-keeper'), msg = document.getElementById('duel-msg');
      me.className = 'd20big rolling'; keep.className = 'd20big rolling';
      const iv = setInterval(() => { me.firstChild.textContent = RI(1, 20); keep.firstChild.textContent = RI(1, 20); }, 80);
      setTimeout(() => {
        clearInterval(iv);
        const my = [d20(), d20()], kp = [d20(), d20()];
        let payout = 0, note = '';
        if (duelMode === 'classic') {
          me.firstChild.textContent = my[0] + my[1]; keep.firstChild.textContent = kp[0] + kp[1];
          if (my[0] + my[1] > kp[0] + kp[1]) { payout = duelBet * 2; note = 'Your bones ring truer!'; }
          else note = 'The Keeper takes it.';
        } else {
          me.firstChild.textContent = my[0] + my[1]; keep.firstChild.textContent = kp[0] + kp[1];
          if (my[0] === 20 || my[1] === 20) { payout = duelBet * 10; note = 'NATURAL 20! The tavern roars!'; }
          else if (my[0] + my[1] >= 40) { payout = duelBet * 3; note = 'Forty! Magnificent.'; }
          else note = 'The Keeper grins wider.';
        }
        const win = payout > 0;
        me.className = 'd20big' + (win ? ' crit' : ' fail');
        keep.className = 'd20big' + (win ? '' : ' crit');
        if (win) {
          Meta.wallet += payout; Meta.tavernStats.won += payout; Meta.tavernStats.duelWins++;
          Meta.tavernStats.biggest = Math.max(Meta.tavernStats.biggest, payout);
          AudioSys.play('gold', 1.1); this.grantTownBuff(duelMode === 'classic' ? 'lucky' : 'hymn');
        } else AudioSys.play('swing', 0.6);
        msg.innerHTML = `<b class="${win ? 'text-emerald-400' : 'text-red-400'}">${note}</b> ${win ? '+' + fmt(payout) + ' gold' : ''}`;
        this.townHeader(); saveGame(false);
      }, 900);
    };
  },
  grantTownBuff(id) {
    const defs = {
      frenzy: { id, name:'Slots Frenzy', icon:gi('flame'), desc:'+50% click damage', dmgMult:1.5, dur:120 },
      lucky:  { id, name:'Keeper\'s Respect', icon:gi('clover'), desc:'+1 crit range', critPlus:1, dur:180 },
      hymn:   { id, name:'Battle Hymn', icon:gi('banjo'), desc:'+35% ally attack speed', allySpeed:1.35, dur:150 },
      fervor: { id, name:'Battle Fervor', icon:gi('stopwatch'), desc:'ability cooldowns tick 2× faster', cdSpeed:2, dur:150 },
    };
    if (Meta.nextRunBuffs.some(b => b.id === id)) return;
    Meta.nextRunBuffs.push(defs[id]);
    this.toast(`Next delve: <b>${defs[id].name}</b> — ${defs[id].desc}`, 'success');
  },

