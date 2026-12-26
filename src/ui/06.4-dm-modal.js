  // [SEC-06.4] MINIGAMES & DICE · JS DM MODAL · DM intervention modal + roll
  /* ---------- DM EVENT modal ---------- */
  dmEvent(enc) {
    const choiceBtn = (k) => {
      const ch = enc[k];
      const label = ch.stat === 'INTISH' ? 'Lore' : ch.stat;
      return `<button class="btn btn-ghost" data-choice="${k}" style="flex-direction:column;gap:2px;height:auto;padding:10px 14px;">
        <span class="text-[12px]">${ch.label}</span>
        <span class="text-[10px] text-amber-300 font-mono2">[${label}] vs DC ${ch.dc}</span></button>`;
    };
    const html = `
      <div class="p-5" style="width:520px;">
        <div class="font-display" style="font-size:15px;color:var(--gold);">${gi('d20')} THE DUNGEON MASTER INTERVENES</div>
        <div class="font-display text-[17px] text-stone-100 mt-2">${enc.title}</div>
        <div class="text-[12px] text-stone-300 mt-2 leading-relaxed">${enc.text}</div>
        <div class="flex gap-3 mt-4" id="dm-choices">${choiceBtn('a')}${choiceBtn('b')}</div>
        <div id="dm-roll" class="mt-4" style="display:none;">
          <div class="flex items-center justify-center gap-4">
            <div class="d20big" id="dm-die"><span>?</span>${D20_ART}</div>
            <div class="font-mono2 text-[12px]" id="dm-math"></div>
          </div>
          <div class="text-center text-[12px] mt-3" id="dm-result"></div>
          <div class="flex justify-center mt-3"><button class="btn btn-gold btn-sm" id="dm-continue">Continue the delve</button></div>
        </div>
      </div>`;
    this.openModal(html);
    document.querySelectorAll('[data-choice]').forEach(b => b.onclick = () => {
      document.getElementById('dm-choices').style.display = 'none';
      const rollBox = document.getElementById('dm-roll');
      rollBox.style.display = 'block';
      const die = document.getElementById('dm-die');
      die.classList.add('rolling');
      AudioSys.play('upgrade', 1.4);
      let ticks = 0;
      const iv = setInterval(() => { die.firstChild.textContent = RI(1, 20); if (++ticks > 9) {
        clearInterval(iv); die.classList.remove('rolling');
        const out = dmResolve(enc, b.dataset.choice);
        die.firstChild.textContent = out.roll;
        die.classList.add(out.win ? 'crit' : 'fail');   /* PT3.1: never an empty token — the old '' threw and froze a winning roll */
        document.getElementById('dm-math').innerHTML =
          `d20(<b>${out.roll}</b>) ${out.statLabel}(${out.statVal >= 0 ? '+' : ''}${out.statVal})${out.keen ? ` keen(+${out.keen})` : ''} = <b>${out.total}</b> vs DC ${out.dc}`;
        const rw = out.win ? `${gi('check')} <b>SUCCESS</b> — the favor of the dice.` : `${gi('xmark')} <b>FAILURE</b> — the DM smiles thinly.`;
        document.getElementById('dm-result').innerHTML = rw;
        AudioSys.play(out.win ? 'gold' : 'swing', out.win ? 1 : 0.5);
      } }, 85);
      document.getElementById('dm-continue').onclick = () => this.closeModal();
    });
  },

