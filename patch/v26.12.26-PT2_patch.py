#!/usr/bin/env python3
"""v26.12.26-PT2 builder — bug-fix pass on the v26.12.26-PT1 build.

Chain: committed v26.12.26-PT1 index.html  →  this patch  →  v26.12.26-PT2 index.html

Scope — the four in-plan bugs reported in manual testing (Update Planning.doc,
8:51 AM 12/26 raw notes, triaged against the phase plan):
  1. REENTRY (menu-bar peek): a peek pauses the raid (UI._paused=true) but
     menuPeekClose() had NO callers — the promised "click the sword to resume"
     did nothing, and DESCEND inside the peek called startRun() while the pause
     flag was still up: a second delve with frozen waves. Fix: startRun()
     always unpauses; the sword click closes an open peek (resumes the raid);
     menuPeekClose() now reachable from the sword and the peek's own rail.
  2. CHARGE MISFIRE: pressStart() set hero.charging=true immediately, so every
     quick click flashed the wind-up pose, and any laggy tap ≥240ms consumed the
     90s charged-strike cooldown. Fix: debounce — the pose and the charge only
     START after a 240ms hold (the same threshold pressEnd already used for
     the quick-tap branch); a release before arming is a plain attack. No
     balance change: same charge rate, damage, cooldown.
  3. CHEST SWEEP: nextPhase() nulled LIVE chests the instant the last foe of a
     phase died — before the Grenadier/pet auto-crack (PT5 feature) could open
     them, so mid-phase chests almost never paid out. Fix: stop sweeping live
     chests; the anti-softlock already waits for chest.dead. Manual Cluster
     Bomb may now target a lone chest (it was refused with 'No foes').
  4. WOLF BUST: bustOf() centered its head-and-shoulders crop on the SPRITE
     CANVAS center; the wolf faces right with its head at x44-66 of 79, so
     the crop showed mid-body. Fix: per-sprite head anchor map (wolf → head
     center x55); every other bust keeps the old centered crop.

NO balance changes: perk costs, renown, legend multiplier, damage math,
cooldown durations, spawn tables and all combat values are untouched.

Every edit is a one-match asserted replacement on the PT1 build.
"""
import re, sys, os

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index_v26.12.26-PT2.html'

data = open(SRC, encoding='utf-8').read()
edits = []

def sub1(old, new, what):
    global data
    n = data.count(old)
    assert n == 1, f'{what}: expected 1 match, found {n}'
    data = data.replace(old, new, 1)
    edits.append(what)

# ─────────────────────────────────────────────────────────────────────────────
# 0. VERSION STRINGS (ToC header, header comment, source banner, GAME.version)
# ─────────────────────────────────────────────────────────────────────────────
sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT1 · TABLE OF CONTENTS',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT2 · TABLE OF CONTENTS',
     'version: ToC header line')

sub1('<!-- v26.12.26-PT1 · Built on the Idle Clicker Template',
     '<!-- v26.12.26-PT2 · Built on the Idle Clicker Template',
     'version: header comment')

sub1('   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT1',
     '   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT2',
     'version: source banner')

sub1("  version: 'v26.12.26-PT1',",
     "  version: 'v26.12.26-PT2',",
     'version: GAME.version')

sub1('''     v26.12.26-PT1 (test-safety patch): Phase 1 controlled dice + time —
     the RNG helpers and now() reroute through swappable indirections with
     byte-identical defaults, and a window.RT harness API forces d20
     sequences and travels time; Phase 2 import safety — importSave()
     validates first, then backs up the current save to a sibling
     localStorage key before replacing state, both Import buttons arm→confirm
     mid-run, and Settings gains Restore Backup. No balance changes.''',
     '''     v26.12.26-PT2 (bug-fix pass, manual-testing findings): peek reentry —
     the menu-bar sword now closes an open town peek (the raid resumes; the
     dead menuPeekClose path is wired up) and startRun() always unpauses, so a
     DESCEND click inside a peek can no longer start a second frozen delve;
     charge debounce — the wind-up pose and the charge only begin after a
     240ms hold, so quick clicks never flash the charge or eat the 90s
     cooldown; chest sweep — nextPhase() no longer deletes live chests before
     the Grenadier/pet auto-crack can open them, and Cluster Bomb may target
     a lone chest; wolf bust — the raid-HUD portrait crop anchors on the
     wolf's actual head instead of the sprite's canvas center.
     v26.12.26-PT1 (test-safety patch): Phase 1 controlled dice + time —
     the RNG helpers and now() reroute through swappable indirections with
     byte-identical defaults, and a window.RT harness API forces d20
     sequences and travels time; Phase 2 import safety — importSave()
     validates first, then backs up the current save to a sibling
     localStorage key before replacing state, both Import buttons arm→confirm
     mid-run, and Settings gains Restore Backup. No balance changes.''',
     'header: PT2 description block')

# ─────────────────────────────────────────────────────────────────────────────
# 1. REENTRY — startRun() unpauses; sword click closes an open peek
# ─────────────────────────────────────────────────────────────────────────────
sub1('''function startRun(snapshot) {
  UI.closeModal();''',
     '''function startRun(snapshot) {
  UI.closeModal();
  UI.pauseRun(false);   /* PT2 fix: a delve entry must never inherit the
                            menu-peek pause — DESCEND inside a peek used to
                            start a second delve with frozen waves */''',
     'P2 reentry: startRun clears the peek pause')

sub1('''    if (id === 'delve') {
      const inRun = Run && !Run.endedBy;
      if (inRun) return menuRetreat();          // in-run the slot is RETREAT
      return startRun(UI._snapshot || null);      // in town it is DELVE
    }''',
     '''    if (id === 'delve') {
      /* PT2 fix: with a town PEEK open over a live raid the sword RESUMES the
         raid (the peek pane promises exactly that) — it never retreats and
         never starts a second delve. */
      const peekOpen = document.getElementById('town').classList.contains('peek');
      if (peekOpen && Run && !Run.endedBy) return menuPeekClose();
      const inRun = Run && !Run.endedBy;
      if (inRun) return menuRetreat();          // in-run the slot is RETREAT
      return startRun(UI._snapshot || null);      // in town it is DELVE
    }''',
     'P2 reentry: sword closes an open peek')

# ─────────────────────────────────────────────────────────────────────────────
# 2. CHARGE DEBOUNCE — pose starts after a 240ms hold, not on mousedown
# ─────────────────────────────────────────────────────────────────────────────
sub1('''let _press = null;
function pressStart(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  if (Run.hero.dead) return;
  const t = targetAt(x, y);
  if (t && (t.gd || t.chest)) { handleTap(x, y); return; }   // interactives fire instantly
  /* PT3: the charged attack starts on a 90s base cooldown (like every class
     ability), trimmed by the wielder's level, Battle Cadence / Quickened
     Sigils and ticking 2× under Battle Fervor. Taps still swing normally. */
  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }
  _press = { t0: now(), x, y, foe: (t && t.foe) || null };
  Run.hero.charging = true; Run.hero.charge = 0;
}''',
     '''let _press = null;
const CHARGE_ARM_MS = 240;   /* PT2 fix: hold this long before the wind-up pose
                                begins — the same quick-tap threshold pressEnd
                                uses, so quick clicks never flash the charge */
function pressStart(x, y) {
  if (!Run || Run.endedBy || UI.modalOpen) return;
  if (Run.hero.dead) return;
  const t = targetAt(x, y);
  if (t && (t.gd || t.chest)) { handleTap(x, y); return; }   // interactives fire instantly
  /* PT3: the charged attack starts on a 90s base cooldown (like every class
     ability), trimmed by the wielder's level, Battle Cadence / Quickened
     Sigils and ticking 2× under Battle Fervor. Taps still swing normally. */
  if (Run.hero.chargeCd > 0 || Run.hero.stunUntil > now()) { handleTap(x, y); return; }
  _press = { t0: now(), x, y, foe: (t && t.foe) || null, armed: false };
  Run.hero.charge = 0;   /* PT2: no pose until the hold arms below */
}''',
     'P2 charge: pressStart no longer enters the pose')

sub1('''  if (r.hero.charging) {
    if (r.hero.stunUntil > now()) { r.hero.charging = false; r.hero.charge = 0; }
    else r.hero.charge = Math.min(1, r.hero.charge + dt / 1.35);   /* PT2 balance: a slower, heavier wind-up */
  }''',
     '''  if (_press && !r.hero.charging && now() - _press.t0 >= CHARGE_ARM_MS
      && r.hero.chargeCd <= 0 && r.hero.stunUntil <= now()) {
    r.hero.charging = true; r.hero.charge = 0;   /* PT2 fix: the wind-up only
        begins once the hold outlasts a quick tap — the debounce */
  }
  if (r.hero.charging) {
    if (r.hero.stunUntil > now()) { r.hero.charging = false; r.hero.charge = 0; _press = null; }
    else r.hero.charge = Math.min(1, r.hero.charge + dt / 1.35);   /* PT2 balance: a slower, heavier wind-up */
  }''',
     'P2 charge: pose arms after 240ms in updateRun')

sub1('''function pressEnd() {
  if (!Run || !_press) return;
  const held = now() - _press.t0, ch = Run.hero.charge;
  const foe = _press.foe && !_press.foe.dead ? _press.foe : null;
  _press = null;
  Run.hero.charging = false;''',
     '''function pressEnd() {
  if (!Run || !_press) return;
  const held = now() - _press.t0, ch = Run.hero.charge;
  const foe = _press.foe && !_press.foe.dead ? _press.foe : null;
  _press = null;
  Run.hero.charging = false;   /* PT2: a release before the 240ms arm leaves
                                   charge at 0 — the quick-tap branch below
                                   attacks, exactly as before */''',
     'P2 charge: pressEnd comment + safe release')

# ─────────────────────────────────────────────────────────────────────────────
# 3. CHEST SWEEP — stop deleting live chests at phase turn; bomb may target one
# ─────────────────────────────────────────────────────────────────────────────
sub1('''  Run.phase++;
  Run.phaseTransition = true;
  if (Run.chest && !(Run.chest.dead || Run.chest.breaking > 0)) Run.chest = null;  // sweep stale chest
  setTimeout(() => { if (Run) { Run.phaseTransition = false; beginPhase(); } }, 650);''',
     '''  Run.phase++;
  Run.phaseTransition = true;
  /* PT2 fix: LIVE chests are no longer swept at the phase turn — the
     Grenadier/pet auto-crack (PT5) and the player's own clicks keep their
     chance to open them. The anti-softlock in updateRun already waits for
     chest.dead before advancing a chest-only field. */
  setTimeout(() => { if (Run) { Run.phaseTransition = false; beginPhase(); } }, 650);''',
     'P2 chest: nextPhase keeps live chests')

sub1('''  } else if (id === 'engineer') { // Cluster Bomb: double charge, wide blast
    if (!front) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2 * c.allyDmg));
    const ex = slotXOf('engineer') || 40;
    r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', radius: 100 });''',
     '''  } else if (id === 'engineer') { // Cluster Bomb: double charge, wide blast
    /* PT2 fix: with the field clear of foes a lone chest is a valid target —
       the Grenadier bombs it open instead of refusing ('No foes in sight'). */
    const chestOnly = !front && r.chest && !r.chest.dead && !r.chest.breaking ? r.chest : null;
    if (!front && !chestOnly) return noTarget();
    const dmg = Math.max(4, Math.round((12 + 6 * (m.lvl - 1)) * 2 * c.allyDmg));
    const ex = slotXOf('engineer') || 40;
    r.bombs.push({ x: ex, y: WORLD.groundY - 54, tx: front || chestOnly, dmg, t: 0, dur: 0.9, fromX: ex, fromY: WORLD.groundY - 54, lastX: 560, src: 'engineer', txChest: !front && !!chestOnly, radius: 100 });''',
     'P2 chest: manual Cluster Bomb may target a lone chest')

# ─────────────────────────────────────────────────────────────────────────────
# 4. WOLF BUST — head-anchored crop for the wolf (per-sprite anchor map)
# ─────────────────────────────────────────────────────────────────────────────
sub1('''  _bustCache: {},
  bustOf(key) {
    const s = ASSETS.sprites, img = s[key];
    if (!img) return s.gold_icon;
    if (this._bustCache[key]) return this._bustCache[key];
    const im = new Image(); im.src = img;
    const cv2 = document.createElement('canvas');
    const draw = () => {
      const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
      if (!iw || !ih) return;
      cv2.width = 48; cv2.height = 48;
      const c2 = cv2.getContext('2d'); c2.imageSmoothingEnabled = false;
      const bustH = Math.max(1, Math.round(ih * 0.52));          // head + shoulders
      const cx = iw / 2;
      const boxW = Math.min(iw, Math.round(bustH * (48 / 48)));   // square bust window
      const sx = Math.max(0, Math.round(cx - boxW / 2));
      c2.drawImage(im, sx, 0, boxW, bustH, 0, 0, 48, 48);''',
     '''  _bustCache: {},
  /* PT2 fix: side-profile sprites keep their head far from the canvas center
     (the wolf faces right, head at x44-66 of 79) — a center-anchored bust crop
     beheaded it. Anchors are the measured head-center x per sprite; any
     sprite not listed keeps the old canvas-center crop. */
  BUST_HEAD_ANCHOR: { wolf_idle_1: 55 },
  bustOf(key) {
    const s = ASSETS.sprites, img = s[key];
    if (!img) return s.gold_icon;
    if (this._bustCache[key]) return this._bustCache[key];
    const im = new Image(); im.src = img;
    const cv2 = document.createElement('canvas');
    const draw = () => {
      const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height;
      if (!iw || !ih) return;
      cv2.width = 48; cv2.height = 48;
      const c2 = cv2.getContext('2d'); c2.imageSmoothingEnabled = false;
      const bustH = Math.max(1, Math.round(ih * 0.52));          // head + shoulders
      const cx = (this.BUST_HEAD_ANCHOR[key] != null) ? this.BUST_HEAD_ANCHOR[key] : iw / 2;
      const boxW = Math.min(iw, Math.round(bustH * (48 / 48)));   // square bust window
      const sx = Math.max(0, Math.min(iw - boxW, Math.round(cx - boxW / 2)));
      c2.drawImage(im, sx, 0, boxW, bustH, 0, 0, 48, 48);''',
     'P2 wolf: head-anchored bust crop + clamp inside sprite')

# ─────────────────────────────────────────────────────────────────────────────
# 5. ToC REBUILD — the header-comment insert and every content edit below L56
#    shift section ranges, so the 55-line ToC table is regenerated from the
#    REAL final banner lines and re-verified line-for-line (PT3.3 rules).
# ─────────────────────────────────────────────────────────────────────────────
ls = data.split('\n')
H = 55                                    # fixed ToC height (L2-L56)
assert ls[0] == '<!DOCTYPE html>', 'L1 is not the DOCTYPE'
assert ls[1].startswith('<!-- ═'), 'ToC does not open at L2'
assert ls[H].rstrip().endswith('-->'), f'ToC closer is not at L{1+H}'

toc_rows = []                              # [(tag, name, summ)]
for l in ls[2:1+H]:
    m = re.match(r'\s+L(\d+)-L(\d+)\s+\[(SEC-[^\]]+)\]', l)
    if m:
        toc_rows.append((m.group(3), l[30:66].rstrip(), l[68:].rstrip()))
assert len(toc_rows) == 43, f'ToC parses {len(toc_rows)} entries, expected 43'

banners = []
for i, l in enumerate(ls, 1):
    if i <= 1 + H:
        continue
    m = re.match(r'\s*(?:<!--|/\*|//)\s*\[(SEC-[^\]]+)\]', l)
    if m:
        banners.append((i, m.group(1)))
assert len(banners) == 42, f'found {len(banners)} banners, expected 42'
want_tags = [t for t, _, _ in toc_rows][1:]
assert [t for _, t in banners] == want_tags, 'banner tag order does not match the ToC'

html_close = next(i for i, l in enumerate(ls, 1) if l.strip() == '</html>')
def fmt_range(a, b): return f'L{a:04d}-L{b:04d}'
new_rows = [f'     {fmt_range(2, 1+H)}  {"[SEC-00]":<10}  {toc_rows[0][1]:<36}  {toc_rows[0][2]}']
for k, (bl, bt) in enumerate(banners):
    end = banners[k+1][0] - 1 if k + 1 < 42 else html_close
    tag, name, summ = toc_rows[k+1]
    new_rows.append(f'     {fmt_range(bl, end)}  {f"[{tag}]":<10}  {name:<36}  {summ}')
block = ls[1:12] + new_rows + [ls[H]]
assert len(block) == H, f'rebuilt ToC height drifted: {len(block)} != {H}'
final = '\n'.join([ls[0]] + block + ls[1+H:])

def verify(text):
    v = text.split('\n')
    errs = []
    if v[0] != '<!DOCTYPE html>': errs.append('L1 is not the DOCTYPE')
    if not v[1].startswith('<!-- ═'): errs.append('ToC does not open at L2')
    if not v[H].rstrip().endswith('-->'): errs.append(f'ToC closer is not at L{1+H}')
    table = []
    for l in v[2:1+H]:
        m = re.match(r'\s+L(\d+)-L(\d+)\s+\[(SEC-[^\]]+)\]', l)
        if m: table.append((int(m.group(1)), int(m.group(2)), m.group(3)))
    if len(table) != 43: errs.append(f'ToC parses {len(table)} entries, expected 43')
    bns = []
    for i, l in enumerate(v, 1):
        if i <= 1 + H: continue
        m = re.match(r'\s*(?:<!--|/\*|//)\s*\[(SEC-[^\]]+)\]', l)
        if m: bns.append((i, m.group(1)))
    if len(bns) != 42: errs.append(f'found {len(bns)} banners, expected 42')
    if [t for _, t in bns] != want_tags: errs.append('banner tag order mismatch')
    for (bl, bt), (ts, te, tt) in zip(bns, table[1:]):
        if bt != tt: errs.append(f'tag mismatch in table at L{bl}')
        if bl != ts: errs.append(f'{bt}: table says L{ts}, banner is at L{bl}')
        if te < ts: errs.append(f'{bt}: inverted range')
    for a, b in zip(table, table[1:]):
        if b[0] != a[1] + 1: errs.append(f'gap between {a[2]} and {b[2]}')
    hf = next(i for i, l in enumerate(v, 1) if l.strip() == '</html>')
    if table and table[-1][1] != hf: errs.append(f'last section ends L{table[-1][1]}, </html> at L{hf}')
    if table and table[0][:2] != (2, 1+H): errs.append('SEC-00 range wrong')
    if not v[1].startswith('<!--') or '--' in v[1][4:]: errs.append('ToC opener malformed')
    for l in v[2:H]:
        if '--' in l: errs.append(f'double hyphen inside ToC: {l[:60]!r}')
    if not v[H].rstrip().endswith('-->') or '--' in v[H].rstrip()[:-3]: errs.append('ToC closer malformed')
    return errs, bns

errs, bns = verify(final)
assert not errs, 'ToC verification failed:\n  ' + '\n  '.join(errs)
print(f'  ToC rebuilt + verified line-for-line: {len(final.split(chr(10)))} lines, 42 banners, 43 table entries')

data_final = final
open(DST, 'w', encoding='utf-8').write(data_final)
print(f'PT2 edits applied → {DST}')
for e in edits: print('  ✓', e)
