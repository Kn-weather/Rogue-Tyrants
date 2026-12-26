#!/usr/bin/env python3
"""build.py — the one-command builder for Critical Elements: Rogue Tyrants.

Restructure R1 of the v26.12.27-PT-R# plan (Update Planning, 6:46 AM 12/26):
the game now lives as source files under src/ and this script combines them
into the single self-contained index.html.

  * One command creates one index.html. The files are concatenated in their
    ORIGINAL section order (the MANIFEST below) — never alphabetical, never
    re-ordered: CSS cascade order and JS load order are load-bearing.
  * The fixed-width TABLE OF CONTENTS ([SEC-00], lines 2-56 of the built
    file) is REGENERATED on every build with exact, verified line ranges,
    exactly as the PT3.3 dev update specified.
  * The version stamp comes from version.txt (repo root). The token
    {{VERSION}} inside a source file is replaced with it — bump version.txt,
    run the build, and every stamped surface updates together.
  * The build FAILS LOUDLY, naming the file and the problem, if a section
    file is missing, its [SEC-xx] banner does not match the manifest, a
    token is left unresolved, or a regenerated ToC range does not match the
    real banner line positions.

AI-EDITOR STANDING DIRECTIVE: index.html is GENERATED. Never edit it by
hand — edit the source files under src/ (and version.txt / settings), then
run this build. Editing index.html directly throws your work away: the next
build overwrites it.

Usage:
  python build.py                # build index.html from src/ + version.txt
  python build.py --check        # build with extra verbose verification
  python build.py --verify REF   # assemble in memory and byte-compare vs REF
                                 #   (never writes; exit 2 + diff on mismatch)
  python build.py --toc-txt PATH # after building, also refresh the docs ToC
                                 #   text copy at PATH (tools/Docs/...)
  python build.py --out PATH     # write the build somewhere else
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

DOCTYPE = '<!DOCTYPE html>'
TOC_HEIGHT = 55          # the ToC block occupies L2-L56 — fixed height (PT3.3 rule)
VERSION_TOKEN = '{{VERSION}}'
VER_RX = re.compile(r'v\d{2}\.\d{2}\.\d{2}-PT(?:-R)?\d+(?:\.\d+)?')  # PTn and PT-Rn

# ── ToC frame lines (byte-exact, verified against the v26.12.26-PT3 build) ──
TOC_TOP    = '<!-- ' + '═' * 93
TOC_TITLE  = '     CRITICAL ELEMENTS: ROGUE TYRANTS · {ver} · TABLE OF CONTENTS'
TOC_PROSE = [
    '     Every section opens with a one-line [SEC-XX] banner comment written in the',
    '     syntax of its own block: CSS blocks use slash-star comments, HTML markup',
    '     uses angle-bracket comments, JavaScript uses double-slash comments. Each',
    '     range below INCLUDES its banner line and runs to the line just above the',
    '     next banner (L1 above this block is the DOCTYPE). Decimal sub-tags tie the',
    '     CSS, markup and JS parts of one feature together. All line numbers were',
    '     verified line-for-line against the shipped file.',
]
TOC_SEP    = '     ' + '═' * 93
TOC_HEADER = '     LINES        TAG         SECTION                               WHAT LIVES HERE'
TOC_BOTTOM = '     ' + '═' * 93 + ' -->'

# ── The 43 ToC rows: [SEC-00] (this map) + the 42 code sections, in build order.
#    (tag, SECTION column, WHAT LIVES HERE column) — original text, kept verbatim.
TOC_ROWS = [
    ('00',    'TABLE OF CONTENTS · THIS MAP', 'the navigation block you are reading'),
    ('01',    'DOCUMENT HEAD & IDENTITY · MARKUP', 'html, head, meta, PWA manifest, fonts, icons'),
    ('02.1',  'THEME & BASE STYLES · CSS', 'style open, root vars, stage, frame, canvas'),
    ('03.1',  'HUD & LAYOUT · CSS', 'HP/gold/combo cards, pips, banners, party frame'),
    ('04.1',  'SHARED UI & MODALS · CSS', 'buttons, modals, cards, slots, dice, toasts'),
    ('05.1',  'TOWN & GUILD · CSS', 'town overlay, rail tabs, PT5 sidebar'),
    ('03.2',  'HUD & LAYOUT · PT5 TRAY CSS', 'info card dock, party tray, log tray (PT3.2)'),
    ('07.1',  'MARKET & ECONOMY · CSS', 'market ledger polish (PT5)'),
    ('06.1',  'MINIGAMES & GAMBLING · CSS', 'three-card dragon deck styling (PT5)'),
    ('03.3',  'HUD & LAYOUT · PT2 OVERRIDE CSS', 'icon sizing, party HUD, boon dock (PT2)'),
    ('07.2',  'MARKET & ECONOMY · PT2 RESKIN CSS', 'market reskin, companion unlock cards (PT2)'),
    ('02.2',  'THEME & RESPONSIVE TIERS · CSS', 'portrait + Android tiers, style/head close'),
    ('03.4',  'HUD & LAYOUT · MARKUP', 'stage, menu bar, frame, HUD cards, trays'),
    ('05.2',  'TOWN & GUILD · MARKUP', 'town overlay, modal root, toast root'),
    ('13',    'EMBEDDED ASSETS · DATA', 'ASSETS base64 sprite + audio pack (one line)'),
    ('14',    'GAME CORE & UTILITIES · JS', 'source banner, GAME, fmt, rng, combat math'),
    ('04.3',  'ICONS · SHARED UI JS', 'game-icons SVG registry + gi() helper'),
    ('08.1',  'UPGRADES & GEAR · JS DATA', 'merchant upgrade definitions'),
    ('09.1',  'MONSTERS & COMBAT · JS DATA', 'enemy roster, tiers, boss flavor'),
    ('08.2',  'UPGRADES & BOONS · JS DATA', 'eldritch augment definitions'),
    ('06.3',  'MINIGAMES & DICE · JS DATA', 'DM encounters, die art, d20 wanderer buffs'),
    ('05.3',  'TOWN & GUILD · JS DATA', 'renown perks, guild ventures'),
    ('07.3',  'MARKET & ECONOMY · JS DATA', 'fighter market roster'),
    ('10',    'AUDIO ENGINE · JS', 'WebAudio synth, SFX + music playback'),
    ('11',    'SAVE / LOAD · JS', 'localStorage saves, snapshots, export/import'),
    ('09.2',  'MONSTERS & COMBAT · RUN ENGINE JS', 'run state, ZONES, raid slots, pets, recalc'),
    ('09.3',  'MONSTERS & COMBAT · SPAWNING JS', 'phases, waves, floor flow, boss spawns'),
    ('09.4',  'MONSTERS & COMBAT · CORE JS', 'clicks, damage, coins, allies, AI, d20, run end'),
    ('12',    'RENDERER & BIOMES · JS', 'canvas draw, sprites, biome bands'),
    ('03.5',  'HUD & LAYOUT · JS', 'menu bar, HUD render, party tray, toasts, log'),
    ('04.2',  'SHARED UI & MODALS · JS', 'modal veil/card core helpers'),
    ('08.3',  'UPGRADES & BOONS · JS DRAFT MODAL', 'post-boss augment draft (1-of-3)'),
    ('07.4',  'MARKET & GEAR SHOP · JS', 'between-floor merchant shop'),
    ('06.4',  'MINIGAMES & DICE · JS DM MODAL', 'DM intervention modal + d20 roll'),
    ('09.5',  'MONSTERS & COMBAT · JS RUN END', 'run end, death and victory screens'),
    ('05.4',  'TOWN & GUILD · JS TOWN UI', 'town shell, rail tabs, header'),
    ('06.2',  'MINIGAMES & GAMBLING · JS TAVERN', 'tavern dice duel + three-card dragon'),
    ('07.5',  'MARKET & ECONOMY · JS MARKET TAB', 'fighter market tab and ledger'),
    ('05.5',  'TOWN & GUILD · JS VENTURES', 'guild ventures tab, offline income'),
    ('05.6',  'TOWN & GUILD · JS RECORDS/SETTINGS', 'records, settings, welcome back'),
    ('15',    'RUN SERVICES · JS', 'market sim ticks, combat log, coach'),
    ('16',    'GAME LOOP, INPUT & BOOT · JS', 'run start, input, buttons, main loop, boot'),
    ('06.5',  'MINIGAMES & DICE · SVG DEFS & TAIL', 'golden dice SVG defs, body/html close'),
]

# ── The build manifest: 42 sections, ORIGINAL FILE ORDER.
#    (sec, source path, wrapper lines injected right after the banner line,
#     wrapper lines appended after the section's last line)
#    Wrappers keep every .css file free of <style> tags and every .js file
#    free of <script> tags — the build owns the document skeleton.
MANIFEST = [
    ('01',   'src/page/01-head.html',            [], []),
    ('02.1', 'src/styles/02.1-theme-base.css',   ['<style>'], []),
    ('03.1', 'src/styles/03.1-hud.css',          [], []),
    ('04.1', 'src/styles/04.1-shared-ui.css',    [], []),
    ('05.1', 'src/styles/05.1-town.css',         [], []),
    ('03.2', 'src/styles/03.2-hud-tray.css',     [], []),
    ('07.1', 'src/styles/07.1-market.css',       [], []),
    ('06.1', 'src/styles/06.1-minigames.css',    [], []),
    ('03.3', 'src/styles/03.3-hud-overrides.css', [], []),
    ('07.2', 'src/styles/07.2-market-reskin.css', [], []),
    ('02.2', 'src/styles/02.2-responsive.css',   [], ['</style>', '</head>']),
    ('03.4', 'src/page/03.4-hud-markup.html',    ['<body>'], []),
    ('05.2', 'src/page/05.2-town-markup.html',   [], []),
    ('13',   'src/assets/13-assets.js',          ['<script>'], ['</script>']),
    ('14',   'src/core/14-core.js',              ['<script>'], []),
    ('04.3', 'src/ui/04.3-icons.js',             [], []),
    ('08.1', 'src/data/08.1-shop.js',            [], []),
    ('09.1', 'src/data/09.1-foes.js',            [], []),
    ('08.2', 'src/data/08.2-augments.js',        [], []),
    ('06.3', 'src/data/06.3-encounters.js',      [], []),
    ('05.3', 'src/data/05.3-perks-ventures.js',  [], []),
    ('07.3', 'src/data/07.3-fighters.js',        [], []),
    ('10',   'src/core/10-audio.js',             [], []),
    ('11',   'src/core/11-saveload.js',          [], []),
    ('09.2', 'src/combat/09.2-run-engine.js',    [], []),
    ('09.3', 'src/combat/09.3-spawning.js',      [], []),
    ('09.4', 'src/combat/09.4-combat-core.js',   [], []),
    ('12',   'src/render/12-renderer.js',        [], []),
    ('03.5', 'src/ui/03.5-hud.js',               [], []),
    ('04.2', 'src/ui/04.2-modals.js',            [], []),
    ('08.3', 'src/ui/08.3-draft-modal.js',       [], []),
    ('07.4', 'src/ui/07.4-merchant.js',          [], []),
    ('06.4', 'src/ui/06.4-dm-modal.js',          [], []),
    ('09.5', 'src/combat/09.5-run-end.js',       [], []),
    ('05.4', 'src/town/05.4-town-shell.js',      [], []),
    ('06.2', 'src/town/06.2-tavern.js',          [], []),
    ('07.5', 'src/town/07.5-market-tab.js',      [], []),
    ('05.5', 'src/town/05.5-ventures.js',        [], []),
    ('05.6', 'src/town/05.6-records-settings.js', [], []),
    ('15',   'src/core/15-run-services.js',      [], []),
    ('16',   'src/core/16-loop-boot.js',         [], ['</script>']),
    ('06.5', 'src/page/06.5-svg-defs-tail.html', [], []),
]

BANNER_RX = re.compile(r'^\s*(?:<!--|/\*|//)\s*\[SEC-([0-9]+(?:\.[0-9]+)?)\]')


class BuildError(Exception):
    pass


def fail(path, msg):
    raise BuildError(f'{path}: {msg}')


def load_version():
    vpath = os.path.join(HERE, 'version.txt')
    if not os.path.isfile(vpath):
        fail('version.txt', 'missing — the version stamp lives here and nowhere else')
    ver = open(vpath, encoding='utf-8').read().strip()
    if not VER_RX.fullmatch(ver):
        fail('version.txt', f'{ver!r} is not a valid vYY.MM.DD-PTn / vYY.MM.DD-PT-Rn stamp')
    return ver


def read_section(sec, path, after_banner, append, ver):
    """Read one source file, validate it, stamp the version, inject wrappers."""
    full = os.path.join(HERE, path)
    if not os.path.isfile(full):
        fail(path, 'source file missing')
    raw = open(full, encoding='utf-8').read()
    if not raw.endswith('\n'):
        fail(path, 'file must end with a newline')
    lines = raw.split('\n')[:-1]
    if not lines:
        fail(path, 'file is empty')
    if f'[SEC-{sec}]' not in lines[0]:
        fail(path, f'first line must be the [SEC-{sec}] banner comment')
    stamped = []
    for n, ln in enumerate(lines, 1):
        if VERSION_TOKEN in ln:
            ln = ln.replace(VERSION_TOKEN, ver)
        if VERSION_TOKEN in ln or ('{{' in ln and '}}' in ln):
            fail(path, f'line {n}: unresolved token after version stamping')
        stamped.append(ln)
    return [stamped[0]] + list(after_banner) + stamped[1:] + list(append)


def assemble(ver):
    """Assemble the full file. Returns (lines, {sec: (start,end)})."""
    if [m[0] for m in MANIFEST] != [t for t, _, _ in TOC_ROWS if t != '00']:
        raise BuildError('MANIFEST and TOC_ROWS disagree on section order — fix build.py')
    body, pos, cursor = [], {}, 2 + TOC_HEIGHT   # L1 DOCTYPE, L2-L56 ToC, body from L57
    for sec, path, after_banner, append in MANIFEST:
        chunk = read_section(sec, path, after_banner, append, ver)
        start = cursor
        end = cursor + len(chunk) - 1
        pos[sec] = (start, end)
        body.extend(chunk)
        cursor = end + 1
    toc = render_toc(ver, pos)
    lines = [DOCTYPE] + toc + body
    return lines, pos


def render_toc(ver, pos):
    rows = [('     L%04d-L%04d  [SEC-%s]' % (2, 1 + TOC_HEIGHT, '00')).ljust(30)
            + TOC_ROWS[0][1].ljust(38) + TOC_ROWS[0][2]]
    for tag, name, summary in TOC_ROWS[1:]:
        s, e = pos[tag]
        if len(name) > 36:
            raise BuildError(f'ToC name too long for the fixed columns: {name!r}')
        rows.append(('     L%04d-L%04d  [SEC-%s]' % (s, e, tag)).ljust(30)
                    + name.ljust(38) + summary)
    toc = ([TOC_TOP, TOC_TITLE.format(ver=ver)] + TOC_PROSE
           + [TOC_SEP, TOC_HEADER] + rows + [TOC_BOTTOM])
    if len(toc) != TOC_HEIGHT:
        raise BuildError(f'ToC block is {len(toc)} lines, must be exactly {TOC_HEIGHT}')
    return toc


def verify_banners(lines, pos):
    """Every [SEC-xx] banner comment must sit exactly at its table range start."""
    found = {}
    for i, ln in enumerate(lines, 1):
        m = BANNER_RX.match(ln)
        if m:
            if m.group(1) in found:
                raise BuildError(f'duplicate [SEC-{m.group(1)}] banner at L{i}')
            found[m.group(1)] = i
    if set(found) != set(pos):
        missing = sorted(set(pos) - set(found))
        extra = sorted(set(found) - set(pos))
        raise BuildError(f'banner set mismatch — missing {missing}, unexpected {extra}')
    bad = [f'[SEC-{t}] at L{found[t]}, table says L{pos[t][0]}'
           for t in pos if found[t] != pos[t][0]]
    if bad:
        raise BuildError('ToC range out of sync with real banners: ' + '; '.join(bad))
    return found


def main():
    args = sys.argv[1:]
    verify_ref = args[args.index('--verify') + 1] if '--verify' in args else None
    toc_txt = args[args.index('--toc-txt') + 1] if '--toc-txt' in args else None
    out = args[args.index('--out') + 1] if '--out' in args else os.path.join(HERE, 'index.html')
    verbose = '--check' in args

    ver = load_version()
    lines, pos = assemble(ver)
    verify_banners(lines, pos)
    data = ('\n'.join(lines) + '\n').encode('utf-8')

    if verify_ref is not None:
        ref = open(verify_ref, 'rb').read()
        if data == ref:
            print(f'VERIFIED: build is byte-identical to {verify_ref} '
                  f'({len(data):,} bytes, {len(lines)} lines, {ver})')
            return 0
        ref_lines = ref.decode('utf-8').split('\n')
        import difflib
        diff = list(difflib.unified_diff(ref_lines, lines,
                                         fromfile=os.path.basename(verify_ref),
                                         tofile='build', n=1, lineterm=''))
        print('\n'.join(diff[:120]))
        if len(diff) > 120:
            print(f'... {len(diff) - 120} more diff lines')
        n_changed = sum(1 for l in diff if l[:1] in '+-' and l[:3] not in ('+++', '---'))
        print(f'\nMISMATCH: {len(data):,} built bytes vs {len(ref):,} reference bytes '
              f'({n_changed} changed lines). Nothing was written.')
        return 2

    with open(out, 'wb') as f:
        f.write(data)

    if toc_txt:
        toc_path = os.path.join(HERE, toc_txt)
        os.makedirs(os.path.dirname(toc_path), exist_ok=True)
        with open(toc_path, 'wb') as f:
            f.write(('\n'.join(lines[1:1 + TOC_HEIGHT]) + '\n').encode('utf-8'))
        print(f'docs ToC copy refreshed: {toc_txt}')

    print(f'BUILT index.html — {len(data):,} bytes, {len(lines)} lines, version {ver}')
    print(f'  42 sections, ToC regenerated and verified banner-for-banner '
          f'(map L0002-L{1 + TOC_HEIGHT:04d}, body L{pos["01"][0]}-L{pos["06.5"][1]})')
    if verbose:
        for tag, name, _ in TOC_ROWS[1:]:
            s, e = pos[tag]
            print(f'  L{s:04d}-L{e:04d}  [SEC-{tag.ljust(4)}] {name}')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except BuildError as e:
        print(f'BUILD FAILED — {e}', file=sys.stderr)
        sys.exit(1)
