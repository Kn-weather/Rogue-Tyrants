#!/usr/bin/env python3
"""v26.12.26-PT3 builder — save-safety fix on the v26.12.26-PT2 build.

Chain: committed v26.12.26-PT2 index.html  →  this patch  →  v26.12.26-PT3 index.html

Scope — the save-loss risk found by the full review of the shipped PT1/PT2
(Update Planning.doc rule: "Report any risk of losing saves immediately"):

  PARKED-DELVE WIPE (verified live, five scenarios): with a mid-delve parked
  at a floor boundary (boot → RESUME THE DELVE card up, Run not started yet),
  EVERY saveGame() call with Run==null nulled the persisted run snapshot —
  the 10-second loop autosave, menuMute(), perk purchases, tavern gambling,
  ventures collection, and beforeunload all reach saveGame, so:
    - open the game after quitting mid-delve, wait ~10 seconds (or mute, or
      buy a perk, or gamble, or close the tab), and the RESUME card still
      shows in THAT session (UI._snapshot is a separate in-memory reference)
      but localStorage has run:null — the next boot has no delve to resume.
    - verified: 5/5 wipe scenarios reproduced on the live PT2 build; the
      same-session resume path still worked (the mitigation that hid the
      bug from the PT1/PT2 harness, which never reloaded a parked delve).
  The shipped test-save fixtures carry no `run` field (exports are meta-only
  by design), which is why the Phase-2 round-trip never caught it.

Fix (smallest change, no balance impact):
  1. saveGame(): a parked delve (UI._snapshot alive, Run==null) persists the
     snapshot instead of nulling it. Run-end / abandon / import / hard reset
     still clear it exactly as before (those paths null UI._snapshot first).
  2. startRun(): consumes the parked snapshot (UI._snapshot = null after
     newRun) so a save after this run's end can never resurrect the old
     delve from a stale UI._snapshot.

NO balance changes: perk costs, renown, legend multiplier, damage math,
cooldown durations, spawn tables and all combat values are untouched.

Every edit is a one-match asserted replacement on the PT2 build.
"""
import re, sys, os

SRC = sys.argv[1] if len(sys.argv) > 1 else 'download/index_v26.12.26-PT2.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'download/index.html'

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
sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT2 · TABLE OF CONTENTS',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT3 · TABLE OF CONTENTS',
     'version: ToC header line')

sub1('<!-- v26.12.26-PT2 · Built on the Idle Clicker Template',
     '<!-- v26.12.26-PT3 · Built on the Idle Clicker Template',
     'version: header comment')

sub1('   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT2',
     '   CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.26-PT3',
     'version: source banner')

sub1("  version: 'v26.12.26-PT2',",
     "  version: 'v26.12.26-PT3',",
     'version: GAME.version')

sub1('''     v26.12.26-PT2 (bug-fix pass, manual-testing findings): peek reentry —''',
     '''     v26.12.26-PT3 (save-safety fix, full-review finding): parked delves —
     a booted RESUME-card delve survives town-time saves. Previously ANY
     saveGame() while Run was parked (the 10-second loop autosave, mute,
     perk, tavern and ventures saves, beforeunload) nulled the persisted
     snapshot, so closing the game before clicking RESUME lost the
     mid-delve on the next boot; startRun() now consumes the parked
     snapshot so a finished run cannot resurrect it. No balance changes.
     v26.12.26-PT2 (bug-fix pass, manual-testing findings): peek reentry —''',
     'header: PT3 description block')

# ─────────────────────────────────────────────────────────────────────────────
# 1. PARKED-DELVE WIPE — saveGame() persists the parked snapshot
# ─────────────────────────────────────────────────────────────────────────────
sub1('''  let runSnap = null;
  if (Run && !Run.endedBy) {
    if (Run.snapshotOk) _lastRunSnap = serializeRun();
    runSnap = _lastRunSnap;
  } else {
    _lastRunSnap = null;
  }''',
     '''  let runSnap = null;
  if (Run && !Run.endedBy) {
    if (Run.snapshotOk) _lastRunSnap = serializeRun();
    runSnap = _lastRunSnap;
  } else if (UI._snapshot) {
    /* PT3 fix (full-review finding): a PARKED delve — booted, RESUME card up,
       Run not started yet — must survive town-time saves. Every saveGame with
       Run==null used to null the persisted snapshot, so the 10-second loop
       autosave, mute, perk, tavern or ventures saves, or beforeunload could
       silently destroy the mid-delve before the player clicked RESUME. */
    runSnap = UI._snapshot;
  } else {
    _lastRunSnap = null;
  }''',
     'P3 wipe: saveGame persists a parked delve')

# ─────────────────────────────────────────────────────────────────────────────
# 2. STALE-RESURRECTION GUARD — startRun() consumes the parked snapshot
# ─────────────────────────────────────────────────────────────────────────────
sub1('''  newRun(snapshot ? { snapshot } : {});
  if (!snapshot) {''',
     '''  newRun(snapshot ? { snapshot } : {});
  UI._snapshot = null;   /* PT3 fix: the parked snapshot is consumed here — left
                            alive, saveGame would resurrect the old delve from
                            UI._snapshot after this new run ends */
  if (!snapshot) {''',
     'P3 stale guard: startRun consumes the parked snapshot')

# ─────────────────────────────────────────────────────────────────────────────
# 3. ToC REBUILD — the header-comment insert and every content edit below L56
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
print(f'PT3 edits applied → {DST}')
for e in edits: print('  ✓', e)
