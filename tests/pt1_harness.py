#!/usr/bin/env python3
"""v26.12.26-PT1 regression harness — Chromium headless via Playwright.

Runs against the patched build. Covers:
  T1  boot + version badge + zero console errors
  T2  Phase 1 dice hook: forced d20 sequence (crit/fumble), default-random restore
  T3  Phase 1 time hook: travel past a cooldown, freeze, restore
  T4  Phase 2 import: mid-run import arms once (no replace on 1st click), replaces on 2nd,
      writes backup slot; failed string changes nothing; restoreBackup round-trips
  T5  Phase 6 repeated floor-1 retreat: renown +3 each, legendMult +0.12 each (the
      Claude lead, verified live) — REPORT ONLY, no balance change
  T6  Phase 3 rotation: portrait↔landscape mid-play, no clipped HUD, menu usable
  T7  zone-layout regression on 4 viewports (PT3 baseline checks)

Usage: python3 pt1_harness.py <index.html> [--json out.json]
       Default build: version/v26.12.26-PT1/index.html — this suite's pinned
       archived build. (R1 moved the harnesses to tests/; the live build is
       covered by pt3_harness, which re-runs this entire suite on it.)
"""
import json, os, sys, time, re
from playwright.sync_api import sync_playwright

def _default_build():
    """R1: resolve the repo root, then this suite's pinned archived build."""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(4):
        if os.path.isfile(os.path.join(d, 'version.txt')):
            return os.path.join(d, 'version', 'v26.12.26-PT1', 'index.html')
        d = os.path.dirname(d)
    return 'index_v26.12.26-PT1.html'

BUILD = sys.argv[1] if len(sys.argv) > 1 else _default_build()
OUT   = None
if '--json' in sys.argv:
    OUT = sys.argv[sys.argv.index('--json') + 1]

results = []
def record(name, ok, detail=''):
    results.append({'test': name, 'ok': bool(ok), 'detail': str(detail)[:4000]})
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  —  {detail}" if detail else ''))

def fresh_page(ctx, **kw):
    page = ctx.new_page()
    errs = []
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('file://' + os.path.abspath(BUILD))   # R1: resolve CWD-relative paths too
    page.wait_for_timeout(900)
    return page, errs

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1280, 'height': 720})

    # ── T1 boot ────────────────────────────────────────────────────────
    page, errs = fresh_page(ctx)
    ver = page.evaluate("GAME.version")
    town_open = page.evaluate("document.getElementById('town').classList.contains('open')")
    has_rt = page.evaluate("typeof window.RT")
    record('T1 boot: version + town + RT API',
           ver == 'v26.12.26-PT1' and town_open and has_rt == 'object' and not errs,
           f"ver={ver} town={town_open} RT={has_rt} errors={errs[:3]}")

    # ── T2 dice hook ───────────────────────────────────────────────────
    page.evaluate("RT.dice.queue(20, 20, 20, 1, 5)")
    forced = page.evaluate("[d20(), d20(), d20(), d20(), d20()]")
    page.evaluate("RT.dice.clear()")
    rng_flex = page.evaluate("""(() => {
        const a = [d20(), d20(), d20(), d20(), d20()];
        RT.rng.sequence([0.999]);
        const b = [RI(0, 100), RI(0, 100)];
        RT.reset();
        return { a, b, restoredDifferent: [d20(), d20(), d20()] };
    })()""")
    record('T2 Phase 1 dice hook: forced sequence + rng sequence + restore',
           forced == [20, 20, 20, 1, 5] and rng_flex['b'] == [100, 100]
           and len(set(rng_flex['a'])) > 1 and len(set(rng_flex['restoredDifferent'])) > 1,
           f"forced={forced} fixedRI={rng_flex['b']} randomsOK={len(set(rng_flex['a']))>1}")

    # ── T3 time hook ────────────────────────────────────────────────────
    t3 = page.evaluate("""(() => {
        const t0 = now();
        RT.time.freeze();
        const t1 = now();
        RT.time.travel(5000);
        const t2 = now();
        RT.time.restore();
        const t3 = now();
        return { frozen: t1 === t0, traveled: t2 - t1 >= 5000,
                 live: t3 < t2 && t3 >= t0 };   // restored = real time, behind the traveled point
    })()""")
    record('T3 Phase 1 time hook: freeze/travel/restore',
           t3['frozen'] and t3['traveled'] and t3['live'], str(t3))

    # forced d20 through a real attack path → guaranteed crit
    crit = page.evaluate("""(() => {
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Run.buffs = []; recalcRun();
        Run.clickThrottle = 0; Run.clickCount = 0;
        RT.dice.queue(20);
        const crits0 = Run.crits;
        spawnEnemy('skeleton');           // queue delays mean enemies list is empty at first; spawn directly
        const foe = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
        heroAttack(foe);                  // one swing with a forced natural 20
        const critGain = Run.crits - crits0;
        RT.dice.clear();
        return { critGain, critT: Run.calc.critT };
    })()""")
    record('T2b forced nat-20 crits through the real attack path',
           crit['critGain'] == 1, str(crit))

    # ── T4 import safety ────────────────────────────────────────────────
    # Freeze time first: enemies keep walking behind the town peek, and a
    # death would mutate Meta mid-test.
    t4 = page.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear();
        boot();
        // (0) build the stranger save FIRST (slot ends up holding it)
        Meta.wallet = 12345; saveGame(true);
        const stranger = exportSave();               // string: wallet 12345
        // (1) now the current game is a mid-run delve, wallet 250, floor 2
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Meta.wallet = 250; Run.gold = 80; Run.floor = 2; Run.snapshotOk = true; saveGame(true);
        const before = localStorage.getItem(GAME.saveKey);
        const midRun = !!(Run && !Run.endedBy);

        // (a) a CORRUPT string must change nothing
        const bad = importSave('garbage!!!');
        const afterBad = localStorage.getItem(GAME.saveKey);
        const badNoChange = afterBad === before && !!(Run && !Run.endedBy);

        // (b) validation-only pass must not replace
        const valOnly = importSave(stranger, { confirmOnly: true });
        const afterValOnly = (Meta.wallet === 250) && !!(Run && !Run.endedBy);

        // (c) confirmed import: backs up, replaces, kills the run, clears resume
        const ok = importSave(stranger);
        const backup = localStorage.getItem(GAME.backupKey);
        const importedWallet = Meta.wallet;
        const runDead = Run === null;
        const snapGone = UI._snapshot === null;
        const resumeCardGone = !document.getElementById('tn-body').innerHTML.includes('RESUME THE DELVE');

        // (d) restoreBackup round-trip
        const restored = restoreBackup();
        const walletBack = Meta.wallet === 250;
        const snapBack = !!UI._snapshot;
        return { midRun, bad, badNoChange, valOnly, afterValOnly, ok,
                 backupIsPrev: backup === before, importedWallet, runDead, snapGone,
                 resumeCardGone, restored, walletBack, snapBack };
    })()""")
    page.wait_for_timeout(300)
    ok4 = (t4['midRun'] and (not t4['bad']) and t4['badNoChange'] and t4['valOnly']
           and t4['afterValOnly'] and t4['ok'] and t4['backupIsPrev']
           and t4['importedWallet'] == 12345 and t4['runDead'] and t4['snapGone']
           and t4['resumeCardGone'] and t4['restored'] and t4['walletBack'] and t4['snapBack'])
    record('T4 Phase 2 import safety: guard/backup/replace/restore round-trip', ok4, json.dumps(t4)[:600])

    # T4b: the UI arm→confirm on the town settings tab Import button (run live)
    t4b = page.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        // stranger save exported first (slot holds 777 while exporting)
        Meta.wallet = 777; saveGame(true);
        const other = exportSave();               // string: wallet 777
        // current game: mid-run delve with wallet 55
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Meta.wallet = 55; saveGame(true);
        UI.town(); UI.renderTab('settings');      // town Options tab → set-* buttons
        const box = document.getElementById('set-savestr');
        box.value = other;
        const btn = document.getElementById('set-import');
        btn.click();                       // first click: arms, must NOT import
        const armed = btn.dataset.armed === '1';
        const stillMine = Meta.wallet === 55 && !!(Run && !Run.endedBy);
        btn.click();                       // second click: confirmed import
        const replaced = Meta.wallet === 777 && Run === null;
        return { armed, stillMine, replaced };
    })()""")
    record('T4b settings Import arms on 1st click mid-run, replaces on 2nd',
           t4b['armed'] and t4b['stillMine'] and t4b['replaced'], str(t4b))

    # T4c: Restore Backup button in the same tab (armed, like the wipe)
    t4c = page.evaluate("""(() => {
        RT.time.freeze();
        UI.town(); UI.renderTab('settings');
        const btn = document.getElementById('set-restore');
        const first = btn.textContent.includes('Restore');
        btn.click();                       // arms
        const armed = btn.dataset.armed === '1';
        btn.click();                       // restores the pre-import save (wallet 55)
        const restoredWallet = Meta.wallet;
        return { first, armed, restoredWallet };
    })()""")
    record('T4c Restore Backup button armed-restores the pre-import save',
           t4c['first'] and t4c['armed'] and t4c['restoredWallet'] == 55, str(t4c))

    # ── T5 Phase 6: repeated floor-1 retreat (real player flow) ─────────
    page.evaluate("RT.time.freeze()")
    t5 = page.evaluate("""(() => {
        localStorage.clear(); boot();
        for (let i = 0; i < 5; i++) {
            startRun();                    // the real Delve button path
            runEnd('retreat');             // immediate retreat on floor 1
        }
        return { renown: Meta.renown, totalRuns: Meta.stats.totalRuns };
    })()""")
    page.wait_for_timeout(700)             # let the run-end modal mount
    t5b = page.evaluate("""(() => {
        const re = document.getElementById('re-town');
        if (re) re.click();                // Return to the Guild Tavern
        const h = Meta.history.slice(0, 5);
        return { history: h, renown: Meta.renown, totalRuns: Meta.stats.totalRuns,
                 legend: legendMult().toFixed(4), wallet: Meta.wallet,
                 saveHasRuns: (JSON.parse(localStorage.getItem(GAME.saveKey)).meta.stats.totalRuns) };
    })()""")
    hist = t5b.get('history', [])
    all3 = len(hist) == 5 and all(x.get('renown') == 3 for x in hist)
    all_retreat_f1 = len(hist) == 5 and all(x.get('floor') == 1 and x.get('endedBy') == 'retreat' and (x.get('kills') or 0) == 0 for x in hist)
    record('T5 Phase 6: 5 immediate floor-1 retreats — renown +3 each, totalRuns 5, legend x1.60',
           all3 and all_retreat_f1 and t5b['renown'] == 15 and t5b['totalRuns'] == 5
           and t5b['legend'] == '1.6000' and t5b['saveHasRuns'] == 5,
           json.dumps(t5b)[:500])

    # T5b: 79-renown tree math — how many quick retreats buy the whole tree
    t5b = page.evaluate("""(() => {
        const total = PERKS.reduce((s, pk) => s + pk.cost * pk.ranks, 0);
        return { perkTreeCost: total, quickRunsNeeded: Math.ceil(total / 3) };
    })()""")
    record('T5b perk tree = 79 renown → ' + str(t5b['quickRunsNeeded']) + ' floor-1 retreats',
           t5b['perkTreeCost'] == 79 and t5b['quickRunsNeeded'] == 27, str(t5b))

    # ── T6 rotation mid-play ────────────────────────────────────────────
    page2, errs6 = fresh_page(ctx)
    rot = page2.evaluate("""(() => {
        RT.time.freeze();
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        return true;
    })()""")
    page2.set_viewport_size({'width': 412, 'height': 915})   # portrait
    page2.wait_for_timeout(600)
    clip_p = page2.evaluate("""(() => {
        const bad = [];
        for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
            const el = document.querySelector(sel);
            if (!el) { bad.push(sel + ':missing'); continue; }
            const r = el.getBoundingClientRect();
            const vw = window.innerWidth;
            if (r.width <= 0) bad.push(sel + ':zero');
            if (r.left < -1 || r.right > vw + 1) bad.push(sel + ':offL' + Math.round(r.left));
        }
        // portrait rule: the menu bar is hidden by design (no left letterbox)
        if (!document.getElementById('menu-bar').classList.contains('hidden'))
            bad.push('menu-bar:should-be-hidden-in-portrait');
        return bad;
    })()""")
    page2.set_viewport_size({'width': 915, 'height': 412})   # landscape
    page2.wait_for_timeout(600)
    page2.evaluate("""(() => {
        Run.clickThrottle = 0; Run.clickCount = 0;
        RT.dice.queue(20);
        spawnEnemy('skeleton');
        const foe = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
        heroAttack(foe);
        RT.dice.clear();
    })()""")
    clip_l = page2.evaluate("""(() => {
        const bad = [];
        for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
            const el = document.querySelector(sel);
            if (!el) { bad.push(sel + ':missing'); continue; }
            const r = el.getBoundingClientRect();
            const vw = window.innerWidth;
            if (r.width <= 0) bad.push(sel + ':zero');
            if (r.left < -1 || r.right > vw + 1) bad.push(sel + ':offL' + Math.round(r.left));
        }
        // landscape rule: the menu bar rides the left letterbox, clear of the frame
        const bar = document.getElementById('menu-bar');
        const fr = document.getElementById('frame').getBoundingClientRect();
        const br = bar.getBoundingClientRect();
        const menuOK = !bar.classList.contains('hidden') && br.width > 0
                       && br.x + br.width <= fr.x + 1;
        return { bad, menuOK };
    })()""")
    record('T6 Phase 3 rotation: portrait→landscape mid-play, zones intact, menu live',
           rot and not clip_p and not clip_l['bad'] and clip_l['menuOK'] and not errs6,
           f"portrait={clip_p} landscape={clip_l} errs={errs6[:2]}")

    # ── T7 zone regression: full-party mid-run layout on 4 viewports ────
    VP = [(1280, 720, 'desktop'), (915, 412, 'android-landscape'), (800, 360, 'android-small'), (412, 915, 'portrait')]
    zone_ok = []
    for w, h, name in VP:
        page3, errs7 = fresh_page(ctx)
        page3.set_viewport_size({'width': w, 'height': h})
        page3.wait_for_timeout(700)
        page3.evaluate("""(() => {
            RT.time.freeze();
            Meta.settings.tutorial = false;
            startRun();
            Run.raid.order = ['necro','king','hero','archer','mage','engineer','cleric'];
            const lv = {king:3, archer:6, mage:2, engineer:4, cleric:2, necro:3};
            for (const k of Object.keys(lv)) {
                if (!Run.allies[k]) Run.allies[k] = {lvl:1, hp:1, max:1, mana:0, manaMax:60, dead:false, animT:0, dpsWin:0, hpsWin:0, spCd:0};
                Run.allies[k].lvl = lv[k]; Run.allies[k].dead = false;
            }
            Run.raid.petType = 'golem';
            Run.gold = 123456; Run.floor = 12; Run.phase = 7;
            Run.augments = ['pierce','pierce','keen','loaded','heartsurg','tempo'];
            Run.stats = {STR:14, DEX:12, CON:12, CHA:10};
            recalcRun();
            Object.values(Run.allies).forEach(a => { if (a && a.max) { a.hp = a.max; a.mana = a.manaMax || 60; } });
            Run.hero.hp = Run.hero.max; Run.hero.mana = Run.hero.manaMax;
            recalcRun(); UI.raid(); UI.hud();
            return true;
        })()""")
        page3.wait_for_timeout(400)
        z = page3.evaluate("""(() => {
            const bad = [];
            const f = document.getElementById('frame');
            if (!f) return ['frame:missing'];
            const fr = f.getBoundingClientRect();
            for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
                const el = document.querySelector(sel);
                if (!el) { bad.push(sel + ':missing'); continue; }
                const r = el.getBoundingClientRect();
                if (r.width <= 0 || r.height <= 0) bad.push(sel + ':zero');
                if (r.left < fr.left - 0.5 || r.right > fr.right + 0.5) bad.push(sel + ':spill');
                const clip = el.scrollWidth > Math.ceil(r.width) + 1;
                if (clip) bad.push(sel + ':clipped');
            }
            // the PT3.2 rule: HUD cards ride above the old spot (stage y < 65)
            const su = py => (py - fr.y) / fr.h * 360;
            for (const sel of ['.hud-tl', '.hud-tr']) {
                const el = document.querySelector(sel);
                if (el && su(el.getBoundingClientRect().bottom) > 65.5) bad.push(sel + ':belowOldSpot');
            }
            // menu bar: hidden when there is no left letterbox (desktop fill,
            // portrait); visible and inside the letterbox on Android landscape
            const bar = document.getElementById('menu-bar');
            const br = bar.getBoundingClientRect();
            const portrait = window.matchMedia('(max-aspect-ratio: 4/5)').matches;
            if (portrait || fr.left < 54) {
                if (!bar.classList.contains('hidden')) bad.push('menu-bar:should-be-hidden');
            } else {
                if (bar.classList.contains('hidden')) bad.push('menu-bar:should-be-visible');
                else if (br.x + br.width > fr.left + 1) bad.push('menu-bar:overlaps-frame');
            }
            return bad;
        })()""")
        zone_ok.append((name, not z, z, len(errs7)))
        page3.close()
    allz = all(ok for _, ok, _, _ in zone_ok)
    record('T7 zone regression on 4 viewports (PT3.2 rules + menu-bar design)', allz, str(zone_ok))

    # ── T8 failed-load lock: corrupt save never gets overwritten ────────
    page4, errs8 = fresh_page(ctx)
    t8 = page4.evaluate("""(() => {
        // simulate a corrupted main save slot
        localStorage.clear();
        localStorage.setItem(GAME.saveKey, '{corrupted!!!');
        const backupBefore = localStorage.getItem(GAME.backupKey);
        const saved = localStorage.getItem(GAME.saveKey);
        loadGame();                       // fails, preserves raw bytes, locks
        const locked = _saveLocked === true;
        const backupNow = localStorage.getItem(GAME.backupKey);
        saveGame(true);                   // must be refused by the lock
        const afterSave = localStorage.getItem(GAME.saveKey);
        const preserved = afterSave === saved;
        hardReset();                       // a confirmed wipe unlocks
        const unlocked = _saveLocked === false;
        return { locked, backupNow, preserved, unlocked,
                 rawBackedUp: backupNow === saved };
    })()""")
    record('T8 Phase 2: failed load preserves the corrupted save (auto-save locked)',
           t8['locked'] and t8['preserved'] and t8['rawBackedUp'] and t8['unlocked'] and not errs8,
           str(t8))

    browser.close()

passed = sum(1 for r in results if r['ok'])
print(f"\n{passed}/{len(results)} tests passed")
if OUT:
    json.dump({'build': BUILD, 'results': results}, open(OUT, 'w'), indent=1)
sys.exit(0 if passed == len(results) else 1)
