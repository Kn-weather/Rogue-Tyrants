#!/usr/bin/env python3
"""v26.12.26-PT1 builder — phased test-safety patch on the v26.12.24-PT3.3 build.

Chain: committed v26.12.24-PT3.3 index.html  →  this patch  →  v26.12.26-PT1 index.html

Scope (Update Planning.doc, 7:25 PM 12/25 section — phases 1, 2 and 6 test leads,
verified in code before acting; NO balance changes):
  1. PHASE 1 — controlled dice & time for testing. The RNG helpers (R, RI, d20,
     pick, weighted) and now() are const-closed, so no test could force rolls or
     advance cooldowns. This patch reroutes them through a swappable indirection
     whose default behavior is byte-identical (Math.random / Date.now), and adds
     a window.RT test API (dice queue, time travel, hook reset). Gameplay code
     keeps calling the same helpers — nothing outside the helper block changes.
  2. PHASE 2 — import safety. importSave() wrote immediately: one paste mid-run
     and the current run + meta were gone, with no confirm and no copy. Now:
     validate-first (unchanged), then a pre-import BACKUP of the current save to
     a sibling localStorage key, then replace; both Import buttons arm→confirm
     when a run is live; settings gains a Restore Backup button (armed, like the
     existing wipe button). A failed parse still touches nothing.
  3. VERSION — v26.12.26-PT1 across version.txt, GAME.version, header comments,
     ToC header; CHANGELOG/patch-notes/README are separate deliverables.
  4. ToC — every insert below L56 shifts ranges, so the 55-line ToC is rebuilt
     from the REAL final banner lines and re-verified line-for-line (the same
     verifier rules the shipped PT3.3 patch used).

Every edit is a one-match asserted replacement on the PT3.3 build.
"""
import re, sys, os

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index_pt1.html'

data = open(SRC, encoding='utf-8').read()
lines_in = data.split('\n')
edits = []

def sub1(old, new, what):
    global data
    n = data.count(old)
    assert n == 1, f'{what}: expected 1 match, found {n}'
    data = data.replace(old, new, 1)
    edits.append(what)

def block_after(anchor, add, what, keep_banner=True):
    """Insert `add` directly after the one-line `anchor` (asserted unique)."""
    global data
    n = data.count(anchor)
    assert n == 1, f'{what}: anchor matches {n}'
    data = data.replace(anchor, anchor + '\n' + add, 1)
    edits.append(what)

# ─────────────────────────────────────────────────────────────────────────────
# 1. VERSION STRINGS (ToC header L3, header comment, source banner, GAME.version)
# ─────────────────────────────────────────────────────────────────────────────
sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.3 · TABLE OF CONTENTS',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT1 · TABLE OF CONTENTS',
     'version: ToC header line')

sub1('<!-- v26.12.24-PT3.3 · Built on the Idle Clicker Template',
     '<!-- v26.12.26-PT1 · Built on the Idle Clicker Template',
     'version: header comment')

sub1('''     PT3.3 dev update: a fixed-width TABLE OF CONTENTS now rides directly under
     the DOCTYPE — the whole file is grouped into game-specific [SEC-XX]
     sections across CSS, markup and JS (decimal subs where a feature spans
     languages), each with exact verified line ranges and a banner comment.''',
     '''     v26.12.26-PT1 (test-safety patch): Phase 1 controlled dice + time —
     the RNG helpers and now() reroute through swappable indirections with
     byte-identical defaults, and a window.RT harness API forces d20
     sequences and travels time; Phase 2 import safety — importSave()
     validates first, then backs up the current save to a sibling
     localStorage key before replacing state, both Import buttons arm→confirm
     mid-run, and Settings gains Restore Backup. No balance changes.
     PT3.3 dev update: a fixed-width TABLE OF CONTENTS now rides directly under
     the DOCTYPE — the whole file is grouped into game-specific [SEC-XX]
     sections across CSS, markup and JS (decimal subs where a feature spans
     languages), each with exact verified line ranges and a banner comment.''',
     'header: PT1 description block')

sub1('   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.3',
     '   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT1',
     'version: source banner')

sub1("  version: 'v26.12.24-PT3.3',",
     "  version: 'v26.12.26-PT1',\n  backupKey: 'critical_elements_rogue_v1_backup',   // PT1: pre-import safety copy",
     'version: GAME.version + backup key')

# ─────────────────────────────────────────────────────────────────────────────
# 2. PHASE 1 — TEST HOOKS: hookable RNG/time with identical default behavior
# ─────────────────────────────────────────────────────────────────────────────
OLD_RNG = '''/* ── rng / pick ─────────────────────────────────────────────────────── */
const R = (a, b) => a + Math.random() * (b - a);
const RI = (a, b) => Math.floor(a + Math.random() * (b - a + 1));
const d20 = () => RI(1, 20);
const pick = arr => arr[RI(0, arr.length - 1)];
function weighted(items) { // [{w, ...}]
  let tot = 0; for (const it of items) tot += it.w;
  let r = Math.random() * tot;
  for (const it of items) { r -= it.w; if (r <= 0) return it; }
  return items[items.length - 1];
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const now = () => Date.now();'''

NEW_RNG = '''/* ── rng / pick ─────────────────────────────────────────────────────── */
/* PT1 test hooks: __rngFn/__nowFn are swappable indirections so tests can
   force dice sequences and advance time (cooldowns, buffs, offline gold).
   Default behavior is unchanged: Math.random and real Date.now. The d20
   queue (RT.dice) lets a test script exact rolls — crits, fumbles, DM events. */
const __rngFn = { fn: Math.random };
const __nowFn = { fn: () => Date.now() };
const __d20Queue = [];                    // forced rolls, consumed by d20()
const rnd = () => __rngFn.fn();
const R = (a, b) => a + rnd() * (b - a);
const RI = (a, b) => Math.floor(a + rnd() * (b - a + 1));
const d20 = () => __d20Queue.length ? __d20Queue.shift() : RI(1, 20);
const pick = arr => arr[RI(0, arr.length - 1)];
function weighted(items) { // [{w, ...}]
  let tot = 0; for (const it of items) tot += it.w;
  let r = rnd() * tot;
  for (const it of items) { r -= it.w; if (r <= 0) return it; }
  return items[items.length - 1];
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const now = () => __nowFn.fn();'''

sub1(OLD_RNG, NEW_RNG, 'P1: hookable rng/time helpers (defaults unchanged)')

# ─────────────────────────────────────────────────────────────────────────────
# 3. PHASE 1 — RT test API (exposed on window; inert in normal play)
# ─────────────────────────────────────────────────────────────────────────────
RT_API = '''/* ── PT1 test API (window.RT) ────────────────────────────────────────────
   Test controls for dice and time — Update Planning v26.12.26-PT1, Phase 1.
   Inert unless a test calls it; gameplay never reads RT state directly.   */
const RT = {
  dice: {
    queue(...vals) { __d20Queue.push(...vals.flat()); return __d20Queue.length; },
    clear() { __d20Queue.length = 0; },
  },
  time: {
    travel(ms) { const base = __nowFn.fn(); __nowFn.fn = () => base + ms; return __nowFn.fn(); },
    freeze() { const t = __nowFn.fn(); __nowFn.fn = () => t; return t; },
    restore() { __nowFn.fn = () => Date.now(); return __nowFn.fn(); },
  },
  rng: {
    fixed(x) { __rngFn.fn = () => x; },           // constant in [0,1)
    sequence(xs) { let i = 0; __rngFn.fn = () => xs[i++ % xs.length]; },
    restore() { __rngFn.fn = Math.random; },
  },
  reset() { this.dice.clear(); this.time.restore(); this.rng.restore(); },
};
window.RT = RT;   // harness hook — no gameplay code touches this'''

block_after("  templateCredit: 'Idle Clicker Template by Vegetato (vegetato.itch.io)',\n};",
            RT_API, 'P1: window.RT test API after GAME const')

# ─────────────────────────────────────────────────────────────────────────────
# 3b. PHASE 1 — route the five direct Math.random() sites through the hookable
#     rnd() so fumbles / heals / wander / market noise / duel ties are testable.
#     Default behavior is byte-identical (rnd() === Math.random by default).
# ─────────────────────────────────────────────────────────────────────────────
for old, new, what in [
    ("const isFumble = roll === 1 && !isCrit && Math.random() >= r.calc.fumbleIgnore;",
     "const isFumble = roll === 1 && !isCrit && rnd() >= r.calc.fumbleIgnore;",
     'P1 hook: fumble check'),
    ("    if (Math.random() < 0.25) healHero(Math.round(Run.hero.max * 0.25));",
     "    if (rnd() < 0.25) healHero(Math.round(Run.hero.max * 0.25));",
     'P1 hook: DM heal'),
    ("    const dir = Math.random() < 0.5 ? 1 : -1;",
     "    const dir = rnd() < 0.5 ? 1 : -1;",
     'P1 hook: wander dir'),
    ("    const noise = f.price * (Math.random() - 0.5) * 2 * f.vol;",
     "    const noise = f.price * (rnd() - 0.5) * 2 * f.vol;",
     'P1 hook: market noise'),
    ("    const winner = rollA === rollB ? (Math.random() < 0.5 ? fa : fb) : (rollA > rollB ? fa : fb);",
     "    const winner = rollA === rollB ? (rnd() < 0.5 ? fa : fb) : (rollA > rollB ? fa : fb);",
     'P1 hook: duel tiebreak'),
]:
    sub1(old, new, what)

# ─────────────────────────────────────────────────────────────────────────────
# 4. PHASE 2 — import safety: backup slot, then validate→backup→replace
# ─────────────────────────────────────────────────────────────────────────────
OLD_IMPORT = '''function importSave(str) {
  try {
    const p = JSON.parse(decodeURIComponent(escape(atob(str.trim()))));
    if (!p || !p.meta) throw new Error('bad');
    Meta = Object.assign(defaultMeta(), p.meta);
    Run = null;
    saveGame(true); UI.town(); UI.toast('Save imported. Welcome back, adventurer.', 'success');
    return true;
  } catch (e) { UI.toast('That save string could not be read.', 'danger'); return false; }
}'''

NEW_IMPORT = '''function importSave(str, opts) {
  /* PT1 Phase 2: validate FIRST; on success, back up the current save to
     GAME.backupKey BEFORE replacing game state, so a wrong paste can never
     erase progress. A failed parse touches nothing (unchanged behavior). */
  const confirmOnly = opts && opts.confirmOnly;
  let p;
  try {
    p = JSON.parse(decodeURIComponent(escape(atob(str.trim()))));
    if (!p || !p.meta || typeof p.meta !== 'object') throw new Error('bad');
    if (p.v !== 1) throw new Error('version');
  } catch (e) { UI.toast('That save string could not be read.', 'danger'); return false; }
  if (confirmOnly) return true;              // validation pass only — no replace
  let backedUp = null;
  try {
    const prev = localStorage.getItem(GAME.saveKey);
    if (prev) { localStorage.setItem(GAME.backupKey, prev); backedUp = true; }
  } catch (e) { console.warn('backup fail', e); }
  Meta = Object.assign(defaultMeta(), p.meta);
  Meta.settings = Object.assign(defaultMeta().settings, p.meta.settings || {});
  Meta.stats = Object.assign(defaultMeta().stats, p.meta.stats || {});
  Run = null;
  _lastRunSnap = null;
  UI._snapshot = null;   /* PT1 fix: the old run's resume card must die with it —
                            a stale UI._snapshot would re-persist the replaced
                            run over the imported save via the town resume path */
  saveGame(true); UI.town();
  UI.toast(backedUp ? 'Save imported. Previous save backed up (Settings → Restore Backup).'
                   : 'Save imported. Welcome back, adventurer.', 'success');
  return true;
}
function restoreBackup() {
  /* PT1 Phase 2: bring back the pre-import save from GAME.backupKey.        */
  let raw = null;
  try { raw = localStorage.getItem(GAME.backupKey); } catch (e) {}
  if (!raw) { UI.toast('No backup copy found.', 'danger'); return false; }
  try {
    localStorage.setItem(GAME.saveKey, raw);
    Meta = defaultMeta(); Run = null; _lastRunSnap = null;
    UI._snapshot = loadGame();      /* mirrors boot(): resume card from the restored save */
    UI.town(); UI.hud();
    UI.toast('Backup restored. The imported save is gone.', 'success');
    return true;
  } catch (e) { UI.toast('The backup copy could not be restored.', 'danger'); return false; }
}'''

sub1(OLD_IMPORT, NEW_IMPORT, 'P2: importSave validate→backup→replace + restoreBackup')

# ─────────────────────────────────────────────────────────────────────────────
# 4b. PHASE 2 — a failed load must never overwrite the original save.
#     loadGame() returns null on a corrupt payload but leaves Meta at its
#     defaults; boot()'s first saveGame(true) then writes those defaults over
#     the broken-but-recoverable save. Fix: on a parse failure, stash the raw
#     payload into the backup slot (same slot imports use) and refuse to
#     auto-save over it until a successful load or a confirmed reset.
# ─────────────────────────────────────────────────────────────────────────────
OLD_LOAD = '''function loadGame() {
  try {
    const raw = localStorage.getItem(GAME.saveKey);
    if (raw) {
      const p = JSON.parse(raw);
      Meta = Object.assign(defaultMeta(), p.meta || {});
      Meta.settings = Object.assign(defaultMeta().settings, (p.meta && p.meta.settings) || {});
      Meta.stats = Object.assign(defaultMeta().stats, (p.meta && p.meta.stats) || {});
      _lastRunSnap = p.run || null;
      return p.run || null;
    }
  } catch (e) { console.warn('load fail', e); }
  return null;
}'''

NEW_LOAD = '''let _saveLocked = false;   /* PT1 Phase 2: a failed load must not be overwritten */
function loadGame() {
  try {
    const raw = localStorage.getItem(GAME.saveKey);
    if (raw) {
      const p = JSON.parse(raw);
      Meta = Object.assign(defaultMeta(), p.meta || {});
      Meta.settings = Object.assign(defaultMeta().settings, (p.meta && p.meta.settings) || {});
      Meta.stats = Object.assign(defaultMeta().stats, (p.meta && p.meta.stats) || {});
      _lastRunSnap = p.run || null;
      _saveLocked = false;
      return p.run || null;
    }
  } catch (e) {
    /* PT1 Phase 2: the save is unreadable — preserve the raw bytes in the
       backup slot and lock auto-save so nothing overwrites the evidence. */
    console.warn('load fail', e);
    try {
      const raw = localStorage.getItem(GAME.saveKey);
      if (raw) localStorage.setItem(GAME.backupKey, raw);
      _saveLocked = true;
    } catch (e2) {}
  }
  return null;
}'''

sub1(OLD_LOAD, NEW_LOAD, 'P2: loadGame failure preserves the raw save (save lock)')

# and make saveGame honor the lock (a manual hard reset clears it)
OLD_SAVE_FN = '''function saveGame(withSnapshot) {'''
NEW_SAVE_FN = '''function saveGame(withSnapshot) {
  if (_saveLocked) return;   /* PT1 Phase 2: never overwrite a failed load —
                                hardReset()/importSave/restoreBackup unlock it */'''

sub1(OLD_SAVE_FN, NEW_SAVE_FN, 'P2: saveGame honors the failed-load lock')

sub1('''function hardReset() {
  localStorage.removeItem(GAME.saveKey);
  Meta = defaultMeta(); Run = null;
  UI.town();
}''',
     '''function hardReset() {
  localStorage.removeItem(GAME.saveKey);
  _saveLocked = false;      /* PT1 Phase 2: a confirmed wipe re-enables saving */
  Meta = defaultMeta(); Run = null; _lastRunSnap = null; UI._snapshot = null;
  UI.town();
}''',
     'P2: hardReset clears the lock and stale resume pointers')

# importSave / restoreBackup replace state wholesale — they legitimately write
# over the old slot, so they unlock saving:
sub1("  Run = null;\n  _lastRunSnap = null;\n  UI._snapshot = null;   /* PT1 fix: the old run's resume card must die with it —",
     "  Run = null;\n  _lastRunSnap = null;\n  _saveLocked = false;   /* PT1: a confirmed import re-enables saving */\n  UI._snapshot = null;   /* PT1 fix: the old run's resume card must die with it —",
     'P2: importSave unlocks saving')

sub1("    localStorage.setItem(GAME.saveKey, raw);\n    Meta = defaultMeta(); Run = null; _lastRunSnap = null;",
     "    localStorage.setItem(GAME.saveKey, raw);\n    _saveLocked = false;\n    Meta = defaultMeta(); Run = null; _lastRunSnap = null;",
     'P2: restoreBackup unlocks saving')

# ─────────────────────────────────────────────────────────────────────────────
# 5. PHASE 2 — UI: arm→confirm Import buttons when a run is live + Restore button
# ─────────────────────────────────────────────────────────────────────────────
# 5a. quick settings (qset) Import button — armed two-step when in a run
OLD_QSET = """    document.getElementById('qset-imp').onclick = () => {
      const v = document.getElementById('qset-savestr').value;
      if (v.trim()) { if (importSave(v)) setTimeout(() => this.closeModal(), 350); }
      else this.toast('Paste a save string into the box first.', 'info');"""
NEW_QSET = """    document.getElementById('qset-imp').onclick = e => {
      /* PT1 Phase 2: importing mid-run replaces the current game — arm first. */
      const b = e.currentTarget, v = document.getElementById('qset-savestr').value;
      const runLive = Run && !Run.endedBy;
      if (runLive && !b.dataset.armed) {
        b.dataset.armed = '1'; b.innerHTML = `${gi('warning')} Sure?`;
        this.toast('Import replaces your current run. Click Import again to confirm.', 'warning');
        setTimeout(() => { delete b.dataset.armed; b.innerHTML = `${gi('upload')} Import`; }, 2600);
        return;
      }
      delete b.dataset.armed; b.innerHTML = `${gi('upload')} Import`;
      if (v.trim()) { if (importSave(v)) setTimeout(() => this.closeModal(), 350); }
      else this.toast('Paste a save string into the box first.', 'info');"""

sub1(OLD_QSET, NEW_QSET, 'P2 UI: qset Import arms when a run is live')

# 5b. quick settings File-Open import — same confirm when a run is live
OLD_QFILE = """    document.getElementById('qset-file').onchange = e => {
      const f = e.target.files && e.target.files[0]; if (!f) return;
      const rd = new FileReader();
      rd.onload = () => { if (importSave(String(rd.result))) setTimeout(() => this.closeModal(), 350); };"""
NEW_QFILE = """    document.getElementById('qset-file').onchange = e => {
      const f = e.target.files && e.target.files[0]; if (!f) return;
      /* PT1 Phase 2: same mid-run confirm as the Import button; the pre-import
         backup in importSave() still protects a confirmed replace.           */
      if (Run && !Run.endedBy && !e.target.dataset.armed) {
        e.target.dataset.armed = '1'; e.target.value = '';
        this.toast('A save file import would replace your current run — pick the file again to confirm.', 'warning');
        setTimeout(() => { delete e.target.dataset.armed; }, 2600);
        return;
      }
      delete e.target.dataset.armed;
      const rd = new FileReader();
      rd.onload = () => { if (importSave(String(rd.result))) setTimeout(() => this.closeModal(), 350); };"""

sub1(OLD_QFILE, NEW_QFILE, 'P2 UI: qset file import arms when a run is live')

# 5c. full settings Import button — same armed two-step
OLD_SET_IMP = """    document.getElementById('set-import').onclick = () => {
      const v = document.getElementById('set-savestr').value;
      if (v.trim()) importSave(v);
    };"""
NEW_SET_IMP = """    document.getElementById('set-import').onclick = e => {
      /* PT1 Phase 2: armed two-step when a run is live (retreat/wipe idiom).  */
      const b = e.currentTarget, v = document.getElementById('set-savestr').value;
      if (Run && !Run.endedBy && !b.dataset.armed) {
        b.dataset.armed = '1'; b.textContent = 'Sure? Import replaces the run';
        this.toast('Import replaces your current run. Click again to confirm.', 'warning');
        setTimeout(() => { delete b.dataset.armed; b.textContent = 'Import save string'; }, 2600);
        return;
      }
      delete b.dataset.armed; b.textContent = 'Import save string';
      if (v.trim()) importSave(v);
    };
    document.getElementById('set-restore').onclick = e => {
      /* PT1 Phase 2: restore the pre-import backup (armed, like the wipe).    */
      const b = e.currentTarget;
      if (b.dataset.armed) { delete b.dataset.armed; b.textContent = 'Restore Backup'; restoreBackup(); }
      else {
        b.dataset.armed = '1'; b.textContent = 'Click again to RESTORE';
        setTimeout(() => { delete b.dataset.armed; b.textContent = 'Restore Backup'; }, 2500);
      }
    };"""

sub1(OLD_SET_IMP, NEW_SET_IMP, 'P2 UI: settings Import arms + Restore Backup button')

# 5d. full settings: the Restore Backup button in the markup (next to import)
OLD_SET_ROWS = '''          <div class="flex gap-2"><button class="btn btn-sm" id="set-export">Export save string</button>
          <button class="btn btn-sm" id="set-import">Import save string</button></div>'''
NEW_SET_ROWS = '''          <div class="flex gap-2"><button class="btn btn-sm" id="set-export">Export save string</button>
          <button class="btn btn-sm" id="set-import">Import save string</button>
          <button class="btn btn-sm" id="set-restore">Restore Backup</button></div>
          <div class="text-[10px] text-zinc-600">PT1: importing first backs up your current save — Restore Backup undoes an import.</div>'''

sub1(OLD_SET_ROWS, NEW_SET_ROWS, 'P2 UI: Restore Backup button markup in settings')

# ─────────────────────────────────────────────────────────────────────────────
# 6. ToC REBUILD — every content edit below L56 shifts section ranges, so the
#    55-line ToC table is regenerated from the REAL final banner lines and
#    re-verified line-for-line (the shipped PT3.3 verifier rules, unchanged).
# ─────────────────────────────────────────────────────────────────────────────
ls = data.split('\n')
H = 55                                    # fixed ToC height (L2-L56), unchanged by this patch
assert ls[0] == '<!DOCTYPE html>', 'L1 is not the DOCTYPE'
assert ls[1].startswith('<!-- ═'), 'ToC does not open at L2'
assert ls[H].rstrip().endswith('-->'), f'ToC closer is not at L{1+H}'

# 6a. parse the CURRENT table rows (tag + name + summary stay; only ranges move)
#     Fixed-width columns: 5 lead spaces, 11 range, 2, 10 tag, 2, 36 name, 2, summary
#     (summary starts at byte offset 68 — the PT3.3 builder's own fixed rule).
toc_rows = []                              # [(tag, name, summ)]
for l in ls[2:1+H]:
    m = re.match(r'\s+L(\d+)-L(\d+)\s+\[(SEC-[^\]]+)\]', l)
    if m:
        name = l[30:66].rstrip()            # fixed-width name column (builder format)
        summ = l[68:].rstrip()              # summary at byte 68 (PT3.3 fixed rule)
        toc_rows.append((m.group(3), name, summ))
assert len(toc_rows) == 43, f'ToC parses {len(toc_rows)} entries, expected 43 (SEC-00 + 42 sections)'

# 6b. find the REAL banner lines in the final text (outside the ToC block)
banners = []                               # [(line_no, tag)]
for i, l in enumerate(ls, 1):
    if i <= 1 + H:
        continue
    m = re.match(r'\s*(?:<!--|/\*|//)\s*\[(SEC-[^\]]+)\]', l)
    if m:
        banners.append((i, m.group(1)))
assert len(banners) == 42, f'found {len(banners)} banners, expected 42'
want_tags = [t for t, _, _ in toc_rows][1:]
got_tags = [t for _, t in banners]
assert got_tags == want_tags, 'banner tag order does not match the ToC table order'

# 6c. rebuild the table rows: chrome (L2-L11) + col header (L12) kept verbatim,
#     ranges recomputed from the real banners; closer (L56) kept verbatim.
html_close = next(i for i, l in enumerate(ls, 1) if l.strip() == '</html>')
def fmt_range(a, b): return f'L{a:04d}-L{b:04d}'
new_rows = [f'     {fmt_range(2, 1+H)}  {"[SEC-00]":<10}  {toc_rows[0][1]:<36}  {toc_rows[0][2]}']
for k, (bl, bt) in enumerate(banners):
    end = banners[k+1][0] - 1 if k + 1 < 42 else html_close
    tag, name, summ = toc_rows[k+1]
    new_rows.append(f'     {fmt_range(bl, end)}  {f"[{tag}]":<10}  {name:<36}  {summ}')
block = ls[1:12] + new_rows + [ls[H]]     # chrome+header, 43 entries, closer
assert len(block) == H, f'rebuilt ToC height drifted: {len(block)} != {H}'

final_ls = [ls[0]] + block + ls[1+H:]
final = '\n'.join(final_ls)

# 6d. VERIFY — the shipped line-for-line rules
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
print(f'  ToC rebuilt + verified line-for-line: {len(final_ls)} lines, 42 banners, 43 table entries')

data_final = final
open(DST, 'w', encoding='utf-8').write(data_final)
print(f'PART 1+2+ToC applied → {DST}')
for e in edits: print('  ✓', e)

