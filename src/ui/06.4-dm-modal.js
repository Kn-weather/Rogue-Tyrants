  // [SEC-06.4] MINIGAMES & DICE · JS DM MODAL · attribute sheet + DM intervention modal + roll
  /* ═══ PT1.6: the Dungeon Master's screen ═══
     The DM meets the raid once per floor, on the seam between phase 9 and
     the Tyrant (dmGate, [SEC-09.4]). If character creation has not happened
     yet — or points are waiting — the attribute sheet below opens FIRST;
     confirming it chains straight into the d20 skill check. The old 46 s
     wander-timer and the 'INTISH'/"Lore" pseudo-attribute are gone. */

  /* ---------- PT1.6: ATTRIBUTE ALLOCATION (the DM's character sheet) ---------- */
  attrsModal(onDone) {
    const A = Meta.attrs;
    const first = !A.built;
    if (first) { A.built = true; A.granted += {{balance.attributes.initial_points}}; }   /* character creation: the first points */
    const wip = { STR:A.STR, DEX:A.DEX, CON:A.CON, CHA:A.CHA };   /* working copy — confirmed only whole */
    const ROWS = [
      { k:'STR', icon:'muscle',  name:'Strength',     use:'click damage · strength checks' },
      { k:'DEX', icon:'fencing', name:'Dexterity',    use:'crit range · reflex checks' },
      { k:'CON', icon:'shield',  name:'Constitution', use:'max HP · endurance checks' },
      { k:'CHA', icon:'jester',  name:'Charisma',     use:'shop prices · persuasion checks' },
    ];
    const spent = () => ATTR_KEYS.reduce((s, k) => s + (wip[k] - 10), 0);
    const left = () => A.granted - spent();
    const render = () => {
      const l = left();
      const html = `
      <div class="p-5" style="width:520px;">
        <div class="font-display" style="font-size:15px;color:var(--gold);">${gi('d20')} THE DUNGEON MASTER STUDIES YOU</div>
        <div class="font-display text-[17px] text-stone-100 mt-2">${first ? 'Forge your hero' : 'Spend your points, hero'}</div>
        <div class="text-[12px] text-stone-300 mt-2 leading-relaxed">${first
          ? `“Every hero is made, not born. Take these <b>${{balance.attributes.initial_points}} points</b> and shape the adventurer you mean to be — the dice will remember.”`
          : `“Newly earned strength, I see. Shape it before the check.”`}</div>
        <div class="flex justify-center mt-3 font-mono2 text-[13px] text-stone-200">Points available: <b class="text-amber-300" id="attr-pts">&nbsp;${l}</b></div>
        <div class="flex flex-col gap-2 mt-3" id="attr-rows">
          ${ROWS.map(row => `
          <div class="flex items-center gap-3" style="border:1px solid rgba(255,255,255,.08);border-radius:8px;padding:8px 12px;">
            <span class="text-[20px]">${gi(row.icon)}</span>
            <div style="flex:1;">
              <div class="font-display text-[13px] text-stone-100">${row.name} <span class="text-[10px] text-stone-400 font-mono2">${row.k}</span></div>
              <div class="text-[10px] text-stone-400">${row.use}</div>
            </div>
            <button class="btn btn-ghost btn-sm" data-am="${row.k}" data-d="-1">−</button>
            <div class="font-mono2 text-[15px] text-amber-200" style="width:70px;text-align:center;" data-score="${row.k}">${wip[row.k]} (${fmtSigned(statMod(wip[row.k]))})</div>
            <button class="btn btn-ghost btn-sm" data-am="${row.k}" data-d="1">+</button>
          </div>`).join('')}
        </div>
        <div class="text-[10px] text-stone-500 mt-2 text-center">Scores run 10–${{balance.attributes.max_score}} · a lifetime of ${A.granted}/${{balance.attributes.lifetime_cap}} points — not every score can be maxed. Unspent points wait for the next meeting.</div>
        <div class="flex justify-center mt-4"><button class="btn btn-gold btn-sm" id="attr-ok">${first ? 'Confirm the build' : 'Done — to the check'} ${gi('d20')}</button></div>
      </div>`;
      this.openModal(html);   /* NOT dismissable — the DM chain must complete (phase 10 waits behind it) */
      document.querySelectorAll('[data-am]').forEach(b => b.onclick = () => {
        const k = b.dataset.am, d = +b.dataset.d;
        if (d > 0 && (left() <= 0 || wip[k] >= {{balance.attributes.max_score}})) { AudioSys.play('swing', 0.5); return; }
        if (d < 0 && wip[k] <= 10) { AudioSys.play('swing', 0.5); return; }
        wip[k] += d;
        AudioSys.play(d > 0 ? 'upgrade' : 'swing', d > 0 ? 1.1 : 0.6);
        render();
      });
      document.getElementById('attr-ok').onclick = () => {
        const before = { STR:A.STR, DEX:A.DEX, CON:A.CON, CHA:A.CHA };
        ATTR_KEYS.forEach(k => A[k] = wip[k]);
        clampAttrs(A);   /* the same guard as load — the window itself cannot bypass it */
        if (Run && !Run.endedBy) {   /* the live delve inherits the delta; boon gains already in Run.stats ride on top */
          ATTR_KEYS.forEach(k => { Run.stats[k] += A[k] - before[k]; });
          recalcRun(); this.hud();
        }
        saveGame(true);
        checkAttrMilestones(Run && !Run.endedBy ? heroLevel(Run) : scoresLevel(A));
        AudioSys.play('gold', 1.1);
        if (onDone) onDone();
      };
    };
    render();
  },

  /* ---------- DM EVENT modal ---------- */
  dmEvent(enc, onDone) {
    const st = (Run && Run.stats) || Meta.attrs;   /* live scores — exactly what the check rolls */
    const strip = ATTR_KEYS.map(k => `${k} ${st[k]} (${fmtSigned(statMod(st[k]))})`).join(' · ');
    /* RPT0.2: the scenario's choices arrive as a list from
       settings/dm_interventions.yaml — a story may offer any number of
       options, each carrying its id, text, attribute and difficulty. */
    const choiceBtn = (ch) => `<button class="btn btn-ghost" data-choice="${ch.id}" style="flex-direction:column;gap:2px;height:auto;padding:10px 14px;">
        <span class="text-[12px]">${ch.text}</span>
        <span class="text-[10px] text-amber-300 font-mono2">[${ch.attribute}] vs DC ${ch.difficulty}</span></button>`;
    const html = `
      <div class="p-5" style="width:520px;">
        <div class="font-display" style="font-size:15px;color:var(--gold);">${gi('d20')} THE DUNGEON MASTER INTERVENES</div>
        <div class="font-display text-[17px] text-stone-100 mt-2">${enc.title}</div>
        <div class="text-[12px] text-stone-300 mt-2 leading-relaxed">${enc.story}</div>
        <div class="font-mono2 text-[10px] text-stone-400 mt-2" data-logtip="Your hero's live attributes — the persistent build plus any boon riding this run.">${strip}</div>
        <div class="flex gap-3 mt-4" id="dm-choices">${enc.choices.map(choiceBtn).join('')}</div>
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
        let rw = out.win ? `${gi('check')} <b>SUCCESS</b> — the favor of the dice.` : `${gi('xmark')} <b>FAILURE</b> — the DM smiles thinly.`;
        if (out.text) rw += `<div class="mt-1 text-stone-300">${out.text}</div>`;   /* RPT0.2: the outcome's flavor line */
        document.getElementById('dm-result').innerHTML = rw;
        AudioSys.play(out.win ? 'gold' : 'swing', out.win ? 1 : 0.5);
      } }, 85);
      document.getElementById('dm-continue').onclick = () => { this.closeModal(); if (onDone) onDone(); };   /* PT1.6: the chain resumes — phase 10's boss begins */
    });
  },
