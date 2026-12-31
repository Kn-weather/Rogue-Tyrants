#!/usr/bin/env python3
"""Regression harness for the current release (v26.12.31-DEV-PT0.3) — Chromium
headless via Playwright. Born as the v26.12.26-PT3 suite; R1 moved it to
 tests/ and re-pinned T1 to the restructure series (the release gate rule:
the suite must never lag a release). The owner's v26.12.28-PT9 reorganize
moved it to patch/ (an identical twin lives in .github/workflows/).

Re-runs every PT1 + PT2 test (plan rule 7) + the PT3 regression suite for the
parked-delve save fix (plan rule 8 — every confirmed bug gets a permanent
regression test).

  T1-T8, R1-R4, P0-a..d   the full 21-test PT1+PT2 suite (unchanged scope)
  W1  parked delve survives a direct town saveGame(true)   (was: wiped)
  W2  parked delve survives menuMute()                    (was: wiped)
  W3  parked delve survives the REAL 10-second loop autosave (was: wiped)
  W4  reload after town saves: RESUME card still up; clicking DESCEND
      resumes the parked floor; UI._snapshot is consumed by startRun
  W5  after the resumed run ends (retreat) the snapshot does NOT resurrect
  W6  abandon still kills the parked delve (deliberate path, unchanged)
  W7  import while parked still replaces the delve — and the pre-import
      backup preserves the parked run byte-for-byte
  W8  Restore Backup revives the parked delve (card back up, persists)
  F1a old-format pending tavern buff resolves from the live TOWN_BUFFS
      definitions — stale saved names/magnitudes never win (R0 finding 1)
  F1b a granted tavern buff persists as an ID, previews by name, and
      applies on the next delve with the definition's live values
  F2a an old-format market save (roster baked in, tampered names/bases)
      re-syncs names, volatility and base prices from the definitions
      while keeping the runtime state (R0 finding 2)
  F2b a fresh market save persists RUNTIME STATE ONLY — no baked roster
  N1  every menu-bar tab opens a peek that pauses combat — and the raid
      state is really frozen (fingerprint identical over real time)
  N2  sword AND DESCEND-in-peek close the peek and resume the SAME run
      (floor/gold/kills fingerprint — the PT1.1 fix); a run-less town
      still DESCENDs fresh
  N3  five desktop navigation/resume cycles: state identical every cycle,
      ONE animation loop (updateRun calls == rAF ticks), ONE damage event
      per tap (no duplicated input listeners)
  N4  Android landscape 915x412: menu bar visible in-run, five cycles green
  N5  Android portrait 412x915: bar hidden by design, rail navigates,
      raid marches unharmed
  R2  (rewritten PT1.2 + PT1.11) charge debounce with real mouse events:
      120/350ms holds = plain attacks paid on the RELEASE; an 800ms hold =
      charged strike ONLY (no quick attack) + cd
  C1  the PT1.2 quick table on the FROZEN clock — 100/200/450ms holds stay
      plain attacks ('pressed', one release-fired swing, no charge, no cd)
  C2  the PT1.2 charge table on the frozen clock — 500ms arms at the
      threshold (below the charge floor, still a plain attack); 900ms is a
      charged strike; 1500ms reaches FULL charge (state 'full', the
      one-time FULL CHARGE cue, a 100% strike)
  C3  rapid clicking — 10 fast real taps: plain attacks only, zero
      accidental charges, exactly one damage event per accepted tap
  C4  pointer interruption — touchcancel + pointercancel mid-charge = safe
      cancel (no attack, no cooldown); the next tap starts fresh
  C5  release OUTSIDE the canvas — the hold charges, the off-field release
      resolves through the window listener (strike fires), nothing sticks
  C6  window blur mid-charge — the release the page never sees cancels safely
  C7  stun interruption mid-charge — cancels on the next tick, the release
      is a no-op, no cooldown
  C8  state machine integrity — a second press during a live hold (two
      finger) is a plain swing that preserves the original clock; presses
      during the 90s cooldown stay quick-only (the cooldown state)
  C9  (PT1.11) the owner's bug, verbatim — "a quick attack is being performed
      when triggering a charged attack": a full hold to a charged release
      pays ONLY the strike (clickCount 0, exactly one damage event), while a
      sub-threshold tap and an armed-but-below-floor release still pay their
      quick attack on the release
  M1  the PT1.3 targeting ladder, three consecutive runs — living foes before
      Mimics before reward chests: with a foe + Mimic + chest up, the
      Grenadier's bomb and the companion's bite take the FOE; foe gone, both
      take the MIMIC; mimic gone, the bomb takes the CHEST (txChest)
  M2  Mimic lifecycle — spawns hostile, walks in, bites the raid line, dies to
      damage, counts toward phaseTarget, and pays the CHEST bounty (the hoard
      it swallowed) exactly once
  M3  rewards granted exactly once — a chest hammered past death (5 hits
      incl. post-kill) pays ONE bounty; the bomb's double-hit on a 1-hp chest
      pays ONE bounty; two lethal hits on a Mimic pay ONE bounty
  M4  no soft-lock, dead units — a DESTROYED chest never blocks the phase; a
      live chest waits by design (PT2 R3) and the player's click always opens
      it; a dead Grenadier leaves the companion cracking alone; a fully-fallen
      party with a live Mimic ends the run (no hang)
  P1  the PT1.3 passive framework contract — a synthetic probe passive (via
      RT.passives) proves the condition gate, the internal cooldown, the owner
      gate and unregistration; the shipped cleric_triage releases at full
      mana, holds while the debt lasts, and never ticks for a dead Cleric
  P2  existing ACTIVE abilities remain functional on the ladder — all six
      class specials cast without error; Cluster Bomb takes the Mimic (never
      the chest) while it stands; Shield Wall lands; volley/nova hurt the Mimic
  L1  (PT1.5) buff applied — name, effect, duration AND source on every
      granting surface (tavern, DM favor, DM curse, golden d20, Shield Wall)
  L2  (PT1.5) buff expired — each expiration logs its own notification with
      per-buff timing on the frozen clock
  L3  (PT1.5) boon acquired — name, effect, stack count; re-drafts of the
      same boon read as distinct stack-counted entries
  L4  (PT1.5) no duplicate spam — consecutive identical entries merge into
      one ×N line; the 12-line cap holds under a 200-line flood
  L5  (PT1.5) readable ordering — run-clock m:ss stamps on every entry,
      monotonic down the tray, merged repeats refresh their stamp
  L6  (PT1.5) tooltips on desktop AND mobile — click/tap a log entry, buff
      chip or boon chip -> the shared tooltip; the boon flyout stays open
  A1  (PT1.6) allocation works — the first DM meeting opens character
      creation with 8 points; spending + confirming persists the build,
      chains straight into the d20 check, and the boss begins on close
  A2  (PT1.6) point limits cannot be bypassed — + is refused at score 20
      and when the pool is dry; a refund flows back and re-spends; the
      confirm persists exactly what the sheet allowed
  A3  (PT1.6) scores never exceed 20 — a tampered save (25s, granted 99,
      odd milestone) loads clamped: scores 10-20, grants <= the lifetime
      cap, spent never above granted
  A4  (PT1.6) level-up points awarded correctly — the even-level ladder
      pays once per level through the REAL draft handler (multiclass ->
      L4 pays), never twice, and run-end banks nothing already paid
  A5  (PT1.6) attribute state saves and loads — export/import round-trips
      the build; a wiped profile adopts defaults; an old-format save (no
      attrs key) boots clean on the default sheet
  A6  (PT1.6) DM encounters use the correct modifiers — the 46 s timer is
      gone (no maybeDMEvent, no dmTimer fields), the phase-9.5 boundary
      goes straight to the check when no points wait, the strip shows the
      live scores, and the former 'INTISH'/"Lore" choices now name CHA
  E1  (PT1.7) base sustainability — hero regen 12/s, ally regen 7/s, every
      unit (incl. the Seraph at her 14-mana bolt) sustains its full cadence
      over 300 s with zero mana-starved frames
  E2  (PT1.7) haste delivers in full — at the max attack-speed stack
      (Quickdraw 3 + Action Economy x2 + Battle Hymn = 4.725x) the ally
      regen scales with the speed (33.07/s measured) and every unit
      sustains its promised cadence with zero starved frames
  E3  (PT1.7) no infinite mana — Arrow Rain still costs exactly 30 and
      refills only at the regen pace, the Cleric's resurrection debt still
      suppresses her heals under max haste, and a 100%-crit fireball window
      still drains the hero's bar
  E4  (PT1.7) the settings drive combat — ALLY_MANA_COST (fed by
      characters.yaml attack_mana) is what the attack loops actually spend;
      the specials still cost 30
  E5  (PT1.7) long-run gameplay — a 900-s window at the max stack
      (level-50 raid) stays mana-healthy: zero starved frames, bars never
      collapse
  E6  (PT1.7) the hero's crit-proc economy — at a realistic 20% crit rate
      with both crit boons drafted, ~all crits proc over a 120-s window
  V1  (PT1.8) the per-biome rosters — every biome dispatches its own foe
      models over the untouched chassis (the Gate keeps the 3D bodies), and
      all 32 new sprite sets load as real images
  V2  (PT1.8) the elite contract — orc chassis x the declared multipliers
      (HP 2.0 / dmg 1.25 / gold 4.0 from balance.elites.*), the champion art,
      gold-trim bar, never flies, announces in the log, pays exactly x4
  V3  (PT1.8) the dedicated boss models — all six biomes x (everyday Tyrant
      at 1.0 = the zone model, Major 1.35, Zone 1.75), the zone/major flags
      still ride the milestones
  V4  (PT1.8) the identity tints are retired — no PT5 sepia/hue milestone
      recoloring in the build (dedicated models replaced it), the enrage
      flash stays, drawEnemy dispatches on the per-biome sprite key
  V5  (PT1.8) the elite roll gate — phase 1 and the early floors (to 4)
      open clean, a forced low roll at floor 25 fields the champion as the
      wave's first foe (counting toward phaseTarget), a high roll fields none
  V6  (PT1.8) the new fields are transient — serializeRun never persists
      sprite/elite (the save stays PT6-shaped), and a fresh floor-25 wave
      re-derives its biome sprites from the floor alone
  I1  (PT1.9) boss drops award exactly once — the everyday Tyrant's forced
      roll, the Major's guaranteed flask and the Zone Boss's pair all land
      through the real killEnemy path (a second lethal hit on the corpse is
      a no-op), each announced by its own pickup line
  I2  (PT1.9) inventory limits are enforced — drops at the 3-flask cap are
      declined aloud (the shatter line), counts never exceed the cap
  I3  (PT1.9) potions function — a health flask heals every living member
      exactly +50% max HP (the fallen stay fallen), a mana flask +50% max
      mana, a zero-benefit use is refused unconsumed, and the dock's real
      button drives usePotion (gray-out at zero)
  I4  (PT1.9) trophies award exactly once — the first Major/Zone kill claims
      the biome's trophy (timestamped, logged, saved), a re-victory on a
      later run never re-awards, and the Records shelf renders 12 slots
  I5  (PT1.9) saves stay compatible — old-format saves adopt the empty
      satchel and shelf, the floor-boundary snapshot round-trips the flask
      counts, and tampered values clamp (counts 0..3, foreign trophy keys
      dropped)
  I6  (PT1.9) no duplicate-item exploits — a boundary save + reload keeps
      the drunk flask drunk, the satchel resets on a new delve, and an
      import replaces the shelf with the imported claims (clamped)
  A1  (PT1.10) boss achievements unlock exactly once through the real kill
      path — first Tyrant, Major, Zone and the first biome, each with its
      log line; re-kills and second lethal hits never re-award
  A2  (PT1.10) A Full Company — five hires without a companion never
      unlock; the real summonPet completes the raid and unlocks; a snapshot
      resume of the full company never re-awards
  A3  (PT1.10) Death Denied — the real reviveParty with the Hero fallen and
      a living Cleric raises him, drains her mana and unlocks once; raises
      that spare the Hero never unlock it
  A4  (PT1.10) Fifty Floors Down — the merchant's REAL Descend button at
      floor 49 crosses to 50 and unlocks (after the descend line); the next
      descend never re-awards
  A5  (PT1.10) the retroactive scan pays banked evidence only — an injected
      pre-PT1.10 save (trophies, best floor, delve history) boots through
      the real boot path to exactly its provable achievements with one
      consolidated toast, reloads never repeat it, tampered ids clamp, and
      an import pays the imported trophies' deeds at one moment
  A6  (PT1.10) Records + notifications — the shelf renders the eight slots
      (locked ones named and described), unlocks light their slot with the
      date, the combat log carries the canonical line with its tooltip,
      and the toast fires
  Y1  (RPT0.1) the frozen enhancement table — every one of the 21 boons,
      5 golden-d20 buffs, 10 Forge perks and 8 merchant upgrades carries
      the exact shipped v26.12.29-PT1 name / icon / tier / desc / numbers
      (the YAML migration changed no value; the desc lambdas reproduce
      their level text; the shop keys keep their render order)
  Y2  (RPT0.1) the four families work LIVE through their real surfaces —
      a forced golden-d20 click applies the YAML magnitude (7× click
      damage, 13 s) with the toast; the real draft handler banks a boon
      whose chip tooltip shows the YAML name + desc; the merchant card
      prices from the YAML base (12 → buy → Lv1, next 17) and the Forge
      card renders the YAML cost/ranks and buys at renown 2
  Y3  (RPT0.1) legacy saves ride the ids — a pre-RPT0.1-format save with
      perks {quickdraw:3} boots through the real path, drafts tempo ×2
      through the real handler, and the shipped formulas read the YAML
      values unchanged: ally speed 1.75×, charge cooldown 62 s at L3
      (90 × 0.95 × 0.85²), clickBase 2+3+4, blade Lv3 prices at 33
  Y4  (RPT0.2) the frozen DM narrative table — all six tales (dm_001–
      dm_006, the id is the order), their choices, attributes, DCs and
      outcome effects carry the exact shipped v26.12.30-RPT0.1 values;
      the favor/curse/tavern vocabularies are value-identical; all 24
      outcome flavor lines are present; selection ships random + a
      one-tell cooldown
  Y5  (RPT0.2) the story engine — random never repeats a tale back-to-
      back, min_floor holds a tale back, weighted_random honors the
      weight, sequential serves dm_001 -> dm_002 (wrapping dm_006 ->
      dm_001), and a saved dmProgress 3 boots through the real path and
      resumes at dm_004 — story progress saves and loads
  Y6  (RPT0.2) the live DM modal — the choices render from the YAML list
      (any count), a forced natural 20 wins through the real roll (the
      gold lands floor-scaled, the flavor line shows, the math names the
      attribute) and Continue resumes the chain; a forced 1 fails (the
      flavor line, the curse, recalc honors it)
  Y7  (RPT0.3) the frozen world table — all six depth bands (id, name,
      flavor, floor range, level art, light grading, weather, foe pool)
      carry the exact shipped v26.12.30-RPT0.2 values; the pools ride the
      biomes.yaml payload; the floor → band mapping stays the shipped
      (floor−1)/20 table; the roster/boss/elite tables stay in step
  Y8  (RPT0.3) the live world — crossing each boundary fires the banner
      once and switches the level art (every art key resolves in the
      sprite pack), and each band's waves field their own roster through
      the real beginPhase
  Y13 (RPT0.6) the whole-reconstruction legacy save — a pre-RPT0.1-shape
      save carrying perks, trophies, a tavern buff and attributes across
      every migrated family at once boots through the real path with all
      systems reading their YAML values live
  Y14 (RPT0.6) the deterministic cross-build delve — the same scripted
      delve (forced dice, fixed rng, frozen-clock swings) on the
      v26.12.29-PT1 archive and on this release: every state snapshot
      matches (waves, combat, boss, band, draft, DM, retreat)
  Y15 (RPT0.7) the east-family mirror renders — a west-only scene never
      calls the mirror transform, east families on screen call it on the
      real render pass, and the nine east families (the Void roster + all
      six elite champions) — and only they — declare east
  Y9  (RPT0.4) the frozen foe table — all five chassis (template names,
      models, west facing, fly flags, categories, hp/dmg coefficients)
      and all six bands' roster tables (foe display overrides, boss pairs,
      elite champions) carry the exact shipped v26.12.30-RPT0.3 values;
      every referenced model exists in the sprite pack (idle/hurt/death,
      bosses also walk, the chest family for the Mimic); the payload is
      index-aligned with the world table and the pools never name the Mimic
  Y10 (RPT0.4) the live foe identity — through the real spawn paths every
      band's foes wear their mobs.yaml models and flavor names, the fly
      contract rides the chassis data, elites wear the champion art and
      never fly, and the milestone bosses keep their dedicated models,
      names and scales (everyday 1.0 / Major 1.35 / Zone 1.75)
  Y11 (RPT0.5) the frozen sprite catalog — the payload rebuilds the exact
      shipped ANIMS table (48 families, 149 clips: frame counts, rates,
      starting offsets — the hero attack's frames 10-22 among them, and
      the flame/candle flickers under their documented flick clip), the
      nine party bindings are the runtime ids (hero->player, cleric->bard,
      phantom->pet — the legacy prefixes), every anim's full frame range
      loads in the page, the 28 statics are closed against the pack, and
      every family mobs.yaml names is declared with its facing in
      agreement
  Y12 (RPT0.5) the live model identity — frameOf walks the payload math
      (the hero attack's offset, the flick fixtures), the charged pose is
      the attack clip's 4th frame through the binding, the party families
      resolve through the models map on the real draw lookups, every foe
      family the game can field draws west (nothing mirrors on shipped
      data), every party family faces east, and every static key loads

Usage: python3 pt3_harness.py <index.html> [--json out.json]
       (default: the repo-root index.html built by build.py)
"""
import json, os, re, sys
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError

def _default_build():
    """R1: resolve the repo root (dir with version.txt), use its index.html."""
    d = os.path.dirname(os.path.abspath(__file__))
    for _ in range(4):
        if os.path.isfile(os.path.join(d, 'version.txt')):
            return os.path.join(d, 'index.html')
        d = os.path.dirname(d)
    return 'index_v26.12.26-PT3.html'

BUILD = sys.argv[1] if len(sys.argv) > 1 else _default_build()
OUT = None
if '--json' in sys.argv:
    OUT = sys.argv[sys.argv.index('--json') + 1]

results = []
def record(name, ok, detail=''):
    results.append({'test': name, 'ok': bool(ok), 'detail': str(detail)[:4000]})
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  —  {detail}" if detail else ''))

def fresh_page(ctx):
    page = ctx.new_page()
    errs = []
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errs.append(str(e)))
    # PT1.1: wait for DOMContentLoaded, not the full load event — the game is
    # one self-contained file whose boot runs synchronously at script end; the
    # only external request (the Google-Fonts @import) can stall 'load' for
    # minutes when the CDN is unreachable (the PT0 §2 boot-timeout flake class,
    # which recurred twice this session). No assertion depends on 'load'.
    # A 5 MB file:// navigation also very occasionally stalls past 30 s in
    # this sandbox — an environment stall, not a game fault; PT0 §2 proved
    # immediate retries pass. One retry (60 s), then fail loudly.
    try:
        page.goto('file://' + os.path.abspath(BUILD), wait_until='domcontentloaded')
    except PWTimeoutError:
        page.goto('file://' + os.path.abspath(BUILD), wait_until='domcontentloaded', timeout=60000)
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
           ver == 'v26.12.31-DEV-PT0.3' and town_open and has_rt == 'object' and not errs,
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
           f"forced={forced} fixedRI={rng_flex['b']}")

    # ── T3 time hook ────────────────────────────────────────────────────
    t3 = page.evaluate("""(() => {
        const t0 = now();
        RT.time.freeze();
        const t1 = now(); const t1b = now();   // two reads UNDER the freeze —
        // PT1.10 race fix: the old assertion t1 === t0 compared two real
        // Date.now() reads across the freeze call and flaked on a millisecond
        // boundary (observed once on the pristine PT8 baseline, once here).
        // The freeze contract is that the clock STOPS: consecutive reads are
        // identical and never run backwards — asserted race-free below.
        RT.time.travel(5000);
        const t2 = now();
        RT.time.restore();
        const t3 = now();
        return { frozen: t1 === t1b && t1 >= t0, traveled: t2 - t1 >= 5000,
                 live: t3 < t2 && t3 >= t0 };
    })()""")
    record('T3 Phase 1 time hook: freeze/travel/restore',
           t3['frozen'] and t3['traveled'] and t3['live'], str(t3))

    # ── T2b forced crit through the real attack path ────────────────────
    crit = page.evaluate("""(() => {
        RT.time.freeze();
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Run.buffs = []; recalcRun();
        Run.clickThrottle = 0; Run.clickCount = 0;
        RT.dice.queue(20);
        const crits0 = Run.crits;
        spawnEnemy('skeleton');
        const foe = Run.enemies.filter(e => !e.dead).sort((a, b) => a.x - b.x)[0];
        heroAttack(foe);
        const critGain = Run.crits - crits0;
        RT.dice.clear();
        return { critGain, critT: Run.calc.critT };
    })()""")
    record('T2b forced nat-20 crits through the real attack path',
           crit['critGain'] == 1, str(crit))

    # ── T4 import safety round-trip ─────────────────────────────────────
    t4 = page.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        Meta.wallet = 12345; saveGame(true);
        const stranger = exportSave();
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Meta.wallet = 250; Run.gold = 80; Run.floor = 2; Run.snapshotOk = true; saveGame(true);
        const before = localStorage.getItem(GAME.saveKey);
        const midRun = !!(Run && !Run.endedBy);
        const bad = importSave('garbage!!!');
        const badNoChange = localStorage.getItem(GAME.saveKey) === before && !!(Run && !Run.endedBy);
        const valOnly = importSave(stranger, { confirmOnly: true });
        const afterValOnly = (Meta.wallet === 250) && !!(Run && !Run.endedBy);
        const ok = importSave(stranger);
        const backup = localStorage.getItem(GAME.backupKey);
        const runDead = Run === null;
        const snapGone = UI._snapshot === null;
        const resumeCardGone = !document.getElementById('tn-body').innerHTML.includes('RESUME THE DELVE');
        const restored = restoreBackup();
        const walletBack = Meta.wallet === 250;
        const snapBack = !!UI._snapshot;
        return { midRun, bad, badNoChange, valOnly, afterValOnly, ok,
                 backupIsPrev: backup === before, runDead, snapGone,
                 resumeCardGone, restored, walletBack, snapBack };
    })()""")
    ok4 = (t4['midRun'] and (not t4['bad']) and t4['badNoChange'] and t4['valOnly']
           and t4['afterValOnly'] and t4['ok'] and t4['backupIsPrev']
           and t4['runDead'] and t4['snapGone'] and t4['resumeCardGone']
           and t4['restored'] and t4['walletBack'] and t4['snapBack'])
    record('T4 Phase 2 import safety: guard/backup/replace/restore round-trip', ok4, json.dumps(t4)[:500])

    # ── T4b/T4c armed Import + Restore Backup ──────────────────────────
    t4b = page.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        Meta.wallet = 777; saveGame(true);
        const other = exportSave();
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Meta.wallet = 55; saveGame(true);
        UI.town(); UI.renderTab('settings');
        document.getElementById('set-savestr').value = other;
        const btn = document.getElementById('set-import');
        btn.click();
        const armed = btn.dataset.armed === '1';
        const stillMine = Meta.wallet === 55 && !!(Run && !Run.endedBy);
        btn.click();
        const replaced = Meta.wallet === 777 && Run === null;
        return { armed, stillMine, replaced };
    })()""")
    record('T4b settings Import arms on 1st click mid-run, replaces on 2nd',
           t4b['armed'] and t4b['stillMine'] and t4b['replaced'], str(t4b))
    t4c = page.evaluate("""(() => {
        RT.time.freeze();
        UI.town(); UI.renderTab('settings');
        const btn = document.getElementById('set-restore');
        btn.click();
        const armed = btn.dataset.armed === '1';
        btn.click();
        return { armed, restoredWallet: Meta.wallet };
    })()""")
    record('T4c Restore Backup button armed-restores the pre-import save',
           t4c['armed'] and t4c['restoredWallet'] == 55, str(t4c))

    # ── T5 Phase 6 repeated floor-1 retreat report ─────────────────────
    page.evaluate("RT.time.freeze()")
    page.evaluate("""(() => {
        localStorage.clear(); boot();
        for (let i = 0; i < 5; i++) { startRun(); runEnd('retreat'); }
    })()""")
    page.wait_for_timeout(700)
    t5b = page.evaluate("""(() => {
        const re = document.getElementById('re-town');
        if (re) re.click();
        const h = Meta.history.slice(0, 5);
        return { history: h, renown: Meta.renown, totalRuns: Meta.stats.totalRuns,
                 legend: legendMult().toFixed(4),
                 saveHasRuns: (JSON.parse(localStorage.getItem(GAME.saveKey)).meta.stats.totalRuns) };
    })()""")
    hist = t5b.get('history', [])
    all3 = len(hist) == 5 and all(x.get('renown') == 3 for x in hist)
    all_ret = len(hist) == 5 and all(x.get('floor') == 1 and x.get('endedBy') == 'retreat' for x in hist)
    record('T5 Phase 6: 5 immediate floor-1 retreats — renown +3 each, legend x1.60',
           all3 and all_ret and t5b['renown'] == 15 and t5b['totalRuns'] == 5
           and t5b['legend'] == '1.6000' and t5b['saveHasRuns'] == 5, json.dumps(t5b)[:400])

    # ── T6 rotation ─────────────────────────────────────────────────────
    page2, errs6 = fresh_page(ctx)
    page2.evaluate("RT.time.freeze(); Meta.settings.tutorial = false; startRun();")
    page2.set_viewport_size({'width': 412, 'height': 915})
    page2.wait_for_timeout(600)
    clip_p = page2.evaluate("""(() => {
        const bad = [];
        for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
            const el = document.querySelector(sel);
            if (!el) { bad.push(sel + ':missing'); continue; }
            const r = el.getBoundingClientRect();
            if (r.width <= 0) bad.push(sel + ':zero');
            if (r.left < -1 || r.right > window.innerWidth + 1) bad.push(sel + ':off');
        }
        if (!document.getElementById('menu-bar').classList.contains('hidden')) bad.push('menu-bar:visible-in-portrait');
        return bad;
    })()""")
    page2.set_viewport_size({'width': 915, 'height': 412})
    page2.wait_for_timeout(600)
    clip_l = page2.evaluate("""(() => {
        const bad = [];
        for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
            const el = document.querySelector(sel);
            if (!el) { bad.push(sel + ':missing'); continue; }
            const r = el.getBoundingClientRect();
            if (r.width <= 0) bad.push(sel + ':zero');
            if (r.left < -1 || r.right > window.innerWidth + 1) bad.push(sel + ':off');
        }
        const bar = document.getElementById('menu-bar');
        const fr = document.getElementById('frame').getBoundingClientRect();
        const br = bar.getBoundingClientRect();
        const menuOK = !bar.classList.contains('hidden') && br.width > 0 && br.x + br.width <= fr.x + 1;
        return { bad, menuOK };
    })()""")
    record('T6 rotation: portrait→landscape mid-play, zones intact, menu live',
           not clip_p and not clip_l['bad'] and clip_l['menuOK'] and not errs6,
           f"portrait={clip_p} landscape={clip_l} errs={errs6[:2]}")

    # ── T7 zone regression, 4 viewports ─────────────────────────────────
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
            const portrait = window.matchMedia('(max-aspect-ratio: 4/5)').matches;
            for (const sel of ['.hud-tl', '.hud-tr', '#party-hud']) {
                const el = document.querySelector(sel);
                if (!el) { bad.push(sel + ':missing'); continue; }
                const r = el.getBoundingClientRect();
                if (r.width <= 0 || r.height <= 0) bad.push(sel + ':zero');
                if (r.left < fr.left - 0.5 || r.right > fr.right + 0.5) bad.push(sel + ':spill');
                if (el.scrollWidth > Math.ceil(r.width) + 1) bad.push(sel + ':clipped');
            }
            const su = py => (py - fr.y) / fr.h * 360;
            for (const sel of ['.hud-tl', '.hud-tr']) {
                const el = document.querySelector(sel);
                if (el && su(el.getBoundingClientRect().bottom) > 65.5) bad.push(sel + ':belowOldSpot');
            }
            const bar = document.getElementById('menu-bar');
            const br = bar.getBoundingClientRect();
            if (portrait) {
                if (!bar.classList.contains('hidden')) bad.push('menu-bar:should-be-hidden');
            } else if (fr.left < 54) {
                /* DEV-PT0.2: margin-thin desktop — the in-run bar COLLAPSES to
                   the flush-left handle instead of hiding (the fixed bug) */
                if (bar.classList.contains('hidden')) bad.push('menu-bar:should-be-collapsed');
                else if (!bar.classList.contains('collapsed')) bad.push('menu-bar:should-collapse');
                else if (br.x < -1 || br.x + br.width > 16) bad.push('menu-bar:handle-not-flush-left');
            } else {
                if (bar.classList.contains('hidden')) bad.push('menu-bar:should-be-visible');
                else if (bar.classList.contains('collapsed')) bad.push('menu-bar:should-not-collapse');
                else if (br.x + br.width > fr.left + 1) bad.push('menu-bar:overlaps-frame');
            }
            return bad;
        })()""")
        zone_ok.append((name, not z, z, len(errs7)))
        page3.close()
    record('T7 zone regression on 4 viewports', all(ok for _, ok, _, _ in zone_ok), str(zone_ok))

    # ── T8 failed-load lock ─────────────────────────────────────────────
    page4, errs8 = fresh_page(ctx)
    t8 = page4.evaluate("""(() => {
        localStorage.clear();
        localStorage.setItem(GAME.saveKey, '{corrupted!!!');
        const saved = localStorage.getItem(GAME.saveKey);
        loadGame();
        const locked = _saveLocked === true;
        saveGame(true);
        const preserved = localStorage.getItem(GAME.saveKey) === saved;
        hardReset();
        const unlocked = _saveLocked === false;
        return { locked, preserved, rawBackedUp: localStorage.getItem(GAME.backupKey) === saved, unlocked };
    })()""")
    record('T8 failed load preserves the corrupted save (auto-save locked)',
           t8['locked'] and t8['preserved'] and t8['rawBackedUp'] and t8['unlocked'], str(t8))

    # ═══════════════ PT2 REGRESSIONS (the four fixed bugs) ═══════════════
    # ── R1 reentry: peek → sword resumes; descend-in-peek resumes ──────
    page5, errsR1 = fresh_page(ctx)
    r1 = page5.evaluate("""(() => {
        RT.time.freeze();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        const runId = Run.startedAt;
        menuTownPeek('records');
        const peekPaused = UI._paused === true;
        // the promised resume: click the sword
        document.querySelector('#menu-bar [data-mb="delve"]').click();
        const afterSword = {
            paused: UI._paused,
            runAlive: !!Run && !Run.endedBy,
            sameRun: Run && Run.startedAt === runId,
            peekClosed: !document.getElementById('town').classList.contains('peek'),
            townClosed: !document.getElementById('town').classList.contains('open'),
            hudShown: document.getElementById('hud').style.display !== 'none',
        };
        // again with a peek open, then DESCEND inside the peek descend tab
        menuTownPeek('descend');
        const pausedAgain = UI._paused === true;
        UI.renderTab('descend');
        document.getElementById('btn-descend').click();
        const afterDescend = {
            paused: UI._paused,
            sameRun: Run && Run.startedAt === runId,     // must NOT be a 2nd delve
            runAlive: !!Run && !Run.endedBy,
            hudShown: document.getElementById('hud').style.display !== 'none',
        };
        return { peekPaused, afterSword, pausedAgain, afterDescend };
    })()""")
    okr1 = (r1['peekPaused']
            and not r1['afterSword']['paused'] and r1['afterSword']['sameRun'] and r1['afterSword']['peekClosed']
            and r1['afterSword']['hudShown']
            and r1['pausedAgain']
            and not r1['afterDescend']['paused'] and r1['afterDescend']['sameRun']
            and r1['afterDescend']['runAlive'] and r1['afterDescend']['hudShown']
            and not errsR1)
    record('R1 reentry: sword + DESCEND-in-peek resume the SAME run, pause cleared', okr1, json.dumps(r1)[:400])

    # R1b: waves actually move after resume (real time, no freeze)
    page5.evaluate("RT.time.restore()")
    page5.wait_for_timeout(250)
    x0 = page5.evaluate("Run.enemies.filter(e=>!e.dead).map(e=>+e.x.toFixed(1))")
    page5.wait_for_timeout(800)
    x1 = page5.evaluate("Run.enemies.filter(e=>!e.dead).map(e=>+e.x.toFixed(1))")
    moved = len(x1) > 0 and x0 != x1
    record('R1b waves march after resume (no frozen second delve)', moved,
           f"x0={x0[:4]} x1={x1[:4]}")

    # ── R2 charge debounce: real mouse events (the PT1.2 machine) ──────
    page6, errsR2 = fresh_page(ctx)
    page6.evaluate("""(() => {
        RT.time.restore(); RT.dice.clear();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        Run.enemies[0].x = 320; Run.enemies[0].hp = 99999; Run.enemies[0].max = 99999;
        Run.hero.chargeCd = 0; Run.hero.stunUntil = 0; Run.hero.dead = false;
        Run.clickThrottle = 0;
        for (let i = 0; i < 80; i++) RT.dice.queue(10);   /* PT1.2: no fumbles, no crits — the dice cannot poison the input test */
    })()""")
    rect = page6.evaluate("""(() => {
        const r = cv.getBoundingClientRect();
        return { x: r.left + r.width * (320/640), y: r.top + r.height * (180/360) };
    })()""")
    # (a) quick click 120ms: no pose, no cd — and NOTHING fires on the press
    #     (PT1.11: the swing waits for the release — a hold to charge must
    #     not open with a quick attack); the tap pays its swing on the lift
    page6.mouse.move(rect['x'], rect['y'])
    page6.mouse.down()
    press_silent = page6.evaluate("Run.clickCount === 0 && _press !== null")
    page6.wait_for_timeout(120)
    pose_quick = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, +Run.hero.charge.toFixed(2)]")
    page6.mouse.up()
    page6.wait_for_timeout(60)
    after_quick = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, Run.hero.chargeCd > 0, Run.clickCount]")
    # (b) hold 350ms: still a plain attack — the PT1.2 threshold is 500ms, and
    #     real-time margins here are generous (the exact 100/200/450ms table
    #     rows are the frozen-clock C-suite below, where overshoot is impossible)
    page6.evaluate("Run.clickThrottle = 0; Run.clickCount = 0; Run.hero.chargeCd = 0; Run.hero.stunUntil = 0;")
    page6.mouse.down()
    page6.wait_for_timeout(350)
    pose_hold = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, +Run.hero.charge.toFixed(2)]")
    page6.mouse.up()
    page6.wait_for_timeout(60)
    after_hold = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, Run.hero.chargeCd > 0, Run.clickCount]")
    # (c) hold 800ms: the wind-up pose is up, release fires the charged strike
    #     and consumes the 90s cooldown
    page6.evaluate("Run.clickThrottle = 0; Run.clickCount = 0; Run.hero.chargeCd = 0; Run.hero.stunUntil = 0;")
    page6.mouse.down()
    page6.wait_for_timeout(800)
    pose_charged = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, +Run.hero.charge.toFixed(2)]")
    page6.mouse.up()
    page6.wait_for_timeout(120)
    after_charged = page6.evaluate("[Run.hero.chargeState, Run.hero.charging, Run.hero.chargeCd > 0, document.getElementById('log-lines').textContent.includes('Charged strike'), Run.clickCount]")
    okr2 = (press_silent
            and pose_quick[0] == 'pressed' and not pose_quick[1]
            and after_quick[0] == 'idle' and not after_quick[2] and after_quick[3] == 1
            and pose_hold[0] == 'pressed' and not pose_hold[1] and pose_hold[2] == 0
            and after_hold[0] == 'idle' and not after_hold[2] and after_hold[3] == 1
            and pose_charged[0] == 'charging' and pose_charged[1] and 0.1 < pose_charged[2] < 0.6
            and after_charged[0] == 'idle' and not after_charged[1] and after_charged[2] and after_charged[3]
            and after_charged[4] == 0
            and not errsR2)
    record('R2 charge debounce (PT1.2 + PT1.11): 120/350ms holds = plain attacks paid on the release; an 800ms hold = charged strike ONLY (no quick attack) + cd',
           okr2, f"pressSilent={press_silent} quick={pose_quick}/{after_quick} hold350={pose_hold}/{after_hold} hold800={pose_charged}/{after_charged}")

    # ── C-suite (PT1.2): the charge state machine, deterministic ───────
    # The exact timing table (100/200/450/500/900/1500 ms) runs on the FROZEN
    # clock: RT.time.freeze() pins now() — the state machine's only time source
    # (arm, boundary, cooldown) — travel() advances it in exact steps, and a
    # manual updateRun(dt) pump builds the charge deterministically. Wall-clock
    # sleeps (the old R2 flake class — a 450ms sleep oversleeping past the
    # threshold under load) cannot occur: only the machine's clock matters and
    # it is pinned. Real mouse events still drive every gesture.
    pageC, errsC = fresh_page(ctx)
    pageC.evaluate("""(() => {
        RT.reset(); Meta.settings.tutorial = false;
        localStorage.clear(); boot(); startRun();
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        Run.enemies[0].x = 520; Run.enemies[0].hp = 999999; Run.enemies[0].max = 999999;
        Run.hero.hp = Run.hero.max;
        window.__evts = 0;
        const _dd = window.dealDamage;
        window.dealDamage = function(){ window.__evts++; return _dd.apply(this, arguments); };
        return true;
    })()""")
    rectC = pageC.evaluate("""(() => {
        const r = cv.getBoundingClientRect();
        return { x: r.left + r.width * (320/640), y: r.top + r.height * (180/360) };
    })()""")
    def c_reset(p):
        p.evaluate("""(() => {
            RT.time.restore(); RT.dice.clear();
            for (let i = 0; i < 80; i++) RT.dice.queue(10);
            Run.hero.chargeCd = 0; Run.hero.stunUntil = 0; Run.hero.dead = false;
            Run.hero.charge = 0; Run.hero.charging = false; Run.hero.chargeState = 'idle';
            Run.clickThrottle = 0; Run.clickCount = 0; window.__evts = 0;
            Run.enemies.filter(e => !e.dead).forEach(e => { e.x = 520; e.hp = 999999; });
            document.getElementById('log-lines').textContent = '';   /* the log is cumulative — a negative assertion must start from a clean log */
            _press = null;
            return true;
        })()""")
    def c_frozen_hold(p, ms, pump_s):
        """One frozen-clock hold of exactly `ms`, charge pumped by `pump_s`.
        The pump runs in ten small steps (a real hold ticks many small dt's) —
        updateRun decays damage floats by dt AFTER the charge block, so one
        big 1.0s pump would expire the 0.9s FULL CHARGE cue it just fired; and
        the cue is asserted at MID-HOLD for the same reason."""
        p.evaluate("RT.time.freeze();")
        p.mouse.down()
        p.evaluate("RT.time.travel(%d); for (let i = 0; i < 4; i++) updateRun(%s / 4);" % (ms, pump_s))
        mid = p.evaluate("[Run.hero.chargeState, Run.hero.charging, +Run.hero.charge.toFixed(3), _press !== null, Run.floats.filter(f => f.text === 'FULL CHARGE').length]")
        p.mouse.up()
        after = p.evaluate("[Run.hero.chargeState, Run.hero.chargeCd > 0, Run.clickCount, window.__evts, document.getElementById('log-lines').textContent.includes('Charged strike')]")
        p.evaluate("RT.time.restore();")
        return mid, after

    # C1: the quick rows of the PT1.2 table — 100/200/450ms holds are plain
    #     attacks: 'pressed' throughout, one release-fired swing (PT1.11:
    #     nothing fires on the press), no charge, no cd
    c1_rows = {}
    for ms in (100, 200, 450):
        c_reset(pageC)
        mid, after = c_frozen_hold(pageC, ms, ms / 1000.0)
        c1_rows[ms] = (mid, after)
    c1_ok = all(mid[0] == 'pressed' and not mid[1] and mid[2] == 0.0
                and after[0] == 'idle' and after[1] is False and after[2] == 1
                and after[3] == 1 and after[4] is False
                for mid, after in c1_rows.values())
    record('C1 frozen-clock quick table: 100/200/450ms holds = plain attacks (pressed, one release-fired swing, no cd)',
           c1_ok and not errsC, '; '.join(f'{ms}ms={mid}/{a}' for ms, (mid, a) in c1_rows.items()))

    # C2: the charge rows — 500ms arms at the threshold (still below the
    #     charge floor), 900ms is a charged strike, 1500ms reaches FULL charge
    #     (state 'full', the one-time cue, a 100% strike)
    c_reset(pageC)
    mid500, after500 = c_frozen_hold(pageC, 500, 0)
    c_reset(pageC)
    mid900, after900 = c_frozen_hold(pageC, 900, 0.4)
    c_reset(pageC)
    mid1500, after1500 = c_frozen_hold(pageC, 1500, 1.0)
    full_cue = mid1500[4]
    pct100 = pageC.evaluate("document.getElementById('log-lines').textContent.includes('(charge 100%)')")
    c2_ok = (mid500[0] == 'charging' and mid500[2] < 0.12
             and after500[0] == 'idle' and after500[1] is False and after500[4] is False
             and mid900[0] == 'charging' and mid900[1] and 0.35 <= mid900[2] <= 0.55
             and after900[0] == 'idle' and after900[1] and after900[4]
             and after900[2] == 0 and after900[3] == 1
             and mid1500[0] == 'full' and mid1500[2] == 1.0 and full_cue == 1
             and after1500[0] == 'idle' and after1500[1] and after1500[4] and pct100
             and after1500[2] == 0 and after1500[3] == 1)
    record('C2 frozen-clock charge table: 500ms arms (below floor, still plain); 900ms charged; 1500ms FULL charge + cue — charged releases pay exactly ONE strike, ZERO quick attacks (PT1.11)',
           c2_ok and not errsC,
           f"500={mid500}/{after500} 900={mid900}/{after900} 1500={mid1500}/{after1500} fullCue={full_cue} pct100={pct100}")

    # C3: rapid clicking — 10 real taps at ~130ms intervals: every tap a plain
    #     press-fired attack (throttling silent), ZERO accidental charges
    c_reset(pageC)
    pageC.evaluate("document.getElementById('log-lines').textContent = '';")
    for _ in range(10):
        pageC.mouse.down(); pageC.wait_for_timeout(40); pageC.mouse.up()
        pageC.wait_for_timeout(90)
    c3 = pageC.evaluate("[Run.hero.chargeCd > 0, Run.hero.charging, Run.clickCount, window.__evts, document.getElementById('log-lines').textContent.includes('Charged strike'), Run.hero.chargeState]")
    c3_ok = (c3[0] is False and not c3[1] and c3[2] >= 5 and c3[2] == c3[3]
             and not c3[4] and c3[5] == 'idle')
    record('C3 rapid clicking: 10 fast taps = plain attacks only, no accidental charges, 1 damage per accepted tap',
           c3_ok, f"cd={c3[0]} clicks={c3[2]} dmg={c3[3]} chargedLog={c3[4]}")

    # C4: pointer interruption — touchcancel and pointercancel mid-charge
    #     cancel safely (no attack, no cooldown), and the next tap is fresh
    c_reset(pageC)
    pageC.mouse.down(); pageC.wait_for_timeout(700)
    pageC.evaluate("window.dispatchEvent(new Event('touchcancel'));")
    c4a = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging, Run.hero.chargeCd > 0, _press === null]")
    pageC.mouse.up(); pageC.wait_for_timeout(60)
    n0 = pageC.evaluate("Run.clickCount")
    pageC.mouse.down(); pageC.wait_for_timeout(80); pageC.mouse.up(); pageC.wait_for_timeout(80)
    c4b = pageC.evaluate("[Run.hero.chargeState, Run.clickCount > %d, _press === null]" % n0)
    pageC.mouse.down(); pageC.wait_for_timeout(700)
    pageC.evaluate("window.dispatchEvent(new Event('pointercancel'));")
    c4c = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging, Run.hero.chargeCd > 0, _press === null]")
    pageC.mouse.up(); pageC.wait_for_timeout(60)
    c4_ok = (c4a == ['idle', False, False, True] and c4b[0] == 'idle' and c4b[1] and c4b[2]
             and c4c == ['idle', False, False, True])
    record('C4 pointer interruption: touchcancel + pointercancel mid-charge = safe cancel; next tap fresh',
           c4_ok and not errsC, f"touchcancel={c4a} nextTap={c4b} pointercancel={c4c}")

    # C5: release OUTSIDE the canvas — the hold charges, the release off-field
    #     resolves through the window listener (strike fires), nothing sticks
    c_reset(pageC)
    pageC.mouse.down(); pageC.wait_for_timeout(300)
    pageC.mouse.move(8, 8)   # page corner, outside the canvas
    pageC.wait_for_timeout(500)
    c5mid = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging]")
    pageC.mouse.up(); pageC.wait_for_timeout(100)
    c5a = pageC.evaluate("[Run.hero.chargeState, Run.hero.chargeCd > 0, _press === null, document.getElementById('log-lines').textContent.includes('Charged strike')]")
    n0 = pageC.evaluate("Run.clickCount")
    pageC.wait_for_timeout(400)   # the charged strike's 0.3s click throttle must lapse — the follow-up is a real tap
    pageC.mouse.move(rectC['x'], rectC['y']); pageC.mouse.down(); pageC.wait_for_timeout(80); pageC.mouse.up()
    pageC.wait_for_timeout(80)
    c5b = pageC.evaluate("[Run.hero.chargeState, Run.clickCount > %d]" % n0)
    c5_ok = (c5mid[1] and c5a[0] == 'idle' and c5a[1] and c5a[2] and c5a[3]
             and c5b == ['idle', True])
    record('C5 release outside canvas: resolves via the window listener (charged strike fires), no stuck input',
           c5_ok and not errsC, f"mid={c5mid} after={c5a} nextTap={c5b}")

    # C6: window blur mid-charge — the release the page never sees cancels
    #     safely (no attack, no cooldown, nothing stuck)
    c_reset(pageC)
    pageC.mouse.down(); pageC.wait_for_timeout(700)
    pageC.evaluate("window.dispatchEvent(new Event('blur'));")
    c6a = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging, _press === null]")
    pageC.mouse.up(); pageC.wait_for_timeout(60)
    c6b = pageC.evaluate("[Run.hero.chargeState, Run.hero.chargeCd > 0]")
    c6_ok = (c6a == ['idle', False, True] and c6b == ['idle', False])
    record('C6 window blur mid-charge: safe cancel, no cooldown, nothing stuck',
           c6_ok and not errsC, f"blur={c6a} after={c6b}")

    # C7: stun interruption mid-charge — the state machine cancels on the next
    #     tick; the later release is a no-op (no attack, no cooldown)
    c_reset(pageC)
    pageC.mouse.down(); pageC.wait_for_timeout(700)
    pageC.evaluate("Run.hero.stunUntil = now() + 5000; updateRun(0.016);")
    c7a = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging, _press === null]")
    pageC.mouse.up(); pageC.wait_for_timeout(80)
    c7b = pageC.evaluate("[Run.hero.chargeState, Run.hero.chargeCd > 0, document.getElementById('log-lines').textContent.includes('Charged strike')]")
    pageC.evaluate("Run.hero.stunUntil = 0;")
    c7_ok = (c7a == ['idle', False, True] and c7b[0] == 'idle' and not c7b[1] and not c7b[2])
    record('C7 stun interruption mid-charge: cancels on the tick, release is a no-op, no cooldown',
           c7_ok and not errsC, f"stunned={c7a} after={c7b}")

    # C8: the state machine never stacks — a second press during a live hold
    #     (two-finger) is a plain swing that preserves the original hold's
    #     clock; and during the strike's cooldown a press stays 'idle' (quick
    #     attacks only — the cooldown state of the plan's machine)
    c_reset(pageC)
    pageC.evaluate("RT.time.freeze();")
    pageC.mouse.down()
    t0 = pageC.evaluate("_press.t0")
    pageC.evaluate("Run.clickThrottle = 0; pressStart(320, 180);")   # the second press's plain swing must not be eaten by a stray throttle
    c8a = pageC.evaluate("[Run.hero.chargeState, _press.t0 === %d, Run.clickCount]" % t0)
    pageC.evaluate("RT.time.travel(900); updateRun(0.4);")
    c8b = pageC.evaluate("[Run.hero.chargeState, Run.hero.charging]")
    pageC.mouse.up(); pageC.wait_for_timeout(120)
    c8c = pageC.evaluate("[Run.hero.chargeState, Run.hero.chargeCd > 0, document.getElementById('log-lines').textContent.includes('Charged strike')]")
    pageC.evaluate("RT.time.restore();")
    pageC.wait_for_timeout(400)   # let the charged strike's click throttle lapse
    pageC.evaluate("Run.clickThrottle = 0;")
    n0 = pageC.evaluate("Run.clickCount")
    pageC.mouse.down()
    c8d = pageC.evaluate("[Run.hero.chargeState, _press !== null, Run.clickCount]")   # PT1.11: a cooldown press never arms — its release still owes the swing
    pageC.mouse.up(); pageC.wait_for_timeout(60)
    c8e = pageC.evaluate("[Run.hero.chargeState, _press === null, Run.clickCount > %d]" % n0)
    c8_ok = (c8a[0] == 'pressed' and c8a[1] and c8a[2] == 1
             and c8b[0] == 'charging' and c8b[1]
             and c8c[0] == 'idle' and c8c[1] and c8c[2]
             and c8d == ['idle', True, n0]
             and c8e[0] == 'idle' and c8e[1] and c8e[2])
    record('C8 state machine integrity: second press = plain swing (clock preserved); cooldown presses stay quick — paid on their release (PT1.11)',
           c8_ok and not errsC, f"second={c8a} armed={c8b} released={c8c} cdPress={c8d} cdRelease={c8e}")

    # C9: the PT1.11 bug, verbatim — "a quick attack is being performed when
    #     triggering a charged attack". The full hold-to-charge gesture pays
    #     ONLY the charged strike: Run.clickCount (quick attacks only) never
    #     moves, exactly ONE damage event lands, and the cooldown + log prove
    #     the strike. The two neighboring rows prove the fix stole nothing:
    #     a sub-threshold tap and an armed-but-below-floor release still pay
    #     their quick attack on the release.
    c_reset(pageC)
    _, after_tap = c_frozen_hold(pageC, 120, 0)
    c_reset(pageC)
    _, after_floor = c_frozen_hold(pageC, 560, 0)
    c_reset(pageC)
    mid_full, after_full = c_frozen_hold(pageC, 1500, 1.0)
    c9_ok = (after_tap[0] == 'idle' and after_tap[1] is False and after_tap[2] == 1
             and after_tap[3] == 1 and after_tap[4] is False
             and after_floor[0] == 'idle' and after_floor[1] is False and after_floor[2] == 1
             and after_floor[3] == 1 and after_floor[4] is False
             and mid_full[0] == 'full' and mid_full[2] == 1.0
             and after_full[0] == 'idle' and after_full[1] and after_full[2] == 0
             and after_full[3] == 1 and after_full[4])
    record('C9 (PT1.11) a charged attack never opens with a quick attack: the full hold pays ONLY the strike (clickCount 0, one damage event); taps and below-floor releases still pay theirs',
           c9_ok and not errsC, f"tap120={after_tap} floor560={after_floor} full1500={mid_full}/{after_full}")
    pageC.close()

    # ── R3 chest: survives phase turn + cracked open + manual bomb ─────
    page7, errsR3 = fresh_page(ctx)
    r3 = page7.evaluate("""(() => {
        RT.time.freeze();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.raid.order = ['necro','king','hero','archer','mage','engineer','cleric'];
        const lv = {king:3, archer:6, mage:2, engineer:4, cleric:2, necro:3};
        for (const k of Object.keys(lv)) { Run.allies[k].lvl = lv[k]; Run.allies[k].dead = false; }
        recalcRun();
        Object.values(Run.allies).forEach(a => { if (a.max) { a.hp = a.max; a.mana = a.manaMax || 60; } });
        // (a) live chest must survive the phase turn
        Run.enemies = []; Run.queue = [];
        spawnChest();
        nextPhase();
        const survived = !!(Run.chest && !Run.chest.dead);
        // (b) manual Cluster Bomb on the lone chest
        Run.allies.engineer.spCd = 0; Run.allies.engineer.mana = 200;
        const bombs0 = Run.bombs.length;
        triggerSpecial('engineer');
        const bombThrown = Run.bombs.length > bombs0;
        return { survived, bombThrown, spCd: Run.allies.engineer.spCd };
    })()""")
    # let the bomb fly + explode on real time
    page7.evaluate("RT.time.restore()")
    page7.wait_for_timeout(1600)
    r3b = page7.evaluate("""(() => {
        RT.time.freeze();
        // coins need physics time to land; count them too so the test can't
        // depend on collection timing
        return { chestOpened: !Run.chest || Run.chest.dead,
                 gold: Run.gold, coins: Run.coins.length };
    })()""")
    okr3 = (r3['survived'] and r3['bombThrown'] and r3b['chestOpened']
            and (r3b['gold'] > 0 or r3b['coins'] > 0) and not errsR3)
    record('R3 chest: survives phase turn; Cluster Bomb cracks a lone chest',
           okr3, f"survived={r3['survived']} bomb={r3['bombThrown']} after={r3b}")

    # R4: the early T/R pages above keep their rAF + autosave loops running
    # against this shared context — under load they steal R3b's 8-second
    # real-time window (it passes deterministically with the field clear).
    # page.close() does not fire beforeunload, so no ghost saves happen.
    for _pg in list(ctx.pages):
        _pg.close()

    # R3b: pet + grenadier auto-crack a surviving chest in real time
    page8, errsR3b = fresh_page(ctx)
    page8.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.raid.order = ['necro','king','hero','archer','mage','engineer','cleric'];
        const lv = {king:3, archer:6, mage:2, engineer:4, cleric:2, necro:3};
        for (const k of Object.keys(lv)) { Run.allies[k].lvl = lv[k]; Run.allies[k].dead = false; }
        recalcRun();
        Object.values(Run.allies).forEach(a => { if (a.max) { a.hp = a.max; a.mana = a.manaMax || 60; } });
        Run.hero.hp = Run.hero.max;
        Run.enemies = []; Run.queue = [];
        spawnChest();
        window.__r3bChest = Run.chest;   /* PT1.3 hardening: hold the chest UNDER TEST by
           identity — a later wave's 1-in-26 chest roll can legitimately spawn a
           NEW chest inside the 8 s window (the crack itself is deterministic:
           5/5 evidence runs, gold == exactly one bounty), and the old read
           (!Run.chest || Run.chest.dead) flaked on that new object */
    })()""")
    page8.wait_for_timeout(8000)
    r3b2 = page8.evaluate("""(() => {
        const first = window.__r3bChest;
        return { chestGone: !first || !!first.dead, gold: Run.gold };
    })()""")
    record('R3b pet + Grenadier auto-crack a field-clear chest within 8s',
           r3b2['chestGone'] and r3b2['gold'] > 0 and not errsR3b, str(r3b2))

    # ── R4 wolf bust anchor ─────────────────────────────────────────────
    page9, errsR9 = fresh_page(ctx)
    r4 = page9.evaluate("""(() => {
        RT.time.freeze();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.raid.order = ['necro','hero',null,null,null,null,null];
        Run.raid.petType = 'wolf';
        Run.allies.necro.lvl = 1; Run.allies.necro.dead = false;
        recalcRun();
        Run.allies.necro.max = Run.allies.necro.max || 45; Run.allies.necro.hp = Run.allies.necro.max;
        UI.raid();
        return true;
    })()""")
    page9.wait_for_timeout(500)   # let the bust canvas draw
    r4b = page9.evaluate("""(() => {
        const el = document.querySelector('.ph-face[data-bust="wolf_idle_1"]');
        if (!el) return { missing: true };
        // decode the bust dataURL and check BOTH sprite halves have content
        const img = new Image();
        img.src = el.src;
        const cv2 = document.createElement('canvas');
        cv2.width = 48; cv2.height = 48;
        const c2 = cv2.getContext('2d');
        c2.drawImage(img, 0, 0);
        const d = c2.getImageData(0, 0, 48, 48).data;
        let leftContent = 0, rightContent = 0;
        for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) {
            const i = (y * 48 + x) * 4, v = d[i] + d[i+1] + d[i+2];
            if (v > 40) { if (x < 24) leftContent++; else rightContent++; }
        }
        return { missing: false, leftContent, rightContent,
                 anchored: UI.BUST_HEAD_ANCHOR.wolf_idle_1 === 55 };
    })()""")
    okr4 = (r4 and not r4b.get('missing') and r4b.get('anchored')
            and r4b['leftContent'] > 200 and r4b['rightContent'] > 200 and not errsR9)
    record('R4 wolf bust: head-anchored crop (content across the whole window)',
           okr4, str(r4b))

    # ── P0-a ally animation clocks tick with combat ─────────────────────
    page10, errsP0a = fresh_page(ctx)
    p0a = page10.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.raid.order = ['necro','king','hero','archer','mage','engineer','cleric'];
        const lv = {king:3, archer:6, mage:2, engineer:4, cleric:2, necro:3};
        for (const k of Object.keys(lv)) { Run.allies[k].lvl = lv[k]; Run.allies[k].dead = false; }
        recalcRun();
        Object.values(Run.allies).forEach(a => { if (a.max) { a.hp = a.max; a.mana = a.manaMax || 60; } });
        Run.enemies = []; Run.queue = [];   // no foes: nobody fires, clocks just tick
        const t0 = {};
        for (const k of ['king','archer','mage','engineer','cleric','necro']) {
            Run.allies[k].animT = Run.allies[k].animT || 0;   // standing allies have clocks
            t0[k] = Run.allies[k].animT;
        }
        return t0;
    })()""")
    page10.wait_for_timeout(1200)
    p0a2 = page10.evaluate("""(() => {
        const t1 = {};
        for (const k of ['king','archer','mage','engineer','cleric','necro']) t1[k] = Run.allies[k].animT;
        return t1;
    })()""")
    okp0a = all(p0a2[k] > p0a[k] + 0.5 for k in p0a) and not errsP0a
    record('P0-a ally animation clocks tick while combat runs', okp0a,
           f"before={p0a} after={p0a2}")

    # ── P0-b phone CSS order: responsive tiers precede desktop tier ──────
    p0b = page10.evaluate("""(() => {
        const css = [...document.styleSheets].map(s => { try { return [...s.cssRules].map(r => r.cssText); } catch(e) { return []; } }).flat().join('\\n');
        const idx = n => css.indexOf(n);
        const phoneTier = idx('@media (max-height:480px)');
        const desktopTier = css.indexOf('display:flex');
        return { phoneTier, has480: idx('(max-height: 480px)') >= 0 || idx('(max-height:480px)') >= 0,
                 ok: phoneTier > 0 };
    })()""")
    src = open(BUILD, encoding='utf-8').read()
    i_480 = src.find('@media (max-height:480px)')
    i_resp = src.find('RESPONSIVE')
    i_boot_end = src.find('/* ── boot ──')
    okp0b = i_480 > 0 and i_480 < i_boot_end
    record('P0-b phone CSS tier present before the JS boot section', okp0b,
           f"tierIdx={i_480}")

    # ── P0-c menu bar builds + lays out on boot ──────────────────────────
    p0c = page10.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const btns = [...bar.querySelectorAll('.mb-btn')].map(b => b.dataset.mb);
        // DEV-PT0.2: re-boot hermetically FIRST — P0-a left a live run on
        // this page, and the old ≤16:9 hide rule masked the run behind the
        // same 'hidden' class the full town gets; the collapse contract
        // demands the two states be observed separately.
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        const inTownHidden = bar.classList.contains('hidden');   // full town → hidden
        // enter a run and check it appears (desktop full-width → DEV-PT0.2:
        // the bar COLLAPSES to the flush-left handle instead of hiding)
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        layoutMenuBar();
        const inRunCollapsed = bar.classList.contains('collapsed') && !bar.classList.contains('hidden');
        return { btns, inTownHidden, inRunCollapsed,
                 hasDelive: btns.includes('delve'), hasMute: btns.includes('mute'), hasOptions: btns.includes('options') };
    })()""")
    okp0c = (p0c['inTownHidden'] and p0c['inRunCollapsed']
             and p0c['hasDelive'] and p0c['hasMute'] and p0c['hasOptions'])
    record('P0-c menu bar: built with delve/mute/options, hidden in town + collapsed flush-left on full-width desktop',
           okp0c, str(p0c))

    # ── P0-d DM dice callback resolves with a forced roll ────────────────
    page11, errsP0d = fresh_page(ctx)
    p0d = page11.evaluate("""(() => {
        RT.time.freeze();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.enemies = []; Run.queue = [];
        // force a nat-20 on the resolve roll
        RT.dice.queue(20);
        UI.dmEvent(DM_INTERVENTIONS[0]);
        const modalUp = !!document.getElementById('dm-choices');
        // click choice A — the interval ticks 10×85ms then resolves
        document.querySelector('[data-choice="sneak"]').click();
        return { modalUp, armed: RT.dice ? true : false };
    })()""")
    page11.wait_for_timeout(1400)   # 10 ticks × 85ms + margin
    p0d2 = page11.evaluate("""(() => {
        const die = document.getElementById('dm-die');
        const math = document.getElementById('dm-math');
        const res = document.getElementById('dm-result');
        return { dieFace: die ? die.firstChild.textContent : null,
                 critClass: die ? die.className : null,
                 mathText: math ? math.textContent : null,
                 resultShown: res && res.textContent.length > 0,
                 stillOpen: !!document.getElementById('dm-continue') };
    })()""")
    okp0d = (p0d['modalUp'] and p0d2['dieFace'] == '20'
             and 'crit' in (p0d2['critClass'] or '')
             and p0d2['resultShown'] and p0d2['stillOpen'] and not errsP0d)
    record('P0-d DM dice callback resolves (forced nat-20 → SUCCESS, no freeze)',
           okp0d, f"setUp={p0d} resolved={p0d2}")


    # ── PT3 suite preamble ─────────────────────────────────────────────
    # The PT1/PT2 pages above keep running their 10-second autosave loops
    # against this context's shared localStorage; left open they clobber
    # the parked-delve payloads below. page.close() does not fire beforeunload
    # (Playwright default), so no ghost saves happen on the way out.
    for _pg in list(ctx.pages):
        _pg.close()


    # ── F1a old-format pending buff resolves from the live defs (R4) ────
    pageF1, errsF1 = fresh_page(ctx)
    pageF1.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        // an OLD-FORMAT save: the whole buff object baked in, values tampered
        Meta.nextRunBuffs = [{ id:'fervor', name:'STALE NAME', icon:'x', desc:'stale', cdSpeed:99, dur:77 }];
        saveGame(true);
    })()""")
    pageF1.reload(wait_until='domcontentloaded'); pageF1.wait_for_timeout(900)
    f1a = pageF1.evaluate("""(() => {
        const preview = document.getElementById('tn-body').innerHTML.includes('Battle Fervor');
        const stale = document.getElementById('tn-body').innerHTML.includes('STALE NAME');
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        startRun(null);
        const b = Run.buffs[0];
        return { preview, stale, buff: b ? { id: b.id, name: b.name, cdSpeed: b.cdSpeed, dur: b.dur } : null,
                 consumed: Meta.nextRunBuffs.length === 0 };
    })()""")
    record('F1a old-format pending buff resolves from the live definitions',
           f1a['preview'] and not f1a['stale']
           and f1a['buff'] == {'id': 'fervor', 'name': 'Battle Fervor', 'cdSpeed': 2, 'dur': 150}
           and f1a['consumed'] and not errsF1, str(f1a))

    # ── F1b a granted buff persists as an id and applies next run ──────
    f1b = pageF1.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        UI.grantTownBuff('hymn'); UI.grantTownBuff('hymn');   // second grant is a no-op
        const n = Meta.nextRunBuffs.length;
        saveGame(true);
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { n, saved: JSON.stringify(p.meta.nextRunBuffs) };
    })()""")
    pageF1.reload(wait_until='domcontentloaded'); pageF1.wait_for_timeout(900)
    f1b2 = pageF1.evaluate("""(() => {
        const preview = document.getElementById('tn-body').innerHTML.includes('Battle Hymn');
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        startRun(null);
        const b = Run.buffs[0];
        return { preview, buff: b ? { id: b.id, name: b.name, allySpeed: b.allySpeed, dur: b.dur } : null };
    })()""")
    record('F1b granted tavern buff persists as an id and applies on the next run',
           f1b['n'] == 1 and f1b['saved'] == '["hymn"]' and f1b2['preview']
           and f1b2['buff'] == {'id': 'hymn', 'name': 'Battle Hymn', 'allySpeed': 1.35, 'dur': 150}
           and not errsF1, f"{f1b} {f1b2}")
    pageF1.close()

    # ── F2a old-format market save re-syncs from the definitions (R4) ──
    pageF2, errsF2 = fresh_page(ctx)
    pageF2.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        // an OLD-FORMAT market save: the whole roster baked in, tampered
        Meta.market = { fighters: FIGHTERS.map((f, i) => ({ ...f,
            name: 'TAMPERED ' + i, vol: 0.9, price: 111 + i, base: 999,
            hist: [111 + i, 105 + i], wins: 3, losses: 1, streak: 2, owned: 1 })),
          nextBoutAt: now() + 50000, tick: 0, log: ['old log'] };
        saveGame(true);
    })()""")
    pageF2.reload(wait_until='domcontentloaded'); pageF2.wait_for_timeout(900)
    f2a = pageF2.evaluate("""(() => {
        const m = ensureMarket();
        const b = m.fighters[0];
        UI.renderTab('market');
        const shown = document.getElementById('tn-body').innerHTML;
        return { id: b.id, keys: Object.keys(b).sort(), price: b.price, hist: b.hist,
                 wins: b.wins, streak: b.streak, owned: b.owned,
                 baseFromDefs: FDEF['bosun'].base === 140 && MARKET_BASE['bosun'] === 140,
                 noTampered: !shown.includes('TAMPERED'), showsLiveName: shown.includes('Bosun'),
                 allIds: m.fighters.map(f => f.id).join(',') };
    })()""")
    record('F2a old-format market save re-syncs names and base prices from the definitions',
           f2a['id'] == 'bosun'
           and f2a['keys'] == ['hist', 'id', 'losses', 'owned', 'price', 'streak', 'wins']
           and f2a['price'] == 111 and f2a['hist'] == [111, 105] and f2a['wins'] == 3
           and f2a['streak'] == 2 and f2a['owned'] == 1 and f2a['baseFromDefs']
           and f2a['noTampered'] and f2a['showsLiveName']
           and f2a['allIds'] == 'bosun,mags,sister,gorm,petra,rattson' and not errsF2, str(f2a))

    # ── F2b a fresh market save persists runtime state only ────────────
    f2b = pageF2.evaluate("""(() => {
        RT.time.freeze(); saveGame(true);
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        const f = p.meta.market.fighters[0];
        return { keys: Object.keys(f).sort(), id: f.id, price: f.price, wins: f.wins,
                 allRuntimeOnly: p.meta.market.fighters.every(x => !('name' in x) && !('vol' in x) && !('base' in x)) };
    })()""")
    record('F2b the market save persists runtime state only (no baked roster)',
           f2b['keys'] == ['hist', 'id', 'losses', 'owned', 'price', 'streak', 'wins']
           and f2b['id'] == 'bosun' and f2b['price'] == 111 and f2b['wins'] == 3
           and f2b['allRuntimeOnly'] and not errsF2, str(f2b))
    pageF2.close()
    def build_parked(page):
        """A genuine parked delve: mid-run save at a floor boundary, reload."""
        page.evaluate("""(() => {
            RT.time.freeze();
            localStorage.clear(); boot();
            Meta.wallet = 4242;
            document.getElementById('town').classList.remove('open','peek');
            document.getElementById('hud').style.display = '';
            if (!Run || Run.endedBy) newRun({});
            Run.floor = 2; Run.gold = 77; Run.snapshotOk = true; saveGame(true);
        })()""")
        page.reload(wait_until='domcontentloaded'); page.wait_for_timeout(900)

    # ── W1 parked delve survives a direct town saveGame(true) ───────────
    pageW1, errsW1 = fresh_page(ctx)
    build_parked(pageW1)
    w1 = pageW1.evaluate("""(() => {
        const cardUp = !!UI._snapshot && !Run;
        RT.time.freeze(); saveGame(true);
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { cardUp, runAlive: p.run != null, floor: p.run ? p.run.floor : null,
                 gold: p.run ? p.run.gold : null };
    })()""")
    record('W1 parked delve survives a direct town saveGame(true)',
           w1['cardUp'] and w1['runAlive'] and w1['floor'] == 2 and w1['gold'] == 77 and not errsW1,
           str(w1))
    pageW1.close()

    # ── W2 parked delve survives menuMute() ─────────────────────────────
    pageW2, errsW2 = fresh_page(ctx)
    build_parked(pageW2)
    w2 = pageW2.evaluate("""(() => {
        RT.time.freeze(); menuMute();
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { runAlive: p.run != null, floor: p.run ? p.run.floor : null };
    })()""")
    record('W2 parked delve survives menuMute()',
           w2['runAlive'] and w2['floor'] == 2 and not errsW2, str(w2))
    pageW2.close()

    # ── W3 the REAL 10-second loop autosave preserves the parked delve ─
    pageW3, errsW3 = fresh_page(ctx)
    build_parked(pageW3)
    card = pageW3.evaluate("!!UI._snapshot && !Run")
    pageW3.wait_for_timeout(14000)          # real loop: saveAcc > 10 fires
    w3 = pageW3.evaluate("""(() => {
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { runAlive: p.run != null, floor: p.run ? p.run.floor : null };
    })()""")
    record('W3 real 10-second loop autosave preserves the parked delve',
           card and w3['runAlive'] and w3['floor'] == 2 and not errsW3,
           f"card_was_up={card} {w3}")
    pageW3.close()

    # ── W4 reload after town saves: card up, DESCEND resumes, snapshot consumed
    pageW4, errsW4 = fresh_page(ctx)
    build_parked(pageW4)
    pageW4.evaluate("RT.time.freeze(); saveGame(true);")   # town save first
    pageW4.reload(wait_until='domcontentloaded'); pageW4.wait_for_timeout(900)
    w4 = pageW4.evaluate("""(() => {
        const cardUp = !!UI._snapshot && !Run
            && document.getElementById('tn-body').innerHTML.includes('RESUME THE DELVE');
        document.getElementById('btn-descend').click();
        const resumed = !!(Run && !Run.endedBy && Run.floor === 2);
        const consumed = UI._snapshot === null;
        RT.time.freeze(); saveGame(true);
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { cardUp, resumed, consumed, livePersisted: p.run != null && p.run.floor === 2 };
    })()""")
    record('W4 reload keeps the RESUME card; DESCEND resumes floor 2 and consumes the snapshot',
           w4['cardUp'] and w4['resumed'] and w4['consumed'] and w4['livePersisted'] and not errsW4,
           str(w4))

    # ── W5 the resumed run's end does NOT resurrect the parked delve ───
    w5 = pageW4.evaluate("""(() => {
        runEnd('retreat');
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { ended: !!(Run && Run.endedBy === 'retreat'),
                 runNull: p.run == null, snapCleared: UI._snapshot === null,
                 historyTop: Meta.history[0] ? [Meta.history[0].floor, Meta.history[0].endedBy] : null };
    })()""")
    record('W5 after the resumed run ends, the snapshot does not resurrect',
           w5['ended'] and w5['runNull'] and w5['snapCleared']
           and w5['historyTop'] == [2, 'retreat'] and not errsW4,
           str(w5))
    pageW4.close()

    # ── W6 abandon still kills the parked delve (deliberate path) ──────
    pageW6, errsW6 = fresh_page(ctx)
    build_parked(pageW6)
    w6 = pageW6.evaluate("""(() => {
        const wasUp = !!UI._snapshot && !Run;
        document.getElementById('abandon-run').click();
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { wasUp, runNull: p.run == null, snapCleared: UI._snapshot === null };
    })()""")
    record('W6 abandon still kills the parked delve',
           w6['wasUp'] and w6['runNull'] and w6['snapCleared'] and not errsW6, str(w6))
    pageW6.close()

    # ── W7 import while parked replaces the delve; backup keeps it ─────
    pageW7, errsW7 = fresh_page(ctx)
    pageW7.evaluate("""(() => {
        RT.time.freeze();
        localStorage.clear(); boot();
        Meta.wallet = 777; saveGame(true);
        localStorage.setItem('__stranger', exportSave());   // wallet 777 export
        Meta.wallet = 4242;
        document.getElementById('town').classList.remove('open','peek');
        document.getElementById('hud').style.display = '';
        if (!Run || Run.endedBy) newRun({});
        Run.floor = 3; Run.snapshotOk = true; saveGame(true);   // parked at floor 3
    })()""")
    pageW7.reload(wait_until='domcontentloaded'); pageW7.wait_for_timeout(900)
    w7 = pageW7.evaluate("""(() => {
        const parkedBefore = !!UI._snapshot && !Run
            && JSON.parse(localStorage.getItem(GAME.saveKey)).run != null;
        const ok = importSave(localStorage.getItem('__stranger'));
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        const b = JSON.parse(localStorage.getItem(GAME.backupKey));
        return { parkedBefore, imported: ok, wallet: Meta.wallet,
                 runNull: p.run == null, snapGone: UI._snapshot === null,
                 backupHoldsDelve: b && b.run != null && b.run.floor === 3 };
    })()""")
    record('W7 import while parked replaces the delve; backup preserves it',
           w7['parkedBefore'] and w7['imported'] and w7['wallet'] == 777
           and w7['runNull'] and w7['snapGone'] and w7['backupHoldsDelve'] and not errsW7,
           str(w7))

    # ── W8 Restore Backup revives the parked delve ──────────────────────
    w8 = pageW7.evaluate("""(() => {
        restoreBackup();
        const cardUp = !!UI._snapshot && !Run;
        RT.time.freeze(); saveGame(true);        // a town save after restore
        const p = JSON.parse(localStorage.getItem(GAME.saveKey));
        return { cardUp, runAlive: p.run != null, floor: p.run ? p.run.floor : null };
    })()""")
    record('W8 Restore Backup revives the parked delve (and it persists)',
           w8['cardUp'] and w8['runAlive'] and w8['floor'] == 3 and not errsW7,
           str(w8))
    pageW7.close()

    # ── PT1.1 N-checks: menu & run-state stability ─────────────────────
    # Plan PT1.1: navigation must never create a second delve; opening menus
    # pauses combat, closing restores it, run state never changes, no
    # duplicate listeners, no duplicate loops. Fingerprints use
    # floor/gold/kills/party/foes — NOT startedAt alone (frozen time makes
    # startedAt blind: a fresh run stamps the same now(); that gap hid the
    # DESCEND-in-peek run replacement this phase fixes in [SEC-16]/[SEC-05.4]).

    pageN, errsN = fresh_page(ctx)
    pageN.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.floor = 7; Run.gold = 1234; Run.kills = 42; Run.phase = 3;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        if (Run.enemies[0]) { Run.enemies[0].x = 300; Run.enemies[0].hp = 9999; }
        Run.snapshotOk = false;
        window.__fp = () => JSON.stringify({
            f: Run.floor, p: Run.phase, g: Math.round(Run.gold), k: Run.kills,
            hero: [Math.round(Run.hero.hp), Math.round(Run.hero.mana), Run.hero.dead ? 1 : 0],
            allies: Object.values(Run.allies).map(a => [a.id, a.lvl, Math.round(a.hp), a.dead ? 1 : 0]),
            order: Run.raid.order.slice(),
            foes: Run.enemies.filter(e => !e.dead).map(e => [Math.round(e.x), Math.round(e.hp)]),
        });
        return window.__fp();
    })()""")

    # N1: every menu-bar tab opens a peek that pauses combat — and the raid
    # is REALLY frozen: fingerprint identical over real time while peeked.
    n1_tabs = pageN.evaluate("""(() => {
        const per = [];
        for (const t of ['forge', 'tavern', 'market', 'ventures', 'records']) {
            menuTownPeek(t);
            per.push({ tab: t, paused: UI._paused === true,
                       peek: document.getElementById('town').classList.contains('peek'),
                       hudHidden: document.getElementById('hud').style.display === 'none' });
            menuPeekClose();
        }
        return per;
    })()""")
    pageN.evaluate("menuTownPeek('forge')")
    n1_fpA = pageN.evaluate("window.__fp()")
    pageN.wait_for_timeout(700)   # real time — foes would advance if not paused
    n1_fpB = pageN.evaluate("window.__fp()")
    n1_still = pageN.evaluate("UI._paused === true && document.getElementById('town').classList.contains('peek')")
    pageN.evaluate("menuPeekClose()")
    n1_ok = (all(t['paused'] and t['peek'] and t['hudHidden'] for t in n1_tabs)
             and n1_still and n1_fpA == n1_fpB and not errsN)
    record('N1 all five menu tabs peek + pause; raid state frozen while peeked',
           n1_ok, f"tabs={n1_tabs} frozen={n1_fpA == n1_fpB} stillPeeked={n1_still}")

    # N2: closing restores combat and the SAME run — sword AND DESCEND-in-peek
    # (the rail Delve tab over a live raid — the PT1.1 bug path); a run-less
    # town still DESCENDs fresh.
    n2 = pageN.evaluate("""(() => {
        const out = { fp: window.__fp() };
        const town = document.getElementById('town');
        const sword = document.querySelector('#menu-bar [data-mb="delve"]');
        const railDelve = document.querySelector('.tn-tab[data-tab="descend"]');
        menuTownPeek('records');
        sword.click();
        out.sword = { paused: UI._paused, peekClosed: !town.classList.contains('peek'),
                      hudShown: document.getElementById('hud').style.display !== 'none',
                      sameRun: window.__fp() === out.fp };
        menuTownPeek('tavern');
        railDelve.click();                      // exactly the user path to the trap
        out.tab = { label: document.getElementById('btn-descend').textContent.trim(),
                    card: document.getElementById('tn-body').textContent.includes('The raid waits behind you') };
        document.getElementById('btn-descend').click();
        out.descend = { paused: UI._paused, peekClosed: !town.classList.contains('peek'),
                        hudShown: document.getElementById('hud').style.display !== 'none',
                        sameRun: window.__fp() === out.fp };
        runEnd('retreat');                      // bank & end → run-less town
        UI.town('descend');
        out.freshLabel = document.getElementById('btn-descend').textContent.trim();
        document.getElementById('btn-descend').click();
        out.fresh = { newRun: !!Run && !Run.endedBy && window.__fp() !== out.fp,
                      floor1: Run && Run.floor === 1 };
        return out;
    })()""")
    n2_ok = (n2['sword']['sameRun'] and not n2['sword']['paused'] and n2['sword']['peekClosed'] and n2['sword']['hudShown']
             and n2['tab']['label'] == 'RESUME THE DELVE' and n2['tab']['card']
             and n2['descend']['sameRun'] and not n2['descend']['paused'] and n2['descend']['peekClosed'] and n2['descend']['hudShown']
             and n2['freshLabel'] == 'DESCEND' and n2['fresh']['newRun'] and n2['fresh']['floor1']
             and not errsN)
    record('N2 sword + DESCEND-in-peek resume the SAME run (fingerprint); run-less town still DESCENDs fresh',
           n2_ok, str(n2)[:400])
    pageN.close()

    # N3: five navigation/resume cycles on desktop (the exit criteria) —
    # state fingerprint identical every cycle, ONE animation loop, ONE damage
    # event per tap (no duplicated input listeners).
    pageN3, errsN3 = fresh_page(ctx)
    pageN3.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.floor = 9; Run.gold = 555; Run.kills = 17; Run.phase = 5;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        if (Run.enemies[0]) { Run.enemies[0].x = 300; Run.enemies[0].hp = 9999; }
        Run.snapshotOk = false;
        window.__fp = () => JSON.stringify({
            f: Run.floor, p: Run.phase, g: Math.round(Run.gold), k: Run.kills,
            hero: [Math.round(Run.hero.hp), Math.round(Run.hero.mana), Run.hero.dead ? 1 : 0],
            allies: Object.values(Run.allies).map(a => [a.id, a.lvl, Math.round(a.hp), a.dead ? 1 : 0]),
            order: Run.raid.order.slice(),
            foes: Run.enemies.filter(e => !e.dead).map(e => [Math.round(e.x), Math.round(e.hp)]),
        });
        return window.__fp();
    })()""")
    n3 = pageN3.evaluate("""(() => {
        const fp0 = window.__fp();
        const sword = document.querySelector('#menu-bar [data-mb="delve"]');
        const railDelve = document.querySelector('.tn-tab[data-tab="descend"]');
        const tabs = ['forge', 'tavern', 'market', 'ventures', 'records'];
        const cycles = [];
        for (let i = 0; i < 5; i++) {
            menuTownPeek(tabs[i % tabs.length]);
            if (i % 2 === 1) { railDelve.click(); document.getElementById('btn-descend').click(); }
            else sword.click();
            cycles.push({ i, paused: UI._paused, same: window.__fp() === fp0 });
        }
        return { cycles, allSame: cycles.every(c => c.same && !c.paused) };
    })()""")
    n3_loop = pageN3.evaluate("""(async () => {
        const orig = window.updateRun;
        let ur = 0, ticks = 0;
        window.updateRun = function(dt){ ur++; return orig(dt); };
        function tick(){ ticks++; requestAnimationFrame(tick); }
        const h = requestAnimationFrame(tick);
        await new Promise(r => setTimeout(r, 600));
        window.updateRun = orig;
        return { ur, ticks };
    })()""")
    n3_tap = pageN3.evaluate("""(() => {
        Run.hero.chargeCd = 99999; Run.hero.stunUntil = 0; Run.hero.dead = false;
        Run.clickThrottle = 0;
        RT.dice.queue(10, 10, 10, 10, 10);
        window.__hits = 0;
        const orig = window.dealDamage;
        window.dealDamage = function(){ window.__hits++; return orig.apply(this, arguments); };
        window.__ddRestore = () => { window.dealDamage = orig; };
        const foe = Run.enemies.find(e => !e.dead);
        const rect = cv.getBoundingClientRect();
        return { x: rect.left + (foe.x / 640) * rect.width,
                 y: rect.top + ((foe.y - 40) / 360) * rect.height };
    })()""")
    pageN3.mouse.move(n3_tap['x'], n3_tap['y'])
    pageN3.mouse.down(); pageN3.mouse.up()
    n3_hits = pageN3.evaluate("window.__hits")
    pageN3.evaluate("window.__ddRestore()")
    n3_ratio = (n3_loop['ur'] / n3_loop['ticks']) if n3_loop['ticks'] else 0
    n3_ok = (n3['allSame'] and len(n3['cycles']) == 5
             and n3_loop['ur'] >= 15 and 0.7 <= n3_ratio <= 1.3
             and n3_hits == 1 and not errsN3)
    record('N3 five desktop nav/resume cycles: state identical, ONE loop, ONE damage per tap',
           n3_ok, f"cycles={n3['cycles']} loop={n3_loop} ratio={n3_ratio:.2f} tapHits={n3_hits}")
    pageN3.close()

    # N4: Android landscape (915x412) — menu bar visible in-run, five
    # navigation/resume cycles green (the Android half of the exit criteria).
    ctxA = browser.new_context(viewport={'width': 915, 'height': 412})
    pageA, errsA = fresh_page(ctxA)
    pageA.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.floor = 4; Run.gold = 321; Run.kills = 9; Run.phase = 2;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        if (Run.enemies[0]) { Run.enemies[0].x = 300; Run.enemies[0].hp = 9999; }
        Run.snapshotOk = false;
        window.__fp = () => JSON.stringify({
            f: Run.floor, p: Run.phase, g: Math.round(Run.gold), k: Run.kills,
            foes: Run.enemies.filter(e => !e.dead).map(e => [Math.round(e.x), Math.round(e.hp)]),
        });
        return window.__fp();
    })()""")
    n4 = pageA.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const r = bar.getBoundingClientRect();   /* position:fixed — offsetParent is null; measure the box */
        const barVisible = !bar.classList.contains('hidden') && r.width > 0 && r.height > 0;
        const fp0 = window.__fp();
        const sword = document.querySelector('#menu-bar [data-mb="delve"]');
        const tabs = ['forge', 'tavern', 'market', 'ventures', 'records'];
        const cycles = [];
        for (let i = 0; i < 5; i++) {
            menuTownPeek(tabs[i % tabs.length]);
            sword.click();
            cycles.push({ i, paused: UI._paused, same: window.__fp() === fp0 });
        }
        return { barVisible, cycles, allSame: cycles.every(c => c.same && !c.paused) };
    })()""")
    n4_ok = n4['barVisible'] and n4['allSame'] and len(n4['cycles']) == 5 and not errsA
    record('N4 Android landscape 915x412: bar visible, five nav/resume cycles state-identical',
           n4_ok, f"bar={n4['barVisible']} cycles={n4['cycles']}")
    pageA.close(); ctxA.close()

    # N5: Android portrait (412x915) — the bar hides by design (the town rail
    # navigates); the run is unharmed and waves march.
    ctxP = browser.new_context(viewport={'width': 412, 'height': 915})
    pageP, errsP = fresh_page(ctxP)
    n5 = pageP.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        // town rail navigation first (no run)
        document.querySelector('.tn-tab[data-tab="forge"]').click();
        const railNav = document.querySelector('.tn-tab[data-tab="forge"]').classList.contains('on');
        startRun();
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        if (Run.enemies[0]) Run.enemies[0].x = 300;
        const bar = document.getElementById('menu-bar');
        return { railNav, barHidden: bar.classList.contains('hidden'),
                 x0: Run.enemies[0] ? Run.enemies[0].x : null };
    })()""")
    pageP.wait_for_timeout(600)
    n5_x1 = pageP.evaluate("Run.enemies[0] ? Run.enemies[0].x : null")
    n5_ok = (n5['railNav'] and n5['barHidden'] and n5['x0'] is not None
             and n5_x1 is not None and abs(n5_x1 - n5['x0']) > 2 and not errsP)
    record('N5 Android portrait 412x915: bar hidden by design, rail navigates, raid marches unharmed',
           n5_ok, f"railNav={n5['railNav']} barHidden={n5['barHidden']} x0={n5['x0']} x1={n5_x1}")
    pageP.close(); ctxP.close()

    # ══ PT1.3 — chest targeting & the passive framework ═══════════════
    # The plan's Part A priority ladder: living hostile enemies > hostile
    # Mimics > reward chests (only when ordinary combat is complete). Every
    # check runs on the frozen clock with direct updateRun pumps — the same
    # determinism discipline as the C-series.

    # M1: the targeting ladder, three consecutive runs ("passes repeatedly").
    pageM, errsM = fresh_page(ctx)
    m1 = pageM.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run, a = r.allies;
        const iters = [];
        for (let it = 0; it < 3; it++) {
          r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
          r.phaseTarget = 99; r.phaseKills = 0; r.phaseTransition = false; r.fieldClearT = 0;
          // the auto units: Grenadier + companion, hired, standing, ready
          a.engineer.lvl = 3; a.engineer.dead = false; a.engineer.hp = a.engineer.max = 200;
          a.engineer.mana = 500; a.engineer.cd = 0;
          r.raid.petType = 'wolf'; a.necro.lvl = 1; a.necro.dead = false;
          a.necro.hp = a.necro.max = 100; a.necro.mana = 500; a.necro.cd = 0;
          // the field: one ordinary foe + one Mimic + one live chest
          spawnEnemy('skeleton'); const foe = r.enemies[0];
          spawnEnemy('mimic');     const mim = r.enemies[1];
          foe.x = 300; foe.state = 'attack'; foe.tele = -99;
          mim.x = 400;  mim.state = 'attack';  mim.tele = -99;
          spawnChest();
          const foeHp0 = foe.hp;
          updateRun(1/60);
          const b1 = r.bombs[r.bombs.length - 1];
          const t1 = { top: frontHostile(r) === foe, bomb: !!(b1 && b1.tx === foe), bombChest: !!(b1 && b1.txChest),
                       petOnFoe: foe.hp < foeHp0, chestUntouched: r.chest.hp === 3 };
          // tier 2: the ordinary foe gone -> the Mimic
          foe.dead = true; r.bombs = []; a.engineer.cd = 0; a.engineer.mana = 500;
          a.necro.cd = 0; a.necro.mana = 500;               // the pet re-armed for its tier-2 bite
          const mimHp0 = mim.hp;
          updateRun(1/60);
          const b2 = r.bombs[r.bombs.length - 1];
          const t2 = { top: frontHostile(r) === mim, bomb: !!(b2 && b2.tx === mim), bombChest: !!(b2 && b2.txChest),
                       petOnMim: mim.hp < mimHp0, chestUntouched: r.chest.hp === 3 };
          // tier 3: the Mimic gone -> the chest, only now
          mim.dead = true; r.bombs = []; a.engineer.cd = 0; a.engineer.mana = 500;
          updateRun(1/60);
          const b3 = r.bombs[r.bombs.length - 1];
          const t3 = { top: frontHostile(r) === null, bomb: !!(b3 && b3.tx === r.chest), bombChest: !!(b3 && b3.txChest) };
          iters.push({ t1, t2, t3 });
        }
        return iters;
    })()""")
    m1_ok = all(
        i['t1']['top'] and i['t1']['bomb'] and i['t1']['bombChest'] is False
        and i['t1']['petOnFoe'] and i['t1']['chestUntouched']
        and i['t2']['top'] and i['t2']['bomb'] and i['t2']['bombChest'] is False
        and i['t2']['petOnMim'] and i['t2']['chestUntouched']
        and i['t3']['top'] is True and i['t3']['bomb'] and i['t3']['bombChest'] is True
        for i in m1
    ) and len(m1) == 3 and not errsM
    record('M1 targeting ladder x3: foes > Mimics > chest (Grenadier bomb + companion bite, all three tiers)',
           m1_ok, str(m1[:1]) + f' errors={errsM[:3]}')
    pageM.close()

    # M2 + M3: the Mimic lifecycle + rewards granted exactly once.
    pageM2, errsM2 = fresh_page(ctx)
    m23 = pageM2.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        // -- M2: lifecycle --------------------------------------------------
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        r.phase = 3; r.phaseTarget = 1; r.phaseKills = 0; r.phaseTransition = false;
        spawnEnemy('mimic');
        const m = r.enemies[0];
        const x0 = m.x;
        for (let i = 0; i < 120; i++) updateRun(1/60);      // 2 s: it walks
        const walked = m.x < x0;
        m.x = 180; m.state = 'attack'; m.tele = 99; m.animT = 5;
        const hp0 = r.hero.hp;
        for (let i = 0; i < 60; i++) updateRun(1/60);       // 1 s: it bites
        const bit = r.hero.hp < hp0;
        const gold0 = r.gold;
        dealDamage(m, 99999, false, null);                  // the kill
        dealDamage(m, 99999, false, null);                  // second lethal: no-op
        collectCoins();
        const bounty = Math.round((10 + 10 * r.floor) * 2.2 * r.calc.goldMult);
        const m2 = { walked, bit, dead: m.dead, gain: r.gold - gold0, bounty,
                     phaseKills: r.phaseKills, countKills: r.kills };
        // -- M3: rewards exactly once ---------------------------------------
        r.enemies = []; r.queue = []; r.bombs = []; r.chest = null;
        spawnChest();
        const g1 = r.gold;
        hitChest(); hitChest();                             // hp 3 -> 1
        hitChest();                                         // kill + bounty
        hitChest(); hitChest();                             // post-kill: no-ops
        collectCoins();
        const chestOnce = r.gold - g1;
        // the bomb's double-hit path on a 1-hp chest: one bounty
        r.chest = null; spawnChest(); r.chest.hp = 1;
        const g2 = r.gold;
        hitChest(); hitChest();                             // the bomb's hitChest(); hitChest();
        collectCoins();
        const bombOnce = r.gold - g2;
        // two lethal hits on a Mimic: one bounty (re-checked)
        r.chest = null; r.enemies = [];
        spawnEnemy('mimic'); const m3f = r.enemies[0];
        const g3 = r.gold;
        dealDamage(m3f, 99999, false, null); dealDamage(m3f, 99999, false, null);
        collectCoins();
        const mimOnce = r.gold - g3;
        return { m2, chestOnce, bombOnce, mimOnce, bounty };
    })()""")
    m2 = m23['m2']
    m2_ok = (m2['walked'] and m2['bit'] and m2['dead'] and m2['gain'] == m2['bounty']
             and m2['phaseKills'] == 1 and m2['countKills'] >= 1 and not errsM2)
    record('M2 Mimic lifecycle: spawns hostile, walks, bites the line, dies, counts toward the phase, pays the chest bounty',
           m2_ok, str(m2) + f' errors={errsM2[:3]}')
    m3_ok = (m23['chestOnce'] == m23['bounty'] and m23['bombOnce'] == m23['bounty']
             and m23['mimOnce'] == m23['bounty'])
    record('M3 rewards exactly once: hammered chest, bomb double-hit, double-lethal Mimic — each pays ONE bounty',
           m3_ok, f"chest={m23['chestOnce']} bomb={m23['bombOnce']} mimic={m23['mimOnce']} bounty={m23['bounty']}")
    pageM2.close()

    # M4: no soft-lock + dead/unavailable units.
    pageM4, errsM4 = fresh_page(ctx)
    m4a = pageM4.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.bombs = [];
        r.allies.engineer.lvl = 0; r.allies.necro.lvl = 0;   // no auto units
        spawnChest(); r.chest.dead = true;                    // a DESTROYED chest
        const phase0 = r.phase;
        r.phaseTarget = 99; r.phaseKills = 0; r.phaseTransition = false; r.fieldClearT = 0;
        for (let i = 0; i < 90; i++) updateRun(1/60);        // 1.5 s
        return { destroyedAdvances: r.phase > phase0 || r.phaseTransition };
    })()""")
    # m4b/m4c use the harness's own pattern — synchronous evaluates separated
    # by real waits (an evaluate that AWAITS across the pending 650 ms
    # beginPhase timeout intermittently kills its own Playwright execution
    # context in this sandbox — the game state is provably healthy through
    # the failure; M2/M3 prove the same flows synchronous, and the waits let
    # the pending transition settle exactly like the promise did).
    pageM4.wait_for_timeout(900)                     # let the pending beginPhase settle
    m4b = pageM4.evaluate("""(() => {
        const r = Run;
        r.enemies = []; r.queue = []; r.bombs = [];
        r.phaseTransition = false; r.fieldClearT = 0; r.phaseTarget = 99; r.phaseKills = 0;
        r.chest = null; spawnChest();                       // a LIVE chest
        for (let i = 0; i < 90; i++) updateRun(1/60);       // 1.5 s: waits (PT2 R3 design)
        const waited = !r.phaseTransition;
        hitChest(); hitChest(); hitChest();                 // the player's click
        for (let i = 0; i < 90; i++) updateRun(1/60);       // 1.5 s: advances
        return { waited, advanced: r.phaseTransition };
    })()""")
    pageM4.wait_for_timeout(900)                     # settle the next pending transition
    m4c = pageM4.evaluate("""(() => {
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        r.phaseTransition = false; r.fieldClearT = 0; r.phaseTarget = 99; r.phaseKills = 0;
        // dead Grenadier, LIVE companion: the pet cracks alone
        r.allies.engineer.lvl = 3; r.allies.engineer.dead = true; r.allies.engineer.hp = 0;
        r.raid.petType = 'wolf'; r.allies.necro.lvl = 1; r.allies.necro.dead = false;
        r.allies.necro.hp = r.allies.necro.max = 100; r.allies.necro.mana = 200; r.allies.necro.cd = 0;
        spawnChest(); r.chest.hp = 1;
        const gold0 = r.gold;
        for (let i = 0; i < 30; i++) updateRun(1/60);
        collectCoins();
        const petAlone = !r.chest || r.chest.dead;
        // fully-fallen party with a LIVE Mimic: the run ends, no hang
        spawnEnemy('mimic');
        r.hero.dead = true; r.hero.hp = 0;
        for (const k of ALLY_KEYS) { r.allies[k].lvl = 1; r.allies[k].dead = true; r.allies[k].hp = 0; }
        for (let i = 0; i < 30; i++) updateRun(1/60);
        return { petAlone, petGold: r.gold > gold0, runEnded: r.endedBy === 'death' };
    })()""")
    m4_ok = (m4a['destroyedAdvances'] and m4b['waited'] and m4b['advanced']
             and m4c['petAlone'] and m4c['petGold'] and m4c['runEnded'] and not errsM4)
    record('M4 no soft-lock: destroyed chest never blocks; live chest waits for the click; dead Grenadier leaves the pet cracking; fallen party + live Mimic ends the run',
           m4_ok, f"{m4a} {m4b} {m4c} errors={errsM4[:3]}")
    pageM4.close()

    # P1: the passive framework contract.
    pageP1, errsP1 = fresh_page(ctx)
    p1 = pageP1.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        // stable field: a parked, harmless, immortal skeleton — no transitions
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        r.phaseTarget = 99; r.phaseKills = 0; r.phaseTransition = false; r.fieldClearT = 0;
        spawnEnemy('skeleton');
        const park = r.enemies[0];
        park.x = 180; park.state = 'attack'; park.tele = -9999; park.hp = park.max = 999999;
        r.hero.hp = r.hero.max = 9999;
        // the probe passive's owner must be hired & standing
        r.allies.engineer.lvl = 3; r.allies.engineer.dead = false; r.allies.engineer.hp = 100;
        // the synthetic probe passive
        window.__fires = 0;
        RT.passives.register({ id: 'probe', owner: 'engineer', icd: 2,
          when: () => window.__cond === true, fire: () => { window.__fires++; } });
        window.__cond = false;
        updateRun(1/60);  const condFalse = window.__fires;   // 0
        window.__cond = true;
        updateRun(1/60);  const firstFire = window.__fires;  // 1
        for (let i = 0; i < 20; i++) updateRun(1/60);
        const icdHeld = window.__fires;                       // still 1
        for (let i = 0; i < 150; i++) updateRun(1/60);
        const refired = window.__fires;                       // 2
        r.allies.engineer.dead = true;
        for (let i = 0; i < 10; i++) updateRun(1/60);
        const ownerGated = window.__fires;                    // still 2
        RT.passives.unregister('probe');
        for (let i = 0; i < 10; i++) updateRun(1/60);
        const unregistered = window.__fires;                  // still 2
        // the shipped cleric_triage passive
        const cl = r.allies.cleric;
        cl.lvl = 2; cl.dead = false; cl.hp = cl.max = 200; cl.manaMax = 100;
        cl.resLock = true; cl.mana = 97;
        for (let i = 0; i < 60; i++) updateRun(1/60);         // 1 s regen: full
        const releasedFull = !cl.resLock;
        cl.resLock = true; cl.mana = 50;
        for (let i = 0; i < 5; i++) updateRun(1/60);
        const heldShort = cl.resLock;
        cl.dead = true; cl.mana = cl.manaMax;
        for (let i = 0; i < 5; i++) updateRun(1/60);
        const heldDead = cl.resLock;
        return { condFalse, firstFire, icdHeld, refired, ownerGated, unregistered,
                 releasedFull, heldShort, heldDead,
                 listed: RT.passives.list() };
    })()""")
    p1_ok = (p1['condFalse'] == 0 and p1['firstFire'] == 1 and p1['icdHeld'] == 1
             and p1['refired'] == 2 and p1['ownerGated'] == 2 and p1['unregistered'] == 2
             and 'cleric_triage' in p1['listed'] and 'probe' not in p1['listed']
             and p1['releasedFull'] and p1['heldShort'] and p1['heldDead'] and not errsP1)
    record('P1 passive framework: condition gate, internal cooldown, owner gate, unregister + the shipped cleric_triage release',
           p1_ok, f"{p1} errors={errsP1[:3]}")
    pageP1.close()

    # P2: the existing ACTIVE abilities remain functional on the ladder.
    pageP2, errsP2 = fresh_page(ctx)
    p2 = pageP2.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        r.phaseTarget = 99; r.phaseKills = 0; r.phaseTransition = false;
        spawnEnemy('mimic'); const mim = r.enemies[0];
        mim.x = 300; mim.state = 'attack'; mim.tele = -99;
        spawnChest();
        for (const k of ['king','archer','cleric','mage','engineer','necro']) {
          const m = r.allies[k];
          m.lvl = m.lvl || 2; m.dead = false; m.hp = m.max = 300;
          m.mana = m.manaMax = 500; m.spCd = 0;
        }
        r.raid.petType = 'wolf';
        const hp0 = mim.hp;
        // Cluster Bomb FIRST, on the fresh field: with a Mimic standing it
        // must take the Mimic (tier 2) — never the chest (tier 3)
        triggerSpecial('engineer');
        const bomb = r.bombs[r.bombs.length - 1];
        const bombTakesMimic = !!(bomb && bomb.tx === mim && bomb.txChest === false);
        // the other five cast without error
        for (const k of ['king','archer','cleric','mage','necro']) triggerSpecial(k);
        return { bombTakesMimic,
                 shield: r.buffs.some(b => b.id === 'wall'),
                 mimicHurt: mim.hp < hp0 || mim.dead };
    })()""")
    p2_ok = p2['bombTakesMimic'] and p2['shield'] and p2['mimicHurt'] and not errsP2
    record('P2 actives on the ladder: all six specials cast; Cluster Bomb takes the Mimic (never the chest) while it stands',
           p2_ok, f"{p2} errors={errsP2[:3]}")
    pageP2.close()

    # ── L-suite (PT1.5): the combat log speaks in canonical entries ────
    # The plan's required events — buff applied (name, effect, duration,
    # source), buff expired (name + notification), boon acquired (name,
    # effect, stack count) — every granting surface, deterministic on the
    # frozen clock. Closes PT0's recorded coverage gap ("no dedicated
    # combat-log buff/boon-entry check yet").

    # L1: buff-applied entries — all four required fields on all five
    # granting surfaces (tavern, DM favor, DM curse, golden d20, the
    # Knight's Shield Wall), curse classed red, data-tip canonical.
    pageL1, errsL1 = fresh_page(ctx)
    l1 = pageL1.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear();
        Meta.nextRunBuffs = ['frenzy'];
        startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // win -> Action Surge
        RT.dice.queue(1);  dmResolve(DM_INTERVENTIONS[0], 'sneak');   // lose -> Wary Foes curse
        RT.rng.fixed(0.02); clickGD20();                    // -> Click Frenzy
        const k = r.allies.king;                            // Shield Wall via the real special
        k.lvl = 2; k.dead = false; k.hp = k.max = 300; k.mana = k.manaMax = 500; k.spCd = 0;
        triggerSpecial('king');
        const els = [...document.querySelectorAll('#log-lines .log-line')];
        const line = (frag, not) => els.find(e => e.textContent.includes(frag) && (!not || !e.textContent.includes(not)));
        const fields = (el, name, desc, dur, src) => el && [name, desc, dur, src]
            .every(f => el.textContent.includes(f)) && el.dataset.logtip && el.dataset.logtip.includes(desc);
        return {
          tavern: fields(line('Slots Frenzy'), 'Slots Frenzy', '+50% click damage', '(120s)', 'the Guild Tavern'),
          dmBuff: fields(line('Action Surge'), 'Action Surge', '+35% click damage', '(25s)', "the Dungeon Master's favor"),
          curse:  fields(line('Wary Foes'), 'Wary Foes', 'foes hit +20% harder', '(45s)', "the Dungeon Master's curse"),
          curseRed: line('Wary Foes') && line('Wary Foes').className.includes('text-red-300'),
          gd20:   fields(line('Click Frenzy'), 'Click Frenzy', '7\\u00d7 click damage', '(13s)', 'the golden d20'),
          wall:   fields(line('Shield Wall'), 'Shield Wall', 'party takes \\u221250% damage', '(6s)', "the Knight's oath"),
          allStamped: els.every(e => e.querySelector('.log-ts')),
        };
    })()""")
    l1_ok = all(l1[k] for k in ('tavern', 'dmBuff', 'curse', 'curseRed', 'gd20', 'wall', 'allStamped')) and not errsL1
    record('L1 buff applied: name, effect, duration AND source on all five granting surfaces (tavern, DM favor, DM curse, golden d20, Shield Wall) — curse red, canonical data-logtip',
           l1_ok, f"{l1} errors={errsL1[:3]}")
    pageL1.close()

    # L2: buff-expiry entries — per-buff timing on the frozen clock: the
    # 6s wall expires first (its own line), the 25s surge outlives it,
    # then expires with its line; the buff list empties.
    pageL2, errsL2 = fresh_page(ctx)
    l2 = pageL2.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // Action Surge, 25s
        const k = r.allies.king;
        k.lvl = 2; k.dead = false; k.hp = k.max = 300; k.mana = k.manaMax = 500; k.spCd = 0;
        triggerSpecial('king');                              // Shield Wall, 6s
        RT.time.travel(7000);
        for (let i = 0; i < 10; i++) updateRun(1/60);        // wall expires, surge lives
        const wallGone = [...document.querySelectorAll('#log-lines .log-line')]
          .some(e => e.textContent.includes('Shield Wall wears off (party takes \\u221250% damage)'));
        const surgeStillUp = Run.buffs.some(b => b.id === 'surge');
        const surgeNotYet = ![...document.querySelectorAll('#log-lines .log-line')]
          .some(e => e.textContent.includes('Action Surge wears off'));
        RT.time.travel(20000);                               // t = 27s > 25s
        for (let i = 0; i < 10; i++) updateRun(1/60);
        const surgeGone = [...document.querySelectorAll('#log-lines .log-line')]
          .some(e => e.textContent.includes('Action Surge wears off (+35% click damage)'));
        return { wallGone, surgeStillUp, surgeNotYet, surgeGone, empty: Run.buffs.length === 0 };
    })()""")
    l2_ok = all(l2[k] for k in ('wallGone', 'surgeStillUp', 'surgeNotYet', 'surgeGone', 'empty')) and not errsL2
    record('L2 buff expired: each expiration logs its own notification (wall at 6s while the 25s surge lives, surge at 25s) — the plan\'s expiration events',
           l2_ok, f"{l2} errors={errsL2[:3]}")
    pageL2.close()

    # L3: boon-acquired entries — name, effect, stack count; the same boon
    # drafted three times reads as three DISTINCT entries (the stack count
    # grows), never a bare duplicate, single trailing period.
    pageL3, errsL3 = fresh_page(ctx)
    l3 = pageL3.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        for (let i = 0; i < 3; i++) {
          UI.draft([augById('dual'), augById('dual'), augById('dual')]);
          document.querySelector('[data-draft="0"]').click();
        }
        const els = [...document.querySelectorAll('#log-lines .log-line')]
          .filter(e => e.textContent.includes('Dual Wielder'));
        const txts = els.map(e => e.textContent);
        return {
          n: els.length,
          allHaveDesc: txts.every(t => t.includes('A blade in each hand. +25% click damage')),
          hasX2: txts.some(t => t.includes('\\u00b7 stacks \\u00d72')),
          hasX3: txts.some(t => t.includes('\\u00b7 stacks \\u00d73')),
          distinct: new Set(txts).size === txts.length,
          singlePeriod: txts.every(t => !t.includes('..')),
          allTipped: els.every(e => e.dataset.logtip && e.dataset.logtip.includes('A blade in each hand')),
        };
    })()""")
    l3_ok = (l3['n'] == 3 and l3['allHaveDesc'] and l3['hasX2'] and l3['hasX3']
             and l3['distinct'] and l3['singlePeriod'] and l3['allTipped'] and not errsL3)
    record('L3 boon acquired: name, effect and stack count (×2, ×3 as the same boon re-drafts) — distinct entries, canonical descriptions',
           l3_ok, f"{l3} errors={errsL3[:3]}")
    pageL3.close()

    # L4: duplicate protection + the 12-line cap — consecutive identical
    # grants merge into ONE line with a ×N badge; a different entry between
    # two grants keeps them separate (no false merge); a 200-line flood
    # still leaves exactly 12 lines.
    pageL4, errsL4 = fresh_page(ctx)
    l4 = pageL4.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // surge A
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // consecutive -> merges into A ×2
        RT.rng.fixed(0.02); clickGD20();                    // Click Frenzy between
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // surge B — must NOT merge with A
        const surge = [...document.querySelectorAll('#log-lines .log-line')]
          .filter(e => e.textContent.includes('Action Surge'));
        const merged = surge.find(e => e.textContent.includes('\\u00d72'));
        const separate = surge.filter(e => !e.textContent.includes('\\u00d72')).length;
        for (let i = 0; i < 200; i++) logLine('filler ' + i, 'text-stone-300');
        return { surgeLines: surge.length, merged: !!merged, separate,
                 cap: document.querySelectorAll('#log-lines .log-line').length };
    })()""")
    l4_ok = (l4['surgeLines'] == 2 and l4['merged'] and l4['separate'] == 1
             and l4['cap'] == 12 and not errsL4)
    record('L4 no duplicate spam: consecutive identical entries merge (×N badge), interleaved ones stay separate, and the 12-line performance cap holds under a 200-line flood',
           l4_ok, f"{l4} errors={errsL4[:3]}")
    pageL4.close()

    # L5: readable run-clock timestamps — every line stamped m:ss, order
    # monotonic down the tray, and a later event after a time travel
    # carries the later stamp.
    pageL5, errsL5 = fresh_page(ctx)
    l5 = pageL5.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear();
        Meta.nextRunBuffs = ['frenzy']; startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');
        RT.time.travel(65000);                              // 1:05 into the delve
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');   // merges — stamp must refresh to 1:05
        const els = [...document.querySelectorAll('#log-lines .log-line')];
        const stamps = els.map(e => { const t = e.querySelector('.log-ts'); return t ? t.textContent : ''; });
        const valid = stamps.every(t => /^\\d+:\\d\\d$/.test(t));
        let mono = true, prev = -1;
        for (const t of stamps) { const m = t.match(/^(\\d+):(\\d\\d)$/); const v = (+m[1]) * 60 + (+m[2]);
                                  if (v < prev) mono = false; prev = v; }
        const surge = els.find(e => e.textContent.includes('Action Surge'));
        const last = surge ? surge.querySelector('.log-ts').textContent : '';
        return { valid, mono, allStamped: stamps.length === els.length && els.length > 0,
                 lateStamp: /^1:0/.test(last) };
    })()""")
    l5_ok = all(l5[k] for k in ('valid', 'mono', 'allStamped', 'lateStamp')) and not errsL5
    record('L5 readable ordering: every entry carries a run-clock m:ss stamp, stamps never run backwards, and a merged repeat refreshes its stamp',
           l5_ok, f"{l5} errors={errsL5[:3]}")
    pageL5.close()

    # L6: tooltip interaction on desktop AND mobile — a click/tap on any
    # marked entry (log line, buff chip, boon chip) shows the shared
    # tooltip with the canonical description; the next click dismisses it;
    # tapping a boon chip inside the flyout keeps the flyout open.
    pageL6, errsL6 = fresh_page(ctx)
    l6 = pageL6.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear(); startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');
        UI.hud();
        // desktop: click the buff chip
        document.querySelector('#buff-row .buff-chip').click();
        const chipTip = document.querySelector('.tap-tip');
        const chipTxt = chipTip ? chipTip.textContent : null;
        document.body.click();
        const dismissed = !document.querySelector('.tap-tip');
        // boon chip inside the flyout: tip shows AND the flyout stays open
        UI.draft([augById('dual'), augById('dual'), augById('dual')]);
        document.querySelector('[data-draft="0"]').click();
        UI.hud();
        const pill = document.getElementById('boon-pill');
        pill.classList.add('open'); document.getElementById('boon-flyout').style.display = 'flex';
        document.querySelector('.aug-chip[data-logtip]').click();
        const augTip = document.querySelector('.tap-tip');
        const augTxt = augTip ? augTip.textContent : null;
        const flyoutOpen = document.getElementById('boon-flyout').style.display === 'flex';
        return { chipTxt, dismissed, augTxt, flyoutOpen };
    })()""")
    # mobile: real touch taps on the phone viewport
    ctxL6 = browser.new_context(viewport={'width': 412, 'height': 915}, has_touch=True)
    pageL6m, errsL6m = fresh_page(ctxL6)
    pageL6m.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false;
        localStorage.clear();
        Meta.nextRunBuffs = ['frenzy']; startRun(null);
        const r = Run;
        r.enemies = []; r.queue = []; r.chest = null; r.bombs = [];
        RT.dice.queue(20); dmResolve(DM_INTERVENTIONS[2], 'fight');
        UI.hud();
    })()""")
    pageL6m.tap('#buff-row .buff-chip')
    touch_chip = pageL6m.evaluate("() => { const t = document.querySelector('.tap-tip'); return t ? t.textContent : null; }")
    pageL6m.evaluate("document.body.click();")
    pageL6m.tap('#log-lines .log-line[data-logtip]')
    touch_log = pageL6m.evaluate("() => { const t = document.querySelector('.tap-tip'); return t ? t.textContent : null; }")
    l6_ok = (l6['chipTxt'] and 'Action Surge' in l6['chipTxt'] and l6['dismissed']
             and l6['augTxt'] and 'Dual Wielder' in l6['augTxt'] and l6['flyoutOpen']
             and touch_chip and 'Slots Frenzy' in touch_chip
             and touch_log and not errsL6 and not errsL6m)
    record('L6 tooltips on desktop AND mobile: click/tap a log entry, buff chip or boon chip -> the shared tooltip shows the canonical description; dismissed by the next click; the boon flyout stays open',
           l6_ok, f"desktop={l6} touch_chip={touch_chip!r} touch_log={touch_log!r} errors={errsL6[:2]}/{errsL6m[:2]}")
    pageL6.close(); pageL6m.close(); ctxL6.close()

    # ══ PT1.6 — the D&D attribute system (A1-A6) ═════════════════════
    # The long-lived browser instance is ~30 pages heavy by now and its 5 MB
    # file:// navigations begin to stall (the PT0 §2 environment class). The
    # A-suite starts a FRESH instance — same viewport, clean memory.
    browser.close()
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1280, 'height': 720})

    # ── A1 the first DM meeting opens character creation ──────────────
    pageA1, errsA1 = fresh_page(ctx)
    a1pre = pageA1.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false; localStorage.clear(); boot();
        startRun(null);
        const r = Run; r.enemies = []; r.queue = []; r.chest = null; r.bombs = []; r.bossBar = null;
        r.phase = 9; nextPhase();          // the phase-9.5 boundary — the gate fires after the 650 ms turn
        return { built: Meta.attrs.built, granted: Meta.attrs.granted, STR: Meta.attrs.STR };
    })()""")
    pageA1.wait_for_timeout(900)           # the 650 ms phase turn + margin
    a1m = pageA1.evaluate("""(() => ({
        sheetUp: !!document.getElementById('attr-rows'),
        pts: (document.getElementById('attr-pts') || {}).textContent || '',
        checkUp: !!document.getElementById('dm-choices'),
    }))()""")
    # JS clicks throughout — late-suite browser load makes Playwright's
    # two-frame stability check flake on freshly-reopened modals; pointer
    # behavior itself is covered by the C/N-series on their own pages.
    pageA1.evaluate("""(() => {
        for (let i = 0; i < 8; i++) document.querySelector('[data-am="STR"][data-d="1"]').click();
    })()""")
    a1s = pageA1.evaluate("() => document.querySelector('[data-score=STR]').textContent")
    pageA1.evaluate("document.getElementById('attr-ok').click()")
    a1c = pageA1.evaluate("""(() => ({
        checkUp: !!document.getElementById('dm-choices'),
        attrs: { STR: Meta.attrs.STR, DEX: Meta.attrs.DEX, granted: Meta.attrs.granted,
                 nextMilestone: Meta.attrs.nextMilestone, built: Meta.attrs.built },
        liveSTR: Run.stats.STR, heroLvl: heroLevel(Run),
    }))()""")
    pageA1.evaluate("RT.dice.queue(20)")
    pageA1.evaluate("document.querySelector('[data-choice]').click()")   # JS click — the die's glint animation never settles for a pointer click (RPT0.2: whichever tale the engine picked, its first option)
    pageA1.wait_for_timeout(1400)          # 10 ticks x 85 ms + margin
    a1r = pageA1.evaluate("() => { const el = document.getElementById('dm-result'); return el ? el.textContent.length > 0 : false; }")
    pageA1.evaluate("document.querySelector('#dm-continue').click()")
    pageA1.wait_for_timeout(900)           # the boss enters through the spawn queue (0.35 s delay)
    a1z = pageA1.evaluate("""(() => ({
        modalClosed: !UI.modalOpen, phase: Run.phase,
        bossUp: Run.enemies.some(e => !e.dead) || Run.queue.length > 0,
        savedSTR: JSON.parse(localStorage.getItem(GAME.saveKey)).meta.attrs.STR,
    }))()""")
    a1_ok = (not a1pre['built'] and a1pre['granted'] == 0 and a1pre['STR'] == 10
             and a1m['sheetUp'] and not a1m['checkUp'] and '8' in a1m['pts']
             and a1s.startswith('18') and a1c['checkUp']
             and a1c['attrs'] == {'STR': 18, 'DEX': 10, 'granted': 9, 'nextMilestone': 4, 'built': True}
             and a1c['liveSTR'] == 18 and a1c['heroLvl'] == 3
             and a1r and a1z['modalClosed'] and a1z['phase'] == 10
             and a1z['bossUp'] and a1z['savedSTR'] == 18 and not errsA1)
    record('A1 allocation works: first DM meeting = character creation (8 points), spend+confirm persists, chains into the check, boss begins on close',
           a1_ok, f"pre={a1pre} sheet={a1m} str={a1s!r} after={a1c} end={a1z} errors={errsA1[:3]}")
    pageA1.close()

    # ── A2 point limits cannot be bypassed (the sheet's own guards) ───
    pageA2, errsA2 = fresh_page(ctx)
    pageA2.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        localStorage.clear();
        const meta = { attrs: { STR: 20, DEX: 10, CON: 10, CHA: 10, granted: 12, nextMilestone: 4, built: true } };
        localStorage.setItem(GAME.saveKey, JSON.stringify({ v: 1, savedAt: Date.now(), meta, run: null }));
        boot(); Meta.settings.tutorial = false;
        startRun(null);
        const r = Run; r.enemies = []; r.queue = []; r.chest = null; r.bombs = []; r.bossBar = null;
        r.phase = 9; nextPhase();          // pool 2 waiting -> the sheet opens at the boundary
    })()""")
    pageA2.wait_for_timeout(900)
    pageA2.evaluate("document.querySelector('[data-am=\"STR\"][data-d=\"1\"]').click()")   # + at the 20 ceiling: refused
    a2s1 = pageA2.evaluate("() => document.querySelector('[data-score=STR]').textContent")
    pageA2.evaluate("""(() => {
        for (let i = 0; i < 3; i++) document.querySelector('[data-am="DEX"][data-d="1"]').click();   // pool 2 accepts two, refuses the third
    })()""")
    a2s2 = pageA2.evaluate("() => document.querySelector('[data-score=DEX]').textContent")
    pageA2.evaluate("document.querySelector('[data-am=\"STR\"][data-d=\"-1\"]').click()")   # refund 20 -> 19, a point returns
    pageA2.evaluate("document.querySelector('[data-am=\"CON\"][data-d=\"1\"]').click()")    # and re-spends
    pageA2.evaluate("document.getElementById('attr-ok').click()")
    a2c = pageA2.evaluate("""(() => ({
        attrs: { STR: Meta.attrs.STR, DEX: Meta.attrs.DEX, CON: Meta.attrs.CON, CHA: Meta.attrs.CHA },
        granted: Meta.attrs.granted, nextMilestone: Meta.attrs.nextMilestone, pool: attrPool(),
        saved: (() => { const p = JSON.parse(localStorage.getItem(GAME.saveKey)); return p.meta.attrs; })(),
    }))()""")
    # the confirm itself lifts the live hero to L4 (19+12+11+10 = 52) — the ladder
    # pays that even level on the spot: granted 12 -> 13, next milestone 6, pool 1
    a2_ok = (a2s1.startswith('20') and a2s2.startswith('12')
             and a2c['attrs'] == {'STR': 19, 'DEX': 12, 'CON': 11, 'CHA': 10}
             and a2c['granted'] == 13 and a2c['nextMilestone'] == 6 and a2c['pool'] == 1
             and a2c['saved']['STR'] == 19 and a2c['saved']['granted'] == 13
             and a2c['saved']['nextMilestone'] == 6 and not errsA2)
    record('A2 point limits cannot be bypassed: + refused at score 20 and at an empty pool, refund re-spends, confirm persists exactly the allowed spend',
           a2_ok, f"strAfterCeilingTry={a2s1!r} dexAfter3Tries={a2s2!r} after={a2c} errors={errsA2[:3]}")
    pageA2.close()

    # ── A3 scores never exceed 20 (the defensive load clamp) ──────────
    pageA3, errsA3 = fresh_page(ctx)
    a3 = pageA3.evaluate("""(() => {
        localStorage.clear();
        const meta = { attrs: { STR: 25, DEX: 7, CON: 20, CHA: 14, granted: 99, nextMilestone: 3, built: true } };
        localStorage.setItem(GAME.saveKey, JSON.stringify({ v: 1, savedAt: Date.now(), meta, run: null }));
        boot();
        const a = Meta.attrs;
        return { attrs: { STR: a.STR, DEX: a.DEX, CON: a.CON, CHA: a.CHA, granted: a.granted, nextMilestone: a.nextMilestone, built: a.built },
                 spent: attrSpent(a), pool: attrPool() };
    })()""")
    a3_ok = (a3['attrs'] == {'STR': 16, 'DEX': 10, 'CON': 20, 'CHA': 14, 'granted': 20, 'nextMilestone': 2, 'built': True}
             and a3['spent'] == 20 and a3['pool'] == 0 and not errsA3)
    record('A3 scores never exceed 20: a tampered save (25s, granted 99, odd milestone) loads clamped — scores 10-20, grants <= the lifetime cap, spent never above granted',
           a3_ok, f"clamped={a3} errors={errsA3[:3]}")
    pageA3.close()

    # ── A4 level-up points awarded correctly (the even-level ladder) ──
    pageA4, errsA4 = fresh_page(ctx)
    a4 = pageA4.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false; localStorage.clear(); boot();
        Meta.attrs = clampAttrs({ STR: 18, DEX: 10, CON: 10, CHA: 10, granted: 9, nextMilestone: 4, built: true });
        startRun(null);
        const r = Run; r.enemies = []; r.queue = []; r.chest = null; r.bombs = []; r.bossBar = null;
        const seq = [];
        seq.push({ lvl: heroLevel(r), granted: Meta.attrs.granted, next: Meta.attrs.nextMilestone });
        UI.draft([{ id: 'multiclass', name: 'Multiclass', tier: 'gold', desc: 'test' }]);   // the REAL draft handler
        document.querySelector('[data-draft="0"]').click();                                  // +2 each -> sum 56 -> L5 -> L4 pays
        seq.push({ lvl: heroLevel(r), granted: Meta.attrs.granted, next: Meta.attrs.nextMilestone, pool: attrPool() });
        checkAttrMilestones(heroLevel(r)); checkAttrMilestones(heroLevel(r));                // never twice
        seq.push({ granted: Meta.attrs.granted });
        runEnd('retreat');                                                                   // run-end banks nothing already paid
        seq.push({ granted: Meta.attrs.granted, next: Meta.attrs.nextMilestone });
        return seq;
    })()""")
    a4_ok = (a4[0] == {'lvl': 3, 'granted': 9, 'next': 4}
             and a4[1]['lvl'] == 5 and a4[1]['granted'] == 10 and a4[1]['next'] == 6 and a4[1]['pool'] == 2
             and a4[2] == {'granted': 10} and a4[3] == {'granted': 10, 'next': 6} and not errsA4)
    record('A4 level-up points awarded correctly: the REAL draft handler pays each even level once (multiclass -> L4 pays +1), repeat checks pay nothing, run-end banks nothing already paid',
           a4_ok, f"ladder={a4} errors={errsA4[:3]}")
    pageA4.close()

    # ── A5 attribute state saves and loads ────────────────────────────
    pageA5, errsA5 = fresh_page(ctx)
    a5 = pageA5.evaluate("""(() => {
        RT.time.freeze();
        Meta.settings.tutorial = false; localStorage.clear(); boot();
        Meta.attrs = clampAttrs({ STR: 16, DEX: 12, CON: 11, CHA: 10, granted: 12, nextMilestone: 4, built: true });
        saveGame(true);
        const exported = exportSave();
        hardReset();                                          // the real wipe path — Meta adopts the default sheet
        const afterWipe = { STR: Meta.attrs.STR, granted: Meta.attrs.granted, built: Meta.attrs.built };
        importSave(exported);
        const imported = { STR: Meta.attrs.STR, DEX: Meta.attrs.DEX, CON: Meta.attrs.CON, CHA: Meta.attrs.CHA,
                           granted: Meta.attrs.granted, nextMilestone: Meta.attrs.nextMilestone, built: Meta.attrs.built };
        localStorage.clear();                                          // an old-format save: no attrs key at all
        localStorage.setItem(GAME.saveKey, JSON.stringify({ v: 1, savedAt: Date.now(), meta: { renown: 5 }, run: null }));
        boot();
        const legacy = { STR: Meta.attrs.STR, granted: Meta.attrs.granted, nextMilestone: Meta.attrs.nextMilestone, built: Meta.attrs.built };
        return { afterWipe, imported, legacy };
    })()""")
    a5_ok = (a5['afterWipe'] == {'STR': 10, 'granted': 0, 'built': False}
             and a5['imported'] == {'STR': 16, 'DEX': 12, 'CON': 11, 'CHA': 10, 'granted': 12, 'nextMilestone': 4, 'built': True}
             and a5['legacy'] == {'STR': 10, 'granted': 0, 'nextMilestone': 2, 'built': False} and not errsA5)
    record('A5 attribute state saves and loads: export/import round-trips the build, a wiped profile adopts defaults, an old-format save boots clean on the default sheet',
           a5_ok, f"wipe={a5['afterWipe']} imported={a5['imported']} legacy={a5['legacy']} errors={errsA5[:3]}")
    pageA5.close()

    # ── A6 DM encounters use the correct modifiers ────────────────────
    pageA6, errsA6 = fresh_page(ctx)
    a6 = pageA6.evaluate("""(() => {
        RT.time.freeze(); RT.rng.fixed(0.5);
        Meta.settings.tutorial = false; localStorage.clear(); boot();
        Meta.attrs = clampAttrs({ STR: 18, DEX: 10, CON: 10, CHA: 10, granted: 8, nextMilestone: 4, built: true });  // pool 0
        startRun(null);
        const r = Run; r.enemies = []; r.queue = []; r.chest = null; r.bombs = []; r.bossBar = null;
        const structural = { noTimerFn: typeof maybeDMEvent === 'undefined',
                             noTimerFields: !('dmTimer' in r) && !('dmCooldownUntil' in r) };
        RT.dice.queue(10, 11);
        const outStr = dmResolve(DM_INTERVENTIONS[2], 'fight');        // a STR check rolls the true STR modifier
        const outCha = dmResolve(DM_INTERVENTIONS[1], 'read');        // the former 'INTISH'/"Lore" row — now CHA
        const T = ['STR', 'DEX', 'CON', 'CHA'];
        const noIntish = DM_INTERVENTIONS.every(e => e.choices.every(c => T.includes(c.attribute)));
        r.phase = 9; nextPhase();                             // pool 0 -> straight to the check, no sheet
        return { structural, outStr: { label: outStr.statLabel, val: outStr.statVal },
                 outCha: { label: outCha.statLabel, val: outCha.statVal }, noIntish };
    })()""")
    pageA6.wait_for_timeout(900)
    a6b = pageA6.evaluate("""(() => ({
        checkUp: !!document.getElementById('dm-choices'),
        sheetUp: !!document.getElementById('attr-rows'),
        strip: (document.querySelector('.modal [data-logtip]') || {}).textContent || '',
        phase: Run.phase,
    }))()""")
    a6_ok = (a6['structural']['noTimerFn'] and a6['structural']['noTimerFields']
             and a6['outStr'] == {'label': 'STR', 'val': 4}
             and a6['outCha'] == {'label': 'CHA', 'val': 0}
             and a6['noIntish'] and a6b['checkUp'] and not a6b['sheetUp']
             and 'STR 18 (+4)' in a6b['strip'] and a6b['phase'] == 10 and not errsA6)
    record('A6 DM encounters use the correct modifiers: the 46 s timer is gone, the phase-9.5 boundary goes straight to the check when no points wait, the strip shows the live scores, and the former Lore rows name CHA',
           a6_ok, f"struct={a6['structural']} str={a6['outStr']} cha={a6['outCha']} noIntish={a6['noIntish']} modal={a6b} errors={errsA6[:3]}")
    pageA6.close()

    # ══ PT1.7 — the mana economy (E1-E6) ═══════════════════════════════
    # The phase's evidence probe, locked as permanent regressions. All six are
    # deterministic on the frozen clock: updateRun(dt) is pumped directly, dice
    # are queued through RT.dice, and the counters watch the real state objects
    # (an attack "fires" when its cd resets upward; a frame is "starved" when
    # the cd is ready but the mana is short).
    def _mana_cell(page, js):
        return page.evaluate(js)

    # ── E1 base sustainability ─────────────────────────────────────────
    pageE1, errsE1 = fresh_page(ctx)
    e1 = _mana_cell(pageE1, """(() => {
      const dt = 0.05, T = 300, pumps = T / dt, L = 5;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      for (const k of ['king','archer','mage','engineer','cleric']) {
        r.allies[k].lvl = L; initAllyCombat(k, L); assignSlot(k);
      }
      r.raid.petsUnlocked = { wolf: true }; summonPet('wolf', true);
      r.allies.necro.lvl = L; initAllyCombat('necro', L);
      // raw regen, no foe: hero 12/s, ally 7/s at base speed
      r.hero.mana = 0; r.allies.archer.mana = 0;
      for (let i = 0; i < 80; i++) updateRun(dt);
      const heroRegen = r.hero.mana / 4, archerRegen = r.allies.archer.mana / 4;
      // steady-state window with a durable harmless foe
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      for (const k of ['king','archer','mage','engineer','cleric','necro']) r.allies[k].mana = r.allies[k].manaMax;
      const U = ['king','archer','mage','engineer','cleric','necro'];
      const COST = { king:14, archer:8, mage:14, engineer:22, cleric:24, necro: petDef().mana };
      const CD = { king:2.6, archer:1.4, mage:2.2, engineer:3.5, cleric:5, necro: petDef().atkCd };
      const un = {}; for (const k of U) un[k] = { att:0, starved:0, sum:0 };
      for (let i = 0; i < pumps; i++) {
        const pre = {}; for (const k of U) pre[k] = { cd: r.allies[k].cd, mana: r.allies[k].mana };
        updateRun(dt);
        for (const k of U) {
          const m = r.allies[k], u = un[k], p = pre[k];
          if (m.cd > p.cd + 1e-9) u.att++;
          else if (p.cd <= 0 && m.mana < COST[k]) u.starved++;
          u.sum += m.mana;
        }
        r.allies.king.hp = Math.min(r.allies.king.max - 30, r.allies.king.hp);
      }
      const out = { heroRegen, archerRegen, units: {} };
      for (const k of U) {
        const promised = T / CD[k];
        out.units[k] = { att: un[k].att, pct: +(100 * un[k].att / promised).toFixed(1),
                         starved: un[k].starved, avgPct: +(100 * un[k].sum / pumps / r.allies[k].manaMax).toFixed(1) };
      }
      return out;
    })()""")
    e1_ok = (11.5 < e1['heroRegen'] < 12.5 and 6.5 < e1['archerRegen'] < 7.5
             and all(u['starved'] == 0 and u['pct'] >= 95 and u['avgPct'] >= 50
                     for u in e1['units'].values())
             and not errsE1)
    record('E1 base sustainability: hero regen 12/s, ally regen 7/s, every unit (incl. the Seraph at 14 mana) sustains its full cadence over 300 s with zero mana-starved frames',
           e1_ok, f"heroRegen={e1['heroRegen']:.2f} archerRegen={e1['archerRegen']:.2f} units={json.dumps(e1['units'])} errors={errsE1[:3]}")
    pageE1.close()

    # ── E2 haste delivers in full (regen scales with the attack speed) ─
    pageE2, errsE2 = fresh_page(ctx)
    e2 = _mana_cell(pageE2, """(() => {
      const dt = 0.05, T = 300, pumps = T / dt, L = 20;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      for (const k of ['king','archer','mage','engineer','cleric']) {
        r.allies[k].lvl = L; initAllyCombat(k, L); assignSlot(k);
      }
      r.raid.petsUnlocked = { wolf: true }; summonPet('wolf', true);
      r.allies.necro.lvl = L; initAllyCombat('necro', L);
      // max stack: Quickdraw 3 ranks + Action Economy x2 + Battle Hymn
      Meta.perks.quickdraw = 3;
      r.augments.push('economy', 'economy');
      r.buffs.push({ id:'hymn', name:'Battle Hymn', allySpeed:1.35, until: now() + 1e12 });
      recalcRun();
      // scaled regen, no foe: 7 x 4.725 over 2 s
      r.allies.archer.mana = 0;
      for (let i = 0; i < 40; i++) updateRun(dt);
      const scaledRegen = r.allies.archer.mana / 2;
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      for (const k of ['king','archer','mage','engineer','cleric','necro']) r.allies[k].mana = r.allies[k].manaMax;
      const U = ['king','archer','mage','engineer','cleric','necro'];
      const COST = { king:14, archer:8, mage:14, engineer:22, cleric:24, necro: petDef().mana };
      const CD = { king:2.6, archer:1.4, mage:2.2, engineer:3.5, cleric:5, necro: petDef().atkCd };
      const un = {}; for (const k of U) un[k] = { att:0, starved:0, sum:0 };
      for (let i = 0; i < pumps; i++) {
        const pre = {}; for (const k of U) pre[k] = { cd: r.allies[k].cd, mana: r.allies[k].mana };
        updateRun(dt);
        for (const k of U) {
          const m = r.allies[k], u = un[k], p = pre[k];
          const spd = (k === 'cleric') ? 1 : r.calc.allySpeed;
          if (m.cd > p.cd + 1e-9) u.att++;
          else if (p.cd <= 0 && m.mana < COST[k]) u.starved++;
          u.sum += m.mana;
          u.promised = (u.promised || 0) + (dt * spd / CD[k]);
        }
        r.allies.king.hp = Math.min(r.allies.king.max - 30, r.allies.king.hp);
      }
      const out = { allySpeed: r.calc.allySpeed, scaledRegen, units: {} };
      for (const k of U) out.units[k] = {
        pct: +(100 * un[k].att / Math.max(1, un[k].promised)).toFixed(1),
        starved: un[k].starved, avgPct: +(100 * un[k].sum / pumps / r.allies[k].manaMax).toFixed(1) };
      return out;
    })()""")
    e2_ok = (abs(e2['allySpeed'] - 4.725) < 1e-6
             and 32.5 < e2['scaledRegen'] < 33.5   # 7 x 4.725 = 33.075/s (the measured rate)
             and all(u['starved'] == 0 and u['pct'] >= 80 and u['avgPct'] >= 50
                     for u in e2['units'].values())
             and not errsE2)
    record('E2 haste delivers in full: at the max attack-speed stack (4.725x) the ally regen scales with it (33.07/s measured), and every unit sustains its promised cadence with zero starved frames — was 21-41% delivered / 53-75% starved before the fix',
           e2_ok, f"speed={e2['allySpeed']} scaledRegen={e2['scaledRegen']:.2f} units={json.dumps(e2['units'])} errors={errsE2[:3]}")
    pageE2.close()

    # ── E3 no infinite mana: burst costs still bite ────────────────────
    pageE3, errsE3 = fresh_page(ctx)
    e3 = _mana_cell(pageE3, """(() => {
      const dt = 0.05;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      const L = 20;
      for (const k of ['king','archer','mage','engineer','cleric']) {
        r.allies[k].lvl = L; initAllyCombat(k, L); assignSlot(k);
      }
      Meta.perks.quickdraw = 3;
      r.augments.push('economy', 'economy');
      r.buffs.push({ id:'hymn', name:'Battle Hymn', allySpeed:1.35, until: now() + 1e12 });
      recalcRun();
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      // (a) the special still costs its chunk and does not instantly refill
      r.allies.archer.mana = r.allies.archer.manaMax;
      const before = r.allies.archer.mana;
      triggerSpecial('archer');
      const afterCast = r.allies.archer.mana;
      updateRun(dt);
      const afterTick = r.allies.archer.mana;
      // (b) the Cleric's resurrection debt still gates her heals under haste
      r.allies.cleric.mana = 10; r.allies.cleric.resLock = true; r.allies.cleric.cd = 0;
      r.allies.king.hp = r.allies.king.max - 30;
      let heals = 0;
      for (let i = 0; i < 40; i++) {
        const preCd = r.allies.cleric.cd;
        updateRun(dt);
        if (r.allies.cleric.cd > preCd + 1e-9) heals++;
        r.allies.king.hp = Math.min(r.allies.king.max - 30, r.allies.king.hp);
      }
      const clericMana2s = r.allies.cleric.mana;   // ~10 + 33.075x2 (scaled regen, still locked)
      r.allies.cleric.resLock = false;
      // (c) the hero's all-crit window still drains (no infinite proc machine)
      r.stats.DEX = 20;   // the run's live scores (statMod reads r.stats, not Meta)
      r.augments.push('fireball', 'vamp'); recalcRun();
      r.hero.mana = r.hero.manaMax;
      const rolls = []; for (let i = 0; i < 4000; i++) rolls.push(15);
      RT.dice.queue(...rolls);
      let crits = 0, manaSum = 0, clicks = 0;
      for (let i = 0; i < 1200; i++) {   // 60 s
        const pc = r.crits;
        updateRun(dt);
        if (r.clickThrottle <= 0 && !r.hero.dead) { heroAttack(f); clicks++; }
        if (r.crits > pc) crits++;
        manaSum += r.hero.mana; f.hp = 1e12;
      }
      return { before, afterCast, afterTick, specialCost: before - afterCast,
               healsWhileLocked: heals, clericMana2s, heroManaMax: r.hero.manaMax,
               heroManaAvg: +(manaSum / 1200).toFixed(1), crits, clicks };
    })()""")
    e3_ok = (e3['specialCost'] == 30 and e3['afterTick'] < e3['before']
             and e3['healsWhileLocked'] == 0 and e3['clericMana2s'] > 10
             and e3['heroManaAvg'] < 0.5 * e3['heroManaMax']
             and e3['crits'] > 100 and not errsE3)
    record('E3 no infinite mana: Arrow Rain still costs exactly 30 and refills only at the regen pace, the Cleric\'s resurrection debt still suppresses her heals under max haste (her recovery quickens, the gate holds), and a 100%-crit fireball window still drains the hero\'s bar',
           e3_ok, f"cost={e3['specialCost']} tickRefill={e3['afterTick']:.1f}<{e3['before']} healsLocked={e3['healsWhileLocked']} clericMana2s={e3['clericMana2s']:.1f} heroAvg={e3['heroManaAvg']}/{e3['heroManaMax']} crits={e3['crits']} errors={errsE3[:3]}")
    pageE3.close()

    # ── E4 the settings drive the combat costs ─────────────────────────
    pageE4, errsE4 = fresh_page(ctx)
    e4 = _mana_cell(pageE4, """(() => {
      const dt = 0.05, L = 5;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      for (const k of ['king','archer','mage','engineer','cleric']) {
        r.allies[k].lvl = L; initAllyCombat(k, L); assignSlot(k);
      }
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      // one Seraph bolt: the mana delta IS the characters.yaml value
      r.allies.mage.mana = 20; r.allies.mage.cd = 0;
      updateRun(dt);
      const mageDelta = 20 - r.allies.mage.mana, mageCd = r.allies.mage.cd;
      // one Sentinel shard
      r.allies.archer.mana = 20; r.allies.archer.cd = 0;
      updateRun(dt);
      const archerDelta = 20 - r.allies.archer.mana;
      return { consts: ALLY_MANA_COST, specials: { archer: SPECIALS.archer.mana, mage: SPECIALS.mage.mana },
               mageDelta, mageCd, archerDelta };
    })()""")
    e4_ok = (e4['consts']['mage'] == 14 and abs(e4['mageDelta'] + 7 * 0.05 - 14) < 0.1 and abs(e4['mageCd'] - 2.2) < 1e-9
             and e4['consts']['archer'] == 8 and abs(e4['archerDelta'] + 7 * 0.05 - 8) < 0.1
             and e4['consts']['king'] == 14 and e4['consts']['engineer'] == 22
             and e4['consts']['cleric'] == 24
             and e4['specials']['archer'] == 30 and e4['specials']['mage'] == 30
             and not errsE4)
    record('E4 the settings drive combat: ALLY_MANA_COST (fed by characters.yaml attack_mana) is what the attack loops actually spend — the Seraph bolt costs 14, the Sentinel shard 8 — and the class specials still cost 30',
           e4_ok, f"consts={e4['consts']} specials={e4['specials']} mageDelta={e4['mageDelta']} cd={e4['mageCd']} archerDelta={e4['archerDelta']} errors={errsE4[:3]}")
    pageE4.close()

    # ── E5 the long-run window (900 s at the max stack, level 50) ──────
    pageE5, errsE5 = fresh_page(ctx)
    e5 = _mana_cell(pageE5, """(() => {
      const dt = 0.05, T = 900, pumps = T / dt, L = 50;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      for (const k of ['king','archer','mage','engineer','cleric']) {
        r.allies[k].lvl = L; initAllyCombat(k, L); assignSlot(k);
      }
      r.raid.petsUnlocked = { wolf: true }; summonPet('wolf', true);
      r.allies.necro.lvl = L; initAllyCombat('necro', L);
      Meta.perks.quickdraw = 3;
      r.augments.push('economy', 'economy');
      r.buffs.push({ id:'hymn', name:'Battle Hymn', allySpeed:1.35, until: now() + 1e12 });
      recalcRun();
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      for (const k of ['king','archer','mage','engineer','cleric','necro']) r.allies[k].mana = r.allies[k].manaMax;
      const U = ['king','archer','mage','engineer','cleric','necro'];
      const COST = { king:14, archer:8, mage:14, engineer:22, cleric:24, necro: petDef().mana };
      const un = {}; for (const k of U) un[k] = { starved:0, sum:0, min:Infinity };
      for (let i = 0; i < pumps; i++) {
        updateRun(dt);
        for (const k of U) {
          const m = r.allies[k], u = un[k];
          if (m.cd <= 0 && m.mana < COST[k]) u.starved++;
          u.sum += m.mana; u.min = Math.min(u.min, m.mana);
        }
        r.allies.king.hp = Math.min(r.allies.king.max - 30, r.allies.king.hp);
      }
      const out = {}; for (const k of U) out[k] = { starved: un[k].starved, avgPct: +(100 * un[k].sum / pumps / r.allies[k].manaMax).toFixed(1) };
      return out;
    })()""")
    e5_ok = (all(u['starved'] == 0 and u['avgPct'] >= 40 for u in e5.values()) and not errsE5)
    record('E5 long-run gameplay: a 900-second window at the max attack-speed stack (level-50 raid) stays mana-healthy — zero starved frames for every unit, bars never collapse',
           e5_ok, f"units={json.dumps(e5)} errors={errsE5[:3]}")
    pageE5.close()

    # ── E6 the hero's crit-proc economy ────────────────────────────────
    pageE6, errsE6 = fresh_page(ctx)
    e6 = _mana_cell(pageE6, """(() => {
      const dt = 0.05, T = 120, pumps = T / dt;
      RT.time.freeze(); Meta.settings.tutorial = false;
      startRun();
      const r = Run;
      r.queue.length = 0; r.enemies.length = 0; r.chest = null;
      r.augments.push('fireball', 'vamp');
      recalcRun();
      spawnEnemy('skeleton');
      const f = r.enemies[r.enemies.length - 1];
      f.hp = f.max = 1e12; f.dmg = 0; f.spd = 0.0001; f.x = 300; f.state = 'fight';
      r.hero.mana = r.hero.manaMax;
      // DEX 10: only natural 20s crit. Queue 20% crits, never fumbles.
      const rolls = []; for (let i = 0; i < 20000; i++) rolls.push(i % 5 === 0 ? 20 : 15);
      RT.dice.queue(...rolls);
      let crits = 0, fb = 0, vamp = 0, manaSum = 0;
      for (let i = 0; i < pumps; i++) {
        const pc = r.crits, pm = r.hero.mana;
        updateRun(dt);
        if (r.clickThrottle <= 0 && !r.hero.dead) heroAttack(f);
        if (r.crits > pc) {
          crits++;
          const spent = pm - r.hero.mana;
          if (spent >= 15) { fb++; if (spent >= 27) vamp++; }
          else if (spent >= 12) vamp++;
        }
        manaSum += r.hero.mana; f.hp = 1e12;
      }
      return { crits, fb, vamp, delivered: +((fb + vamp) / Math.max(1, crits)).toFixed(3),
               manaAvg: +(manaSum / pumps).toFixed(1), manaMax: r.hero.manaMax, regen: 12 };
    })()""")
    e6_ok = (e6['crits'] >= 70 and e6['delivered'] >= 0.9 and e6['manaAvg'] > 0 and not errsE6)
    record('E6 the hero\'s crit-proc economy: at a realistic 20% crit rate with both crit boons drafted, ~all crits proc (fireball splash or vampiric heal) over a 120-second window — was ~37% delivered at 6/s regen',
           e6_ok, f"crits={e6['crits']} fb={e6['fb']} vamp={e6['vamp']} delivered={e6['delivered']} manaAvg={e6['manaAvg']}/{e6['manaMax']} errors={errsE6[:3]}")
    pageE6.close()

    # ══ PT1.8 — the biome rosters, elites and dedicated bosses (V1-V6) ══
    # All through the real code paths: real spawnEnemy/beginPhase/spawnBoss,
    # the frozen clock, and the live sprite table. The chassis stats, pools
    # and floor gates are untouched — every check below proves the VISUAL
    # layer rides them without changing them.

    # ── V1 the per-biome standard-foe rosters ──────────────────────────
    pageV1, errsV1 = fresh_page(ctx)
    v1 = pageV1.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const floors = [5, 25, 45, 65, 85, 105];
        const out = [];
        for (const fl of floors) {
            Run.floor = fl; Bg.enter(fl, true); Run.phase = 3;
            const bi = Bg.biomeOf(fl);
            const bf = BIOME_FOES[bi];
            for (const t of Object.keys((bf && bf.sprites) || { skeleton: null, bat: null, orc: null, mushroom: null })) {
                Run.enemies = []; Run.queue = [];
                spawnEnemy(t);
                const e = Run.enemies[0];
                const want = (bf && bf.sprites && bf.sprites[t]) || t;
                out.push({ fl, bi, t, sprite: e.sprite, want, ok: e.sprite === want && e.type === t });
            }
        }
        // every PT1.8 sprite prefix resolves to a real loaded image
        const keys = ['myc','cadaver','sporebat','rimeye','frosts','icegolem','balor','cimp',
                      'felem','wskull','nwisp','dspawn','dbones','stroll','thound',
                      'vamp','shriek','cyclops','pyro','owatcher','ettin',
                      'bmaj1','bmaj2','bmaj3','bmaj4','bmaj5','bmaj6',
                      'bzone2','bzone3','bzone4','bzone5','bzone6'];
        const missing = keys.filter(k => !(SPR[k + '_idle_1'] && SPR[k + '_idle_1'].naturalWidth > 0));
        return { out, missing };
    })()""")
    v1_rows_ok = all(r['ok'] for r in v1['out'])
    v1_ok = v1_rows_ok and not v1['missing'] and not errsV1
    record('V1 the per-biome rosters: every biome dispatches its own foe models over the untouched chassis (floor 5 keeps the 3D bodies; 25/45/65/85/105 field myc/cadaver/sporebat, rimeye/frosts/icegolem, balor/cimp/felem, wskull/nwisp/dspawn, dbones/stroll/thound) and all 32 PT1.8 sprite sets load',
           v1_ok, f"rows={sum(1 for r in v1['out'] if r['ok'])}/{len(v1['out'])} missing={v1['missing']} errors={errsV1[:3]}")
    pageV1.close()

    # ── V2 the elite contract ──────────────────────────────────────────
    pageV2, errsV2 = fresh_page(ctx)
    v2 = pageV2.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        Run.floor = 25; Bg.enter(25, true); Run.phase = 3;
        // forced elite through the REAL spawnEnemy
        const goldBefore = Run.gold;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('bat', true);
        const e = Run.enemies[0];
        const wantHp = Math.round(FOES.orc.hp(25, 2) * 2.0);
        const stat = { type: e.type, sprite: e.sprite, elite: !!e.elite, fly: !!e.fly,
                       hp: e.hp, wantHp, atk: FOES.orc.atk };
        // the elite's strike: the passed damage IS round(orc dmg x 1.25) —
        // intercept damageMember at the call boundary (damageHero/ally defense
        // then applies on top, which is not this check's subject)
        let struckDmg = null;
        const origDM = damageMember;
        damageMember = function (m, d) { struckDmg = d; return origDM(m, d); };
        const m = raidFrontMember().m;
        Run.hero.hp = Run.hero.max = 99999;   // the strike must not end the run
        e.x = 200; e.state = 'attack'; e.tele = 999; e.targetM = m;
        updateRun(0.05);
        damageMember = origDM;
        const dmgTaken = struckDmg;
        const wantDmg = Math.max(1, Math.round(FOES.orc.dmg(25) * 1.25));
        // kill it -> the x4 bounty (coins fly to the hero on pumped updates;
        // phaseTarget pinned so the phase cannot advance and sweep them)
        e.dead = false; e.state = 'walk'; e.hp = 1;
        Run.phaseTarget = 99; Run.phaseTransition = false;
        dealDamage(e, 999, false, null);
        for (let i = 0; i < 90; i++) updateRun(0.05);
        const gain = Run.gold - goldBefore;
        const wantGold = Math.max(1, Math.round((FOES.orc.gold + 2 * 24) * Run.calc.goldMult * 4 + (Run.shop.bounty || 0) * FOES.orc.tier));
        const logTxt = document.getElementById('log-lines').textContent;
        return { stat, dmgTaken, wantDmg, gain, wantGold,
                 announced: logTxt.includes('elite prowls this wave') && logTxt.includes('Shrieker Matriarch') };
    })()""")
    v2s = v2['stat']
    v2_ok = (v2s['type'] == 'orc' and v2s['sprite'] == 'shriek' and v2s['elite'] and not v2s['fly']
             and v2s['hp'] == v2s['wantHp'] and v2['dmgTaken'] == v2['wantDmg']
             and v2['gain'] == v2['wantGold'] and v2['announced'] and not errsV2)
    record('V2 the elite contract: orc chassis x the declared multipliers (HP 2.0, dmg 1.25, gold 4.0 — all from balance.elites.*), the biome champion art + gold-trim bar, never flies, announces in the log, and pays exactly the multiplied bounty',
           v2_ok, f"stat={json.dumps(v2s)} dmg={v2['dmgTaken']}/{v2['wantDmg']} gold={v2['gain']}/{v2['wantGold']} announced={v2['announced']} errors={errsV2[:3]}")
    pageV2.close()

    # ── V3 the dedicated boss models ───────────────────────────────────
    pageV3, errsV3 = fresh_page(ctx)
    v3 = pageV3.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const slots = [ [9,'boss',1.0], [10,'bmaj1',1.35], [20,'boss',1.75],
                        [22,'bzone2',1.0], [30,'bmaj2',1.35], [40,'bzone2',1.75],
                        [50,'bmaj3',1.35], [60,'bzone3',1.75],
                        [70,'bmaj4',1.35], [80,'bzone4',1.75],
                        [90,'bmaj5',1.35], [100,'bzone5',1.75],
                        [110,'bmaj6',1.35], [120,'bzone6',1.75] ];
        const out = [];
        for (const [fl, want, wscale] of slots) {
            Run.floor = fl; Bg.enter(fl, true); Run.phase = 10;
            Run.enemies = []; Run.queue = [];
            spawnBoss();
            const e = Run.enemies[0];
            out.push({ fl, want, sprite: e.sprite, scale: e.scale, wscale,
                       zone: !!e.zone, major: !!e.major,
                       ok: e.sprite === want && Math.abs(e.scale - wscale) < 0.001
                           && e.zone === (fl % 20 === 0) && e.major === (fl % 20 === 10) });
        }
        return out;
    })()""")
    v3_ok = all(r['ok'] for r in v3) and not errsV3
    record('V3 the dedicated boss models: all six biomes x (everyday Tyrant = the zone model at 1.0, Major Boss = its own model at 1.35, Zone Boss at 1.75) — the Gate keeps the Minotaur Chieftain, the depths field Crimsoncrest/Alchemist/Parasitic, Golem/Runeguard, Wraith/Bloodforge, Necromancer/Guardian, Warbeast/Templar — and the zone/major flags still ride the milestones',
           v3_ok, f"slots={sum(1 for r in v3 if r['ok'])}/{len(v3)} bad={[r for r in v3 if not r['ok']][:3]} errors={errsV3[:3]}")
    pageV3.close()

    # ── V4 the identity tints are retired ──────────────────────────────
    with open(BUILD, encoding='utf-8') as fh:
        built_src = fh.read()
    v4_ok = ('hue-rotate(160deg)' not in built_src        # PT5 cold-iron Major tint
             and 'hue-rotate(-38deg)' not in built_src    # PT5 gold-crimson Zone tint
             and 'brightness(1.3)' in built_src           # the enrage flash stays
             and 'data-logtip' in built_src               # PT1.5's namespace untouched
             and "e.sprite || e.type" in built_src)       # the dispatch is live
    record('V4 the identity tints are retired: the built file carries no PT5 sepia/hue milestone recoloring (dedicated models replaced it), keeps the enrage flash, and drawEnemy dispatches on the per-biome sprite key',
           v4_ok, 'source-level checks on the exact release file')
    # (no browser needed — a deterministic source check)

    # ── V5 the elite roll gate ─────────────────────────────────────────
    pageV5, errsV5 = fresh_page(ctx)
    v5 = pageV5.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const out = {};
        // phase 1 never rolls an elite, even with rnd() forced low
        Run.floor = 25; Bg.enter(25, true); Run.phase = 1; Run.enemies = []; Run.queue = [];
        RT.rng.sequence([0.0]); beginPhase();
        out.phase1Clean = Run.queue.every(q => !q.elite);
        // the early floors are gated too — floor 4 stays clean even on a
        // forced low roll (the pools soften the early roster on purpose)
        Run.floor = 4; Bg.enter(4, true); Run.phase = 3; Run.enemies = []; Run.queue = [];
        RT.reset(); RT.rng.sequence([0.999, 0.5, 0.0]); beginPhase();
        out.floor4Clean = Run.queue.every(q => !q.elite);
        // phase 3 at floor 25: consumption order is RI(1,26) [chest roll] ->
        // pick(pool) -> the elite roll — 0.999 misses the chest, 0.5 picks,
        // 0.0 hits
        RT.reset(); RT.rng.sequence([0.999, 0.5, 0.0]);
        Run.floor = 25; Bg.enter(25, true);
        Run.phase = 3; Run.phaseTransition = false; Run.enemies = []; Run.queue = [];
        beginPhase();
        const first = Run.queue[0];
        out.forced = { elite: !!first.elite, type: first.type,
                       target: Run.phaseTarget, queueLen: Run.queue.length };
        out.countsTowardTarget = Run.phaseTarget >= 1 && !!first.elite;
        // phase 3 with rnd() forced high -> no elite anywhere in the wave
        RT.reset(); RT.rng.sequence([0.999, 0.999, 0.999]);
        Run.phase = 4; Run.phaseTransition = false; Run.enemies = []; Run.queue = [];
        beginPhase();
        out.noneWhenHigh = Run.queue.every(q => !q.elite);
        RT.reset();
        return out;
    })()""")
    v5_ok = (v5['phase1Clean'] and v5['floor4Clean'] and v5['forced']['elite']
             and v5['countsTowardTarget'] and v5['noneWhenHigh'] and not errsV5)
    record("V5 the elite roll gate: phase 1 never rolls a champion (a floor opens clean), the early floors are gated too (floor 4 stays clean — the pools soften the early roster on purpose), phase 3 at floor 25 with rnd() below balance.elites.spawn_chance fields the elite as the wave's first foe and counts it toward phaseTarget, and a high roll fields none — the settings drive the gate",
           v5_ok, f"v5={json.dumps(v5)[:400]} errors={errsV5[:3]}")
    pageV5.close()

    # ── V6 the new fields are transient — saves stay PT6-shaped ────────
    pageV6, errsV6 = fresh_page(ctx)
    v6 = pageV6.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        Run.floor = 25; Bg.enter(25, true); Run.phase = 3;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('mushroom'); spawnEnemy('bat', true);   // a biome foe + a live elite
        const snap = serializeRun();
        const persistedEnemyFields = Object.keys(snap).filter(k => /sprite|elite/i.test(k));
        // save -> wipe -> restore the exact save bytes -> load: the delve is
        // back, and a fresh wave re-derives its per-biome sprites from the floor
        saveGame();
        const saved = localStorage.getItem('critical_elements_rogue_v1');
        localStorage.clear();
        localStorage.setItem('critical_elements_rogue_v1', saved);
        loadGame();
        const metaOk = !!(Meta && Meta.attrs && Meta.attrs.STR !== undefined);
        startRun();
        Run.floor = 25; Bg.enter(25, true); Run.phase = 3;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('mushroom'); spawnEnemy('skeleton'); spawnEnemy('bat');
        const rederived = Run.enemies.map(e => e.sprite);
        return { persistedEnemyFields, metaOk, rederived,
                 roundTrip: !!exportSave(),
                 clean: persistedEnemyFields.length === 0 };
    })()""")
    v6_ok = (v6['clean'] and v6['roundTrip'] and v6['metaOk']
             and v6['rederived'] == ['myc', 'cadaver', 'sporebat'] and not errsV6)
    record('V6 the new fields are transient: serializeRun never persists sprite/elite (the save stays PT6-shaped), the save bytes reload clean, and a fresh floor-25 wave re-derives its biome sprites (myc/cadaver/sporebat) from the floor alone',
           v6_ok, f"persisted={v6['persistedEnemyFields']} rederived={v6['rederived']} errors={errsV6[:3]}")
    pageV6.close()

    # ══ PT1.9 — the lightweight inventory: potions & trophies (I1-I6) ══
    # All through the real code paths on the frozen clock: real spawnBoss +
    # dealDamage + killEnemy for the drops/awards, real usePotion + the real
    # dock button for the flasks, real saveGame/loadGame/importSave for the
    # persistence. The boss chassis, bounties and milestone flags are
    # untouched — every check proves the inventory layer rides them.

    def _kill_floor_boss(fl):
        """Shared JS: spawn the floor's boss through the real path and land
        TWO lethal hits (the second proves the dead-guard no-op)."""
        return f"""(() => {{
            Run.floor = {fl}; Bg.enter({fl}, true); Run.phase = 10;
            Run.enemies = []; Run.queue = [];
            spawnBoss();
            const b = Run.enemies[0];
            Run.phaseTarget = 99; Run.phaseTransition = false;
            const before = {{ hp: Run.inv.hp, mp: Run.inv.mp }};
            dealDamage(b, 1e12, false, null);
            dealDamage(b, 1e12, false, null);
            if (UI.modalOpen) UI.closeModal();
            return {{ before, after: {{ hp: Run.inv.hp, mp: Run.inv.mp }},
                      kind: b.zone ? 'zone' : (b.major ? 'major' : 'tyrant') }};
        }})()"""

    # ── I1 drops awarded exactly once, per boss class ──────────────────
    pageI1, errsI1 = fresh_page(ctx)
    i1 = pageI1.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        window.__log = () => document.getElementById('log-lines').textContent;
        return true;
    })()""")
    t9 = pageI1.evaluate("RT.rng.sequence([0.01, 0.01]);" + _kill_floor_boss(9))
    pageI1.evaluate("RT.rng.restore();")
    # PT1.10 re-scope: the achievement lines double the log traffic, so the
    # tray's 12-line cap can evict the earliest pickup line before an
    # end-of-sequence count — each kill's pickup line is now counted at its
    # own moment (the same assertion, eviction-proof).
    c9 = pageI1.evaluate("(window.__log().match(/clinks into the satchel/g) || []).length")
    t10 = pageI1.evaluate("RT.rng.sequence([0.9, 0.9]);" + _kill_floor_boss(10))
    pageI1.evaluate("RT.rng.restore();")
    c10 = pageI1.evaluate("(window.__log().match(/clinks into the satchel/g) || []).length")
    t20 = pageI1.evaluate(_kill_floor_boss(20))
    i1b = pageI1.evaluate("""(() => {
        const logTxt = window.__log();
        const lines = [...document.querySelectorAll('#log-lines .log-line')].map(l => l.textContent);
        return { pickLines: (logTxt.match(/clinks into the satchel/g) || []).length,
                 lastTwoPicks: lines.slice(-2).every(l => l.includes('clinks into the satchel')),
                 drinkLines: (logTxt.match(/the raid drinks deep/g) || []).length };
    })()""")
    i1_ok = (t9['kind'] == 'tyrant' and t9['after']['hp'] - t9['before']['hp'] == 1 and t9['after']['mp'] == t9['before']['mp']
             and t10['kind'] == 'major' and t10['after']['mp'] - t10['before']['mp'] == 1 and t10['after']['hp'] == t10['before']['hp']
             and t20['kind'] == 'zone' and t20['after']['hp'] - t20['before']['hp'] == 1 and t20['after']['mp'] - t20['before']['mp'] == 1
             and c9 == 1 and c10 == 2 and i1b['lastTwoPicks']
             and i1b['drinkLines'] == 0 and not errsI1)
    record('I1 (PT1.9) boss drops award exactly once: the floor-9 Tyrant\'s forced roll pays 1 health flask, the floor-10 Major\'s guaranteed drop pays 1 mana flask, the floor-20 Zone Boss pays both — a second lethal hit on each corpse is a no-op (dealDamage\'s dead-guard), and every pickup has its own log line (counted at its own moment — the PT1.10 achievement lines would otherwise age the earliest line out of the 12-line tray)',
           i1_ok, f"t9={t9} t10={t10} t20={t20} c9={c9} c10={c10} lastTwoPicks={i1b['lastTwoPicks']} pickLines={i1b['pickLines']} errors={errsI1[:3]}")
    pageI1.close()

    # ── I2 the stack cap is enforced ───────────────────────────────────
    pageI2, errsI2 = fresh_page(ctx)
    i2 = pageI2.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const out = [];
        const kill = (fl) => {
            Run.floor = fl; Bg.enter(fl, true); Run.phase = 10;
            Run.enemies = []; Run.queue = [];
            spawnBoss();
            const b = Run.enemies[0];
            Run.phaseTarget = 99; Run.phaseTransition = false;
            dealDamage(b, 1e12, false, null);
            if (UI.modalOpen) UI.closeModal();
        };
        // park the satchel at the cap, then let every class of boss try to pay in
        Run.inv = { hp: 3, mp: 3 };
        RT.rng.sequence([0.01, 0.01]);
        kill(9); RT.rng.restore();
        const afterTyrant = { ...Run.inv };
        kill(20);   // the zone pair — both declined
        const afterZone = { ...Run.inv };
        // a second givePotion direct call at cap also declines
        givePotion('hp', 2);
        const afterDirect = { ...Run.inv };
        const logTxt = document.getElementById('log-lines').textContent;
        return { afterTyrant, afterZone, afterDirect,
                 shatters: (logTxt.match(/shatters on the stones/g) || []).length,
                 capHeld: afterDirect.hp === 3 && afterDirect.mp === 3 };
    })()""")
    i2_ok = (i2['afterTyrant'] == {'hp': 3, 'mp': 3} and i2['afterZone'] == {'hp': 3, 'mp': 3}
             and i2['afterDirect'] == {'hp': 3, 'mp': 3} and i2['shatters'] >= 3 and i2['capHeld'] and not errsI2)
    record('I2 (PT1.9) inventory limits are enforced: with the satchel at the 3-flask cap the Tyrant roll, the Zone pair and a direct givePotion are ALL declined aloud (the shatter line), and neither count ever exceeds the cap',
           i2_ok, f"tyrant={i2['afterTyrant']} zone={i2['afterZone']} direct={i2['afterDirect']} shatters={i2['shatters']} errors={errsI2[:3]}")
    pageI2.close()

    # ── I3 the flasks function — exact math, dead stay dead, refusal ───
    pageI3, errsI3 = fresh_page(ctx)
    i3 = pageI3.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        // field a wounded Knight next to the wounded Hero
        Run.allies.king.lvl = 3; initAllyCombat('king', 3); assignSlot('king');
        const ally = Run.allies.king;
        ally.hp = 1; ally.dead = false; ally.mana = 0;
        Run.hero.hp = Math.round(Run.hero.max * 0.2);
        Run.hero.mana = 0;
        Run.inv = { hp: 3, mp: 3 };
        // health flask: every living member exactly +50% max HP
        const wantHero = Math.min(Run.hero.max, Run.hero.hp + Math.round(Run.hero.max * 0.5));
        const wantAlly = Math.min(ally.max, ally.hp + Math.round(ally.max * 0.5));
        usePotion('hp');
        const hpUse = { hero: Run.hero.hp, wantHero, ally: ally.hp, wantAlly, inv: Run.inv.hp,
                        line: document.getElementById('log-lines').textContent.includes('the raid drinks deep') };
        // the fallen stay fallen — a flask is not a resurrection
        ally.hp = 0; ally.dead = true;
        Run.hero.hp = Math.round(Run.hero.max * 0.3);
        const heroBefore = Run.hero.hp;
        usePotion('hp');
        const deadStay = { allyDead: ally.dead, allyHp: ally.hp, heroHealed: Run.hero.hp > heroBefore };
        // zero-benefit use is refused unconsumed
        Run.hero.hp = Run.hero.max; ally.dead = false; ally.hp = ally.max;
        const beforeFull = Run.inv.hp;
        usePotion('hp');
        const refused = Run.inv.hp === beforeFull;
        // mana flask: every living member exactly +50% max mana
        Run.hero.mana = 0; ally.mana = 0;
        const wantHeroM = Math.min(Run.hero.manaMax, Math.round(Run.hero.manaMax * 0.5));
        const wantAllyM = Math.round(ally.manaMax * 0.5);
        usePotion('mp');
        const mpUse = { hero: Run.hero.mana, wantHeroM, ally: ally.mana, wantAllyM, inv: Run.inv.mp };
        // the dock button state for the real-click pass below
        Run.inv.mp = 1; UI.syncPotionDock();
        return { hpUse, deadStay, refused, mpUse,
                 btnOff: document.querySelector('#potion-dock [data-pt=mp]').classList.contains('off') };
    })()""")
    # the real dock button drives usePotion (a genuine click, like a player)
    pageI3.click('#potion-dock [data-pt="mp"]')
    i3b = pageI3.evaluate("({ invMp: Run.inv.mp, offNow: document.querySelector('#potion-dock [data-pt=mp]').classList.contains('off') })")
    i3a = i3['hpUse']; i3d = i3['deadStay']; i3m = i3['mpUse']
    i3_ok = (i3a['hero'] == i3a['wantHero'] and i3a['ally'] == i3a['wantAlly'] and i3a['inv'] == 2 and i3a['line']
             and i3d['allyDead'] and i3d['allyHp'] == 0 and i3d['heroHealed']
             and i3['refused']
             and i3m['hero'] == i3m['wantHeroM'] and i3m['ally'] == i3m['wantAllyM'] and i3m['inv'] == 2
             and not i3['btnOff'] and i3b['invMp'] == 0 and i3b['offNow'] and not errsI3)
    record('I3 (PT1.9) potions function: a health flask heals every living member exactly +50% max HP (Hero 20%->70%, the 1-hp Knight +half his bar), the fallen stay fallen, a zero-benefit use is refused unconsumed, a mana flask restores exactly +50% max mana to both, and the dock\'s real button drives usePotion with a gray-out at zero',
           i3_ok, f"hp={i3a} dead={i3d} refused={i3['refused']} mp={i3m} click={i3b} errors={errsI3[:3]}")
    pageI3.close()

    # ── I4 trophies award exactly once, across runs + the shelf ────────
    pageI4, errsI4 = fresh_page(ctx)
    i4 = pageI4.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false;
        /* own state: the browser context shares localStorage across pages, and
           the I1 page already claimed major_0/zone_0 through real kills — this
           check must start from an EMPTY shelf to prove the first-claim flow */
        Meta.trophies = {};
        startRun();
        const out = { claims: [] };
        const kill = (fl) => {
            Run.floor = fl; Bg.enter(fl, true); Run.phase = 10;
            Run.enemies = []; Run.queue = [];
            spawnBoss();
            const b = Run.enemies[0];
            Run.phaseTarget = 99; Run.phaseTransition = false;
            dealDamage(b, 1e12, false, null);
            if (UI.modalOpen) UI.closeModal();
        };
        kill(10);   // the Gate's Major — first claim
        /* read the log IMMEDIATELY: the 12-line tray cap retires early lines
           once the later kills pile on, and this assertion is about the
           announcement itself, not the tray's memory */
        out.firstClaim = { ts: Meta.trophies['major_0'], line: document.getElementById('log-lines').textContent.includes('Trophy claimed: The Gate Warden') };
        // a SECOND delve, the same boss — no re-award
        runEnd('retreat');
        startRun();
        kill(10);
        out.rekillTs = Meta.trophies['major_0'];
        kill(20);   // the Gate's Zone Boss
        kill(30);   // the Fungal Hollows' Major
        out.keys = Object.keys(Meta.trophies).sort();
        // the shelf — scoped to the TROPHY grid: PT1.10 gave Records a second
        // grid (the eight achievement slots ride the same .tr-slot chassis),
        // so the old global selector would count both shelves
        Run = null; UI.modalOpen = false; UI.town(); UI.renderTab('records');
        const tGrid = [...document.querySelectorAll('.trophy-grid')]
            .find(g => g.previousElementSibling && g.previousElementSibling.textContent.includes('TROPHY SHELF'));
        out.shelf = { slots: tGrid.querySelectorAll('.tr-slot').length,
                      owned: tGrid.querySelectorAll('.tr-slot.owned').length,
                      titled: document.getElementById('town').textContent.includes('TROPHY SHELF') };
        // the profile save carries the shelf
        const saved = JSON.parse(localStorage.getItem(GAME.saveKey));
        out.savedTrophies = Object.keys((saved.meta || {}).trophies || {}).sort();
        return out;
    })()""")
    i4_ok = (i4['firstClaim']['ts'] and i4['firstClaim']['line']
             and i4['rekillTs'] == i4['firstClaim']['ts']
             and i4['keys'] == ['major_0', 'major_1', 'zone_0']
             and i4['shelf']['slots'] == 12 and i4['shelf']['owned'] == 3 and i4['shelf']['titled']
             and i4['savedTrophies'] == i4['keys'] and not errsI4)
    record('I4 (PT1.9) trophies award exactly once: the Gate Warden\'s first kill claims major_0 (timestamped, logged, saved), a second delve against the same boss never re-awards (same timestamp), the Gate Zone Boss and the Fungal Major claim their own keys, and the Records shelf renders 12 slots with 3 owned',
           i4_ok, f"claim={i4['firstClaim']} rekillSame={i4['rekillTs'] == i4['firstClaim']['ts']} keys={i4['keys']} shelf={i4['shelf']} saved={i4['savedTrophies']} errors={errsI4[:3]}")
    pageI4.close()

    # ── I5 save compatibility: old formats, round-trips, clamps ───────
    pageI5, errsI5 = fresh_page(ctx)
    i5 = pageI5.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        const out = {};
        // an old-format save (pre-PT1.9: no trophies, no snapshot inv) boots clean
        const old = { v: 1, savedAt: now(), meta: { renown: 5 }, run: { floor: 2, gold: 10, hp: 30 } };
        localStorage.setItem(GAME.saveKey, JSON.stringify(old));
        UI._snapshot = loadGame();
        out.oldFormat = { trophies: JSON.stringify(Meta.trophies) };
        startRun(UI._snapshot);
        out.oldFormat.inv = JSON.stringify(Run.inv);
        // the boundary snapshot round-trips the flask counts
        Run.inv = { hp: 2, mp: 1 };
        Run.snapshotOk = true; saveGame(true);
        UI._snapshot = loadGame();
        Run = null; startRun(UI._snapshot);
        out.roundTrip = JSON.stringify(Run.inv);
        // a tampered snapshot clamps on resume; foreign trophy keys never load
        const raw = JSON.parse(localStorage.getItem(GAME.saveKey));
        raw.run.inv = { hp: 99, mp: -5 };
        raw.meta.trophies = { major_0: 123, fake_x: 9, major_99: 5, zone_5: 0 };
        localStorage.setItem(GAME.saveKey, JSON.stringify(raw));
        UI._snapshot = loadGame();
        out.tampered = { trophies: JSON.stringify(Meta.trophies) };
        Run = null; startRun(UI._snapshot);
        out.tampered.inv = JSON.stringify(Run.inv);
        return out;
    })()""")
    i5_ok = (i5['oldFormat'] == {'trophies': '{}', 'inv': '{"hp":0,"mp":0}'}
             and i5['roundTrip'] == '{"hp":2,"mp":1}'
             and i5['tampered'] == {'trophies': '{"major_0":123}', 'inv': '{"hp":3,"mp":0}'}
             and not errsI5)
    record('I5 (PT1.9) saves stay compatible: a pre-PT1.9 save boots with the empty satchel and shelf, the floor-boundary snapshot round-trips the flask counts exactly, and tampered state clamps on load (counts 99/-5 -> 3/0; foreign trophy keys fake_x/major_99/zone_5 dropped, only the real major_0 survives)',
           i5_ok, f"old={i5['oldFormat']} roundTrip={i5['roundTrip']} tampered={i5['tampered']} errors={errsI5[:3]}")
    pageI5.close()

    # ── I6 no duplicate-item exploits ──────────────────────────────────
    pageI6, errsI6 = fresh_page(ctx)
    i6 = pageI6.evaluate("""(() => {
        RT.time.freeze(); RT.reset();
        const out = {};
        // a) drink at a floor boundary, save, reload, resume: the flask stays drunk
        Meta.settings.tutorial = false; startRun();
        Run.inv = { hp: 2, mp: 2 };
        Run.allies.king.lvl = 3; initAllyCombat('king', 3); assignSlot('king');
        Run.hero.hp = Math.round(Run.hero.max * 0.2);
        usePotion('hp');
        Run.snapshotOk = true; saveGame(true);
        UI._snapshot = loadGame();
        Run = null; startRun(UI._snapshot);
        out.afterReload = JSON.stringify(Run.inv);
        UI._snapshot = loadGame();
        Run = null; startRun(UI._snapshot);
        out.afterSecondReload = JSON.stringify(Run.inv);
        // b) the satchel resets on a new delve (run-scoped — nothing carries)
        runEnd('retreat');
        startRun();
        out.freshDelve = JSON.stringify(Run.inv);
        // c) an import replaces the shelf with the imported claims, clamped
        Meta.trophies = { major_0: 111, major_1: 222 };
        const str = exportSave();
        Meta.trophies = { zone_0: 999 };
        importSave(str);
        out.afterImport = JSON.stringify(Meta.trophies);
        // d) two uses are two uses — each click moves the count exactly once
        startRun();
        Run.inv = { hp: 3, mp: 3 };
        Run.hero.hp = Math.round(Run.hero.max * 0.2);
        usePotion('hp'); usePotion('hp');
        out.doubleUse = { inv: Run.inv.hp, heroHp: Run.hero.hp };
        return out;
    })()""")
    i6_ok = (i6['afterReload'] == '{"hp":1,"mp":2}' and i6['afterSecondReload'] == '{"hp":1,"mp":2}'
             and i6['freshDelve'] == '{"hp":0,"mp":0}'
             and i6['afterImport'] == '{"major_0":111,"major_1":222}'
             and i6['doubleUse']['inv'] == 1 and not errsI6)
    record('I6 (PT1.9) no duplicate-item exploits: a drunk flask stays drunk across a boundary save + reload + resume (twice), a fresh delve starts with an empty satchel (run-scoped — nothing carries), an import replaces the shelf with the imported claims, and two uses always move the count exactly twice (never double-effect)',
           i6_ok, f"reload={i6['afterReload']}/{i6['afterSecondReload']} fresh={i6['freshDelve']} import={i6['afterImport']} doubleUse={i6['doubleUse']} errors={errsI6[:3]}")
    pageI6.close()

    # ══ PT1.10 — the achievement system (A1-A6) ════════════════════════
    # All through the real code paths on the frozen clock: real spawnBoss +
    # dealDamage + killEnemy for the boss deeds, the real summonPet and
    # reviveParty for the company and the raise, the merchant's REAL Descend
    # button for Floor 50, and the REAL boot path (own context, injected
    # pre-PT1.10 save) for the retroactive scan. The combat chassis, trophies
    # and potions are untouched — every check proves the achievement layer
    # rides them, exactly once, forever.

    # ── A1 boss achievements unlock exactly once, per deed ─────────────
    pageA1, errsA1 = fresh_page(ctx)
    a1 = pageA1.evaluate("""(() => {
        /* own state (the I4 rule): the context shares localStorage across
           pages and earlier pages banked trophies/achievements — hardReset
           gives this check a pristine profile to prove the first-unlock flow */
        hardReset();
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const log = () => document.getElementById('log-lines').innerText;
        const out = {};
        out.firstKill = (() => { _kb(2); return Object.keys(Meta.achievements); })();
        out.firstLine = log().includes('Achievement unlocked: The First Tyrant Falls');
        out.secondKill = (() => { _kb(3); return Object.keys(Meta.achievements).length; })();
        out.major = (() => { _kb(10); return Object.keys(Meta.achievements).sort(); })();
        out.majorLine = log().includes('Achievement unlocked: Major Boss Felled')
                      && log().includes('Achievement unlocked: Trophy Hunter');
        out.zone = (() => { _kb(20); return Object.keys(Meta.achievements).sort(); })();
        out.zoneLines = log().includes('Achievement unlocked: Zone Boss Felled')
                      && log().includes('Achievement unlocked: The Sunless Gate Cleared');
        out.rekill = (() => { const ts = JSON.stringify(Meta.achievements);
            _kb(20); return JSON.stringify(Meta.achievements) === ts; })();   // a re-victory of the same boss
        return out;
        function _kb(fl) {
            Run.floor = fl; Bg.enter(fl, true); Run.phase = 10;
            Run.enemies = []; Run.queue = [];
            spawnBoss();
            Run.phaseTarget = 99; Run.phaseTransition = false;
            const b = Run.enemies[0];
            dealDamage(b, 1e12, false, null);
            dealDamage(b, 1e12, false, null);   // second lethal hit: dead-guard no-op
            if (UI.modalOpen) UI.closeModal();
        }
    })()""")
    a1_ok = (a1['firstKill'] == ['first_tyrant'] and a1['firstLine']
             and a1['secondKill'] == 1
             and a1['major'] == ['first_trophy', 'first_tyrant', 'major_slayer'] and a1['majorLine']
             and a1['zone'] == ['first_biome', 'first_trophy', 'first_tyrant', 'major_slayer', 'zone_slayer']
             and a1['zoneLines'] and a1['rekill'] and not errsA1)
    record('A1 (PT1.10) boss achievements unlock exactly once: the first boss kill pays The First Tyrant Falls (with its log line), a second Tyrant never re-awards, the floor-10 Major pays Major Boss Felled and (with its trophy claim) Trophy Hunter, the floor-20 Zone Boss of the first biome pays Zone Boss Felled and The Sunless Gate Cleared — and a re-victory of the same boss leaves every timestamp untouched (the second lethal hit is the dead-guard no-op it always was)',
           a1_ok, f"a1={json.dumps(a1)[:400]} errors={errsA1[:3]}")
    pageA1.close()

    # ── A2 A Full Company — the real summon path completes the raid ────
    pageA2, errsA2 = fresh_page(ctx)
    a2 = pageA2.evaluate("""(() => {
        hardReset();   /* own state — a pristine profile (the I4 rule) */
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const out = {};
        // five classes hired, no companion: never unlocks
        for (const k of ['king', 'archer', 'mage', 'engineer', 'cleric']) {
            Run.allies[k].lvl = 1; initAllyCombat(k, 1); assignSlot(k);
        }
        out.fiveNoPet = Object.keys(Meta.achievements).length;
        // the real summon path: the companion completes the company
        Run.raid.petsUnlocked.wolf = true;
        summonPet('wolf', true);
        out.afterSummon = Object.keys(Meta.achievements);
        out.summonLine = document.getElementById('log-lines').innerText.includes('Achievement unlocked: A Full Company');
        // a snapshot resume of the full company never re-awards
        const ts = Meta.achievements.full_party;
        Run.phase = 1; Run.snapshotOk = true; saveGame(true);
        const snap = UI._snapshot = loadGame();
        Run = null; startRun(snap);
        out.resumeSame = Meta.achievements.full_party === ts
                      && Object.keys(Meta.achievements).length === 1;
        // a raid missing one hire never unlocks (fresh delve, four hires + pet)
        runEnd('retreat'); startRun();
        for (const k of ['king', 'archer', 'mage', 'engineer']) {
            Run.allies[k].lvl = 1; initAllyCombat(k, 1); assignSlot(k);
        }
        Run.raid.petsUnlocked.wolf = true; summonPet('wolf', true);
        out.fourHiresNoUnlock = Object.keys(Meta.achievements).length === 1;
        return out;
    })()""")
    a2_ok = (a2['fiveNoPet'] == 0 and a2['afterSummon'] == ['full_party'] and a2['summonLine']
             and a2['resumeSame'] and a2['fourHiresNoUnlock'] and not errsA2)
    record('A2 (PT1.10) A Full Company needs the COMPLETE raid: five hired classes without a companion never unlock, the real summonPet (the necro slot answering) completes the company and unlocks with its log line, a floor-boundary snapshot save + reload + resume of the full company never re-awards (exactly once, ever), and a raid missing even one hire stays locked',
           a2_ok, f"a2={json.dumps(a2)[:400]} errors={errsA2[:3]}")
    pageA2.close()

    # ── A3 Death Denied — the real reviveParty raises the Hero ─────────
    pageA3, errsA3 = fresh_page(ctx)
    a3 = pageA3.evaluate("""(() => {
        hardReset();   /* own state — a pristine profile (the I4 rule) */
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const out = {};
        // an ally-only raise never unlocks it (the Hero must be the fallen one)
        Run.allies.cleric.lvl = 1; initAllyCombat('cleric', 1);
        Run.allies.king.lvl = 1; initAllyCombat('king', 1);
        Run.allies.king.dead = true;
        reviveParty();
        out.allyRaiseOnly = Object.keys(Meta.achievements).length;
        // the Hero falls; a living Cleric raises him at the floor boundary
        Run.hero.dead = true; Run.hero.hp = 0;
        reviveParty();
        out.raised = !Run.hero.dead && Run.hero.hp === Run.hero.max;
        out.clericMana = Run.allies.cleric.mana;      // 100% spent
        out.unlocked = Object.keys(Meta.achievements);
        out.line = document.getElementById('log-lines').innerText.includes('Achievement unlocked: Death Denied');
        // a second death + raise: same timestamp, no re-award
        const ts = Meta.achievements.hero_resurrected;
        Run.hero.dead = true; Run.hero.hp = 0;
        Run.allies.cleric.mana = 100; Run.allies.cleric.resLock = false;
        reviveParty();
        out.secondRaiseSame = Meta.achievements.hero_resurrected === ts;
        return out;
    })()""")
    a3_ok = (a3['allyRaiseOnly'] == 0 and a3['raised'] and a3['clericMana'] == 0
             and a3['unlocked'] == ['hero_resurrected'] and a3['line']
             and a3['secondRaiseSame'] and not errsA3)
    record('A3 (PT1.10) Death Denied: a reviveParty that spares the Hero (only an ally fallen) never unlocks, the real raise with the Hero fallen and a living Cleric stands him back up at full HP, drains her mana to zero and unlocks with its log line, and a second death + raise keeps the first timestamp (exactly once, ever)',
           a3_ok, f"a3={json.dumps(a3)[:400]} errors={errsA3[:3]}")
    pageA3.close()

    # ── A4 Fifty Floors Down — the REAL Descend button ─────────────────
    pageA4, errsA4 = fresh_page(ctx)
    a4 = pageA4.evaluate("""(() => {
        hardReset();   /* own state — a pristine profile (the I4 rule) */
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        Run.floor = 49; Run.phase = 11; Run.enemies = []; Run.queue = [];
        Run.snapshotOk = true;
        if (UI.modalOpen) UI.closeModal();
        UI.merchant();
        return { btn: !!document.getElementById('mkt-descend') };
    })()""")
    pageA4.click('#mkt-descend')
    a4b = pageA4.evaluate("""(() => {
        const logBox = document.getElementById('log-lines');
        const lines = [...logBox.children].map(c => c.innerText);
        const descendAt = lines.findIndex(l => l.includes('You descend to Floor 50'));
        const achvAt = lines.findIndex(l => l.includes('Achievement unlocked: Fifty Floors Down'));
        return { floor: Run.floor, unlocked: Object.keys(Meta.achievements),
                 order: descendAt >= 0 && achvAt === descendAt + 1 };
    })()""")
    # a second descend (floor 51): no re-award
    a4c = pageA4.evaluate("""(() => {
        Run.floor = 50; Run.phase = 11; Run.enemies = []; Run.queue = []; Run.snapshotOk = true;
        if (UI.modalOpen) UI.closeModal();
        UI.merchant();
        return true;
    })()""")
    pageA4.click('#mkt-descend')
    a4d = pageA4.evaluate("({ floor: Run.floor, n: Object.keys(Meta.achievements).length })")
    a4_ok = (a4['btn'] and a4b['floor'] == 50 and a4b['unlocked'] == ['floor_50']
             and a4b['order'] and a4d['floor'] == 51 and a4d['n'] == 1 and not errsA4)
    record('A4 (PT1.10) Fifty Floors Down: the merchant\'s REAL Descend button clicked at floor 49 crosses to floor 50 and unlocks — the achievement line lands directly after the descend line — and the next descend to 51 never re-awards',
           a4_ok, f"btn={a4['btn']} after={json.dumps(a4b)} second={json.dumps(a4d)} errors={errsA4[:3]}")
    pageA4.close()

    # ── A5 the retroactive scan — banked evidence only, real boot path ─
    # Own context: the injected pre-PT1.10 save must sit in storage BEFORE
    # the first boot (a post-load injection would be clobbered by the
    # beforeunload save on reload), and the one-shot gate keeps it from
    # re-injecting over the game's own updated save on later reloads.
    ctxA = browser.new_context(viewport={'width': 1280, 'height': 720})
    ctxA.add_init_script("""(() => {
        if (localStorage.getItem('__pt10_injected')) return;
        localStorage.setItem('__pt10_injected', '1');
        const meta = { renown: 100, wallet: 500,
                       trophies: { major_1: 111, zone_2: 222 },
                       stats: { totalRuns: 5, totalKills: 400, totalCrits: 10, totalFumbles: 2, bestFloor: 55, totalGold: 900, totalRenown: 120 },
                       history: [{ endedBy: 'retreat', floor: 55, kills: 300, renown: 120, gold: 400 }] };
        localStorage.setItem('critical_elements_rogue_v1',
            JSON.stringify({ v: 1, savedAt: Date.now(), meta, run: null }));
    })();""")
    pageA5, errsA5 = fresh_page(ctxA)
    a5 = pageA5.evaluate("""(() => {
        const out = {};
        out.boot = Object.keys(Meta.achievements).sort();   // exactly the provable deeds
        out.toast = document.getElementById('toast-root').innerText.includes('achievements unlocked');
        UI.renderTab('records');
        const shelf = document.getElementById('tn-body').innerHTML;
        out.shelfN = (shelf.match(/ACHIEVEMENTS — \d+ \/ 8/) || [''])[0];
        const grid = document.querySelectorAll('#tn-body .trophy-grid')[0];
        out.owned = grid.querySelectorAll('.tr-slot.owned').length;
        out.lockedDescribed = [...grid.querySelectorAll('.tr-slot:not(.owned) .tr-sub')]
            .every(s => s.textContent.length > 20);
        return out;
    })()""")
    pageA5.reload(wait_until='domcontentloaded')
    pageA5.wait_for_timeout(900)
    a5b = pageA5.evaluate("""(() => ({
        n: Object.keys(Meta.achievements).length,
        toastAgain: document.getElementById('toast-root').innerText.includes('achievement'),
        logEmpty: document.getElementById('log-lines').innerText === '',
    }))()""")
    # tamper clamps + the import path (own page on the shared context — the
    # tamper overwrites its own Meta first, so no prior state can leak in)
    pageA5c, errsA5c = fresh_page(ctx)
    a5c = pageA5c.evaluate("""(() => {
        hardReset();   /* own state — a pristine profile (the I4 rule) */
        RT.time.freeze(); RT.reset();      // one frozen moment — every scan unlock timestamps identically
        const out = {};
        // tampered achievements never reach the shelf
        out.clamped = JSON.stringify(clampAchievements(
            { fake_x: 5, first_tyrant: -7, major_slayer: 'abc', zone_slayer: 1e12 }));
        // an export WITHOUT achievements, its trophies prove the deeds on import
        Meta.trophies = { major_1: 111 }; Meta.achievements = {};
        const str = exportSave();
        Meta.trophies = {}; Meta.achievements = { zone_slayer: 999 };
        importSave(str);
        const imp = Meta.achievements;
        out.importKeys = Object.keys(imp).sort();
        out.importOneMoment = new Set(Object.values(imp)).size === 1;
        return out;
    })()""")
    a5_ok = (a5['boot'] == ['first_trophy', 'first_tyrant', 'floor_50', 'major_slayer', 'zone_slayer']
             and a5['toast'] and a5['shelfN'] == 'ACHIEVEMENTS — 5 / 8'
             and a5['owned'] == 5 and a5['lockedDescribed']
             and a5b['n'] == 5 and not a5b['toastAgain'] and a5b['logEmpty']
             and a5c['clamped'] == '{"zone_slayer":1000000000000}'
             and a5c['importKeys'] == ['first_trophy', 'first_tyrant', 'major_slayer']
             and a5c['importOneMoment']
             and not errsA5 and not errsA5c)
    record('A5 (PT1.10) the retroactive scan pays banked evidence only: an injected pre-PT1.10 save (trophies major_1+zone_2, bestFloor 55, a delve-history floor 55) boots through the real boot path to EXACTLY its five provable achievements (first_biome needs zone_0 — not paid; full_party and hero_resurrected are live moments — not paid), one consolidated toast, the shelf reads 5/8 with the locked slots still named and described, a reload keeps the unlocks and never repeats the notification, tampered ids clamp to nothing (a bogus zone_slayer timestamp alone survives), and an imported save without achievements pays its trophies\' deeds at one moment',
           a5_ok, f"boot={json.dumps(a5)} reload={json.dumps(a5b)} tamper={json.dumps(a5c)} errors={errsA5[:2]}/{errsA5c[:2]}")
    pageA5.close(); pageA5c.close(); ctxA.close()

    # ── A6 Records + the canonical notification ────────────────────────
    pageA6, errsA6 = fresh_page(ctx)
    pageA6.evaluate("""(() => {
        hardReset();   /* own state — a pristine profile (the I4 rule) */
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        UI.renderTab('records');
        return true;
    })()""")
    a6 = pageA6.evaluate("""(() => {
        const out = {};
        // the shelf before any unlock: 8 dimmed, named, described
        // (scoped by its header — the trophy shelf rides the same chassis)
        const aGrid = () => [...document.querySelectorAll('#tn-body .trophy-grid')]
            .find(g => g.previousElementSibling && g.previousElementSibling.textContent.includes('ACHIEVEMENTS'));
        let grid = aGrid();
        out.zeroOf8 = (document.getElementById('tn-body').innerHTML.match(/ACHIEVEMENTS — 0 \/ 8/) || [''])[0];
        out.allDimmed = grid.querySelectorAll('.tr-slot').length === 8
                     && grid.querySelectorAll('.tr-slot.owned').length === 0;
        // a live unlock: the canonical log line with its tooltip + a toast
        Run.floor = 4; Bg.enter(4, true); Run.phase = 10;
        Run.enemies = []; Run.queue = []; spawnBoss();
        Run.phaseTarget = 99; Run.phaseTransition = false;
        dealDamage(Run.enemies[0], 1e12, false, null);
        if (UI.modalOpen) UI.closeModal();
        const logBox = document.getElementById('log-lines');
        const line = [...logBox.children].find(c => c.innerText.includes('Achievement unlocked: The First Tyrant Falls'));
        out.line = !!line;
        out.tip = !!(line && (line.dataset.logtip || '').includes('The First Tyrant Falls')
                  && (line.dataset.logtip || '').includes('Unlocked '));
        out.amber = !!(line && line.className.includes('text-amber-200'));
        out.toast = document.getElementById('toast-root').innerText.includes('Achievement');
        // the shelf after: 1/8, the slot lit with name and date
        UI.renderTab('records');
        grid = aGrid();
        out.oneOf8 = (document.getElementById('tn-body').innerHTML.match(/ACHIEVEMENTS — 1 \/ 8/) || [''])[0];
        const owned = grid.querySelector('.tr-slot.owned');
        out.ownedReads = !!(owned && owned.innerText.includes('The First Tyrant Falls')
                         && /\d{4}-\d{2}-\d{2}/.test(owned.innerText));
        // the how-to-play mentions achievements
        UI.howto();
        out.howto = document.getElementById('modal-root').innerText.includes('Achievements');
        UI.closeModal();
        return out;
    })()""")
    a6_ok = (a6['zeroOf8'] == 'ACHIEVEMENTS — 0 / 8' and a6['allDimmed']
             and a6['line'] and a6['tip'] and a6['amber'] and a6['toast']
             and a6['oneOf8'] == 'ACHIEVEMENTS — 1 / 8' and a6['ownedReads']
             and a6['howto'] and not errsA6)
    record('A6 (PT1.10) Records and notifications: the shelf renders all eight slots dimmed-but-described at 0/8, a live unlock writes the canonical combat-log line (amber, with its data-logtip carrying the name and the unlock date) and fires the toast, the shelf re-reads 1/8 with the owned slot lit under its name and date, and the how-to-play explains achievements',
           a6_ok, f"a6={json.dumps(a6)[:400]} errors={errsA6[:3]}")
    pageA6.close()

    # ── Y1 (RPT0.1) the frozen enhancement table ───────────────────────
    # The acceptance criterion is "automated comparison confirms equivalent
    # behavior": every table entry must equal the shipped v26.12.29-PT1
    # value it was migrated from, entry for entry, field for field.
    pageY1, errsY1 = fresh_page(ctx)
    y1 = pageY1.evaluate("""(() => {
        const out = { nBoons: AUGMENTS.length, nGd20: GD20_BUFFS.length, nPerks: PERKS.length,
                     boonOk: true, gdOk: true, perkOk: true, shopOk: true, descOk: false, keys: '' };
        const BOONS = [
          ['dual','iron','Dual Wielder','A blade in each hand. +25% click damage.'],
          ['tongue','iron','Silver Tongue','+20% gold from all kills.'],
          ['steady','iron','Steady Hands','Combo window doubled (3s).'],
          ['savage','iron','Savage Attacker','+20% critical hit damage.'],
          ['pierce','iron','Elemental Piercer','Allies deal +25% damage.'],
          ['keen','iron','Keen Mind','+2 to every d20 save & check.'],
          ['tempo','iron','Battle Cadence','Class ability cooldowns −15% (stacks).'],
          ['luck','gold','Halfling Luck','50% chance to ignore fumbles.'],
          ['loaded','gold','Loaded d20','Critical range widened by 1.'],
          ['fireball','gold','Crit Fireball','Crits splash 50% damage to all foes.'],
          ['vamp','gold','Vampiric Essence','Crits heal 5% of your max HP.'],
          ['economy','gold','Action Economy','Allies attack 50% faster.'],
          ['heartsurg','gold','Heart Surge','Cleric healing +100%, +10 shield each floor.'],
          ['quickened','gold','Quickened Sigils','Class ability cooldowns −25% (stacks).'],
          ['necro','gold','Necromancy 101','Wakes the Shadow Phantom — buy it at the Dungeon Merchant (needs Hero L4). Its power grows with every copy drafted.'],
          ['titan','gold',"Titan's Might",'+4 STR (clicks hit harder).'],
          ['archfiend','pris','Pact of the Archfiend','Critical multiplier +3×.'],
          ['deck','pris','Deck of Many Things','A gold bag (45×floor) drops each floor.'],
          ['chrono','pris','Chronomancer','Merchant prices −25%.'],
          ['resolve','pris',"Champion's Resolve",'+60 max HP and a full heal.'],
          ['multiclass','pris','Multiclass Madness','+2 STR, DEX, CON and CHA.'],
        ];
        BOONS.forEach(([id,tier,name,desc], i) => {
            const a = AUGMENTS[i];
            if (!(a && a.id === id && a.tier === tier && a.name === name && a.desc === desc)) out.boonOk = false;
        });
        const GD = [
          ['frenzy','Click Frenzy','flame','7× click damage',7,0,0,0,0,13,5],
          ['storm','Crit Storm','lightning','every click crits',0,1,0,0,0,10,4],
          ['rally','Party Rally','flag','3× ally damage',0,0,3,0,0,15,4],
          ['fever','Gold Fever','coin','2× gold drops',0,0,0,2,0,20,4],
          ['burst','Healing Light','heal','full heal',0,0,0,0,1,0,2],
        ];
        GD.forEach(([id,name,icon,desc,dm,ac,am,gm,he,dur,w], i) => {
            const b = GD20_BUFFS[i];
            if (!(b && b.id === id && b.name === name && b.icon === gi(icon) && b.desc === desc
                  && (b.dmgMult || 0) === dm && (b.allCrit || 0) === ac && (b.allyMult || 0) === am
                  && (b.goldMult || 0) === gm && (b.heal || 0) === he && b.dur === dur && b.w === w)) out.gdOk = false;
        });
        const PERK_ROWS = [
          ['quickdraw','Quickdraw Strike','fencing',2,3,'+25% ally attack speed per rank'],
          ['owner','Tavern Owner','beer',3,1,'Every run starts with +60 gold & 1 free Blade level'],
          ['hardened','Battle Hardened','muscle',5,1,'+15% all damage, permanently'],
          ['magnet','Golden Magnet','magnet',3,2,'Golden d20 spawns 25% faster per rank'],
          ['overclock','Overclocked d20','stopwatch',6,1,'+1 crit range; every 10th click is a guaranteed crit'],
          ['lucky','Lucky Soul','clover',8,1,'50% chance to ignore combat fumbles'],
          ['commander','Veteran Commander','medal',8,1,'+25% ally damage, permanently'],
          ['ascendant','Critical Ascendant','sparkle',12,1,'+1× critical multiplier'],
          ['vault','Vault of the High Roller','bank',10,1,'Fallen runs keep 100% of leftover gold (instead of 40%)'],
          ['mastery','Renown Mastery','trophy',15,1,'+50% Renown from every run'],
        ];
        PERK_ROWS.forEach(([id,name,icon,cost,ranks,desc], i) => {
            const p = PERKS[i];
            if (!(p && p.id === id && p.name === name && p.icon === gi(icon)
                  && p.cost === cost && p.ranks === ranks && p.desc === desc)) out.perkOk = false;
        });
        const SHOP_ROWS = [
          ['blade','Blade Training','swords',12,'+1 click damage'],
          ['bounty','Bounty Contracts','scroll',15,'+2 gold per kill'],
          ['guard','Guard Stance','shield',20,'+15 max HP, heal 15'],
        ];
        SHOP_ROWS.forEach(([id,name,icon,base,per]) => {
            const s = SHOP[id];
            if (!(s.name === name && s.icon === gi(icon) && s.base === base && s.per === per)) out.shopOk = false;
        });
        const ALLY_PER = { archer: '+3 shard damage', cleric: '+2 healing', mage: '+5 bolt damage',
                           engineer: '+6 bomb damage', king: '+8 slam damage' };
        Object.entries(ALLY_PER).forEach(([id, per]) => { if (SHOP[id].per !== per) out.shopOk = false; });
        out.keys = Object.keys(SHOP).join(',');
        out.descOk = SHOP.blade.desc(3) === '+1 click damage  (now +3)'
                  && SHOP.bounty.desc(4) === '+2 gold per kill  (now +8)'
                  && SHOP.guard.desc(2) === '+15 max HP, heal 15  (now +30)';
        return out;
    })()""")
    y1_ok = (y1['nBoons'] == 21 and y1['nGd20'] == 5 and y1['nPerks'] == 10
             and y1['boonOk'] and y1['gdOk'] and y1['perkOk'] and y1['shopOk']
             and y1['descOk'] and not errsY1
             and y1['keys'] == 'blade,bounty,guard,archer,cleric,mage,engineer,king')
    record('Y1 (RPT0.1) the frozen enhancement table: all 21 boons, 5 golden-d20 buffs, 10 Forge perks and 8 merchant upgrades carry the exact shipped v26.12.29-PT1 names, icons, tiers, descriptions, costs, durations, weights and effect magnitudes (nothing changed in the move to settings/enhancements.yaml) — and the desc lambdas reproduce their level text',
           y1_ok, f"y1={json.dumps(y1)[:300]} errors={errsY1[:3]}")
    pageY1.close()

    # ── Y2 (RPT0.1) the families work LIVE through their real surfaces ──
    pageY2, errsY2 = fresh_page(ctx)
    y2a = pageY2.evaluate("""(() => {
        hardReset();
        RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        const out = {};
        // the golden d20, forced to Click Frenzy through the real pick
        RT.rng.fixed(0);            // weighted(): r = 0 -> the first buff, frenzy (w 5)
        clickGD20();
        RT.rng.restore();
        const b = Run.buffs.find(x => x.id === 'frenzy');
        out.gd20 = !!(b && b.name === 'Click Frenzy' && b.desc === '7× click damage'
                      && b.dmgMult === 7 && b.dur === 13);
        out.gd20Applied = Run.calc.dmgMult === 7;      // recalcRun honored the magnitude
        out.gd20Toast = document.getElementById('toast-root').innerText.includes('Click Frenzy — 7× click damage');
        // a boon through the REAL draft handler -> the chip tooltip reads the YAML text
        UI.draft([augById('tempo')]);
        return out;
    })()""")
    pageY2.click('[data-draft="0"]')
    pageY2.wait_for_timeout(600)   # the draft's 350 ms merchant auto-open lands here
    y2b = pageY2.evaluate("""(() => {
        const chip = document.querySelector('#boon-row .aug-chip');
        const out = { boonTip: !!chip && chip.dataset.logtip === 'Battle Cadence — Class ability cooldowns −15% (stacks).' };
        // the merchant: prices from the YAML base through the real card + buy
        if (UI.modalOpen) UI.closeModal();
        Run.gold = 100; Run.shop.blade = 0;
        UI.merchant();
        const card = document.querySelector('[data-shop="blade"]');
        out.merchantCard = !!(card && card.innerText.includes('Blade Training')
                              && card.innerText.includes('+1 click damage'));
        out.merchantCost0 = !!(card && card.innerText.includes('12'));
        return out;
    })()""")
    pageY2.click('[data-buy="blade"]')
    y2c = pageY2.evaluate("""(() => {
        const out = { bladeLv: Run.shop.blade, gold: Run.gold,
                      cost1: shopCost('blade', Run) };
        // the Forge: the card renders the YAML cost/ranks, buys through the real button
        UI.closeModal(); UI.town();
        Meta.renown = 10;
        UI.renderTab('forge');
        const body = document.getElementById('tn-body').innerHTML;
        out.forgeCard = body.includes('Quickdraw Strike')
                      && body.includes('+25% ally attack speed per rank');
        out.forgeBtn = !!document.querySelector('[data-perk="quickdraw"]');
        return out;
    })()""")
    pageY2.click('[data-perk="quickdraw"]')
    y2d = pageY2.evaluate("""(() => ({ perkRank: Meta.perks.quickdraw || 0, renown: Meta.renown,
                                        toast: document.getElementById('toast-root').innerText.includes('Quickdraw Strike') }))()""")
    y2_ok = (y2a['gd20'] and y2a['gd20Applied'] and y2a['gd20Toast']
             and y2b['boonTip'] and y2b['merchantCard'] and y2b['merchantCost0']
             and y2c['bladeLv'] == 1 and y2c['gold'] == 88 and y2c['cost1'] == 17
             and y2c['forgeCard'] and y2c['forgeBtn']
             and y2d['perkRank'] == 1 and y2d['renown'] == 8 and y2d['toast'] and not errsY2)
    record('Y2 (RPT0.1) the four families work LIVE: a forced golden-d20 click applies the YAML magnitude (Click Frenzy 7× click damage, 13 s, recalc honors it, the toast carries the YAML text), the real draft handler banks a boon whose chip tooltip shows the YAML name + desc, the merchant card prices from the YAML base (12 gold -> buy -> Lv1 at 88 gold, next cost 17) and the Forge card renders the YAML cost/ranks and buys at renown 2',
           y2_ok, f"a={json.dumps(y2a)[:160]} b={json.dumps(y2b)[:160]} c={json.dumps(y2c)[:160]} d={json.dumps(y2d)[:160]} errors={errsY2[:3]}")
    pageY2.close()

    # ── Y3 (RPT0.1) legacy saves ride the ids ──────────────────────────
    # A pre-RPT0.1-format save (same shape the PT1 series wrote — the ids
    # never changed) boots through the real path and every shipped formula
    # reads the YAML values unchanged.
    ctxY3 = browser.new_context(viewport={'width': 1280, 'height': 720})
    ctxY3.add_init_script("""(() => {
        if (localStorage.getItem('__rpt01_injected')) return;
        localStorage.setItem('__rpt01_injected', '1');
        const meta = { renown: 20, wallet: 0,
                       perks: { quickdraw: 3, mastery: 1 }, ventures: {}, trophies: {},
                       stats: { totalRuns: 1 },
                       attrs: { STR: 18, DEX: 10, CON: 10, CHA: 10, granted: 8, nextMilestone: 4, built: true } };
        localStorage.setItem('critical_elements_rogue_v1',
            JSON.stringify({ v: 1, savedAt: Date.now(), meta, run: null }));
    })();""")
    pageY3, errsY3 = fresh_page(ctxY3)
    y3 = pageY3.evaluate("""(() => {
        const out = { perks: JSON.stringify(Meta.perks) };
        Meta.settings.tutorial = false;
        RT.time.freeze(); RT.reset();
        startRun();                       // the real run start reads the save's perks
        out.allySpeed = Run.calc.allySpeed;    // quickdraw 3 -> 1 + 0.75 = 1.75
        Run.shop.blade = 3;                   // the shop state a parked save restores
        recalcRun();
        out.clickBase = Run.calc.clickBase;    // 2 + Lv3 blade + STR-18 mod 4 = 9
        out.bladeCost = shopCost('blade', Run); // round(12 x 1.4^3) = 33
        // two Battle Cadence drafts through the REAL handler -> 90 x 0.95 x 0.85^2 = 62
        UI.draft([augById('tempo')]);
        return out;
    })()""")
    pageY3.click('[data-draft="0"]')
    pageY3.wait_for_timeout(600)   # the first draft's 350 ms merchant auto-open lands here
    pageY3.evaluate("if (UI.modalOpen) UI.closeModal(); UI.draft([augById('tempo')])")
    pageY3.click('[data-draft="0"]')
    y3b = pageY3.evaluate("""(() => ({ cd: heroChargeCd(), augs: Run.augments.join(',') }))()""")
    y3_ok = (y3['perks'] == '{"quickdraw":3,"mastery":1}'
             and abs(y3['allySpeed'] - 1.75) < 1e-9
             and y3['clickBase'] == 9 and y3['bladeCost'] == 33
             and y3b['cd'] == 62 and y3b['augs'] == 'tempo,tempo' and not errsY3)
    record('Y3 (RPT0.1) legacy saves ride the ids: a pre-RPT0.1 save with perks {quickdraw:3} boots through the real path, the quickdraw speed formula reads the YAML ranks (ally speed 1.75×), a Lv3 blade prices at 33 and lifts clickBase to 9, and two Battle Cadence drafts through the real handler stack the cooldown to 62 s at L3 (90 × 0.95 × 0.85²) — every formula unchanged behind the YAML values',
           y3_ok, f"y3={json.dumps(y3)[:200]} b={json.dumps(y3b)[:120]} errors={errsY3[:3]}")
    pageY3.close()
    ctxY3.close()

    # ── Y4 (RPT0.2) the frozen DM narrative table ───────────────────────
    # The acceptance criterion is "existing Dungeon Master encounters remain
    # compatible": every tale, choice, DC, attribute and outcome effect must
    # equal the shipped v26.12.30-RPT0.1 value it was migrated from.
    pageY4, errsY4 = fresh_page(ctx)
    y4 = pageY4.evaluate("""(() => {
        const WANT = [
          ["The Sleeping Beholder's Vault", 'A beholder slumbers atop a heap of coins. Its central eye twitches…',
           [['Sneak past its lashes','DEX',13,{gold:12},{curse:'wary'}],
            ['Bash the vault lock','STR',14,{heal:15},{dmg:8}]]],
          ['Obelisk of Five Winds', 'A humming obelisk of elemental rune-work bars the corridor.',
           [['Read the runes','CHA',12,{buff:'insight'},{curse:'wary'}],
            ['Tough it out','CON',12,{gold:8,heal:10},{dmg:6}]]],
          ['Crossroads Ambush', 'Bandits spring from the shadows — but their leader hesitates.',
           [['Talk your way past','CHA',13,{gold:15},{dmg:7}],
            ['Fight through','STR',13,{buff:'surge'},{dmg:9}]]],
          ['Bottled Tempest Djinn', 'A corked bottle glows with a storm. The djinn inside offers a bargain.',
           [['Uncork the bargain','CHA',14,{buff:'fervor'},{curse:'sapped'}],
            ['Juggle the bottle','DEX',12,{gold:10,heal:8},{dmg:6}]]],
          ['The Weeping Statue', 'A statue of a forgotten queen weeps glowing tears.',
           [['Cup the tears','CON',12,{heal:22},{curse:'sapped'}],
            ['Pry loose her gems','STR',15,{gold:20},{curse:'wary'}]]],
          ["A Merchant's Ghost", 'The ghost of a dead merchant offers his ledger.',
           [['Study the ledger','CHA',13,{gold:14},{dmg:5}],
            ['Buy his silence','CHA',12,{buff:'insight'},{gold:-8}]]],
        ];
        const out = { n: DM_INTERVENTIONS.length, encOk: true, ids: true,
                     buffs: true, curses: true, town: true, icons: true, flavor: 0 };
        DM_INTERVENTIONS.forEach((e, i) => {
            const w = WANT[i];
            const strip = o => { const c = {...o}; delete c.text; return c; };
            if (!(e.id === `dm_00${i + 1}` && e.order === i + 1 && (e.minFloor || 1) === 1
                  && (e.weight || 1) === 1 && e.title === w[0] && e.story === w[1])) out.encOk = false;
            if (e.choices.length !== 2) out.encOk = false;
            e.choices.forEach((c, j) => {
                if (!(c.text === w[2][j][0] && c.attribute === w[2][j][1]
                      && c.difficulty === w[2][j][2]
                      && JSON.stringify(strip(c.success)) === JSON.stringify(w[2][j][3])
                      && JSON.stringify(strip(c.failure)) === JSON.stringify(w[2][j][4]))) out.encOk = false;
                out.flavor += (c.success && c.success.text) ? 1 : 0;
                out.flavor += (c.failure && c.failure.text) ? 1 : 0;
            });
        });
        const BUFFS = { surge: ['Action Surge','+35% click damage',{dmgMult:1.35},25],
                       insight: ['Runic Insight','+1 crit range',{critPlus:1},30],
                       fervor: ['Battle Fervor','ability cooldowns tick 2× faster',{cdSpeed:2},45] };
        Object.entries(BUFFS).forEach(([id, w]) => {
            const b = RUN_BUFFS[id];
            const eff = {...b}; delete eff.id; delete eff.name; delete eff.desc; delete eff.icon; delete eff.dur;
            if (!(b.name === w[0] && b.desc === w[1] && JSON.stringify(eff) === JSON.stringify(w[2]) && b.dur === w[3])) out.buffs = false;
            if (!(b.icon && b.icon.startsWith('<img'))) out.icons = false;
        });
        const CURS = { wary: ['Wary Foes','foes hit +20% harder',{foeDmg:1.2},45],
                       sapped: ['Sapped','−20% click damage',{dmgMult:0.8},45] };
        Object.entries(CURS).forEach(([id, w]) => {
            const c = CURSES[id];
            const eff = {...c}; delete eff.id; delete eff.name; delete eff.desc; delete eff.icon; delete eff.dur;
            if (!(c.name === w[0] && c.desc === w[1] && JSON.stringify(eff) === JSON.stringify(w[2]) && c.dur === w[3])) out.curses = false;
        });
        const TOWN = { frenzy: ['Slots Frenzy','+50% click damage',{dmgMult:1.5},120],
                       lucky: ["Keeper's Respect",'+1 crit range',{critPlus:1},180],
                       hymn: ['Battle Hymn','+35% ally attack speed',{allySpeed:1.35},150],
                       fervor: ['Battle Fervor','ability cooldowns tick 2× faster',{cdSpeed:2},150] };
        Object.entries(TOWN).forEach(([id, w]) => {
            const t = TOWN_BUFFS[id];
            const eff = {...t}; delete eff.name; delete eff.desc; delete eff.icon; delete eff.dur; delete eff.id;
            if (!(t.id === id && t.name === w[0] && t.desc === w[1] && JSON.stringify(eff) === JSON.stringify(w[2]) && t.dur === w[3])) out.town = false;
        });
        out.selection = { mode: DM_SELECTION.mode, cooldown: DM_SELECTION.cooldown };
        return out;
    })()""")
    y4_ok = (y4['n'] == 6 and y4['encOk'] and y4['ids'] and y4['buffs'] and y4['curses']
             and y4['town'] and y4['icons'] and y4['flavor'] == 24 and not errsY4
             and y4['selection'] == {'mode': 'random', 'cooldown': 1})
    record('Y4 (RPT0.2) the frozen DM narrative table: all six tales (dm_001–dm_006, id-is-the-order, minFloor 1, weight 1) carry the exact shipped titles, stories, choice texts, attributes, DCs and outcome effects; the 3 favor buffs (Battle Fervor cdSpeed 2 reads balance.yaml through the {ref}), 2 curses and 4 tavern buffs are value-identical with gi()-rendered icons; all 24 outcome flavor lines present; selection ships random + cooldown 1',
           y4_ok, f"y4={json.dumps(y4)[:300]} errors={errsY4[:3]}")
    pageY4.close()

    # ── Y5 (RPT0.2) the story engine — every selection mode ─────────────
    pageY5, errsY5 = fresh_page(ctx)
    y5a = pageY5.evaluate("""(() => {
        hardReset(); RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        Run.floor = 1;
        const out = {};
        // random + cooldown 1: never the same tale twice in a row, all tales appear
        const seen = new Set(); let repeats = 0, last = null;
        for (let k = 0; k < 60; k++) { const e = pickEncounter();
            if (e.id === last) repeats++; last = e.id; seen.add(e.id); }
        out.randomNoRepeat = repeats === 0; out.randomAllSeen = seen.size === 6;
        // min_floor: dm_005 held back until the raid is deep enough
        DM_INTERVENTIONS[4].minFloor = 99;
        let held = true;
        for (let k = 0; k < 40; k++) { if (pickEncounter().id === 'dm_005') held = false; }
        DM_INTERVENTIONS[4].minFloor = 1;
        out.minFloorHolds = held;
        // weighted_random: a 100-weight tale wins the boundary roll
        _dmRecent = [];                     // the cooldown must not filter the probe
        DM_SELECTION.mode = 'weighted_random';
        DM_INTERVENTIONS.forEach((e, i) => { e.weight = i === 3 ? 100 : 1; });
        RT.rng.fixed(0.5);               // 0.5 * 105 -> lands inside dm_004's span
        out.weightedPick = pickEncounter().id;
        RT.rng.restore();
        DM_INTERVENTIONS.forEach(e => { delete e.weight; });
        // sequential: the saga counts and resumes — dm_001, dm_002, then from 5 the wrap dm_006 -> dm_001
        DM_SELECTION.mode = 'sequential';
        Meta.dmProgress = 0;
        out.seq = [pickEncounter().id, pickEncounter().id];
        Meta.dmProgress = 5;
        out.seqWrap = [pickEncounter().id, pickEncounter().id];
        out.progress = Meta.dmProgress;      // 5 -> dm_006 (6) -> dm_001 (7)
        DM_SELECTION.mode = 'random';        // restore
        return out;
    })()""")
    # the save/load half: a profile carrying dmProgress 3 boots through the
    # real path and the sequential saga resumes at dm_004
    pageY5.evaluate("""(() => {
        hardReset();
        Meta.dmProgress = 3;
        saveGame(true);                      // Run is null — a profile-only save
    })()""")
    pageY5.reload(wait_until='domcontentloaded')
    pageY5.wait_for_timeout(900)
    y5b = pageY5.evaluate("""(() => {
        const out = { loaded: Meta.dmProgress };
        DM_SELECTION.mode = 'sequential';
        out.resumesAt = pickEncounter().id;
        DM_SELECTION.mode = 'random';
        return out;
    })()""")
    y5_ok = (y5a['randomNoRepeat'] and y5a['randomAllSeen'] and y5a['minFloorHolds']
             and y5a['weightedPick'] == 'dm_004'
             and y5a['seq'] == ['dm_001', 'dm_002'] and y5a['seqWrap'] == ['dm_006', 'dm_001']
             and y5a['progress'] == 7
             and y5b['loaded'] == 3 and y5b['resumesAt'] == 'dm_004' and not errsY5)
    record('Y5 (RPT0.2) the story engine: random never tells the same tale twice in a row (60 picks, all 6 seen), min_floor holds a tale back, weighted_random honors a 100-weight tale at the boundary roll, sequential serves dm_001 -> dm_002, wraps dm_006 -> dm_001 from progress 5, and a saved dmProgress 3 boots through the real path and resumes at dm_004 — story progress saves and loads',
           y5_ok, f"a={json.dumps(y5a)[:220]} b={json.dumps(y5b)} errors={errsY5[:3]}")
    pageY5.close()

    # ── Y6 (RPT0.2) the live DM modal through the real UI ───────────────
    pageY6, errsY6 = fresh_page(ctx)
    y6a = pageY6.evaluate("""(() => {
        hardReset(); RT.time.freeze(); RT.reset();
        Meta.settings.tutorial = false; startRun();
        Run.floor = 10; Run.gold = 500;
        Run.enemies = []; Run.queue = [];
        const out = {};
        // a synthetic THIRD choice proves the list renders any number of options
        DM_INTERVENTIONS[0].choices.push({ id: 'study', text: 'Study the coin hoard', attribute: 'CHA',
                                           difficulty: 20, success: { gold: 1 }, failure: { dmg: 1 } });
        UI.dmEvent(DM_INTERVENTIONS[0], () => { window._dmDone = true; });
        out.btns = [...document.querySelectorAll('[data-choice]')].map(b => b.dataset.choice);
        out.btnText = document.querySelector('#modal-root').innerText.includes('Sneak past its lashes')
                   && document.querySelector('#modal-root').innerText.includes('[DEX] vs DC 13');
        out.story = document.querySelector('#modal-root').innerText.includes('A beholder slumbers atop a heap of coins');
        RT.dice.queue(20);                   // a natural 20 always wins
        return out;
    })()""")
    pageY6.click('[data-choice="sneak"]')
    pageY6.wait_for_timeout(1300)           # the die's 10 ticks x 85 ms
    y6b = pageY6.evaluate("""(() => {
        const out = {};
        const res = document.getElementById('dm-result').innerText;
        out.win = res.includes('SUCCESS') && res.includes('You ghost between the coin-heaps, pockets heavier.');
        out.gold = Run.gold;                // 500 + 12 * (1 + 10*0.6) = 584
        out.math = document.getElementById('dm-math').innerText.includes('DEX');
        document.getElementById('dm-continue').click();
        out.closed = window._dmDone === true;   // the chain resumes (phase 10 begins)
        return out;
    })()""")
    y6c = pageY6.evaluate("""(() => {
        Run.gold = 500; Run.hero.hp = 30; Run.hero.max = 100;
        DM_INTERVENTIONS[0].choices.pop();   // restore the two-choice tale
        UI.dmEvent(DM_INTERVENTIONS[0]);
        RT.dice.queue(1);                    // a natural 1 with a DC 13 DEX check: failure
        return true;
    })()""")
    pageY6.click('[data-choice="sneak"]')
    pageY6.wait_for_timeout(1300)
    y6d = pageY6.evaluate("""(() => {
        const res = document.getElementById('dm-result').innerText;
        const last = Run.buffs[Run.buffs.length - 1] || {};
        return { fail: res.includes('FAILURE') && res.includes('The central eye snaps open'),
                 curse: last.id === 'wary' && last.foeDmg === 1.2, recalc: Run.calc.foeDmg === 1.2 };
    })()""")
    y6_ok = (y6a['btns'] == ['sneak', 'bash', 'study'] and y6a['btnText'] and y6a['story']
             and y6b['win'] and y6b['gold'] == 584 and y6b['math'] and y6b['closed']
             and y6d['fail'] and y6d['curse'] and y6d['recalc'] and not errsY6)
    record('Y6 (RPT0.2) the live DM modal: the choices render from the YAML list (a synthetic third option proves any count), the story and [STAT] vs DC labels show, a forced natural 20 wins through the real roll (the gold lands floor-scaled at 84, the flavor line shows, the math names DEX) and Continue resumes the chain, and a forced 1 fails (the flavor line, the Wary Foes curse at 1.2, recalc honors it)',
           y6_ok, f"a={json.dumps(y6a)[:160]} b={json.dumps(y6b)[:160]} d={json.dumps(y6d)[:120]} errors={errsY6[:3]}")
    pageY6.close()

    # ── Y7 (RPT0.3) the frozen world table ──────────────────────────────
    # The acceptance criterion is "all biome data preserved": every band's
    # id, name, flavor, floor range, level art, light grading, weather and
    # foe pool must equal the shipped v26.12.30-RPT0.2 value it was
    # migrated from, and the floor → band mapping must stay the shipped
    # (floor-1)/20 clamped table the hand-built code carried.
    pageY7, errsY7 = fresh_page(ctx)
    y7 = pageY7.evaluate("""(() => {
        const WANT = [
          ['sunless_gate', 'The Sunless Gate', 'Floors 1–20 · torchlit stone', 'level', 1, 20,
           'rgba(28,18,8,0.10)', 'rgba(255,150,50,0.16)', 'rgba(255,190,90,0.13)', 'rgba(0,0,20,0.52)', null, '',
           ['skeleton', 'bat', 'skeleton', 'orc', 'mushroom']],
          ['fungal_hollows', 'The Fungal Hollows', 'Floors 21–40 · spore-choked dark', 'level_band1', 21, 40,
           'rgba(10,36,20,0.08)', 'rgba(150,255,160,0.15)', 'rgba(190,255,200,0.12)', 'rgba(0,18,6,0.55)', 'spores', '#9fef7f',
           ['mushroom', 'mushroom', 'skeleton', 'bat']],
          ['frozen_hollows', 'The Frozen Hollows', 'Floors 41–60 · the cold that hunts', 'level_band2', 41, 60,
           'rgba(24,48,84,0.08)', 'rgba(160,205,255,0.16)', 'rgba(200,230,255,0.13)', 'rgba(0,8,28,0.55)', 'snow', '#e8f2ff',
           ['bat', 'skeleton', 'orc', 'bat']],
          ['ember_halls', 'The Ember Halls', 'Floors 61–80 · the forge-tyrants’ kiln', 'level_band3', 61, 80,
           'rgba(84,26,10,0.08)', 'rgba(255,95,40,0.19)', 'rgba(255,160,80,0.15)', 'rgba(22,2,0,0.55)', 'embers', '#ffb45e',
           ['orc', 'mushroom', 'bat', 'orc']],
          ['void_sanctum', 'The Void Sanctum', 'Floors 81–100 · where light forgets', 'level_band4', 81, 100,
           'rgba(40,20,64,0.10)', 'rgba(190,120,255,0.17)', 'rgba(220,180,255,0.13)', 'rgba(10,0,26,0.58)', 'motes', '#b98cff',
           ['skeleton', 'bat', 'orc', 'skeleton']],
          ['abyssal_court', 'The Abyssal Court', 'Floors 101+ · throne of the first Tyrant', 'level_band5', 101, null,
           'rgba(8,3,16,0.22)', 'rgba(150,90,255,0.15)', 'rgba(180,140,255,0.12)', 'rgba(4,0,12,0.62)', 'motes', '#8f6bd8',
           ['skeleton', 'skeleton', 'orc', 'mushroom']],
        ];
        const out = { n: BIOMES.length, bands: [], pools: [], seam: null };
        for (let i = 0; i < Math.min(BIOMES.length, WANT.length); i++) {
          const b = BIOMES[i], w = WANT[i];
          out.bands.push([b.id, b.name, b.sub, b.art, b.start, b.end, b.tint, b.torch,
                          b.candle, b.vign, b.fx, b.fxColor].join(' ~ ') ===
                         [w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8], w[9], w[10], w[11]].join(' ~ '));
          out.pools.push(b.mobPool.join(',') === w[12].join(','));
        }
        out.seam = [BIOMES.length, BIOME_FOES.length, BIOME_BOSSES.length, BIOME_ELITES.length];
        out.poolsRidePayload = BIOME_FOES.every((x, i) => x.pool === BIOMES[i].mobPool);
        out.mapping = {};
        for (const [f, i] of [[1,0],[15,0],[20,0],[21,1],[40,1],[41,2],[60,2],[61,3],[80,3],
                               [81,4],[100,4],[101,5],[120,5],[999,5],[0,-1]])
          out.mapping[f] = biomeIndexOf(f);
        out.mismatch = null;
        for (let f = 1; f <= 140; f++) if (Bg.biomeOf(f) !== biomeIndexOf(f)) { out.mismatch = f; break; }
        return out;
    })()""")
    y7_ok = (y7['n'] == 6 and all(y7['bands']) and all(y7['pools'])
             and y7['poolsRidePayload'] and y7['seam'] == [6, 6, 6, 6]
             and y7['mapping'] == {'1': 0, '15': 0, '20': 0, '21': 1, '40': 1, '41': 2, '60': 2,
                                   '61': 3, '80': 3, '81': 4, '100': 4, '101': 5, '120': 5,
                                   '999': 5, '0': -1}
             and y7['mismatch'] is None and not errsY7)
    record('Y7 (RPT0.3) the frozen world table: all six depth bands (sunless_gate … abyssal_court, the Abyssal Court running open from 101) carry the exact shipped ids, names, flavor lines, floor ranges, level art, light grading (tint/torch/candle/vignette), weather kinds and colors, and foe pools; the pools ride the biomes.yaml payload (BIOME_FOES reads BIOMES[i].mobPool); the floor → band mapping stays the shipped (floor−1)/20 table (1→0 … 101+→5, 0 → the −1 sentinel) with Bg.biomeOf in agreement on every floor 1–140; the roster/boss/elite tables stay in step (6/6/6/6)',
           y7_ok, f"bands={y7['bands']} pools={y7['pools']} seam={y7['seam']} mapping={json.dumps(y7['mapping'])} mismatch={y7['mismatch']} errors={errsY7[:3]}")
    pageY7.close()

    # ── Y8 (RPT0.3) the live world — bands, transitions, rosters ─────────
    # The acceptance criterion is "background transitions work": crossing
    # each band boundary fires the banner exactly once and switches the
    # level art (the art keys must resolve in the sprite pack — no silent
    # fallback), and every band's waves field their own roster through the
    # real beginPhase.
    pageY8, errsY8 = fresh_page(ctx)
    y8 = pageY8.evaluate("""(() => {
        const out = {};
        RT.time.freeze(); Meta.settings.tutorial = false; startRun();
        let fired = 0; const named = [];
        const ob = UI.biomeBanner; UI.biomeBanner = (b) => { fired++; named.push(b.name); return ob(b); };
        const log = window.logLine; window.logLine = () => {};
        Bg.idx = -1; Bg.canvas = null;          // cold-start the renderer
        Bg.enter(1, true);                        // the silent first entry
        out.firstBand = Bg.cur().name;
        out.arts = [Bg.cur().art];                // floor 1 art, then one per crossing
        for (const f of [21, 41, 61, 81, 101]) { Bg.enter(f); out.arts.push(Bg.cur().art); }
        out.fired = fired; out.named = named;
        out.spr = ['level', 'level_band1', 'level_band2', 'level_band3', 'level_band4', 'level_band5']
                    .map(k => !!SPR[k]);
        RT.rng.fixed(0.5);                        // deterministic waves: no chest, no elite
        out.waves = {};
        for (const f of [1, 21, 41, 61, 81, 101]) {
          Run.floor = f; Run.phase = 1; beginPhase();
          const bi = biomeIndexOf(f);
          out.waves[f] = Run.queue.every(q => q.type === 'chest' || q.type === 'mimic'
                                            || BIOMES[bi].mobPool.includes(q.type));
        }
        RT.rng.restore();
        window.logLine = log;
        return out;
    })()""")
    y8_ok = (y8['firstBand'] == 'The Sunless Gate' and y8['fired'] == 5
             and y8['named'] == ['The Fungal Hollows', 'The Frozen Hollows', 'The Ember Halls',
                                'The Void Sanctum', 'The Abyssal Court']
             and y8['arts'] == ['level', 'level_band1', 'level_band2', 'level_band3', 'level_band4', 'level_band5']
             and all(y8['spr']) and all(y8['waves'].values()) and not errsY8)
    record('Y8 (RPT0.3) the live world: crossing each boundary (21/41/61/81/101) fires the biome banner exactly once and names the band; the level art switches level → level_band1 … level_band5 and every key resolves in the sprite pack (no silent fallback); with the rng fixed, waves at floors 1/21/41/61/81/101 all field their own band\'s roster through the real beginPhase',
           y8_ok, f"fired={y8['fired']} named={y8['named']} arts={y8['arts']} spr={y8['spr']} waves={json.dumps(y8['waves'])} errors={errsY8[:3]}")
    pageY8.close()

    # ── Y9 (RPT0.4) the frozen foe table ──────────────────────────────
    # The acceptance criterion is "every stat and identity preserved": all
    # five chassis (name, model, facing, fly, category, and the hp/dmg
    # curves as bare coefficients the load-time engine re-composes), all six
    # bands' roster tables (display overrides, boss pairs, elite champions)
    # and every sprite reference must equal the shipped v26.12.30-RPT0.3
    # values they were migrated from — and every model must exist in the
    # sprite pack (the build proves the same on the pack keys; this proves
    # the loaded page really carries the frames).
    pageY9, errsY9 = fresh_page(ctx)
    y9 = pageY9.evaluate("""(() => {
        const CH = [
          ['bat','Abyssal Creep','bat','west',true,'normal',9,3,2,2,1,90,1.1,1,1],
          ['skeleton','Shadow Phantom','skeleton','west',false,'normal',16,5,3,4,1,55,1.9,1,1],
          ['mushroom','Gothic Warbeast','mushroom','west',false,'normal',26,8,4,6,1,34,2.4,2,2],
          ['orc','Mutated Warbrute','orc','west',false,'normal',38,11,5,9,2,42,2.1,3,2],
          ['mimic','Mimic','chest','west',false,'mimic',26,8,4,5,1,24,2.0,2,2],
        ];
        const out = { chassis: [], formulas: [], bands: [], seam: null };
        for (let i = 0; i < CH.length; i++) {
          const w = CH[i], m = MOBS.chassis[w[0]], f = FOES[w[0]];
          out.chassis.push([m.name, m.sprite, m.facing, m.fly, m.category,
            m.hp.base, m.hp.floor, m.hp.phase, m.dmg.base, m.dmg.floor,
            m.spd, m.atk, m.gold, m.tier].join('~') ===
            [w[1],w[2],w[3],w[4],w[5],w[6],w[7],w[8],w[9],w[10],w[11],w[12],w[13],w[14]].join('~'));
          out.chassis.push([f.name, f.fly, f.spd, f.atk, f.gold, f.tier].join('~') ===
            [w[1],w[4],w[11],w[12],w[13],w[14]].join('~'));
        }
        // the re-composed curves ARE the shipped formulas at spot depths
        out.formulas.push(FOES.bat.hp(1,0) === 12 && FOES.bat.hp(20,9) === 87 && FOES.bat.dmg(100) === 102);
        out.formulas.push(FOES.skeleton.hp(5,2) === 47 && FOES.orc.dmg(7) === 23 && FOES.mimic.hp(10,3) === 118);
        const BO = [
          ['sunless_gate', [], 'The Gate Warden','bmaj1','Tyrant of the Sunless Gate','boss','Nightstalker','vamp'],
          ['fungal_hollows', ['mushroom:Sporeback Brute|myc','skeleton:Rotshambler|cadaver','bat:Sporebat|sporebat'],
           'The Spore Monarch','bmaj2','Fungal Colossus','bzone2','Shrieker Matriarch','shriek'],
          ['frozen_hollows', ['bat:Rime Watcher|rimeye','skeleton:Rime Phantom|frosts','orc:Jotunn Brute|icegolem'],
           'The Rimeward','bmaj3','Hoarfrost Tyrant','bzone3','Hoarfrost Cyclops','cyclops'],
          ['ember_halls', ['orc:Forgeborn Brute|balor','mushroom:Cinder Imp|cimp','bat:Ember Wisp|felem'],
           'The Kiln Marshal','bmaj4','Forge Tyrant','bzone4','Kiln Pyromancer','pyro'],
          ['void_sanctum', ['skeleton:Void Echo|wskull','bat:Null Wisp|nwisp','orc:Rift Warbrute|dspawn'],
           'The Null Herald','bmaj5','Void Tyrant','bzone5','Null Watcher','owatcher'],
          ['abyssal_court', ['skeleton:Bone Courtier|dbones','orc:Abyss Warden|stroll','mushroom:Deep Warbeast|thound'],
           'The First Tyrant','bmaj6','Abyssal Sovereign','bzone6','Abyssal Ettin','ettin'],
        ];
        for (let i = 0; i < BO.length; i++) {
          const w = BO[i], band = MOBS.bands[i], bf = BIOME_FOES[i],
                bb = BIOME_BOSSES[i], el = BIOME_ELITES[i];
          const overridesOk = w[1].every(p => { const k = p.split(':')[0], v = p.split(':')[1].split('|');
            return (band.foes[k]||{}).name === v[0] && (band.foes[k]||{}).sprite === v[1]
                && bf.names[k] === v[0] && bf.sprites[k] === v[1]; })
            && Object.keys(band.foes || {}).length === w[1].length;
          out.bands.push(overridesOk && band.id === w[0]
            && bb.major === w[2] && bb.majorArt === w[3] && bb.zone === w[4] && bb.zoneArt === w[5]
            && el.name === w[6] && el.art === w[7]
            && band.boss.major === w[2] && band.boss.majorArt === w[3]
            && band.boss.zone === w[4] && band.boss.zoneArt === w[5]
            && band.elite.name === w[6] && band.elite.art === w[7]);
        }
        out.seam = [BIOMES.length, MOBS.bands.length, BIOME_FOES.length,
                    BIOME_BOSSES.length, BIOME_ELITES.length];
        out.aligned = MOBS.bands.every((b, i) => b.id === BIOMES[i].id)
            && BIOME_FOES.every((x, i) => x.pool === BIOMES[i].mobPool);
        out.pools = BIOMES.every(b => b.mobPool.indexOf('mimic') === -1)
            && MOBS.chassis.mimic.category === 'mimic';
        // every referenced model carries its frames in the loaded pack
        const foes = ['bat','skeleton','mushroom','orc'].map(k => MOBS.chassis[k].sprite);
        const bosses = [];
        for (const band of MOBS.bands) {
          for (const k of Object.keys(band.foes)) foes.push(band.foes[k].sprite);
          foes.push(band.elite.art);
          bosses.push(band.boss.majorArt, band.boss.zoneArt);
        }
        out.models = foes.map(p => !!(SPR[p + '_idle_1'] && SPR[p + '_hurt_1'] && SPR[p + '_death_1']));
        out.bossModels = bosses.map(p => !!(SPR[p + '_idle_1'] && SPR[p + '_walk_1']
                                          && SPR[p + '_hurt_1'] && SPR[p + '_death_1']));
        out.chest = !!(SPR.chest_idle && SPR.chest_hurt && SPR.chest_destroyed);
        return out;
    })()""")
    y9_ok = (all(y9['chassis']) and all(y9['formulas']) and all(y9['bands'])
             and y9['seam'] == [6, 6, 6, 6, 6] and y9['aligned'] and y9['pools']
             and all(y9['models']) and all(y9['bossModels']) and y9['chest'] and not errsY9)
    record('Y9 (RPT0.4) the frozen foe table: all five chassis (bat/skeleton/mushroom/orc + the chest-born Mimic) carry the exact shipped names, models, west facing, fly flags, categories, hp/dmg coefficients and flat stats, and the re-composed curves equal the shipped formulas at spot depths; all six bands carry the exact shipped foe overrides, boss pairs (Gate Warden/Minotaur Chieftain … First Tyrant/Abyssal Sovereign) and elite champions; every referenced model carries idle/hurt/death (bosses also walk) in the loaded pack; the payload is index-aligned with the world table (pools ride biomes.yaml, never naming the Mimic)',
           y9_ok, f"chassis={y9['chassis']} formulas={y9['formulas']} bands={y9['bands']} "
                  f"seam={y9['seam']} aligned={y9['aligned']} pools={y9['pools']} "
                  f"models={y9['models'] + y9['bossModels']} chest={y9['chest']} errors={errsY9[:3]}")
    pageY9.close()

    # ── Y10 (RPT0.4) the live foe identity ──────────────────────────
    # The acceptance criterion is "enemy behavior and boss classification
    # remain unchanged": through the real spawn paths every band's foes wear
    # their mobs.yaml models, foeNameOf flavor-names each depth, the fly
    # contract rides the data, elites wear the champion art and never fly,
    # and the milestone bosses keep their dedicated models and scales.
    pageY10, errsY10 = fresh_page(ctx)
    y10 = pageY10.evaluate("""(() => {
        const out = {};
        RT.time.freeze(); Meta.settings.tutorial = false; startRun();
        const log = window.logLine; window.logLine = () => {};
        // the fly contract rides the chassis data
        Run.floor = 1; Run.phase = 1; Run.enemies.length = 0;
        spawnEnemy('bat'); spawnEnemy('skeleton');
        out.fly = [Run.enemies[0].fly === true, Run.enemies[1].fly === false];
        // per-band sprite resolution through the real spawn path
        out.sprites = {};
        for (const f of [1, 21, 41, 61, 81, 101]) {
          Run.floor = f; Run.enemies.length = 0;
          const bi = Bg.biomeOf(f), map = BIOME_FOES[bi].sprites || {};
          for (const t of BIOMES[bi].mobPool) spawnEnemy(t);
          out.sprites[f] = Run.enemies.every(e => e.sprite === (map[e.type] || e.type));
        }
        // foeNameOf flavor-names each depth from the band overrides
        out.names = {};
        for (const f of [1, 21, 41, 61, 81, 101]) {
          Bg.enter(f, true);
          const map = BIOME_FOES[Bg.idx].names || {};
          out.names[f] = Object.keys(map).every(k => foeNameOf(k) === map[k])
            && (!map.bat ? foeNameOf('bat') === 'Abyssal Creep' : true);
        }
        Bg.enter(21, true);
        out.name21 = [foeNameOf('mushroom'), foeNameOf('skeleton'), foeNameOf('bat')];
        // the milestone bosses keep their dedicated models, names, scales
        out.bosses = {};
        for (const f of [5, 10, 20, 30, 40, 100, 120]) {
          Run.floor = f; Run.enemies.length = 0;
          spawnBoss();
          const b = Run.enemies[0];
          out.bosses[f] = { name: b.bname, sprite: b.sprite, scale: b.scale,
                            zone: !!b.zone, major: !!b.major };
        }
        const BOSSW = {
          5:   ['Floor 5 Tyrant', 'boss', 1.0, false, false],
          10:  ['The Gate Warden', 'bmaj1', 1.35, false, true],
          20:  ['Tyrant of the Sunless Gate', 'boss', 1.75, true, false],
          30:  ['The Spore Monarch', 'bmaj2', 1.35, false, true],
          40:  ['Fungal Colossus', 'bzone2', 1.75, true, false],
          100: ['Void Tyrant', 'bzone5', 1.75, true, false],
          120: ['Abyssal Sovereign', 'bzone6', 1.75, true, false],
        };
        out.bossesOk = Object.keys(BOSSW).every(f => { const b = out.bosses[f], w = BOSSW[f];
          return b.name === w[0] && b.sprite === w[1] && b.scale === w[2]
              && b.zone === w[3] && b.major === w[4]; });
        // the elite champion: the band's art, orc chassis, never flies
        Run.floor = 21; Run.enemies.length = 0;
        spawnEnemy('bat', true);
        out.elite = { art: Run.enemies[0].sprite === BIOME_ELITES[1].art,
                      fly: Run.enemies[0].fly === false,
                      type: Run.enemies[0].type === 'orc' };
        out.eliteNames = [1, 21, 41, 61, 81, 101].map(f => eliteNameOf(f));
        window.logLine = log;
        return out;
    })()""")
    y10_ok = (all(y10['fly']) and all(y10['sprites'].values()) and all(y10['names'].values())
              and y10['name21'] == ['Sporeback Brute', 'Rotshambler', 'Sporebat']
              and y10['bossesOk'] and all(y10['elite'].values())
              and y10['eliteNames'] == ['Nightstalker', 'Shrieker Matriarch', 'Hoarfrost Cyclops',
                                        'Kiln Pyromancer', 'Null Watcher', 'Abyssal Ettin']
              and not errsY10)
    record('Y10 (RPT0.4) the live foe identity: through the real spawnEnemy/spawnBoss paths every band\'s foes wear their mobs.yaml models (floor 1 keeps the 3D bodies, 21/41/61/81/101 field myc-cadaver-sporebat … dbones-stroll-thound), foeNameOf flavor-names each depth (floor 21 says Sporeback Brute/Rotshambler/Sporebat), the fly contract rides the chassis data (bat hovers, elites never fly), elites wear the champion art on the orc chassis, and the milestone bosses keep their dedicated models, names and scales (everyday 1.0 / Major 1.35 / Zone 1.75 — Gate Warden bmaj1, Minotaur Chieftain boss, Spore Monarch bmaj2, Fungal Colossus bzone2, Void Tyrant bzone5, Abyssal Sovereign bzone6)',
           y10_ok, f"fly={y10['fly']} sprites={list(y10['sprites'].values())} "
                  f"names={list(y10['names'].values())} name21={y10['name21']} "
                  f"bossesOk={y10['bossesOk']} elite={y10['elite']} eliteNames={y10['eliteNames']} "
                  f"errors={errsY10[:3]}")
    pageY10.close()

    # ── Y11 (RPT0.5) the frozen sprite catalog ──────────────────────
    # The acceptance criterion is "all sprite references resolve" and the
    # RPT0 freeze rule: the payload rebuilds the exact shipped ANIMS table
    # (48 families / 149 clips — counts, rates, offsets; the flick rename
    # is the one documented id change), the models are the runtime ids'
    # legacy pack prefixes, every anim frame loads, the statics catalog is
    # closed against the pack, and mobs.yaml's facing declarations agree
    # with the families.
    pageY11, errsY11 = fresh_page(ctx)
    y11 = pageY11.evaluate("""(() => {
        const out = {};
        const F = SPRITES.families, M = SPRITES.models;
        out.counts = [Object.keys(F).length, Object.keys(ANIMS).length,
                      Object.keys(M).length, SPRITES.statics.length];
        // the frozen table — spot checks across every family shape
        const clip = (f, c) => (F[f] && F[f].clips[c]) || null;
        out.frozen = [
          JSON.stringify(clip('player','idle')) === '{"frames":15,"fps":7,"first":1}',
          JSON.stringify(clip('player','attack')) === '{"frames":13,"fps":26,"first":10}',
          JSON.stringify(clip('player','move')) === '{"frames":8,"fps":10,"first":1}',
          JSON.stringify(clip('bat','idle')) === '{"frames":8,"fps":10,"first":1}',
          JSON.stringify(clip('bat','death')) === '{"frames":4,"fps":8,"first":1}',
          JSON.stringify(clip('boss','hurt')) === '{"frames":3,"fps":10,"first":1}',
          JSON.stringify(clip('myc','death')) === '{"frames":4,"fps":7,"first":1}',
          JSON.stringify(clip('dbones','walk')) === '{"frames":6,"fps":10,"first":1}',
          JSON.stringify(clip('vamp','death')) === '{"frames":6,"fps":7,"first":1}',
          JSON.stringify(clip('bzone5','walk')) === '{"frames":6,"fps":10,"first":1}',
          JSON.stringify(clip('flame','flick')) === '{"frames":6,"fps":11,"first":1}',
          JSON.stringify(clip('candle','flick')) === '{"frames":6,"fps":8,"first":1}',
        ];
        // the ANIMS rows the renderer reads: [prefix, frames, fps, off]
        out.anims = [
          JSON.stringify(ANIMS['player_attack']) === '["player_attack",13,26,10]',
          JSON.stringify(ANIMS['flame_flick']) === '["flame",6,11,1]',
          JSON.stringify(ANIMS['bat_idle']) === '["bat_idle",8,10,1]',
          JSON.stringify(ANIMS['king_attack']) === '["king_attack",12,16,1]',
        ];
        // every anim's full frame range loads in the page
        out.framesLoad = Object.keys(ANIMS).every(id => {
          const a = ANIMS[id];
          for (let i = a[3]; i < a[3] + a[1]; i++)
            if (!SPR[`${a[0]}_${i}`]) return false;
          return true;
        });
        // the party bindings: runtime ids -> legacy pack prefixes
        out.models = JSON.stringify(M) ===
          '{"hero":{"family":"player"},"king":{"family":"king"},"archer":{"family":"archer"},' +
          '"cleric":{"family":"bard"},"mage":{"family":"mage"},"engineer":{"family":"engi"},' +
          '"wolf":{"family":"wolf"},"golem":{"family":"golem"},"phantom":{"family":"pet"}}';
        // the statics catalog is closed against the pack
        const statics = new Set(SPRITES.statics);
        const claimRx = /^([a-z0-9]+)_(idle|walk|hurt|death|attack|move)_(\\d+)$/;
        const flickFams = Object.keys(F).filter(f => F[f].clips.flick);
        const undeclared = [];
        for (const k of Object.keys(ASSETS.sprites)) {
          const m = k.match(claimRx);
          if (m) continue;
          if (flickFams.some(f => k.startsWith(f + '_') && /^\\d+$/.test(k.slice(f.length + 1)))) continue;
          if (!statics.has(k)) undeclared.push(k);
        }
        out.staticsClosed = undeclared.length === 0 && SPRITES.statics.every(k => ASSETS.sprites[k]);
        out.staticSpot = ['chest_idle', 'level_band5', 'arrow', 'gold_bag'].every(k => statics.has(k));
        // mobs.yaml's facing declarations agree with the families
        out.facingAgree = true;
        for (const [cid, ch] of Object.entries(MOBS.chassis)) {
          if (ch.category === 'mimic') continue;
          if (F[ch.sprite].facing !== ch.facing) out.facingAgree = false;
        }
        for (const band of MOBS.bands) {
          for (const v of Object.values(band.foes))
            if (F[v.sprite].facing !== v.facing) out.facingAgree = false;
          if (F[band.elite.art].facing !== band.elite.facing) out.facingAgree = false;
          if (!F[band.boss.majorArt] || !F[band.boss.zoneArt]) out.facingAgree = false;
        }
        return out;
    })()""")
    y11_ok = (y11['counts'] == [48, 149, 9, 28] and all(y11['frozen']) and all(y11['anims'])
              and y11['framesLoad'] and y11['models'] and y11['staticsClosed']
              and y11['staticSpot'] and y11['facingAgree'] and not errsY11)
    record('Y11 (RPT0.5) the frozen sprite catalog: the payload rebuilds the exact shipped ANIMS table (48 families, 149 clips — the hero attack\'s frames 10-22, the pixel rosters, the full strips, the boss shapes, the flame/candle flickers under their documented flick clip), the nine party bindings are the runtime ids over their legacy pack prefixes (hero->player, cleric->bard, phantom->pet), every anim\'s full frame range loads in the page, the 28 statics are closed against the pack, and every family mobs.yaml names declares its facing in agreement',
           y11_ok, f"counts={y11['counts']} frozen={y11['frozen']} anims={y11['anims']} "
                  f"framesLoad={y11['framesLoad']} models={y11['models']} "
                  f"staticsClosed={y11['staticsClosed']} facingAgree={y11['facingAgree']} "
                  f"errors={errsY11[:3]}")
    pageY11.close()

    # ── Y12 (RPT0.5) the live model identity ───────────────────────
    # The acceptance criteria are "changing the sprite location changes
    # the sprite" (the models binding drives every draw lookup) and "no
    # unintended mirroring" (facing only mirrors when the family declares
    # it; on the shipped data every foe family draws west, the party east).
    pageY12, errsY12 = fresh_page(ctx)
    y12 = pageY12.evaluate("""(() => {
        const out = {};
        RT.time.freeze(); Meta.settings.tutorial = false; startRun();
        // frameOf walks the payload math: the offset clip, the flick fixtures
        out.frameMath = [
          frameOf('player_attack', 0.5) === SPR.player_attack_10,
          frameOf('player_attack', 0.04) === SPR.player_attack_11,
          frameOf('flame_flick', 0.09) === SPR.flame_1,
          frameOf('candle_flick', 0.25) === SPR.candle_3,
          frameOf('bat_idle', 0.15) === SPR.bat_idle_2,
        ];
        // the hero binding + the charged pose (attack clip frame 4: first+3)
        const hfam = partyFam('hero');
        out.hero = [hfam === 'player',
                    SPR[hfam + '_attack_' + (ANIMS[hfam + '_attack'][3] + 3)] === SPR.player_attack_13,
                    frameOf(hfam + '_idle', 0) === SPR.player_idle_1];
        // the party families resolve through the models map
        out.party = [partyFam('cleric') === 'bard', partyFam('engineer') === 'engi',
                     partyFam('wolf') === 'wolf', partyFam('golem') === 'golem',
                     partyFam('phantom') === 'pet', partyFam('king') === 'king',
                     partyFam('archer') === 'archer', partyFam('mage') === 'mage'];
        out.partyFrames = [frameOf('bard_attack', 0.05) === SPR.bard_attack_1,
                           frameOf('wolf_idle', 0.1) === SPR.wolf_idle_1,
                           frameOf('pet_attack', 0.1) === SPR.pet_attack_2];
        // the companion slot falls back to the phantom family when unset
        Run.raid.petType = null;
        const famNull = partyFam(Run.raid.petType || 'phantom');
        out.petFallback = famNull === 'pet';
        // nothing mirrors on the shipped data: every foe family the game
        // can field is west, every party family is east
        const foeFams = new Set();
        for (const ch of Object.values(MOBS.chassis))
          if (ch.category !== 'mimic') foeFams.add(ch.sprite);
        for (const band of MOBS.bands) {
          for (const v of Object.values(band.foes)) foeFams.add(v.sprite);
          foeFams.add(band.boss.majorArt); foeFams.add(band.boss.zoneArt);
          foeFams.add(band.elite.art);
        }
        // RPT0.7: the nine east-facing 2D packs (the Void roster + every elite
        // champion) mirror at draw time; every other foe family stays west
        const EAST9 = new Set(['wskull','nwisp','dspawn','vamp','shriek','cyclops','pyro','owatcher','ettin']);
        out.foeFacing = [...foeFams].every(f => EAST9.has(f) ? famFacing(f) === 'east' : famFacing(f) === 'west');
        out.partyEast = ['player','king','archer','bard','mage','engi','pet','wolf','golem']
                        .every(f => famFacing(f) === 'east');
        // every static key loads (the closed catalog is live in the page)
        out.staticsLoad = SPRITES.statics.every(k => !!SPR[k]);
        return out;
    })()""")
    y12_ok = (all(y12['frameMath']) and all(y12['hero']) and all(y12['party'])
              and all(y12['partyFrames']) and y12['petFallback'] and y12['foeFacing']
              and y12['partyEast'] and y12['staticsLoad'] and not errsY12)
    record('Y12 (RPT0.5) the live model identity: frameOf walks the payload math (the hero attack\'s offset clip, the flame/candle flick fixtures), the charged pose resolves through the models binding to the attack clip\'s 4th frame (player_attack_13), every party family resolves through the models map on the real draw lookups (cleric->bard, engineer->engi, the companions; petType null falls back to the phantom), every foe family the game can field declares its true art direction — west unmirrored, or east among the nine RPT0.7 families (the Void roster + all six elite champions) that mirror at draw time — and every party family east, and every static key loads',
           y12_ok, f"frameMath={y12['frameMath']} hero={y12['hero']} party={y12['party']} "
                  f"partyFrames={y12['partyFrames']} petFallback={y12['petFallback']} "
                  f"foeFacing={y12['foeFacing']} partyEast={y12['partyEast']} "
                  f"staticsLoad={y12['staticsLoad']} errors={errsY12[:3]}")
    pageY12.close()

    # ── Y13 (RPT0.6) the whole-reconstruction legacy save ───────────────
    # The plan's final phase protects saves: ONE save in the PRE-reconstruction
    # shape (the v26.12.29-PT1 meta — no dmProgress, the keys PT1 wrote) carries
    # state across every migrated family at once — perks (enhancements),
    # trophies (biomes+mobs), the tavern's next-run buff (dm town_buffs),
    # attributes — and boots through the real path into the current build with
    # every system reading its YAML values live.
    ctxY13 = browser.new_context(viewport={'width': 1280, 'height': 720})
    ctxY13.add_init_script("""(() => {
        const meta = { renown: 42, wallet: 300,
                       perks: { quickdraw: 2, hardened: 1 },
                       trophies: { zone_0: 1, major_1: 2 }, ventures: {},
                       nextRunBuffs: ['lucky'],
                       stats: { totalRuns: 5 },
                       attrs: { STR: 18, DEX: 10, CON: 10, CHA: 10, granted: 8, nextMilestone: 4, built: true } };
        localStorage.setItem('critical_elements_rogue_v1',
            JSON.stringify({ v: 1, savedAt: Date.now(), meta, run: null }));
    })();""")
    pageY13, errsY13 = fresh_page(ctxY13)
    y13 = pageY13.evaluate("""(() => {
        const out = { perks: JSON.stringify(Meta.perks), trophies: JSON.stringify(Meta.trophies),
                      dmDefault: Meta.dmProgress, version: GAME.version };
        Meta.settings.tutorial = false;
        RT.reset(); RT.time.freeze(); RT.rng.fixed(0.5);   // reset FIRST — it restores time+rng
        startRun();                     // the real boot reads the legacy save
        out.allySpeed = Run.calc.allySpeed;          // quickdraw 2 -> 1 + 0.25 x 2 = 1.5
        out.tavernBuff = (Run.buffs[0] || {});        // 'lucky' -> Keeper's Respect, +1 crit range
        out.critT = Run.calc.critT;                   // 20 -> 19 (the buff widens the crit range)
        // the band + its roster live (biomes + mobs payloads)
        Run.floor = 21; Run.phase = 1; beginPhase();
        Bg.enter(21);
        out.band = Bg.cur().name;
        out.wave = Run.queue.map(q => q.type);
        out.roster = BIOME_FOES[1].names;
        // the boss identities the trophies key by index (mobs payload)
        out.trophyNames = [BIOME_BOSSES[0].zone, BIOME_BOSSES[1].major];
        // the DM tale resolves through the modal on this run (dm payload)
        UI.dmEvent(DM_INTERVENTIONS[0]); RT.dice.queue(20);
        return out;
    })()""")
    pageY13.wait_for_timeout(300)
    pageY13.click('[data-choice]')
    pageY13.wait_for_timeout(900)
    y13b = pageY13.evaluate("""(() => {
        const res = document.getElementById('dm-result').innerText;
        document.getElementById('dm-continue').click();
        return { success: res.includes('SUCCESS'), gold: Run.gold,
                 flavor: res.includes('You ghost between the coin-heaps') };
    })()""")
    y13_ok = (y13['perks'] == '{"quickdraw":2,"hardened":1}'
              and json.loads(y13['trophies']) == {'zone_0': 1, 'major_1': 2}
              and y13['dmDefault'] == 0
              and abs(y13['allySpeed'] - 1.5) < 1e-9
              and y13['tavernBuff'].get('id') == 'lucky' and y13['tavernBuff'].get('critPlus') == 1
              and y13['critT'] == 19
              and y13['band'] == 'The Fungal Hollows'
              and y13['roster'].get('mushroom') == 'Sporeback Brute'
              and y13['trophyNames'] == ['Tyrant of the Sunless Gate', 'The Spore Monarch']
              and y13b['success'] and y13b['flavor'] and not errsY13)
    record('Y13 (RPT0.6) the whole-reconstruction legacy save: a pre-RPT0.1-shape save (perks {quickdraw:2,hardened:1}, trophies {zone_0,major_1}, the tavern buff [lucky], STR 18 — no dmProgress key) boots through the real path; quickdraw 2 reads the YAML ranks (ally speed 1.5×), Keeper\'s Respect applies through the dm town_buff vocabulary (critPlus 1 — the crit threshold drops 20 to 19, recalc honors it), dmProgress adopts its default 0, the floor-21 wave fields the Fungal Hollows roster (Sporeback Brute) from the biomes+mobs payloads, the trophy indexes read the mobs.yaml boss identities (Tyrant of the Sunless Gate / The Spore Monarch), and the DM modal resolves on this run with its flavor line — one save, every family',
           y13_ok, f"y13={json.dumps(y13, default=str)[:260]} b={json.dumps(y13b)[:120]} errors={errsY13[:3]}")
    pageY13.close()
    ctxY13.close()

    # ── Y14 (RPT0.6) the deterministic cross-build delve ────────────────
    # The reconstruction's capstone proof: the SAME scripted delve — same
    # forced dice, the same fixed rng, the same frozen-clock swings — runs on
    # the PRE-reconstruction build (the v26.12.29-PT1 archive) and on this
    # release, and every state snapshot must match: wave composition and foe
    # stats, click-combat outcomes and gold, the boss identity, the band
    # switch, the draft, the DM resolution and the retreat's renown. Any
    # migrated formula that drifted would surface here as a divergence.
    pt1 = os.path.join(os.path.dirname(os.path.abspath(BUILD)) if os.path.basename(BUILD) == 'index.html' else os.path.dirname(os.path.abspath(BUILD)),
                       'version', 'v26.12.29-PT1', 'index.html')
    if not os.path.isfile(pt1):
        record('Y14 (RPT0.6) the deterministic cross-build delve', False,
               f'the pre-reconstruction archive is missing at {pt1}')
    else:
        def page_for(ctx, path):
            p = ctx.new_page()
            e = []
            p.on('console', lambda m: e.append(m.text) if m.type == 'error' else None)
            p.on('pageerror', lambda ex: e.append(str(ex)))
            try:
                p.goto('file://' + os.path.abspath(path), wait_until='domcontentloaded')
            except PWTimeoutError:
                p.goto('file://' + os.path.abspath(path), wait_until='domcontentloaded', timeout=60000)
            p.wait_for_timeout(900)
            return p, e

        def delve(page):
            """One deterministic delve; returns the state snapshots."""
            a = page.evaluate("""(() => {
                Meta.settings.tutorial = false;
                RT.reset(); RT.time.freeze(); RT.rng.fixed(0.5);   // reset FIRST — it restores time+rng
                startRun();
                // the delve drives phases manually — neutralize dmGate so no stray
                // real-time phase timer can open a modal mid-probe on either build
                dmGate = function () {};
                for (let i = 0; i < 25; i++) updateRun(0.1);      // let the wave's spawn delays fire
                const enc = (typeof DM_INTERVENTIONS !== 'undefined') ? DM_INTERVENTIONS : ENCOUNTERS;
                return { clickBase: Run.calc.clickBase, heroHp: Run.hero.hp,
                         wave: Run.enemies.map(e => [e.type, e.hp, e.sprite]),
                         band: Bg.cur().name, nTales: enc.length };
            })()""")
            # 15 frozen-clock quick swings — real pointer events, real pipeline.
            # The rAF loop is PAUSED for the swings: frame() integrates on the
            # rAF timestamp (REAL time), so on a loaded machine the world keeps
            # moving between the dispatches and the dying bat's coin can land
            # before snapshot B (one in-gate run measured gold 1 vs 0 — the
            # coin magnet won a real-time race the check never meant to run).
            # With rAF parked, the dive's own pumps are the only sim driver on
            # BOTH builds — the deterministic delve the check was designed as.
            page.evaluate("window.__rAF = requestAnimationFrame; window.__kept = []; "
                          "requestAnimationFrame = cb => { window.__kept.push(cb); return 0; };")
            for _ in range(15):
                page.mouse.down()
                page.evaluate("RT.time.travel(200); for (let i = 0; i < 4; i++) updateRun(0.05);")
                page.mouse.up()
            # snapshot B is read while rAF is still parked — the resume's real
            # frames would otherwise race the corpse cleanup (deathT 0.80 is one
            # frame away from removal) on whatever the machine's timing is
            b = page.evaluate("""(() => ({
                gold: Run.gold, hp: Run.hero.hp, clicks: Run.clickCount,
                alive: Run.enemies.filter(e => !e.dead).length,
                kills: Run.enemies.filter(e => e.dead).length }))()""")
            page.evaluate("requestAnimationFrame = window.__rAF; requestAnimationFrame(frame);")
            # the floor-20 zone boss (identity + the milestone formulas)
            c = page.evaluate("""(() => {
                Run.floor = 20; Run.phase = 10; beginPhase();
                for (let i = 0; i < 25; i++) updateRun(0.1);      // let the boss spawn fire
                const e = Run.enemies[0];
                return { name: bossNameOf(20), hp: e.hp, sprite: e.sprite,
                         zone: e.zone, scale: e.scale }; })()""")
            # the band switch at 21 + its roster
            d = page.evaluate("""(() => {
                Run.floor = 21; Run.phase = 1; beginPhase();
                Bg.enter(21);
                for (let i = 0; i < 25; i++) updateRun(0.1);      // let the wave's spawn delays fire
                return { bi: Bg.biomeOf(21), band: Bg.cur().name, art: Bg.cur().art || 'level',
                         fx: Bg.cur().fx, wave: Run.enemies.map(e => [e.type, e.hp]) };
            })()""")
            # a forced draft through the real handler (titan first)
            e_ = page.evaluate("""(() => { UI.draft([augById('titan'), augById('tempo')]); return true; })()""")
            page.click('[data-draft="0"]')
            page.wait_for_timeout(700)
            page.evaluate("if (UI.modalOpen) UI.closeModal();")
            e_snap = page.evaluate("""(() => ({ augs: Run.augments.join(','),
                                                clickBase: Run.calc.clickBase }))()""")
            # the DM tale, forced, won with a queued natural 20
            page.evaluate("""(() => {
                const enc = (typeof DM_INTERVENTIONS !== 'undefined') ? DM_INTERVENTIONS : ENCOUNTERS;
                UI.dmEvent(enc[0]); RT.dice.queue(20); })()""")
            page.wait_for_timeout(250)
            page.click('[data-choice]')
            page.wait_for_timeout(900)
            f = page.evaluate("""(() => ({
                result: ((document.getElementById('dm-result') || {}).innerText || '').split('\\n')[0],
                gold: Run.gold, buffs: Run.buffs.map(x => x.id).join(',') }))()""")
            page.evaluate("document.getElementById('dm-continue').click();")
            page.wait_for_timeout(400)
            # the retreat banks the run
            g = page.evaluate("""(() => {
                const r0 = Meta.renown, w0 = Meta.wallet;
                runEnd('retreat');
                return { renown: Meta.renown - r0, wallet: Meta.wallet - w0,
                         trophies: Object.keys(Meta.trophies).sort().join(','),
                         legend: +(Meta.stats.legend || 0).toFixed(4) }; })()""")
            return {'A': a, 'B': b, 'C': c, 'D': d, 'E': e_snap, 'F': f, 'G': g}

        pageOld, errsOld = page_for(ctx, pt1)
        pageNew, errsNew = page_for(ctx, BUILD)
        dOld, dNew = delve(pageOld), delve(pageNew)
        diffs = [k for k in dOld if json.dumps(dOld[k], sort_keys=True, default=str)
                 != json.dumps(dNew[k], sort_keys=True, default=str)]
        y14_ok = (not diffs and not errsOld and not errsNew)
        record('Y14 (RPT0.6) the deterministic cross-build delve: the SAME scripted delve — forced nat-20 dice, rng fixed at 0.5, fifteen frozen-clock quick swings — runs on the pre-reconstruction v26.12.29-PT1 archive and on this release, and every snapshot matches: the opening wave\'s composition and foe stats, the click-combat outcomes (gold, hero hp, accepted swings, kills), the floor-20 zone boss (name, HP formula, model, scale), the floor-21 band switch and its roster, the forced titan draft (augments + click damage), the DM tale won through the real roll (gold, result), and the retreat\'s renown/wallet/trophies — the whole reconstruction leaves the shipped trajectory byte-identical',
               y14_ok,
               f"diverging snapshots: {diffs or 'none'} · old={json.dumps(dOld, default=str)[:220]} · new={json.dumps(dNew, default=str)[:220]} · errors old/new: {len(errsOld)}/{len(errsNew)}")
        pageOld.close()
        pageNew.close()

    # ── Y15 (RPT0.7) the east-family mirror RENDERS ─────────────────────
    # The RPT0.6.1 bug class: facing can be declared in the YAML while the
    # game never flips (a half-flip the build refuses, or a build never
    # run). The data checks prove the declarations; this check proves the
    # DRAW — a render pass with east families on screen calls ctx.scale(-1,1)
    # around their sprites (the mirror), and a west-only scene never does.
    pageY15, errsY15 = fresh_page(ctx)
    y15 = pageY15.evaluate("""(() => {
        const out = {};
        Meta.settings.tutorial = false;
        RT.reset(); RT.time.freeze(); RT.rng.fixed(0.5);
        startRun();
        // a west-only scene: the Frozen Hollows roster (all west packs)
        Run.floor = 41; Run.phase = 1; beginPhase(); Bg.enter(41);
        for (let i = 0; i < 25; i++) updateRun(0.1);
        const spy = [];
        const orig = ctx.scale.bind(ctx);
        ctx.scale = (x, y) => { spy.push(Math.round(x * 10) / 10); return orig(x, y); };
        render(0.016);
        out.westScene = spy.filter(x => x === -1).length;   // no mirror expected
        // an east-family scene: the Void Sanctum roster + its champion
        Run.floor = 81; Run.phase = 1; beginPhase(); Bg.enter(81);
        for (let i = 0; i < 25; i++) updateRun(0.1);
        Run.enemies[0].elite = true; Run.enemies[0].sprite = 'owatcher';
        render(0.016);
        ctx.scale = orig;
        out.eastScene = spy.filter(x => x === -1).length;   // the mirror fires
        // and the nine east families + only them
        const EAST9 = ['wskull','nwisp','dspawn','vamp','shriek','cyclops','pyro','owatcher','ettin'];
        out.nineEast = EAST9.every(f => famFacing(f) === 'east');
        const foes = new Set();
        for (const ch of Object.values(MOBS.chassis)) if (ch.category !== 'mimic') foes.add(ch.sprite);
        for (const band of MOBS.bands) { for (const v of Object.values(band.foes)) foes.add(v.sprite);
          foes.add(band.boss.majorArt); foes.add(band.boss.zoneArt); foes.add(band.elite.art); }
        out.restWest = [...foes].filter(f => !EAST9.includes(f) && famFacing(f) !== 'west');
        return out;
    })()""")
    y15_ok = (y15['westScene'] == 0 and y15['eastScene'] >= 2 and y15['nineEast']
              and not y15['restWest'] and not errsY15)
    record('Y15 (RPT0.7) the east-family mirror renders: a west-only scene (the Frozen Hollows roster) never calls the mirror transform, a scene with east families on screen (the Void Sanctum roster + its champion) calls ctx.scale(-1,1) around their sprites on the real render pass, and the nine east families (wskull/nwisp/dspawn + the six elite champions) — and only they — declare east',
           y15_ok, f"west={y15['westScene']} east={y15['eastScene']} nineEast={y15['nineEast']} restWest={y15['restWest']} errors={errsY15[:3]}")
    pageY15.close()

    # ── Y16 (v26.12.31-DEV-PT0.1) the dev update ──────────────────────
    pageY16, errsY16 = fresh_page(ctx)
    card = pageY16.evaluate("""(() => {
        UI.renderTab('settings');
        return { con: !!document.getElementById('dev-console'), perf: !!document.getElementById('dev-perf') };
    })()""")
    modal = pageY16.evaluate("""(() => {
        document.getElementById('dev-console').click();
        const box = document.getElementById('devlog-lines');
        const text = box ? box.textContent : '';
        return { open: !!box, vers: text.includes('booted — dev tools ready') && text.includes(GAME.version) };
    })()""")
    pageY16.evaluate("UI.closeModal()")
    overlay = pageY16.evaluate("""(() => {
        DEV.perfToggle();
        const el = document.getElementById('dev-perf-overlay');
        const shown = !!el && el.style.display !== 'none' && parseFloat(el.style.opacity) < 1;
        const top = !!el && el.style.zIndex === '99999';
        DEV.perfToggle();
        const gone = document.getElementById('dev-perf-overlay').style.display === 'none';
        return { shown, top, gone };
    })()""")
    errs_before_probe = list(errsY16)          # the deliberate probe error below must not count against the page
    graceful = pageY16.evaluate("""(() => {
        const before = DEVLOG.all().filter(l => l.level === 'warning').length;
        const foe = foeChassisOf('nope_such_foe');
        const frame = (() => { try { frameOf('nope_family_idle', 1); return true; } catch (e) { return false; } })();
        const stat = devStat(NaN, 'probe');
        const warned = DEVLOG.all().filter(l => l.level === 'warning').length > before;
        window.dispatchEvent(new ErrorEvent('error', { message: 'y16 probe' }));
        const hooked = DEVLOG.all().some(l => l.level === 'error' && l.msg.includes('y16 probe'));
        return { foeBat: !!foe && foe === FOES.bat, frame: frame, stat: stat, warned: warned, hooked: hooked };
    })()""")
    y16_ok = (card['con'] and card['perf'] and modal['open'] and modal['vers']
              and overlay['shown'] and overlay['top'] and overlay['gone']
              and graceful['foeBat'] and graceful['frame'] and graceful['stat'] == 1
              and graceful['warned'] and graceful['hooked'] and not errs_before_probe)
    record('Y16 (DEV-PT0.1) the dev update: Options carries the Dev card; the console opens with the boot version line; the perf overlay toggles on as a translucent top-layer element and off; graceful lookups degrade (unknown foe id → the bat chassis + a logged warning, a missing clip draws fallback frames without throwing, NaN stats clamp to 1) and the window error hook captures page errors',
           y16_ok, f"card={card} modal={modal} overlay={overlay} graceful={graceful} errors={errs_before_probe[:3]}")
    pageY16.close()

    # ── Y17 (v26.12.31-DEV-PT0.2) the Delve menu-bar fix ───────────────
    # The triaged raw note: "Menu Bar not visible in Delve in desktop view
    # after update, Mobile View is unaffected." Root cause — layoutMenuBar()
    # hid the whole bar whenever the letterboxed 16:9 stage left < 54 px of
    # left margin, i.e. EVERY ≤16:9 desktop (1920×1080, 1440×900, 1366×768…):
    # mid-delve there was no path to Retreat, Mute, Options or the town
    # peeks. Now the in-run bar COLLAPSES to a slim flush-left handle (the
    # delve slot) instead of vanishing: hover expands the compact form and
    # clicks act; a first tap only expands (sticky .open) and a click
    # outside re-collapses it. Portrait, the full town and wide margins
    # keep their exact old stories (N4/N5/T7 pin those). One context, one
    # page, four viewport switches — the bar re-layouts on resize.
    ctx17 = browser.new_context(viewport={'width': 1920, 'height': 1080})
    page17, errs17 = fresh_page(ctx17)
    page17.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.floor = 4; Run.gold = 321; Run.kills = 9; Run.phase = 2;
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        if (Run.enemies[0]) { Run.enemies[0].x = 300; Run.enemies[0].hp = 9999; }
        Run.snapshotOk = false;
        layoutMenuBar();
        return true;
    })()""")
    d1080 = page17.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const handle = document.querySelector('#menu-bar [data-mb="delve"]');
        const options = document.querySelector('#menu-bar [data-mb="options"]');
        const fr = document.getElementById('frame').getBoundingClientRect();
        const br = bar.getBoundingClientRect(), hr = handle.getBoundingClientRect(), or_ = options.getBoundingClientRect();
        return { shown: !bar.classList.contains('hidden'),
                 collapsed: bar.classList.contains('collapsed'),
                 flushLeft: Math.round(br.x) === 0,
                 w: Math.round(br.width),
                 handleVisible: hr.width > 0 && hr.height > 0,
                 optionsHidden: or_.width === 0 && or_.height === 0,
                 margin: Math.round(fr.left) };
    })()""")
    # real-mouse story: hover expands, the slot click ARMS RETREAT (the :hover
    # is set, so the click acts — a trusted tap without hover would only
    # expand), a click away folds it, and Options opens from the expanded bar
    page17.hover('#menu-bar')
    hover17 = page17.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const br = bar.getBoundingClientRect();
        const opts = document.querySelector('#menu-bar [data-mb="options"]').getBoundingClientRect();
        return { w: Math.round(br.width), allShown: opts.width > 0 };
    })()""")
    page17.click('#menu-bar [data-mb="delve"]')
    arm17 = page17.evaluate("(() => { const s = document.querySelector('#menu-bar [data-mb=\"delve\"]'); return { armed: !!s.dataset.armed }; })()")
    page17.mouse.click(1500, 200)                    # away from the bar → hover gone, folds
    outside17 = page17.evaluate("(() => { const b = document.getElementById('menu-bar'); const br = b.getBoundingClientRect(); return { open: b.classList.contains('open'), w: Math.round(br.width) }; })()")
    page17.hover('#menu-bar')
    page17.click('#menu-bar [data-mb="options"]')
    opts17 = page17.evaluate("(() => { const v = document.querySelector('.modal-veil'); const open = !!v; if (open) UI.closeModal(); return { open }; })()")
    # 1920×940 (124 px margin) — the normal full bar, unchanged
    page17.set_viewport_size({'width': 1920, 'height': 940})
    page17.wait_for_timeout(400)
    d940 = page17.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const br = bar.getBoundingClientRect();
        const fr = document.getElementById('frame').getBoundingClientRect();
        return { shown: !bar.classList.contains('hidden'), collapsed: bar.classList.contains('collapsed'),
                 w: Math.round(br.width), noOverlap: br.x + br.width <= fr.x + 1, margin: Math.round(fr.x) };
    })()""")
    # 912×412 Android landscape — the shipped bar, unchanged (N4's story)
    page17.set_viewport_size({'width': 912, 'height': 412})
    page17.wait_for_timeout(400)
    d912 = page17.evaluate("""(() => {
        const bar = document.getElementById('menu-bar');
        const br = bar.getBoundingClientRect();
        return { shown: !bar.classList.contains('hidden'), collapsed: bar.classList.contains('collapsed'),
                 w: Math.round(br.width) };
    })()""")
    # 412×915 portrait — hidden by design (N5's story)
    page17.set_viewport_size({'width': 412, 'height': 915})
    page17.wait_for_timeout(400)
    d412 = page17.evaluate("document.getElementById('menu-bar').classList.contains('hidden')")
    page17.close(); ctx17.close()
    y17_ok = (d1080['shown'] and d1080['collapsed'] and d1080['flushLeft'] and d1080['w'] == 14
              and d1080['handleVisible'] and d1080['optionsHidden'] and d1080['margin'] == 0
              and hover17['w'] == 40 and hover17['allShown']
              and arm17['armed']
              and (not outside17['open']) and outside17['w'] == 14
              and opts17['open']
              and d940['shown'] and not d940['collapsed'] and d940['w'] == 46 and d940['noOverlap'] and d940['margin'] >= 54
              and d912['shown'] and not d912['collapsed'] and d912['w'] == 46
              and d412
              and not errs17)
    record('Y17 (DEV-PT0.2) the Delve menu-bar fix: at 1920×1080 mid-delve the bar COLLAPSES to a 14 px flush-left handle (margin 0 px — the old rule hid it), hover expands the compact 40 px form, a real-mouse click on the slot ARMS RETREAT, a click away re-collapses it, and Options opens from the expanded bar; at 1920×940 nothing changes (the full 46 px bar, no overlap), at 912×412 nothing changes (the shipped landscape bar), and portrait 412×915 still hides by design',
           y17_ok, f"1080={d1080} hover={hover17} arm={arm17} outside={outside17} opts={opts17} 940={d940} 912={d912} portraitHidden={d412} errors={errs17[:3]}")

    # ── Y18 (v26.12.31-DEV-RPT0.3) pack closure ────────────────────────
    # Dev-RPT0.3 pins the asset pipeline's integrity on the exact release
    # file: pack keys == manifest keys == catalog references — the closed
    # catalog stays closed. The embedded pack ([SEC-13], generated from
    # settings/graphics.yaml + settings/audio.yaml at build) is compared
    # key-for-key and size-for-size against the manifests (every base64
    # value must be exactly the length its manifest file size encodes),
    # the sprite catalog (families' computed frame keys + the declared
    # statics) must close over the manifest's keys exactly, every
    # mobs.yaml art reference must resolve, every pooled chassis must
    # carry its die_<id> cue — and the live page proves the runtime
    # loads precisely those keys. The YAML readers are the harness's own
    # (no build.py import — a second, independent set of eyes).
    root18 = os.path.dirname(os.path.abspath(BUILD))
    rel18 = open(BUILD, encoding='utf-8').read()
    m18 = re.search(r'^window\.ASSETS = (\{.*\});$', rel18, re.M)
    pack18 = json.loads(m18.group(1)) if m18 else {}
    spr_keys18 = list(pack18.get('sprites', {}))
    aud_keys18 = list(pack18.get('audio', {}))

    def _man18(path):
        out, cur = {}, None
        for ln in open(os.path.join(root18, path), encoding='utf-8'):
            km = re.match(r'^  ([a-z0-9_]+):\s*$', ln)
            fm = re.match(r"^    ([a-z0-9_]+): (?:'([^']*)'|(-?[0-9]+(?:\.[0-9]+)?))", ln)
            if km:
                cur = km.group(1); out[cur] = {}
            elif cur is not None and fm:
                out[cur][fm.group(1)] = fm.group(3) if fm.group(3) is not None else fm.group(2)
        return out
    gfx18 = _man18('settings/graphics.yaml')
    aud18 = _man18('settings/audio.yaml')
    # 1. pack keys == manifest keys, in pack order
    same_gfx18 = spr_keys18 == list(gfx18)
    same_aud18 = aud_keys18 == list(aud18)
    # 2. every embedded value is exactly its manifest file's base64 length
    b64ok18 = True
    for keys18, man18, group18 in ((spr_keys18, gfx18, 'sprites'), (aud_keys18, aud18, 'audio')):
        for k18 in keys18:
            row18 = man18[k18]
            prefix18 = ('data:image/' if group18 == 'sprites' else 'data:audio/') + row18['format'] + ';base64,'
            want18 = 4 * -(-int(row18['size']) // 3) + len(prefix18)
            if len(pack18[group18][k18]) != want18:
                b64ok18 = False
                break
    # 3. the catalog closes over the manifest's sprite keys exactly
    sy18 = open(os.path.join(root18, 'settings', 'sprites.yaml'), encoding='utf-8').read()
    cat18, fam18 = set(), {}
    body18 = sy18[sy18.index('\nfamilies:'):sy18.index('\nmodels:')]
    for fm18 in re.finditer(r'^  ([a-z0-9_]+):\n((?:    .*\n)+)', body18, re.M):
        f18, b18 = fm18.group(1), fm18.group(2)
        fx18 = re.search(r"^    facing: '(\w+)'", b18, re.M)
        fam18[f18] = fx18.group(1) if fx18 else 'west'
        for cm18 in re.finditer(r'^    ([a-z_]+):\n((?:      .*\n)+)', b18, re.M):
            cb18 = cm18.group(2)
            fr18 = re.search(r'^      frames: (\d+)', cb18, re.M)
            if not fr18:
                continue
            fim18 = re.search(r'^      first: (\d+)', cb18, re.M)
            first18 = int(fim18.group(1)) if fim18 else 1
            pre18 = f18 if cm18.group(1) == 'flick' else f'{f18}_{cm18.group(1)}'
            for n18 in range(first18, first18 + int(fr18.group(1))):
                cat18.add(f'{pre18}_{n18}')
    stats18 = set(re.findall(r'^  ([a-z0-9_]+): true', sy18[sy18.index('\nstatics:'):], re.M))
    cat18 |= stats18
    closure18 = (cat18 == set(gfx18)) and not (cat18 - set(spr_keys18))
    # 4. every mobs.yaml art reference resolves — a declared family, a bare
    # static, or the static-states trio the Mimic's chest wears (the
    # build's own chest contract: chest_idle + chest_hurt +
    # chest_destroyed); the die rule holds for every pooled chassis
    my18 = open(os.path.join(root18, 'settings', 'mobs.yaml'), encoding='utf-8').read()
    art_refs18 = set(re.findall(r"^ +(?:sprite|major_art|zone_art|art): '([a-z0-9_]+)'", my18, re.M))
    def _art_ok18(r18):
        return (r18 in fam18 or r18 in stats18
                or (f'{r18}_idle' in stats18 and f'{r18}_hurt' in stats18
                    and f'{r18}_destroyed' in stats18))
    arts_ok18 = all(_art_ok18(r18) for r18 in art_refs18)
    pooled18 = [c18 for c18, body18b in re.findall(r'^  ([a-z0-9_]+):\n((?:    .*\n)+)',
                                                   my18[my18.index('\nchassis:'):my18.index('\nbands:')], re.M)
                if re.search(r"^    category: 'normal'", body18b, re.M)]
    die_ok18 = all(f'die_{c18}' in aud18 for c18 in pooled18)
    # 5. the live page loads precisely those keys
    ctx18 = browser.new_context(viewport={'width': 1280, 'height': 720})
    page18, errs18 = fresh_page(ctx18)
    live18 = page18.evaluate("(() => ({ s: Object.keys(window.ASSETS.sprites), a: Object.keys(window.ASSETS.audio) }))()")
    page18.close(); ctx18.close()
    live_ok18 = live18['s'] == spr_keys18 and live18['a'] == aud_keys18 and not errs18
    y18_ok = (same_gfx18 and same_aud18 and b64ok18 and closure18 and arts_ok18
              and die_ok18 and live_ok18 and len(spr_keys18) == 745 and len(aud_keys18) == 16)
    record('Y18 (DEV-RPT0.3) pack closure: pack keys == manifest keys == catalog references — the release\'s embedded pack (745 sprite keys + 16 cues) matches settings/graphics.yaml + settings/audio.yaml key-for-key in pack order, every base64 value is exactly its manifest file size\'s encoding, the catalog\'s family frames + the 28 declared statics close over the keys exactly, every mobs.yaml art reference resolves (family, static, or the Mimic\'s chest trio), every pooled chassis carries its die_<id> cue, and the live page loads precisely those keys',
           y18_ok, f"spr={len(spr_keys18)} aud={len(aud_keys18)} sameGfx={same_gfx18} sameAud={same_aud18} b64={b64ok18} closure={closure18} arts={arts_ok18} die={die_ok18} live={live_ok18} errors={errs18[:3]}")

    # ── Y19 (v26.12.31-DEV-PT0.3) the dev-tools close-out ─────────────
    pageY19, errsY19 = fresh_page(ctx)
    btns19 = pageY19.evaluate("""(() => {
        UI.devConsole();
        const out = { exp: !!document.getElementById('devlog-export'),
                      dump: !!document.getElementById('devlog-savedump'),
                      diag: !!document.getElementById('devlog-diag') };
        UI.closeModal();
        return out;
    })()""")
    digest19 = pageY19.evaluate("devSettingsDigest()")
    diag19 = pageY19.evaluate("""(() => {
        const d = devDiagnostics();
        return { vers: d.includes(GAME.version), digest: d.includes(devSettingsDigest()),
                 log: d.includes('--- dev log'), boot: d.includes('booted — dev tools ready') };
    })()""")
    census_town19 = pageY19.evaluate("devEntityCounts()")
    pageY19.evaluate("""(() => {
        RT.time.restore();
        Meta.settings.tutorial = false;
        localStorage.clear(); boot();
        startRun();
        Run.enemies = []; Run.queue = [];
        spawnEnemy('skeleton');
        /* the coin probe — a real coinsFor-shaped body, so the census must read it */
        Run.coins.push({ tier: COIN_TIERS[0], x: 300, y: 120, vx: 0, vy: -120,
                         settled: false, t: 0, dead: false });
        Run.snapshotOk = false;
        return true;
    })()""")
    census_run19 = pageY19.evaluate("devEntityCounts()")
    y19_ok = (btns19['exp'] and btns19['dump'] and btns19['diag']
              and isinstance(digest19, str)
              and all(t in digest19 for t in ('biomes 6', 'mobs 5 chassis + 6 band rosters',
                                              '48 families', '9 models', '28 statics', '149 clips',
                                              'pack 745 keys + 16 cues', 'boons 21',
                                              'golden d20 5', 'forge perks 10', 'merchant 8',
                                              'ventures 6', '6 tales', 'favors 3', 'curses 2', 'town buffs 4',
                                              'achievements 8', 'pets 3'))
              and 'n/a' not in digest19
              and diag19['vers'] and diag19['digest'] and diag19['log'] and diag19['boot']
              and census_town19 == {'fr': 0, 'fo': 0, 'co': 0}
              and census_run19['fr'] >= 1 and census_run19['fo'] >= 1 and census_run19['co'] >= 1
              and not errsY19)
    record('Y19 (DEV-PT0.3) the dev-tools close-out: the dev console grows a Save dump beside Export and a Copy diagnostics button; the settings digest reads every runtime surface with none missing (biomes 6 · mobs 5 chassis + 6 rosters · 48 families · 9 models · 28 statics · 149 clips · pack 745 keys + 16 cues · boons 21 · golden d20 5 · forge perks 10 · merchant 8 · ventures 6 · dm 6 tales · 3 favors · 2 curses · 4 town buffs · 8 achievements · 3 pets); the diagnostics bundle carries the version banner + the digest + the whole log; and the perf overlay census reads friends/foes/coins — zeros in town, the hero + a spawned foe + the coin probe mid-delve',
           y19_ok, f"btns={btns19} digest={digest19 if isinstance(digest19, str) else str(digest19)[:300]} diag={diag19} town={census_town19} run={census_run19} errors={errsY19[:3]}")
    pageY19.close()

    browser.close()

passed = sum(1 for r in results if r['ok'])
print(f"\n{passed}/{len(results)} tests passed")
if OUT:
    json.dump({'build': BUILD, 'results': results}, open(OUT, 'w'), indent=1)
sys.exit(0 if passed == len(results) else 1)
