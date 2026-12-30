#!/usr/bin/env python3
"""Phase 4 (Gameplay polish) baseline measurement harness + Phase 6 farm-rate
timing — run against the UNTOUCHED live build.

No game-code changes: all instrumentation is runtime-only (in-page wrappers),
exactly like the PT1-PT3 harnesses. Measurements (per the v26.12.26-PT1 plan,
Phase 4 and Phase 6):

  S1  input pipeline latency, real mouse events:
        mousedown -> pressStart -> pressEnd(mouseup) -> heroAttack accepted
        -> dealDamage/float pushed -> presented frame (next rAF) -> audio call
      PT1.11: quick attacks fire ON THE RELEASE — the tap's hold time is part
      of the measured pipeline (a 40 ms synthetic press keeps the target
      honest). Provisional target: visible acknowledgment within 50 ms.
  S2  damage integrity: rapid taps (faster than the 0.25 s throttle) must
        produce exactly one damage event per ACCEPTED tap and none for
        throttled taps. No duplicates, no drops.
  S3  frame pacing during active combat (rAF delta distribution).
  S4  charged attack (1.5 s hold) — PT1.11 regression: the hold must open
        with ZERO quick-attack swings; the release fires the full-charge
        strike and sets the 90 s cooldown.
  S5  Phase 6 farm loop: 10 REAL-CLICK floor-1 retreat cycles; renown, legend
        and wall-clock per cycle -> farm Renown/hour (with and without Mastery).
  S6  Phase 6 honest comparison: clear floor 1 (Tyrant, draft, merchant),
        descend to floor 2, retreat -> Renown/hour for shallow honest play.

Usage: python3 phase4_polish_harness.py <index.html> [--json out.json]
       (default: the repo-root index.html built by build.py)
"""
import json, sys, time, statistics, os

try:
    import playwright
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError
except ImportError:
    print('playwright required'); sys.exit(2)

def _default_build():
    """R1: resolve the repo root (dir with version.txt), use its index.html."""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(4):
        if os.path.isfile(os.path.join(d, 'version.txt')):
            return os.path.join(d, 'index.html')
        d = os.path.dirname(d)
    return 'index.html'

BUILD = sys.argv[1] if len(sys.argv) > 1 else _default_build()
OUT = sys.argv[1+sys.argv.index('--json')] if '--json' in sys.argv else None
URL = 'file://' + os.path.abspath(BUILD)

results, measures = [], {}
def record(name, ok, detail=''):
    results.append({'test': name, 'ok': bool(ok), 'detail': str(detail)[:4000]})
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  —  {detail}" if detail else ''))

INSTRUMENT = """
(() => {
  window.__P4 = {ev:[], press:[], accept:[], dmg:[], floats:[], audio:[], frames:[],
                 animIdle:[], animWasAttack:false, charged:[]};
  const P4 = window.__P4;
  window.addEventListener('mousedown', e => P4.ev.push({ts:e.timeStamp, t:performance.now()}), true);
  const _ps = window.pressStart, _pe = window.pressEnd;
  const mopen = () => !!(typeof UI !== 'undefined' && UI.modalOpen);
  window.pressStart = function(x, y){ const t = performance.now(); P4.press.push({k:'down', t, modal:mopen()}); return _ps(x, y); };
  window.pressEnd = function(){ const t = performance.now(); P4.press.push({k:'up', t, modal:mopen()}); return _pe(); };
  const _ha = window.heroAttack;
  window.heroAttack = function(target){
    const t0 = performance.now(), cc = Run ? Run.clickCount : -1;
    _ha(target);
    const acc = !!(Run && Run.clickCount > cc);
    P4.press.push({k:'atk', t0, t:performance.now(), accepted:acc, modal:mopen()});
    if (acc) P4.accept.push({t:t0});
  };
  const _dd = window.dealDamage;
  window.dealDamage = function(e, dmg, isCrit, roll, silent){
    P4.dmg.push({t:performance.now(), dmg, crit:!!isCrit, silent:!!silent,
                 hpAfter:(e && !e.dead) ? Math.max(0, e.hp - dmg) : 0});
    return _dd(e, dmg, isCrit, roll, silent);
  };
  const _af = window.addFloat;
  window.addFloat = function(){ P4.floats.push(performance.now()); return _af.apply(null, arguments); };
  const _pl = AudioSys.play;               // const object — no window property
  AudioSys.play = function(key, vol){ P4.audio.push({t:performance.now(), key}); return _pl.call(AudioSys, key, vol); };
  const tick = ts => {
    P4.frames.push(ts);
    if (Run && Run.hero) {
      if (P4.animWasAttack && Run.hero.anim === 'idle') P4.animIdle.push(performance.now());
      P4.animWasAttack = (Run.hero.anim === 'attack');
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
})();
"""

def fresh_ctx(p, w=1280, h=720):
    ctx = p.chromium.launch().new_context(viewport={'width': w, 'height': h})
    page = ctx.new_page()
    errs = []
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append(str(e)))
    # PT1.1: DOMContentLoaded, not 'load' — the Google-Fonts @import can stall
    # the load event when the CDN is unreachable (PT0 §2 flake class); the
    # game boots synchronously at script end and no check needs 'load'.
    # PT1.3: the one-retry from pt3_harness's fresh_page — a 5 MB file://
    # navigation very occasionally stalls past 30 s in this sandbox (PT0 §2
    # proved immediate retries always pass); no assertion is touched.
    try:
        page.goto(URL, wait_until='domcontentloaded')
    except PWTimeoutError:
        page.goto(URL, wait_until='domcontentloaded', timeout=60000)
    page.wait_for_timeout(900)
    page.evaluate("Meta.settings.tutorial = false;")
    return ctx, page, errs

def fresh_wide(p):
    """1440x720 — 80 px side margins, so the left menu bar is visible in-run
    (at exact 16:9 the bar hides and RETREAT is unreachable)."""
    return fresh_ctx(p, 1440, 720)

def cv_center(page):
    b = page.evaluate("(() => { const r = document.getElementById('cv').getBoundingClientRect(); return {x:r.x, y:r.y, w:r.width, h:r.height}; })()")
    return b['x'] + b['w'] * 0.5, b['y'] + b['h'] * 0.5

def tap(page, x, y, press_ms=40):
    page.mouse.move(x, y)
    page.mouse.down()
    page.wait_for_timeout(press_ms)
    page.mouse.up()

def resolve_dm(page):
    """Resolve a Dungeon Master boundary modal if one is up: the PT1.6
    attribute sheet first (confirm as-is — unspent points stay banked),
    then the d20 check (choice -> roll -> continue). State-aware: the
    choice buttons stay in the DOM (hidden) after picking, so every step
    is gated on its panel actually being visible."""
    if not page.evaluate("UI.modalOpen"):
        return False
    if page.evaluate("(() => !!document.getElementById('attr-rows'))()"):
        # PT1.6 phase 9.5: the character sheet waits before the check
        page.evaluate("document.getElementById('attr-ok').click()")
        page.wait_for_timeout(250)
    if page.evaluate("(() => { const c = document.getElementById('dm-choices'); return c && c.style.display !== 'none'; })()"):
        page.evaluate("document.querySelector('[data-choice]').click()")
        page.wait_for_timeout(1100)
    if page.evaluate("(() => { const r = document.getElementById('dm-roll'); return r && r.style.display !== 'none'; })()"):
        page.evaluate("document.getElementById('dm-continue').click()")
        page.wait_for_timeout(200)
    return True

def do_retreat(page):
    """Arm->confirm the menu-bar RETREAT slot with DM-race retries.
    Returns True when the run has ended and the run-end modal is up."""
    for _ in range(4):
        resolve_dm(page)
        if page.evaluate("UI.modalOpen"):
            page.wait_for_timeout(150)
            continue
        slot = page.evaluate("(() => { const r = document.querySelector('#menu-bar [data-mb=\"delve\"]').getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; })()")
        if slot.get('x', 0) == 0 and slot.get('y', 0) == 0:
            page.wait_for_timeout(200)
            continue
        page.mouse.click(slot['x'], slot['y'])          # arm
        page.wait_for_timeout(150)
        armed = page.evaluate("(() => { const s = document.querySelector('#menu-bar [data-mb=\"delve\"]'); return !!s.dataset.armed; })()")
        if not armed:
            continue
        page.mouse.click(slot['x'], slot['y'])           # confirm -> runEnd('retreat')
        try:
            page.wait_for_selector('#re-town', timeout=3000)
            return True
        except Exception:
            pass
        if page.evaluate("Run && Run.endedBy"):
            return True
    return False

def pctl(xs, q):
    if not xs: return 0.0
    xs2 = sorted(xs); k = max(0, min(len(xs2)-1, int(round(q * (len(xs2)-1)))))
    return xs2[k]

with sync_playwright() as p:
    # ── S0 boot sanity ─────────────────────────────────────────────────
    ctx, page, errs = fresh_ctx(p)
    ver = page.evaluate("GAME.version")
    record('S0 boot: version badge, zero console errors', ver == 'v26.12.31-DEV-RPT0.1' and not errs,
           f'ver={ver} errors={errs[:3]}')

    # ── S1 + S2 + S3: one combat session ─────────────────────────────
    page.evaluate("startRun();")
    page.wait_for_timeout(400)
    page.evaluate(INSTRUMENT)
    cx, cy = cv_center(page)
    page.wait_for_function("Run && !Run.endedBy && Run.enemies.some(e => !e.dead)", timeout=15000)

    # S1: 30 accepted taps at 280 ms interval (below the 0.25 s throttle)
    fumb0 = page.evaluate("Run.fumbles")
    page.evaluate("window.__P4.ev.length = 0; window.__P4.press.length = 0; window.__P4.accept.length = 0; window.__P4.dmg.length = 0; window.__P4.floats.length = 0; window.__P4.audio.length = 0; window.__P4.frames.length = 0;")
    for i in range(30):
        tap(page, cx, cy)
        page.wait_for_timeout(280)
    page.wait_for_timeout(700)
    s1 = page.evaluate("JSON.stringify(window.__P4)")
    s1 = json.loads(s1)
    evs, acc, dmgs, floats, frames = s1['ev'], s1['accept'], s1['dmg'], s1['floats'], s1['frames']
    main_dmg = [d for d in dmgs if not d['silent']]
    atks = [e for e in s1['press'] if e['k'] == 'atk']
    accepted = [a for a in atks if a['accepted']]
    rejected = [a for a in atks if not a['accepted']]

    # per-gesture pipeline (PT1.11: quick attacks fire ON THE RELEASE — the
    # opening swing of a tap lands just AFTER its mouseup, inside the same
    # gesture window): each mousedown -> its attack call -> its mouseup,
    # classifying taps that were throttled / stunned / modal-blocked OUT of
    # the latency stats (they legitimately produce no attack feedback).
    ups = [x for x in s1['press'] if x['k'] == 'up']
    atk_evs = [x for x in s1['press'] if x['k'] == 'atk']
    downs = [x for x in s1['press'] if x['k'] == 'down']
    gestures = []
    for idx, e in enumerate(evs):
        nxt = evs[idx + 1]['t'] if idx + 1 < len(evs) else float('inf')
        atk = next((a for a in atk_evs if e['t'] - 1 <= a['t'] <= min(e['t'] + 400, nxt)), None)
        up = next((u for u in ups if e['t'] <= u['t'] <= min(e['t'] + 600, nxt)), None)
        if atk is None:
            gestures.append({'status': 'throttled-or-stunned'}); continue
        if atk['modal']:
            gestures.append({'status': 'modal-blocked'}); continue
        if not atk['accepted']:
            gestures.append({'status': 'rejected'}); continue
        acc = atk['t0']            # pre-call timestamp — damage/float/audio land inside [t0, t]
        post = atk['t']
        d = next((x for x in main_dmg if acc - 1 <= x['t'] <= post + 150), None)
        fl = next((f for f in floats if acc - 1 <= f <= post + 150), None)
        snd = next((s for s in s1['audio'] if acc - 1 <= s['t'] <= post + 150 and s['key'] in ('swing', 'gold')), None)
        pres = next((f for f in frames if f >= post), None)
        gestures.append({'status': 'accepted', 'md': e['t'], 'up': up['t'] if up else None, 'acc': acc,
                         'dmg': d['t'] if d else None, 'float': fl,
                         'snd': snd['t'] if snd else None, 'present': pres})

    acc_g = [g for g in gestures if g['status'] == 'accepted']
    counts = {s: sum(1 for g in gestures if g['status'] == s) for s in
              ('accepted', 'throttled-or-stunned', 'modal-blocked', 'rejected', 'no-up')}
    fumb1 = page.evaluate("Run.fumbles")
    fumb_s1 = fumb1 - fumb0
    tap_to_visible = [g['present'] - g['md'] for g in acc_g if g['present'] is not None]
    ev_to_game = [dd['t'] - e['t'] for dd, e in zip(downs, evs[:len(downs)])]  # mousedown -> game entry
    down_to_acc = [g['acc'] - g['md'] for g in acc_g]                          # press -> accepted (PT1.2: the immediate ack)
    acc_to_float = [g['float'] - g['acc'] for g in acc_g if g['float'] is not None]
    acc_to_hp = [g['dmg'] - g['acc'] for g in acc_g if g['dmg'] is not None]
    acc_to_snd = [g['snd'] - g['acc'] for g in acc_g if g['snd'] is not None]
    down_to_present = [g['present'] - g['md'] for g in acc_g if g['present'] is not None]

    def mean(xs): return statistics.mean(xs) if xs else 9999.0
    m2v_mean = mean(tap_to_visible)
    m2v_p95 = pctl(tap_to_visible, .95) if tap_to_visible else 9999.0
    m2v_max = max(tap_to_visible) if tap_to_visible else 9999.0
    s1_ok = (len(acc_g) >= 20 and mean(down_to_acc) < 50 and m2v_max < 400)
    record('S1 tap-to-visible latency (30 real taps, per-gesture pipeline, PT1.11 release-fired)', s1_ok,
           f'accepted {len(acc_g)}/{len(gestures)} (throttled/stunned {counts["throttled-or-stunned"]}, '
           f'modal {counts["modal-blocked"]}, fumbles {fumb_s1}) · tap-to-visible mean {m2v_mean:.1f} ms · '
           f'p95 {m2v_p95:.1f} ms · max {m2v_max:.1f} ms · '
           f'mousedown->game-entry mean {mean(ev_to_game):.2f} ms · press->accepted mean {mean(down_to_acc):.2f} ms · '
           f'accepted->float mean {mean(acc_to_float):.2f} ms · accepted->HP mean {mean(acc_to_hp):.2f} ms · '
           f'accepted->audio-call mean {mean(acc_to_snd):.2f} ms · '
           f'press->presented-frame mean {mean(down_to_present):.2f} ms (p95 {pctl(down_to_present, .95):.1f} ms — the game-side ack: '
           f'the swing fires on the release now, not the press — PT1.11)')
    measures['S1'] = {'accepted': len(acc_g), 'counts': counts, 'fumbles': fumb_s1,
                      'tap_to_visible_mean_ms': m2v_mean, 'p95_ms': m2v_p95, 'max_ms': m2v_max,
                      'mousedown_to_game_entry_mean_ms': mean(ev_to_game),
                      'press_to_accepted_mean_ms': mean(down_to_acc),
                      'accepted_to_float_mean_ms': mean(acc_to_float),
                      'accepted_to_hp_mean_ms': mean(acc_to_hp),
                      'accepted_to_audio_mean_ms': mean(acc_to_snd),
                      'press_to_presented_mean_ms': mean(down_to_present),
                      'press_to_presented_p95_ms': pctl(down_to_present, .95)}
    target_50 = m2v_p95 <= 50.0
    print(f"      provisional target (tap ack <= 50 ms): {'MET on desktop headless' if target_50 else 'NOT met on desktop headless — p95 ' + format(m2v_p95, '.1f') + ' ms'}")

    # S2: integrity — every accepted tap produced exactly one main damage event
    # (fumbles are accepted but deal no damage — subtract them)
    n_acc, n_main = len(accepted), len(main_dmg)
    dupes = n_main - (n_acc - fumb_s1)
    record('S2 damage integrity (S1 taps): 1 damage event per accepted tap', n_main == n_acc - fumb_s1 and n_acc > 0,
           f'accepted {n_acc} (fumbles {fumb_s1}), main damage events {n_main}, '
           f'duplicate/dropped {dupes}')

    fumb2a = page.evaluate("Run.fumbles")
    page.evaluate("window.__P4.dmg.length = 0; window.__P4.press.length = 0;")
    for i in range(25):
        tap(page, cx, cy, press_ms=30)
        page.wait_for_timeout(120)          # ~6.5 taps/s — faster than the throttle
    page.wait_for_timeout(400)
    fumb2b = page.evaluate("Run.fumbles")
    fumb_s2 = fumb2b - fumb2a
    s2 = json.loads(page.evaluate("JSON.stringify(window.__P4)"))
    atks2 = [e for e in s2['press'] if e['k'] == 'atk']
    acc2 = [a for a in atks2 if a['accepted']]
    rej2 = [a for a in atks2 if not a['accepted']]
    main2 = [d for d in s2['dmg'] if not d['silent']]
    s2_ok = (len(main2) == len(acc2) - fumb_s2) and (len(rej2) + len(acc2) == len(atks2)) and len(acc2) > 0
    record('S2 damage integrity (rapid taps > throttle): no dupes, no drops, throttled taps silent',
           s2_ok, f'taps {len(atks2)} -> accepted {len(acc2)} (fumbles {fumb_s2}) / throttled {len(rej2)}; '
                  f'damage events {len(main2)} (expected accepted-minus-fumbles). '
                  f'Throttled taps produced {len(s2["dmg"]) - len(main2)} splash-only events')

    # S3: frame pacing during combat
    pacing = [b - a for a, b in zip(s2['frames'], s2['frames'][1:]) if 0 < (b - a) < 1000]
    fps = 1000 / statistics.mean(pacing) if pacing else 0
    within17 = sum(1 for d in pacing if d <= 17.0) / len(pacing) * 100 if pacing else 0
    measures['S3'] = {'avg_fps': fps, 'p95_ms': pctl(pacing, .95), 'max_ms': max(pacing),
                      'pct_within_17ms': within17, 'samples': len(pacing)}
    record('S3 frame pacing (active combat, desktop headless baseline)',
           len(pacing) > 200,
           f"avg {fps:.1f} FPS · p95 frame {pctl(pacing, .95):.1f} ms · max {max(pacing):.1f} ms · "
           f"{within17:.1f}% of frames <= 17 ms · {len(pacing)} samples")
    ctx.browser.close()   # R5: close the BROWSER too — a leaked idle Chromium per check starved S6 (and skews its wall-clock measurements)

    # ── S4 charged attack baseline (no judgement) ────────────────────
    ctx4, page4, errs4 = fresh_ctx(p)
    page4.evaluate("startRun();")
    page4.wait_for_timeout(300)
    page4.evaluate(INSTRUMENT)
    cx4, cy4 = cv_center(page4)
    page4.wait_for_function("Run && !Run.endedBy && Run.enemies.some(e => !e.dead)", timeout=15000)
    page4.mouse.move(cx4, cy4); page4.mouse.down()
    page4.wait_for_timeout(1500)
    page4.mouse.up()
    page4.wait_for_timeout(600)
    s4 = json.loads(page4.evaluate("JSON.stringify(window.__P4)"))
    downs4 = [x for x in s4['press'] if x['k'] == 'down']
    ups4 = [x for x in s4['press'] if x['k'] == 'up']
    hold_ms = (ups4[0]['t'] - downs4[0]['t']) if downs4 and ups4 else 0
    alld = [d for d in s4['dmg'] if not d['silent']]
    # PT1.11: the hold must open with ZERO quick attacks (the owner's bug:
    # "a quick attack is being performed when triggering a charged attack")
    # — no damage may land between the down and the up. The release fires
    # the charged strike, whose damage lands after the up.
    open_swings = [d for d in alld if ups4 and d['t'] <= ups4[0]['t']]
    strike_dmg = [d for d in alld if ups4 and d['t'] > ups4[0]['t']]
    rel_to_dmg = (strike_dmg[0]['t'] - ups4[0]['t']) if ups4 and strike_dmg else None
    charged_logged = page4.evaluate("document.getElementById('log-lines').textContent.includes('Charged strike')")
    cd_set = page4.evaluate("Run && Run.hero ? Run.hero.chargeCd > 0 : false")
    fired = charged_logged and cd_set and len(strike_dmg) >= 1 and len(open_swings) == 0
    record('S4 charged strike (1.5 s hold, PT1.11): ZERO opening quick attacks, full-charge strike fires on release',
           fired and not errs4,
           f"hold {hold_ms:.0f} ms · opening swings {len(open_swings)} · release->strike-damage {rel_to_dmg if rel_to_dmg is not None else -1:.1f} ms · "
           f"strike damage {strike_dmg[0]['dmg'] if strike_dmg else 0} · 90 s cooldown set: {cd_set} · log line: {charged_logged}")
    measures['S4'] = {'hold_ms': hold_ms, 'fired': fired, 'opening_swings': len(open_swings),
                      'release_to_dmg_ms': rel_to_dmg,
                      'damage': strike_dmg[0]['dmg'] if strike_dmg else None}
    ctx4.browser.close()

    # ── S5 Phase 6 farm loop (real clicks) ────────────────────────────
    ctx5, page5, errs5 = fresh_wide(p)
    cycles = []
    ren0 = page5.evaluate("[Meta.renown, Meta.stats.totalRuns, legendMult()]")
    dm_hits = 0
    for i in range(10):
        t0 = time.time()
        page5.evaluate("if (UI.modalOpen) UI.closeModal();")
        btn = page5.evaluate("(() => { const r = document.getElementById('btn-descend').getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; })()")
        page5.mouse.click(btn['x'], btn['y'])
        page5.wait_for_function("Run && !Run.endedBy", timeout=8000)
        # wait until the menu bar is laid out (it hides in town / at 16:9)
        page5.wait_for_function("(() => { const b = document.getElementById('menu-bar'); const s = b && b.querySelector('[data-mb=\"delve\"]'); return s && !b.classList.contains('hidden') && s.getBoundingClientRect().width > 0; })()", timeout=8000)
        dm_hits += 1 if resolve_dm(page5) else 0
        ok_r = do_retreat(page5)
        if not ok_r:
            record('S5 Phase 6 farm loop: 10 real-click floor-1 retreat cycles', False,
                   f'cycle {i+1}: retreat arm->confirm did not end the run')
            break
        re = page5.evaluate("(() => { const r = document.getElementById('re-town').getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; })()")
        page5.mouse.click(re['x'], re['y'])
        page5.wait_for_function("!Run && document.getElementById('town').classList.contains('open')", timeout=8000)
        page5.wait_for_timeout(250)
        cycles.append(time.time() - t0)
    ren1 = page5.evaluate("[Meta.renown, Meta.stats.totalRuns, legendMult()]")
    dr, druns, dleg = ren1[0] - ren0[0], ren1[1] - ren0[1], ren1[2] - ren0[2]
    mean_cyc = statistics.mean(cycles)
    farm_rph = 3 * 3600 / mean_cyc
    farm_rph_m = 4.5 * 3600 / mean_cyc
    record('S5 Phase 6 farm loop: 10 real-click floor-1 retreat cycles',
           dr == 30 and druns == 10 and abs(dleg - 1.2) < 1e-9 and not errs5,
           f'cycles avg {mean_cyc:.2f} s (min {min(cycles):.2f} / max {max(cycles):.2f}) · renown +{dr} (3/cycle) · '
           f'totalRuns +{druns} · legend +{dleg:.2f} · DM interrupts resolved {dm_hits}')
    print(f"      farm rate: {farm_rph:.0f} Renown/hour (Mastery perk: {farm_rph_m:.0f}/h)")
    measures['S5'] = {'cycles_s': cycles, 'mean_cycle_s': mean_cyc, 'renown_per_cycle': 3,
                      'farm_renown_per_hour': farm_rph, 'farm_renown_per_hour_mastery': farm_rph_m,
                      'legend_gain': dleg, 'dm_interrupts': dm_hits, 'errors': errs5[:3]}
    ctx5.browser.close()

    # ── S6 Phase 6 honest shallow run (clear floor 1, descend, retreat) ─
    ctx6, page6, errs6 = fresh_wide(p)
    t0 = time.time()
    page6.evaluate("startRun();")
    cx6, cy6 = cv_center(page6)
    t_clear1 = None
    deadline = time.time() + 300
    handled = {'draft': 0, 'merchant': 0, 'dm': 0}
    while time.time() < deadline:
        st = page6.evaluate("(() => { return {run: !!Run, ended: !!Run && !!Run.endedBy, modal: UI.modalOpen, floor: Run ? Run.floor : 0, phase: Run ? Run.phase : 0, foes: Run ? Run.enemies.filter(e=>!e.dead).length : 0}; })()")
        if not st['run'] or st['ended']:
            break
        if st['modal']:
            if page6.query_selector('.draft-card'):
                page6.evaluate("document.querySelector('.draft-card').click()"); handled['draft'] += 1
            elif page6.evaluate("(() => !!document.getElementById('attr-rows'))()"):
                # PT1.6: the attribute sheet at the phase-9.5 boundary —
                # confirm as-is (unspent points stay banked), then the check
                page6.evaluate("document.getElementById('attr-ok').click()"); handled['dm'] += 1
                page6.wait_for_timeout(250)
            elif page6.evaluate("(() => { const c = document.getElementById('dm-choices'); return c && c.style.display !== 'none'; })()"):
                page6.evaluate("document.querySelector('[data-choice]').click()"); handled['dm'] += 1
                page6.wait_for_timeout(1100)   # let the d20 roll resolve (~10 ticks x 85 ms)
            elif page6.evaluate("(() => { const r = document.getElementById('dm-roll'); return r && r.style.display !== 'none'; })()"):
                page6.evaluate("document.getElementById('dm-continue').click()")
            elif page6.query_selector('#mkt-descend'):
                page6.evaluate("document.getElementById('mkt-descend').click()"); handled['merchant'] += 1
            page6.wait_for_timeout(120)
            continue
        if st['floor'] >= 2:
            break   # on floor 2 — go retreat
        tap(page6, cx6, cy6, press_ms=25)
        page6.wait_for_timeout(265)
    t_clear1 = time.time() - t0
    # retreat on floor 2
    fl = page6.evaluate("Run ? Run.floor : 0")
    if fl >= 2:
        page6.wait_for_function("(() => { const b = document.getElementById('menu-bar'); const s = b && b.querySelector('[data-mb=\"delve\"]'); return s && !b.classList.contains('hidden') && s.getBoundingClientRect().width > 0; })()", timeout=8000)
        do_retreat(page6)
        page6.wait_for_selector('#re-town', timeout=8000)
        page6.evaluate("document.getElementById('re-town').click()")
        page6.wait_for_timeout(400)
    t_total = time.time() - t0
    st6 = page6.evaluate("(() => { const h = Meta.history[0] || {}; return {renown:h.renown, floor:h.floor, endedBy:h.endedBy, bossKills: Meta.stats.totalKills, legend: legendMult()}; })()")
    honest_rph = (st6['renown'] or 0) * 3600 / t_total
    record('S6 Phase 6 honest shallow run: clear floor 1 (draft+merchant), retreat on floor 2',
           (st6['endedBy'] == 'retreat' and st6['floor'] == 2 and not errs6),
           f"wall {t_total:.1f} s (floor-1 clear {t_clear1:.1f} s) · retreated floor {st6['floor']} · renown +{st6['renown']} "
           f"(3 + 2 floor + 1 boss) · draft picks {handled['draft']} · merchant {handled['merchant']} · DM events {handled['dm']}")
    print(f"      honest shallow rate: {honest_rph:.0f} Renown/hour vs farm {farm_rph:.0f}/h")
    measures['S6'] = {'wall_s': t_total, 'floor1_clear_s': t_clear1, 'renown': st6['renown'],
                      'honest_renown_per_hour': honest_rph, 'handled': handled, 'errors': errs6[:3]}
    ctx6.browser.close()

print('\n' + '=' * 72)
print(f"{sum(1 for r in results if r['ok'])}/{len(results)} measurement checks recorded")
if OUT:
    with open(OUT, 'w') as f:
        json.dump({'results': results, 'measures': measures}, f, indent=2)
    print('measures ->', OUT)
