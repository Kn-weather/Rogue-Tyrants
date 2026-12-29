#!/usr/bin/env python3
"""v26.12.24-PT3.3 builder — a verified TABLE OF CONTENTS for index.html.

Chain: v26.12.24-PT3.2 index.html → this patch → v26.12.24-PT3.3 index.html

The plan (11:56 PM 12/23/2026, Dev Update):
 1. Group the whole file into game-specific [SEC-XX] sections across CSS,
    HTML markup and JavaScript, with decimal sub-sections (.1 .2 .3) where a
    feature spans languages, so every place a feature lives is visible.
 2. A fixed-width Table of Contents HTML comment right under <!DOCTYPE html>
    listing each section's exact line range, tag, name and a short summary.
 3. A matching one-line [SEC-XX] banner comment above each section, written
    in the comment syntax of its own block (CSS, HTML markup, or JS).
 4. The ToC block height is fixed BEFORE line numbers are computed, so every
    range matches the final file line-for-line; the builder then re-verifies
    the real line of every banner and patches the table if anything shifted
    (the patch loop cannot change the block height, so it converges at once).
"""
import re, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index_pt33.html'

data = open(SRC, encoding='utf-8').read()
edits = []

def sub1(old, new, what):
    global data
    n = data.count(old)
    assert n == 1, f'{what}: expected 1 match, found {n}'
    data = data.replace(old, new, 1)
    edits.append(what)

# ─────────────────────────────────────────────────────────────────────────────
# 1. VERSION BUMP  PT3.2 → PT3.3  (the description grows by 4 lines BEFORE the
#    anchors are located, so every later line number already accounts for it)
# ─────────────────────────────────────────────────────────────────────────────
sub1('<!-- v26.12.24-PT3.2 · Built on the Idle Clicker Template by Vegetato',
     '<!-- v26.12.24-PT3.3 · Built on the Idle Clicker Template by Vegetato',
     'version: header comment')

sub1('     PT3.2 fix pass: the raid info frame rides ABOVE the roof line again — both',
     '     PT3.3 dev update: a fixed-width TABLE OF CONTENTS now rides directly under\n'
     '     the DOCTYPE — the whole file is grouped into game-specific [SEC-XX]\n'
     '     sections across CSS, markup and JS (decimal subs where a feature spans\n'
     '     languages), each with exact verified line ranges and a banner comment.\n'
     '     PT3.2 fix pass: the raid info frame rides ABOVE the roof line again — both',
     'header: PT3.3 description (+4 lines)')

sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.2',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.3',
     'version: source banner')

sub1("version: 'v26.12.24-PT3.2',",
     "version: 'v26.12.24-PT3.3',",
     'version: GAME.version')

# ─────────────────────────────────────────────────────────────────────────────
# 2. THE SECTION TABLE — document order, feature-numbered.
#    kind: html → <!-- -->, css → /* */ (2-space indent), js → // (indent set)
# ─────────────────────────────────────────────────────────────────────────────
# (tag, name, toc summary, banner blurb, anchor, kind, js_indent)
SECTIONS = [
 ('01',    'DOCUMENT HEAD & IDENTITY · MARKUP', 'html, head, meta, PWA manifest, fonts, icons', 'meta, PWA links, fonts, icon data', ('line', '<html lang="en">'), 'html', 0),
 ('02.1',  'THEME & BASE STYLES · CSS',         'style open, root vars, stage, frame, canvas',  'root vars, stage, frame, canvas',  ('line', '<style>'), 'html', 0),
 ('03.1',  'HUD & LAYOUT · CSS',                'HP/gold/combo cards, pips, banners, party frame', 'info cards, pips, banners, party frame', ('line_n', ('/* ---------- HUD ---------- */', 1)), 'css', 0),
 ('04.1',  'SHARED UI & MODALS · CSS',          'buttons, modals, cards, slots, dice, toasts',  'buttons, modals, slots, dice, toasts', ('line', '/* ---------- buttons ---------- */'), 'css', 0),
 ('05.1',  'TOWN & GUILD · CSS',                'town overlay, rail tabs, PT5 sidebar',         'town overlay, rail tabs, sidebar', ('line', '/* ---------- town ---------- */'), 'css', 0),
 ('03.2',  'HUD & LAYOUT · PT5 TRAY CSS',       'info card dock, party tray, log tray (PT3.2)', 'tray + dock overrides (PT3.2)',    ('line', '/* ---------- PT5: horizontal party HUD (right of the event log) ---------- */'), 'css', 0),
 ('07.1',  'MARKET & ECONOMY · CSS',            'market ledger polish (PT5)',                   'market ledger polish',             ('line', '/* ---------- PT5: market ledger polish ---------- */'), 'css', 0),
 ('06.1',  'MINIGAMES & GAMBLING · CSS',        'three-card dragon deck styling (PT5)',         'three-card dragon deck',           ('line', '/* ---------- PT5: three-card dragon ---------- */'), 'css', 0),
 ('03.3',  'HUD & LAYOUT · PT2 OVERRIDE CSS',   'icon sizing, party HUD, boon dock (PT2)',      'icons, party HUD, boon dock',      ('line', '/* ---------- PT2 (v26.12.24-PT2): game-icons.net inline icons ---------- */'), 'css', 0),
 ('07.2',  'MARKET & ECONOMY · PT2 RESKIN CSS', 'market reskin, companion unlock cards (PT2)',  'market reskin, companion cards',   ('line', '/* ---------- PT2: market reskin (Tavern & Tyrants reference) ---------- */'), 'css', 0),
 ('02.2',  'THEME & RESPONSIVE TIERS · CSS',    'portrait + Android tiers, style/head close',   'portrait + Android tiers',         ('line', '/* ---------- portrait / tall screens: escape the 16:9 letterbox ---------- */'), 'css', 0),
 ('03.4',  'HUD & LAYOUT · MARKUP',             'stage, menu bar, frame, HUD cards, trays',     'stage, frame, HUD cards, trays',   ('line', '<body>'), 'html', 0),
 ('05.2',  'TOWN & GUILD · MARKUP',             'town overlay, modal root, toast root',         'town, modal root, toast root',     ('line', '<div id="town">'), 'html', 0),
 ('13',    'EMBEDDED ASSETS · DATA',            'ASSETS base64 sprite + audio pack (one line)', 'window.ASSETS base64 pack',        ('script', 1), 'html', 0),
 ('14',    'GAME CORE & UTILITIES · JS',        'source banner, GAME, fmt, rng, combat math',   'GAME, fmt, rng, combat math',      ('script', 2), 'html', 0),
 ('04.3',  'ICONS · SHARED UI JS',              'game-icons SVG registry + gi() helper',        'game-icons registry + gi()',       ('prefix', '/* ═══ PT2: GAME-ICONS'), 'js', 0),
 ('08.1',  'UPGRADES & GEAR · JS DATA',         'merchant upgrade definitions',                 'merchant upgrade defs',            ('line', '/* ── MERCHANT upgrades · template DNA: cost ×1.4 per level ─────────── */'), 'js', 0),
 ('09.1',  'MONSTERS & COMBAT · JS DATA',       'enemy roster, tiers, boss flavor',             'enemy roster defs',                ('line', '/* ── ENEMIES · template roster + D&D flavor ────────────────────────── */'), 'js', 0),
 ('08.2',  'UPGRADES & BOONS · JS DATA',        'eldritch augment definitions',                 'eldritch augment defs',            ('line', '/* ── AUGMENTS (draft 1-of-3 after each Tyrant) ─────────────────────── */'), 'js', 0),
 ('06.3',  'MINIGAMES & DICE · JS DATA',        'DM encounters, die art, d20 wanderer buffs',   'DM encounters, die art, gd20',     ('line', '/* ── DM ENCOUNTERS (in-run d20 events) ─────────────────────────────── */'), 'js', 0),
 ('05.3',  'TOWN & GUILD · JS DATA',            'renown perks, guild ventures',                 'renown perks, ventures data',      ('line', '/* ── RENOWN PERKS (meta, from the Tavern & Tyrants tree) ───────────── */'), 'js', 0),
 ('07.3',  'MARKET & ECONOMY · JS DATA',        'fighter market roster',                        'fighter market roster',            ('line', '/* ── FIGHTER MARKET (lite, from the Tavern & Tyrants pit) ──────────── */'), 'js', 0),
 ('10',    'AUDIO ENGINE · JS',                 'WebAudio synth, SFX + music playback',         'WebAudio SFX + music',             ('line', '/* ═══════════ AUDIO ENGINE ═══════════ */'), 'js', 0),
 ('11',    'SAVE / LOAD · JS',                  'localStorage saves, snapshots, export/import', 'saves, snapshots, export/import',  ('line', '/* ═══════════ SAVE SYSTEM ═══════════ */'), 'js', 0),
 ('09.2',  'MONSTERS & COMBAT · RUN ENGINE JS', 'run state, ZONES, raid slots, pets, recalc',   'run state, ZONES, raid, pets',     ('line', '/* ═════════════════ RUN ENGINE ═══════════════ */'), 'js', 0),
 ('09.3',  'MONSTERS & COMBAT · SPAWNING JS',   'phases, waves, floor flow, boss spawns',       'phases, waves, boss spawns',       ('line', '/* ── phases & spawning ─────────────────────────────────────────── */'), 'js', 0),
 ('09.4',  'MONSTERS & COMBAT · CORE JS',       'clicks, damage, coins, allies, AI, d20, run end', 'click core, damage, coins, allies, AI, run end', ('line', '/* ── click attack (the clicker core) ───────────────────────────── */'), 'js', 0),
 ('12',    'RENDERER & BIOMES · JS',            'canvas draw, sprites, biome bands',            'canvas draw, biome bands',         ('line', '/* ═════════════════ RENDERER ═══════════════ */'), 'js', 0),
 ('03.5',  'HUD & LAYOUT · JS',                 'menu bar, HUD render, party tray, toasts, log', 'menu bar, HUD render, toasts',    ('prefix', '/* ═════════════════ PT3 MENU BAR'), 'js', 0),
 ('04.2',  'SHARED UI & MODALS · JS',           'modal veil/card core helpers',                 'modal veil/card core',             ('line', '/* ---------- modal core ---------- */'), 'js', 2),
 ('08.3',  'UPGRADES & BOONS · JS DRAFT MODAL', 'post-boss augment draft (1-of-3)',             'augment draft modal',              ('line', '/* ---------- DRAFT modal ---------- */'), 'js', 2),
 ('07.4',  'MARKET & GEAR SHOP · JS',           'between-floor merchant shop',                  'between-floor merchant modal',     ('line', '/* ---------- MERCHANT modal (between floors) ---------- */'), 'js', 2),
 ('06.4',  'MINIGAMES & DICE · JS DM MODAL',    'DM intervention modal + d20 roll',             'DM intervention modal + roll',     ('line', '/* ---------- DM EVENT modal ---------- */'), 'js', 2),
 ('09.5',  'MONSTERS & COMBAT · JS RUN END',    'run end, death and victory screens',           'run end + death screens',          ('line', '/* ---------- RUN END modal ---------- */'), 'js', 2),
 ('05.4',  'TOWN & GUILD · JS TOWN UI',         'town shell, rail tabs, header',                'town shell + rail tabs',           ('line', '/* ---------- TOWN ---------- */'), 'js', 2),
 ('06.2',  'MINIGAMES & GAMBLING · JS TAVERN',  'tavern dice duel + three-card dragon',         'tavern duel + dragon game',        ('line', '/* ---------- TAVERN (gambling) ---------- */'), 'js', 2),
 ('07.5',  'MARKET & ECONOMY · JS MARKET TAB',  'fighter market tab and ledger',                'fighter market tab + ledger',      ('line', '/* ---------- MARKET ---------- */'), 'js', 2),
 ('05.5',  'TOWN & GUILD · JS VENTURES',        'guild ventures tab, offline income',           'ventures tab, offline income',     ('line', '/* ---------- VENTURES ---------- */'), 'js', 2),
 ('05.6',  'TOWN & GUILD · JS RECORDS/SETTINGS','records, settings, welcome back',              'records, settings, welcome back',  ('line', '/* ---------- RECORDS ---------- */'), 'js', 2),
 ('15',    'RUN SERVICES · JS',                 'market sim ticks, combat log, coach',          'market sim, combat log, coach',    ('line', '/* ── market sim (ticks in town AND during runs) ─────────────────── */'), 'js', 0),
 ('16',    'GAME LOOP, INPUT & BOOT · JS',      'run start, input, buttons, main loop, boot',   'run start, input, loop, boot',     ('line', '/* ═════════════════ MAIN · INPUT · BOOT ═════════════════ */'), 'js', 0),
 ('06.5',  'MINIGAMES & DICE · SVG DEFS & TAIL','golden dice SVG defs, body/html close',        'golden dice SVG defs + doc tail',  ('prefix', '<!-- PT3.1: shared SVG defs'), 'html', 0),
]

# ─────────────────────────────────────────────────────────────────────────────
# 3. LOCATE EVERY ANCHOR in the bumped text (1-based line numbers)
# ─────────────────────────────────────────────────────────────────────────────
lines = data.split('\n')

def find_anchor(spec):
    kindspec, arg = spec
    if kindspec == 'line_n':                      # nth stripped-line match
        text, nth = arg
        hits = [i for i, l in enumerate(lines, 1) if l.strip() == text]
        assert len(hits) >= nth, f'anchor {text!r}: {len(hits)} matches, need #{nth}'
        return hits[nth - 1]
    if kindspec == 'script':                      # nth bare <script> open tag
        hits = [i for i, l in enumerate(lines, 1) if l.strip() == '<script>']
        assert len(hits) >= arg, f'script anchor #{arg}: only {len(hits)} found'
        return hits[arg - 1]
    if kindspec == 'line':                        # unique stripped-line match
        hits = [i for i, l in enumerate(lines, 1) if l.strip() == arg]
        assert len(hits) == 1, f'anchor {arg!r}: {len(hits)} matches'
        return hits[0]
    hits = [i for i, l in enumerate(lines, 1) if l.strip().startswith(arg)]
    assert len(hits) == 1, f'prefix anchor {arg!r}: {len(hits)} matches'
    return hits[0]

starts = []
for tag, name, summ, blurb, spec, kind, ind in SECTIONS:
    starts.append(find_anchor(spec))
assert starts == sorted(starts) and len(set(starts)) == len(starts), 'section starts not strictly increasing'
html_close = next(i for i, l in enumerate(lines, 1) if l.strip() == '</html>')

N = len(SECTIONS)                       # 42 banner sections
# ─────────────────────────────────────────────────────────────────────────────
# 4. FIXED TOC HEIGHT FIRST — then every line number follows from it
# ─────────────────────────────────────────────────────────────────────────────
CHROME_TOP = [
 '<!-- ═════════════════════════════════════════════════════════════════════════════════════════════',
 '     CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.3 · TABLE OF CONTENTS',
 '     Every section opens with a one-line [SEC-XX] banner comment written in the',
 '     syntax of its own block: CSS blocks use slash-star comments, HTML markup',
 '     uses angle-bracket comments, JavaScript uses double-slash comments. Each',
 '     range below INCLUDES its banner line and runs to the line just above the',
 '     next banner (L1 above this block is the DOCTYPE). Decimal sub-tags tie the',
 '     CSS, markup and JS parts of one feature together. All line numbers were',
 '     verified line-for-line against the shipped file.',
 '     ═════════════════════════════════════════════════════════════════════════════════════════════',
]
COL_HEADER = ('     ' + f'{"LINES":<11}' + '  ' + f'{"TAG":<10}' + '  '
              + f'{"SECTION":<36}' + '  WHAT LIVES HERE')
CLOSING    = '     ═════════════════════════════════════════════════════════════════════════════════════════════ -->'
H = len(CHROME_TOP) + 1 + (N + 1) + 1   # chrome + column header + entries + closer

def fmt_range(a, b):
    return f'L{a:04d}-L{b:04d}'

def entry_line(rng, tag, name, summ):
    return f'     {rng}  {"[" + tag + "]":<10}  {name:<36}  {summ}'

def build_toc(starts_final, end_last):
    """starts_final: final banner line per section (doc order); returns ToC lines."""
    toc = list(CHROME_TOP)
    toc.append(COL_HEADER)
    toc.append(entry_line(fmt_range(2, 1 + H), 'SEC-00', 'TABLE OF CONTENTS · THIS MAP',
                          'the navigation block you are reading'))
    for k in range(N):
        end = starts_final[k + 1] - 1 if k + 1 < N else end_last
        toc.append(entry_line(fmt_range(starts_final[k], end),
                              'SEC-' + SECTIONS[k][0], SECTIONS[k][1], SECTIONS[k][2]))
    toc.append(CLOSING)
    assert len(toc) == H, f'ToC height drifted: {len(toc)} != {H}'
    return toc

def banner_text(k):
    tag, name, summ, blurb, spec, kind, ind = SECTIONS[k]
    if kind == 'html':
        return f'<!-- [SEC-{tag}] {name} · {blurb} -->'
    if kind == 'css':
        return f'  /* [SEC-{tag}] {name} · {blurb} */'
    pad = ' ' * ind
    return f'{pad}// [SEC-{tag}] {name} · {blurb}'

# final banner line = bumped original start + H + (banners already inserted above it)
starts_final = [starts[k] + H + k for k in range(N)]
end_last = html_close + H + N
toc_lines = build_toc(starts_final, end_last)

# ─────────────────────────────────────────────────────────────────────────────
# 5. ASSEMBLE — ToC under the DOCTYPE, banners above each section start
# ─────────────────────────────────────────────────────────────────────────────
banner_at = {starts[k]: banner_text(k) for k in range(N)}
out = [lines[0]] + toc_lines
for i, l in enumerate(lines, 1):
    if i == 1:
        continue
    if i in banner_at:
        out.append(banner_at[i])
    out.append(l)
final = '\n'.join(out)

# ─────────────────────────────────────────────────────────────────────────────
# 6. VERIFY + PATCH LOOP — re-read the REAL file, recompute, patch the ToC if
#    any line shifted (patching only edits numbers, never the block height)
# ─────────────────────────────────────────────────────────────────────────────
def verify(text, verbose=False):
    ls = text.split('\n')
    errs = []
    if ls[0] != '<!DOCTYPE html>':
        errs.append('L1 is not the DOCTYPE')
    if not ls[1].startswith('<!-- ═'):
        errs.append('ToC does not open at L2')
    if not ls[H].rstrip().endswith('-->'):
        errs.append(f'ToC closer is not at L{1 + H}')
    # parse the table
    table = []
    for l in ls[2:1 + H]:
        m = re.match(r'\s+L(\d+)-L(\d+)\s+\[(SEC-[^\]]+)\]', l)
        if m:
            table.append((int(m.group(1)), int(m.group(2)), m.group(3)))
    if len(table) != N + 1:
        errs.append(f'ToC parses {len(table)} entries, expected {N + 1}')
    # find the real banners outside the ToC
    banners = []
    for i, l in enumerate(ls, 1):
        if i <= 1 + H:
            continue
        m = re.match(r'\s*(?:<!--|/\*|//)\s*\[(SEC-[^\]]+)\]', l)
        if m:
            banners.append((i, m.group(1)))
    if len(banners) != N:
        errs.append(f'found {len(banners)} banners, expected {N}')
    # tag order
    want_tags = ['SEC-' + s[0] for s in SECTIONS]
    got_tags = [t for _, t in banners]
    if got_tags != want_tags:
        errs.append(f'banner tag order mismatch: {got_tags[:5]}...')
    # ranges vs reality
    for (bl, bt), (tstart, tend, ttag) in zip(banners, table[1:]):
        if bt != ttag:
            errs.append(f'tag mismatch in table at L{bl}')
        if bl != tstart:
            errs.append(f'{bt}: table says L{tstart}, banner is at L{bl}')
        if tend < tstart:
            errs.append(f'{bt}: inverted range')
    # contiguity + last end
    for a, b in zip(table, table[1:]):
        if b[0] != a[1] + 1:
            errs.append(f'gap between {a[2]} and {b[2]}')
    html_final = next(i for i, l in enumerate(ls, 1) if l.strip() == '</html>')
    if table and table[-1][1] != html_final:
        errs.append(f'last section ends L{table[-1][1]}, </html> is at L{html_final}')
    if table and table[0][:2] != (2, 1 + H):
        errs.append('SEC-00 range wrong')
    # no stray double-hyphen inside the ToC comment (HTML comment safety):
    # the opener may carry <!-- and the closer may carry -->, nothing else may
    if not ls[1].startswith('<!--') or '--' in ls[1][4:]:
        errs.append('ToC opener malformed or contains stray double hyphen')
    for l in ls[2:H]:
        if '--' in l:
            errs.append(f'double hyphen inside ToC: {l[:60]!r}')
    if not ls[H].rstrip().endswith('-->') or '--' in ls[H].rstrip()[:-3]:
        errs.append('ToC closer malformed or contains stray double hyphen')
    if verbose:
        print(f'  verify: {len(ls)} lines, ToC L2-L{1 + H}, {len(banners)} banners, table {len(table)} entries')
    return errs, banners

errs, banners = verify(final, verbose=True)
for attempt in range(3):
    if not errs:
        break
    print(f'  patching the table from real banner lines (pass {attempt + 1})…')
    starts_final = [bl for bl, _ in banners]
    toc_lines = build_toc(starts_final, html_close + H + N)
    out = [lines[0]] + toc_lines
    for i, l in enumerate(lines, 1):
        if i == 1:
            continue
        if i in banner_at:
            out.append(banner_at[i])
        out.append(l)
    final = '\n'.join(out)
    errs, banners = verify(final, verbose=True)
assert not errs, 'TOC verification failed:\n  ' + '\n  '.join(errs)

open(DST, 'w', encoding='utf-8').write(final)
print(f'v26.12.24-PT3.3 build written → {DST}')
print(f'{len(edits)} version edits + ToC (fixed {H} lines) + {N} section banners, verified line-for-line')
for e in edits:
    print('  ✓', e)
