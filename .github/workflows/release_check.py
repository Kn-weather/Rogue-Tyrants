#!/usr/bin/env python3
"""release_check.py — the one-command pre-release gate.

Phase 5 of the v26.12.26-PT1 plan: "One command checks version sync,
changelog, regression tests, test saves and the final release file. It stops
on any failure and never publishes automatically."

Usage (from anywhere; paths resolve from the script location):
  python3 patch/release_check.py                 # check the repo build
  python3 patch/release_check.py --index PATH    # check a specific file
  python3 patch/release_check.py --selftest      # prove it catches broken builds

Checks, fast-to-slow — stops at the FIRST failure:
  1. RELEASE FILE   index.html exists, sane size, DOCTYPE head, </html> tail
  2. VERSION SYNC   version.txt == in-game GAME.version == ToC header stamp ==
                    source banner == file-header comment == pt3_harness's
                    expected version (so the suite cannot lag a release).
                    Accepts PTn, the restructure series PT-Rn
                    (v26.12.27-PT-R# plan) and the Reconstruction Part 2
                    series RPTn.m (v26.12.29-RPT0 plan) — every sync rule
                    is unchanged
  3. CHANGELOG      a '## [<version>] — date' section exists for exactly this version
  4. TOC INTEGRITY  44 table rows; 43 real [SEC-xx] banners; every banner sits
                    inside its row's line range; ranges tile the file with no gaps
  5. THEME (R2)     settings/theme.yaml parses via the builder's own loader,
                    every color/font is referenced by at least one token in
                    src/ (no dead settings), every token resolves to a setting
                    that exists, and the built file carries no unresolved token
  6. CHARACTERS (R3) settings/characters.yaml parses via the builder's own
                    loader, the ID sets are exactly the permanent save keys
                    (hero/king/archer/mage/engineer/cleric/necro, the six
                    specials, wolf/golem/phantom), every setting is live
                    (referenced by a token in src/ or a {ref} inside another
                    setting), every token resolves, and the built file carries
                    no unresolved token
  7. BALANCE/LAYOUT the two R4 settings files parse via the builder's own
                    loader, every setting is declared and type-checked in
                    the builder's R5 schema (BAL_TYPES / LAYOUT_TYPES:
                    num / pct / array / object), every setting is live,
                    every token resolves
  8. ENHANCEMENTS   settings/enhancements.yaml parses via the builder's own
     (RPT0.1)       loader, the ID sets are exactly the permanent save keys
                    (the 21 boon ids, the 5 golden-d20 buffs, the 10 Forge
                    perks, the 10 merchant upgrades), the field schema holds
                    (string/number typing, the three-tier whitelist, the
                    required fields per family, at least one registered
                    effect field per golden-d20 buff), every setting is
                    live, every token resolves, and the built file
                    carries no unresolved token
  9. DM (RPT0.2)    settings/dm_interventions.yaml parses and validates via
     INTERVENTIONS  the builder's own loader — the encounter ids (dm_NNN,
                    the id is the order), the true attributes, the DCs,
                    the registered effect fields, and every buff/curse
                    reference (the plan's "missing effect IDs fail
                    validation" rule), the selection knobs — and every dm
                    token resolves and is live
10. BIOMES (RPT0.3) settings/biomes.yaml parses and validates via the
                    builder's own loader — the floor ranges tile the depths
                    from floor 1 with no gaps or overlaps (the last band may
                    run open-ended), every background key is a known level
                    art (no silent fallback), every weather is registered
                    with its hex color exactly when set, the grading strings
                    are well-formed rgba/hex, and every mob_pool is a list
                    of quoted chassis ids (the vocabulary itself is cross-
                    checked by the MOBS gate, which owns the chassis since
                    RPT0.4) — and the one biome token resolves and is live
11. MOBS (RPT0.4)  settings/mobs.yaml parses and validates via the builder's
                    own loader — the five chassis (ids, names, sprite models,
                    facing, fly flags, categories, hp/dmg coefficients), the
                    band roster tables (foe display overrides, boss pairs,
                    elite champions) keyed 1:1 against biomes.yaml's band
                    ids, every sprite reference resolved against the real
                    embedded pack (no silent substitution), and every biome
                    mob_pool ref a declared normal chassis (the Mimic never
                    joins a pool) — and the one mobs token resolves and is
                    live. RPT0.5: mobs publishes only the files through mobs —
                    a broken sprites.yaml belongs to the SPRITES gate below
12. SPRITES (RPT0.5) settings/sprites.yaml parses and validates via the
                    builder's own loader — the animation families (the clip
                    vocabulary, frame counts, rates, starting offsets; every
                    frame key walked IN ORDER against the real embedded
                    pack), the party bindings (exactly the runtime ids, each
                    family carrying the idle/attack draw contract), the
                    statics catalog (CLOSED: every pack key is a declared
                    clip frame or a declared static), the facing vocabulary
                    (west/east — [SEC-12] mirrors when the art opposes the
                    draw) in agreement with every family mobs.yaml names,
                    and the one sprites token live — the LAST settings
                    gate: it loads the full settings tree (and re-proves
                    every earlier file's loader)
13. DOCS TOC PAIR  the R6 docs pair is in sync: tools/Docs/Html Table Of
                    Contents.txt is the byte-copy of the release file's ToC
                    block, tools/Docs/Repo Tree Table Of Contents.txt is the
                    render of build.py's REPO_TREE registry at this version,
                    the registry matches the real tree (every declared path
                    exists; no undeclared file in a mapped folder), and the
                    two files cross-reference each other
14. REGRESSIONS    the full pt3_harness suite (101 checks — includes the test-save
                    fixtures and the failed-load/import/backup paths) passes on
                    the EXACT release file

Never publishes. Exit 0 only when every check passes.
"""
import json, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VER_RX = re.compile(r'v\d{2}\.\d{2}\.\d{2}-(?:PT(?:-R)?|RPT|DEV-PT|DEV-RPT)\d+(?:\.\d+)?')  # PTn · PT-Rn · RPTn.m · DEV-PTn.m · DEV-RPTn.m

def find_root():
    """patch/release_check.py -> repo root (dir with version.txt)."""
    d = HERE
    for _ in range(4):
        if os.path.isfile(os.path.join(d, 'version.txt')):
            return d
        d = os.path.dirname(d)
    return None

def fail(stage, msg):
    print(f"FAIL  [{stage}] {msg}")
    print("\nrelease check FAILED — nothing was published, nothing was changed.")
    sys.exit(1)

def ok(stage, msg=''):
    print(f"PASS  [{stage}] {msg}")

def check_file(idx):
    if not os.path.isfile(idx):
        fail('RELEASE FILE', f"not found: {idx}")
    size = os.path.getsize(idx)
    if not (1_000_000 <= size <= 25_000_000):
        fail('RELEASE FILE', f"implausible size {size:,} bytes")
    with open(idx, 'r', encoding='utf-8') as f:
        html = f.read()
    if not html.lstrip().startswith('<!DOCTYPE html>'):
        fail('RELEASE FILE', 'does not start with <!DOCTYPE html>')
    if not html.rstrip().endswith('</html>'):
        fail('RELEASE FILE', 'does not end with </html> — truncated build?')
    ok('RELEASE FILE', f"{os.path.basename(idx)} · {size:,} bytes · DOCTYPE + </html> present")
    return html

def check_version_sync(root, html, quiet=False):
    ver = open(os.path.join(root, 'version.txt')).read().strip()
    if not VER_RX.fullmatch(ver):
        fail('VERSION SYNC', f"version.txt is not a valid vYY.MM.DD-PTn stamp: {ver!r}")
    lines = html.splitlines()
    problems = []
    mv = re.search(r"version:\s*'(v[^']+)'", html)
    if not mv:
        problems.append("no GAME.version literal ('version: v...') found")
    elif mv.group(1) != ver:
        problems.append(f"GAME.version is {mv.group(1)}, version.txt says {ver}")
    toc_stamps = [l for l in lines[:12] if 'CRITICAL ELEMENTS: ROGUE TYRANTS' in l and 'TABLE OF CONTENTS' in l and '· v' in l]
    if not toc_stamps:
        problems.append('no version stamp on the ToC header line')
    elif ver not in toc_stamps[0]:
        problems.append(f"ToC header stamp says {VER_RX.search(toc_stamps[0]).group(0)}, version.txt says {ver}")
    src_banners = [l for l in lines if l.strip().startswith('CRITICAL ELEMENTS: ROGUE TYRANTS ·') and 'TABLE OF CONTENTS' not in l]
    if not src_banners:
        problems.append('no source-banner version line')
    elif ver not in src_banners[0]:
        problems.append(f"source banner says {VER_RX.search(src_banners[0]).group(0)}, version.txt says {ver}")
    head = next((l for l in lines[:80] if l.startswith('<!-- v')), None)
    if head is None:
        problems.append('no file-header version comment (<!-- vX · ...)')
    elif not head.startswith(f'<!-- {ver} '):
        problems.append(f"file-header comment says {VER_RX.search(head).group(0)}, version.txt says {ver}")
    harn = os.path.join(HERE, 'pt3_harness.py')
    if os.path.isfile(harn):
        hsrc = open(harn).read()
        hv = re.search(r"ver == '(v[^']+)'", hsrc)
        if not hv:
            problems.append('pt3_harness.py has no expected-version assertion (T1)')
        elif hv.group(1) != ver:
            problems.append(f"pt3_harness.py T1 expects {hv.group(1)} — the regression suite lags this release ({ver}); bump it first")
    if problems:
        fail('VERSION SYNC', '; '.join(problems))
    if not quiet:
        ok('VERSION SYNC', f"version.txt == GAME.version == ToC stamp == source banner == file header == harness expectation == {ver}")
    return ver

def check_changelog(root, ver, quiet=False):
    log = open(os.path.join(root, 'CHANGELOG.md'), encoding='utf-8').read()
    sections = re.findall(r'^## \[(v[^\]]+)\]', log, re.M)
    if not sections:
        fail('CHANGELOG', 'no "## [version]" sections found at all')
    if ver not in sections:
        fail('CHANGELOG', f"no changelog section for {ver} (top section is {sections[0]})")
    if not quiet:
        ok('CHANGELOG', f"section ## [{ver}] present · {len(sections)} versions documented")

def parse_toc(lines):
    rows = []
    for i, l in enumerate(lines, 1):
        m = re.match(r'^\s*L(\d{4})-L(\d{4})\s+\[SEC-([0-9]+(?:\.[0-9]+)?)\]', l)
        if m:
            rows.append({'start': int(m.group(1)), 'end': int(m.group(2)), 'tag': m.group(3), 'line': i})
    banners = {}
    for i, l in enumerate(lines, 1):
        m = re.match(r'^\s*(?:<!--|/\*|//)\s*\[SEC-([0-9]+(?:\.[0-9]+)?)\]', l)
        if m:
            banners[m.group(1)] = i
    return rows, banners

def check_toc(html, quiet=False):
    lines = html.splitlines()
    rows, banners = parse_toc(lines)
    if len(rows) != 44:
        fail('TOC INTEGRITY', f"expected 44 table rows (43 sections + the ToC itself), found {len(rows)}")
    if len(banners) != 43:
        fail('TOC INTEGRITY', f"expected 43 real [SEC-xx] banner lines, found {len(banners)}")
    covered = {}
    for r in rows:
        covered[r['tag']] = r
    missing = [t for t in banners if t not in covered]
    if missing:
        fail('TOC INTEGRITY', f"banner without a table row: {missing}")
    misplaced = []
    for tag, ln in banners.items():
        r = covered[tag]
        if not (r['start'] <= ln <= r['end']):
            misplaced.append(f"[SEC-{tag}] banner at L{ln}, table says L{r['start']}-L{r['end']}")
    if misplaced:
        fail('TOC INTEGRITY', 'banner outside its table range: ' + '; '.join(misplaced[:5]))
    no_banner = [r['tag'] for r in rows if r['tag'] != '00' and r['tag'] not in banners]
    if no_banner:
        fail('TOC INTEGRITY', f"table rows with no banner in the file: {no_banner}")
    sorted_rows = sorted(rows, key=lambda r: r['start'])
    gaps = []
    for a, b in zip(sorted_rows, sorted_rows[1:]):
        if b['start'] != a['end'] + 1:
            gaps.append(f"L{a['end']} -> L{b['start']}")
    if sorted_rows and sorted_rows[0]['start'] != 2:
        gaps.append(f"first row starts L{sorted_rows[0]['start']} (expected L0002)")
    if gaps:
        fail('TOC INTEGRITY', 'range gaps/overlaps: ' + '; '.join(gaps[:5]))
    last_end = sorted_rows[-1]['end']
    if last_end != len(lines):
        fail('TOC INTEGRITY', f"last row ends L{last_end} but the file has {len(lines)} lines")
    if not quiet:
        ok('TOC INTEGRITY', f"43 rows · 42 banners · every banner inside its range · ranges tile L{sorted_rows[0]['start']}-L{last_end} with no gaps")

def check_theme(root, html, quiet=False):
    """R2: the theme settings file parses, every setting is live, every token
    resolves, and the release file carries no unresolved token."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('THEME', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('THEME', f'build.py failed to import: {e}')
    try:
        theme = build.load_theme()
    except SystemExit:
        raise
    except Exception as e:
        fail('THEME', str(e).strip())
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('THEME', f'no src/ tree at {srcdir}')
    tok_rx = re.compile(r'\{\{theme\.(colors|fonts)\.([a-z0-9_]+)')
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in tok_rx.finditer(text):
                used.add((m.group(1), m.group(2)))
                n_ref += 1
    dead = sorted(f'theme.{k}.{n}' for k in ('colors', 'fonts')
                  for n in theme.get(k, {}) if (k, n) not in used)
    if dead:
        fail('THEME', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    missing = sorted(f'theme.{k}.{n}' for (k, n) in used if n not in theme.get(k, {}))
    if missing:
        fail('THEME', 'tokens reference settings that do not exist: ' + ', '.join(missing))
    if '{{' in html:
        fail('THEME', 'the built index.html still contains a "{{" — unresolved token')
    if not quiet:
        ok('THEME', f'settings/theme.yaml · {len(theme["colors"])} colors + {len(theme["fonts"])} fonts, '
            f'all live ({n_ref} token references in src/) · no unresolved tokens in the build')


def check_characters(root, html, quiet=False):
    """R3: settings/characters.yaml parses via the builder's own loader,
    the ID sets are exactly the permanent save keys, every setting is live
    (referenced by a token in src/ or a {ref} inside another setting), every
    character token resolves, and the release file carries no unresolved
    character token."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('CHARACTERS', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_c', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('CHARACTERS', f'build.py failed to import: {e}')
    try:
        chars = build.load_characters()
    except SystemExit:
        raise
    except Exception as e:
        fail('CHARACTERS', str(e).strip())
    for g, ids in build.CHAR_IDS.items():
        found = set(chars.get(g, {}))
        if found != set(ids):
            fail('CHARACTERS', f'{g}: the ids are the permanent save keys {sorted(ids)} — found {sorted(found)}')
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('CHARACTERS', f'no src/ tree at {srcdir}')
    # R4: publish only the settings this gate owns — a broken balance.yaml or
    # layout.yaml belongs to the BALANCE/LAYOUT gate below, not this one.
    build.SETTINGS = {'theme': build.load_theme(), **chars}
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] not in ('characters', 'specials', 'pets'):
                    continue      # theme tokens belong to check 5; balance/layout to check 7
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('CHARACTERS', str(e).strip())
    leaves = set()
    for g in build.CHAR_GROUPS:
        for iid, fields in chars[g].items():
            for f in fields:
                leaves.add((g, iid, f))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('CHARACTERS', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    for tok in ('{{characters', '{{specials', '{{pets'):
        if tok in html:
            fail('CHARACTERS', f'the built index.html still contains an unresolved {tok[2:]} token')
    if not quiet:
        n = sum(len(f) for g in build.CHAR_GROUPS for f in chars[g].values())
        ok('CHARACTERS', f'settings/characters.yaml · {n} settings across '
            f'{sum(len(chars[g]) for g in build.CHAR_GROUPS)} roster ids, all live '
            f'({n_ref} token references in src/) · save-key ID sets verified · no unresolved tokens')


def check_balance_layout(root, html, quiet=False):
    """R4: settings/balance.yaml and settings/layout.yaml parse via the
    builder's own loader, every declared group is present, every setting is
    live (referenced by a token in src/), every balance/layout token
    resolves, and the release file carries no unresolved token."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('BALANCE/LAYOUT', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_bl', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('BALANCE/LAYOUT', f'build.py failed to import: {e}')
    files = []
    for fname, loader, groups, prefix in (
            (build.BAL_FILE, build.load_balance, build.BAL_GROUPS, 'balance'),
            (build.LAYOUT_FILE, build.load_layout, build.LAYOUT_GROUPS, 'layout')):
        try:
            data = loader()
        except SystemExit:
            raise
        except Exception as e:
            fail('BALANCE/LAYOUT', str(e).strip())
        files.append((fname, data, groups, prefix))
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('BALANCE/LAYOUT', f'no src/ tree at {srcdir}')
    # publish only the settings this gate owns + the earlier files its
    # values may {ref} (theme, characters) — a broken enhancements.yaml
    # belongs to the ENHANCEMENTS gate below, not this one (the same
    # scoping rule check_characters applies to balance/layout)
    try:
        build.SETTINGS = {'theme': build.load_theme(), **build.load_characters(),
                          'balance': build.load_balance(), 'layout': build.load_layout()}
    except SystemExit:
        raise
    except Exception as e:
        fail('BALANCE/LAYOUT', str(e).strip())
    used, n_ref = set(), 0
    for base, _dirs, fs in os.walk(srcdir):
        for fn in fs:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] not in ('balance', 'layout'):
                    continue
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('BALANCE/LAYOUT', str(e).strip())
    leaves = set()
    for _fname, data, groups, prefix in files:
        for g in groups:
            for name in data[g]:
                leaves.add((prefix, g, name))
    # RPT0.2/RPT0.3: the later settings files (dm narrative, biome bands)
    # may {reference} balance/layout settings (Battle Fervor's cd_speed) —
    # a textual scan counts those refs without loading the files (a broken
    # dm/biomes file belongs to its own gate below)
    for fname in ('dm_interventions.yaml', 'biomes.yaml'):
        fpath = os.path.join(root, 'settings', fname)
        if os.path.isfile(fpath):
            for m in re.finditer(r'\{((?:balance|layout)\.[a-z0-9_]+\.[a-z0-9_]+)\}',
                                 open(fpath, encoding='utf-8').read()):
                used.add(tuple(m.group(1).split('.')))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('BALANCE/LAYOUT', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    for tok in ('{{balance', '{{layout'):
        if tok in html:
            fail('BALANCE/LAYOUT', f'the built index.html still contains an unresolved {tok[2:]} token')
    if not quiet:
        parts = []
        for fname, data, groups, _prefix in files:
            cnt = sum(len(data[g]) for g in groups)
            parts.append(f'{fname} ({cnt} settings across {len(groups)} groups)')
        n_types = len(build.BAL_TYPES) + len(build.LAYOUT_TYPES)
        ok('BALANCE/LAYOUT', ' · '.join(parts) + f', all live and type-checked '
            f'({n_types} R5 schema declarations, {n_ref} token references in src/) · no unresolved tokens')


def check_enhancements(root, html, quiet=False):
    """RPT0.1: settings/enhancements.yaml parses via the builder's own
    loader, the ID sets are exactly the permanent save keys (the 21 boon
    ids, the 5 golden-d20 buffs, the 10 Forge perks, the 10 merchant
    upgrades), the field schema holds (string/number typing, the three-
    tier whitelist, the required fields per family, at least one
    registered effect field per golden-d20 buff), every setting is live
    (referenced by a token in src/ or a {ref} inside another setting),
    every enhancement token resolves, and the release file carries no
    unresolved token."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('ENHANCEMENTS', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_e', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('ENHANCEMENTS', f'build.py failed to import: {e}')
    try:
        enh = build.load_enhancements()
    except SystemExit:
        raise
    except Exception as e:
        fail('ENHANCEMENTS', str(e).strip())
    for g, ids in build.ENH_IDS.items():
        found = set(enh.get(g, {}))
        if found != set(ids):
            fail('ENHANCEMENTS', f'{g}: the ids are the permanent save keys {sorted(ids)} — found {sorted(found)}')
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('ENHANCEMENTS', f'no src/ tree at {srcdir}')
    # publish the settings this gate owns + the earlier files its values may
    # {ref} (theme, characters, balance, layout — heartsurg's desc references
    # {characters.cleric.role}) — a broken dm_interventions.yaml belongs to
    # the DM gate below, not this one (the same scoping rule every settings
    # gate applies)
    try:
        build.SETTINGS = {'theme': build.load_theme(), **build.load_characters(),
                          'balance': build.load_balance(), 'layout': build.load_layout(),
                          **build.load_enhancements()}
    except SystemExit:
        raise
    except Exception as e:
        fail('ENHANCEMENTS', str(e).strip())
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] not in build.ENH_GROUPS:
                    continue      # theme/characters/balance/layout belong to their gates
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('ENHANCEMENTS', str(e).strip())
    leaves = set()
    for g in build.ENH_GROUPS:
        for iid, fields in enh[g].items():
            for f in fields:
                leaves.add((g, iid, f))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('ENHANCEMENTS', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    for tok in ('{{boons', '{{golden_d20', '{{forge', '{{merchant'):
        if tok in html:
            fail('ENHANCEMENTS', f'the built index.html still contains an unresolved {tok[2:]} token')
    if not quiet:
        n = sum(len(f) for g in build.ENH_GROUPS for f in enh[g].values())
        n_ids = sum(len(enh[g]) for g in build.ENH_GROUPS)
        ok('ENHANCEMENTS', f'settings/enhancements.yaml · {n} settings across {n_ids} enhancement ids '
            f'({", ".join(build.ENH_GROUPS)}), all live ({n_ref} token references in src/) · '
            f'save-key ID sets + tier/effect/required-field schema verified · no unresolved tokens')


def check_dm(root, html, quiet=False):
    """RPT0.2: settings/dm_interventions.yaml parses and validates via the
    builder's own loader — the encounter ids (dm_NNN, the id IS the order),
    the true attributes, the DCs, the registered effect fields, every
    buff/curse reference (the plan's "missing effect IDs fail validation"
    rule) and the selection knobs — every dm token resolves, every dm
    setting is live, and the release file carries no unresolved token.
    RPT0.3: biomes.yaml follows this gate (its own check loads it); this
    one publishes only the files through dm."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('DM INTERVENTIONS', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_dm', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('DM INTERVENTIONS', f'build.py failed to import: {e}')
    # publish the settings this gate owns + the earlier files its {refs}
    # may point at (theme, characters, balance, layout, enhancements) — a
    # broken biomes.yaml belongs to the BIOMES gate below, not this one
    # (the same scoping rule every settings gate applies)
    try:
        build.SETTINGS = {'theme': build.load_theme(), **build.load_characters(),
                          'balance': build.load_balance(), 'layout': build.load_layout(),
                          **build.load_enhancements()}
        build.SETTINGS.update(build.load_dm(build.SETTINGS))
    except SystemExit:
        raise
    except Exception as e:
        fail('DM INTERVENTIONS', str(e).strip())
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('DM INTERVENTIONS', f'no src/ tree at {srcdir}')
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] != 'dm':
                    continue      # the other files belong to their own gates
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('DM INTERVENTIONS', str(e).strip())
    leaves = set()
    for g, sub in build.SETTINGS['dm'].items():
        for name in sub:
            leaves.add(('dm', g, name))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('DM INTERVENTIONS', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    if '{{dm.' in html:
        fail('DM INTERVENTIONS', 'the built index.html still contains an unresolved dm token')
    if not quiet:
        n_enc = json.loads(build.SETTINGS['dm']['interventions']['payload'][1])
        n_choices = sum(len(e['choices']) for e in n_enc)
        n_buffs = len(json.loads(build.SETTINGS['dm']['buffs']['payload'][1]))
        n_curses = len(json.loads(build.SETTINGS['dm']['curses']['payload'][1]))
        n_town = len(json.loads(build.SETTINGS['dm']['town_buffs']['payload'][1]))
        ok('DM INTERVENTIONS', f'settings/dm_interventions.yaml · {len(n_enc)} tales '
            f'({n_choices} choices) + {n_buffs} favor buffs + {n_curses} curses + {n_town} tavern '
            f'buffs, all validated (dm_NNN ids, true attributes, DCs, registered effects, '
            f'resolvable buff/curse references) · selection '
            f'{build.SETTINGS["dm"]["selection"]["mode"][1]}/{build.SETTINGS["dm"]["selection"]["repeat_cooldown"][1]} · '
            f'{n_ref} token references in src/ · no unresolved tokens')


def check_biomes(root, html, quiet=False):
    """RPT0.3: settings/biomes.yaml parses and validates via the builder's
    own loader — the floor ranges tile the depths from floor 1 with no gaps
    or overlaps (the last band may run open-ended), every background key is
    a known level art (no silent fallback to the template art), the weather
    is a registered kind with its hex color exactly when set, the grading
    strings are well-formed rgba/hex, and every mob_pool roster entry is a
    quoted chassis id (the plan's "all mob references exist" rule — the
    vocabulary itself, normal bodies only with the Mimic refused, is
    cross-checked by the MOBS gate below: RPT0.4's mobs.yaml owns the
    chassis). The band table is live (the one token the world consumes
    resolves) and the release file carries no unresolved token. RPT0.4:
    biomes publishes only the files through biomes — a broken mobs.yaml
    belongs to the MOBS gate below (the same scoping rule every settings
    gate applies)."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('BIOMES', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_bio', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('BIOMES', f'build.py failed to import: {e}')
    # publish the settings this gate owns + the earlier files its {refs}
    # may point at (theme, characters, balance, layout, enhancements, dm)
    # — a broken mobs.yaml belongs to the MOBS gate below, not this one
    # (the same scoping rule every settings gate applies); the pool
    # vocabulary cross-check lives in load_mobs (RPT0.4 owns the chassis)
    try:
        build.SETTINGS = {'theme': build.load_theme(), **build.load_characters(),
                          'balance': build.load_balance(), 'layout': build.load_layout(),
                          **build.load_enhancements()}
        build.SETTINGS.update(build.load_dm(build.SETTINGS))
        build.SETTINGS.update(build.load_biomes(build.SETTINGS))
    except SystemExit:
        raise
    except Exception as e:
        fail('BIOMES', str(e).strip())
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('BIOMES', f'no src/ tree at {srcdir}')
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] != 'biomes':
                    continue      # the other files belong to their own gates
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('BIOMES', str(e).strip())
    leaves = set()
    for g, sub in build.SETTINGS['biomes'].items():
        for name in sub:
            leaves.add(('biomes', g, name))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('BIOMES', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    if '{{biomes.' in html:
        fail('BIOMES', 'the built index.html still contains an unresolved biomes token')
    if not quiet:
        bands = json.loads(build.SETTINGS['biomes']['bands']['payload'][1])
        span = (f'floors {bands[0]["start"]}–{bands[-2]["end"]} + {bands[-1]["start"]}+'
                if len(bands) > 1 else f'floors {bands[0]["start"]}+')
        n_foes = sum(len(b['mobPool']) for b in bands)
        n_wx = sum(1 for b in bands if b['fx'])
        ok('BIOMES', f'settings/biomes.yaml · {len(bands)} depth bands tiling {span} ({n_foes} '
            f'foes pooled, {n_wx} weathered bands), all validated (contiguous ranges, known '
            f'level art, registered weather + hex colors, rgba grading, quoted pool ids — the '
            f'pool vocabulary rides the MOBS gate) · '
            f'{n_ref} token references in src/ · no unresolved tokens')


def check_mobs(root, html, quiet=False):
    """RPT0.4: settings/mobs.yaml parses and validates via the builder's
    own loader — the chassis ids (runtime ids the spawn code and audio
    cues read), the names, sprite models, facing (the west vocabulary the
    embedded pack ships), fly flags and categories, the hp/dmg curves as
    bare non-negative coefficients, the band roster tables keyed 1:1
    against biomes.yaml's band ids (foe display overrides, the Major/Zone
    boss pairs, the elite champions), every sprite reference resolved
    against the REAL embedded pack (a model must carry idle/hurt/death —
    bosses also walk; the Mimic's chest family must exist: the plan's
    no-silent-substitution rule), and every biome mob_pool ref a declared
    normal chassis (the plan's "reject references to nonexistent mobs";
    the Mimic never joins a pool — it arrives through the chest roll).
    The foe table is live (the one token [SEC-09.1] consumes resolves)
    and the release file carries no unresolved token. RPT0.5: mobs
    publishes only the files through mobs — a broken sprites.yaml belongs
    to the SPRITES gate below (the same scoping rule every settings gate
    applies)."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('MOBS', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_mob', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('MOBS', f'build.py failed to import: {e}')
    # publish the settings this gate owns + the earlier files its {refs}
    # may point at — a broken sprites.yaml belongs to the SPRITES gate
    # below, not this one (the same scoping rule every settings gate
    # applies); the families the roster names are cross-checked there
    try:
        build.SETTINGS = {'theme': build.load_theme(), **build.load_characters(),
                          'balance': build.load_balance(), 'layout': build.load_layout(),
                          **build.load_enhancements()}
        build.SETTINGS.update(build.load_dm(build.SETTINGS))
        build.SETTINGS.update(build.load_biomes(build.SETTINGS))
        build.SETTINGS.update(build.load_mobs(build.SETTINGS))
    except SystemExit:
        raise
    except Exception as e:
        fail('MOBS', str(e).strip())
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('MOBS', f'no src/ tree at {srcdir}')
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] != 'mobs':
                    continue      # the other files belong to their own gates
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('MOBS', str(e).strip())
    leaves = set()
    for g, sub in build.SETTINGS['mobs'].items():
        for name in sub:
            leaves.add(('mobs', g, name))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('MOBS', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    if '{{mobs.' in html:
        fail('MOBS', 'the built index.html still contains an unresolved mobs token')
    if not quiet:
        mobs = json.loads(build.SETTINGS['mobs']['table']['payload'][1])
        n_ch = len(mobs['chassis'])
        n_pool = sum(1 for m in mobs['chassis'].values() if m['category'] == 'normal')
        n_bands = len(mobs['bands'])
        n_foes = sum(len(b['foes']) for b in mobs['bands'])
        ok('MOBS', f'settings/mobs.yaml · {n_ch} chassis ({n_pool} pooled + the Mimic) + '
            f'{n_bands} band rosters ({n_foes} foe renames, {n_bands} boss pairs, '
            f'{n_bands} elite champions), all validated (ids, pack-resolved sprite models, '
            f'the west/east facing vocabulary, hp/dmg coefficients, 1:1 biomes.yaml band '
            f'match, pool chassis cross-check) · {n_ref} token references in src/ · no unresolved tokens')



def check_sprites(root, html, quiet=False):
    """RPT0.5: settings/sprites.yaml parses and validates via the builder's
    own loader — the animation families (ids, the clip vocabulary, frame
    counts, playback rates, starting offsets; every frame key walked IN
    ORDER from `first` for exactly `frames` against the REAL embedded
    pack — deterministic, no silent substitution), the party bindings
    (exactly the runtime ids, every model family carrying the
    idle/attack draw contract), the statics catalog (CLOSED: every pack
    key is a declared clip frame or a declared static — the plan's
    "reject invalid asset paths"), the facing vocabulary (west/east —
    [SEC-12] mirrors when the art opposes the draw) in agreement with
    every family mobs.yaml names, and the fixture flickers under their
    documented flick clip. The catalog is live (the one token [SEC-12]
    consumes resolves) and the release file carries no unresolved token.
    Sprites is the LAST settings gate: it loads the full settings tree —
    every earlier file has already been proven by its own gate."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('SPRITES', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_spr', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('SPRITES', f'build.py failed to import: {e}')
    # the full settings tree — sprites is the last settings gate
    try:
        build.load_settings()
    except SystemExit:
        raise
    except Exception as e:
        fail('SPRITES', str(e).strip())
    srcdir = os.path.join(root, 'src')
    if not os.path.isdir(srcdir):
        fail('SPRITES', f'no src/ tree at {srcdir}')
    used, n_ref = set(), 0
    for base, _dirs, files in os.walk(srcdir):
        for fn in files:
            if fn == 'ASSETS.md':
                continue
            try:
                text = open(os.path.join(base, fn), encoding='utf-8').read()
            except Exception:
                continue
            for m in build.TOKEN_RX.finditer(text):
                path, alpha, mod = m.group(1), m.group(2), m.group(3)
                if path.split('.')[0] != 'sprites':
                    continue      # the other files belong to their own gates
                n_ref += 1
                try:
                    build.token_value(path, alpha=alpha, mod=mod, used=used,
                                      where=os.path.relpath(os.path.join(base, fn), root))
                except SystemExit:
                    raise
                except Exception as e:
                    fail('SPRITES', str(e).strip())
    leaves = set()
    for g, sub in build.SETTINGS['sprites'].items():
        for name in sub:
            leaves.add(('sprites', g, name))
    dead = sorted('.'.join(p) for p in leaves if p not in used)
    if dead:
        fail('SPRITES', 'dead settings (referenced by no token in src/): ' + ', '.join(dead))
    if '{{sprites.' in html:
        fail('SPRITES', 'the built index.html still contains an unresolved sprites token')
    if not quiet:
        spr = json.loads(build.SETTINGS['sprites']['table']['payload'][1])
        n_fam = len(spr['families'])
        n_clips = sum(len(f['clips']) for f in spr['families'].values())
        n_mod = len(spr['models'])
        ok('SPRITES', f'settings/sprites.yaml · {n_fam} animation families ({n_clips} clips: '
            f'frames, rates, starting offsets — every frame pack-resolved in order), '
            f'{n_mod} party bindings (the runtime ids over their pack families, the '
            f'idle/attack draw contract), {len(spr["statics"])} statics (the closed '
            f'catalog), all validated (clip vocabulary, pack-resolved frame ranges, '
            f'exactly the runtime ids, the west/east facing vocabulary in agreement '
            f'with every family mobs.yaml names) · {n_ref} token references in src/ · '
            f'no unresolved tokens')


def check_docs_pair(root, html, quiet=False):
    """R6: the docs ToC pair is in sync. tools/Docs/Html Table Of
    Contents.txt must be the byte-copy of the release file's ToC block,
    tools/Docs/Repo Tree Table Of Contents.txt must be the render of
    build.py's REPO_TREE registry at this version, the registry must match
    the real tree (every declared path exists; no undeclared file in a
    mapped folder), and the two files must cross-reference each other."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('DOCS TOC PAIR', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_d', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('DOCS TOC PAIR', f'build.py failed to import: {e}')
    docs = os.path.join(root, 'tools', 'Docs')
    html_toc_path = os.path.join(docs, 'Html Table Of Contents.txt')
    tree_path = os.path.join(docs, 'Repo Tree Table Of Contents.txt')
    for p in (html_toc_path, tree_path):
        if not os.path.isfile(p):
            fail('DOCS TOC PAIR', f'missing docs ToC file: {os.path.relpath(p, root)}')
    # 1. the Html ToC copy is the byte-copy of the release file's ToC block
    want_toc = '\n'.join(html.split('\n')[1:1 + build.TOC_HEIGHT]) + '\n'
    have_toc = open(html_toc_path, encoding='utf-8').read()
    if have_toc != want_toc:
        fail('DOCS TOC PAIR', 'tools/Docs/Html Table Of Contents.txt is stale — it does not '
             'match the ToC block of the release file. Refresh it: '
             'python build.py --toc-txt "tools/Docs/Html Table Of Contents.txt"')
    # 2. the repo tree copy is the render of build.py's REPO_TREE registry
    ver = open(os.path.join(root, 'version.txt')).read().strip()
    want_tree = build.render_tree_txt(ver)
    have_tree = open(tree_path, encoding='utf-8').read()
    if have_tree != want_tree:
        fail('DOCS TOC PAIR', 'tools/Docs/Repo Tree Table Of Contents.txt is stale — it does '
             "not match build.py's REPO_TREE registry. Refresh it: "
             'python build.py --tree-txt "tools/Docs/Repo Tree Table Of Contents.txt"')
    # 3. the registry matches the real tree (existence + declare-first walk)
    try:
        n_dirs, n_files = build.verify_tree()
    except SystemExit:
        raise
    except Exception as e:
        fail('DOCS TOC PAIR', str(e).strip())
    # 4. the pair cross-reference each other
    if 'Repo Tree Table Of Contents.txt' not in have_toc:
        fail('DOCS TOC PAIR', 'the Html ToC copy does not name its pair '
             '"Repo Tree Table Of Contents.txt"')
    if 'Html Table Of Contents.txt' not in have_tree:
        fail('DOCS TOC PAIR', 'the repo tree ToC copy does not name its pair '
             '"Html Table Of Contents.txt"')
    if not quiet:
        ok('DOCS TOC PAIR', 'tools/Docs ToC pair in sync — Html copy == the built ToC block; '
            f'repo tree copy == REPO_TREE ({n_dirs} folders + {n_files} files declared, '
            'all present, no undeclared files) · cross-references verified')


def check_assets_inventory(root, html, quiet=False):
    """Dev-RPT0.3: the asset inventory pair is in sync. tools/Docs/Game
    Graphics Inventory.txt + Game Audio Inventory.txt must be the exact
    render of build.py's render_asset_inventories at this version — the
    fold-in of the retired make_asset_inventory.py prototype — and the
    render re-pins the pipeline's integrity on the way through (the
    embedded pack's keys == the manifests' keys, order included; every
    base64 value exactly the length its manifest size encodes; the audio
    doc's music + trigger tables exactly covering the manifest's cues)."""
    import importlib.util
    bpath = os.path.join(root, 'build.py')
    if not os.path.isfile(bpath):
        fail('ASSETS INVENTORY', f'build.py not found at {bpath}')
    spec = importlib.util.spec_from_file_location('rt_build_inv', bpath)
    build = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(build)
    except Exception as e:
        fail('ASSETS INVENTORY', f'build.py failed to import: {e}')
    for rel in (build.ASSET_INV_GFX, build.ASSET_INV_AUD):
        if not os.path.isfile(os.path.join(root, rel)):
            fail('ASSETS INVENTORY', f'missing inventory doc: {rel} — regenerate the pair: '
                 'python build.py --assets-txt')
    ver = open(os.path.join(root, 'version.txt')).read().strip()
    try:
        want_gfx, want_aud = build.render_asset_inventories(ver)
    except SystemExit:
        raise
    except Exception as e:
        fail('ASSETS INVENTORY', str(e).strip())
    have_gfx = open(os.path.join(root, build.ASSET_INV_GFX), encoding='utf-8').read()
    have_aud = open(os.path.join(root, build.ASSET_INV_AUD), encoding='utf-8').read()
    if have_gfx != want_gfx:
        fail('ASSETS INVENTORY', 'tools/Docs/Game Graphics Inventory.txt is stale — it does '
             'not match the regeneration from the manifests. Refresh the pair: '
             'python build.py --assets-txt')
    if have_aud != want_aud:
        fail('ASSETS INVENTORY', 'tools/Docs/Game Audio Inventory.txt is stale — it does '
             'not match the regeneration from the manifests. Refresh the pair: '
             'python build.py --assets-txt')
    if not quiet:
        n_gfx = want_gfx.count('\n')
        n_aud = want_aud.count('\n')
        ok('ASSETS INVENTORY', 'tools/Docs asset inventory pair in sync — both docs == the '
            f'regeneration from settings/graphics.yaml + settings/audio.yaml ({n_gfx} + {n_aud} '
            'lines; the render re-pins the pack == the manifest keys and every base64 '
            'value == its manifest size)')


def check_regressions(idx, quiet=False):
    harn = os.path.join(HERE, 'pt3_harness.py')
    if not os.path.isfile(harn):
        fail('REGRESSIONS', f"pt3_harness.py not found next to release_check.py ({HERE})")
    with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as tf:
        out = tf.name
    try:
        proc = subprocess.run([sys.executable, harn, os.path.abspath(idx), '--json', out],
                               capture_output=True, text=True, timeout=560)
    except subprocess.TimeoutExpired:
        fail('REGRESSIONS', 'pt3_harness.py timed out (560 s)')
    if not os.path.isfile(out) or os.path.getsize(out) == 0:
        fail('REGRESSIONS', 'harness produced no results JSON — ' + proc.stdout[-400:])
    data = json.load(open(out))
    res = data.get('results', [])
    bad = [r for r in res if not r.get('ok')]
    n = len(res)
    if bad or n == 0:
        fail('REGRESSIONS', f"{len(bad)}/{n} checks FAILED on the release file — " +
             '; '.join(f"{r['test']}: {r.get('detail','')[:120]}" for r in bad[:3]))
    if not quiet:
        ok('REGRESSIONS', f"full suite green on the exact release file: {n}/{n} checks passed")

def run_all(idx, quiet_version=False):
    html = check_file(idx)
    root = find_root()
    if not root:
        fail('VERSION SYNC', 'repo root not found (no version.txt above the script)')
    ver = check_version_sync(root, html, quiet=quiet_version)
    check_changelog(root, ver, quiet=quiet_version)
    check_toc(html, quiet=quiet_version)
    check_theme(root, html, quiet=quiet_version)
    check_characters(root, html, quiet=quiet_version)
    check_balance_layout(root, html, quiet=quiet_version)
    check_enhancements(root, html, quiet=quiet_version)
    check_dm(root, html, quiet=quiet_version)
    check_biomes(root, html, quiet=quiet_version)
    check_mobs(root, html, quiet=quiet_version)
    check_sprites(root, html, quiet=quiet_version)
    check_docs_pair(root, html, quiet=quiet_version)
    check_assets_inventory(root, html, quiet=quiet_version)
    check_regressions(idx)
    print(f"\nrelease check PASSED — {os.path.abspath(idx)} ({ver}) is ready to ship.")
    print("Publishing stays a manual step: this command never publishes.")

def selftest():
    """Build deliberately broken copies and prove the gate catches each one."""
    root = find_root() or os.getcwd()
    idx = os.path.join(root, 'index.html')
    if not os.path.isfile(idx):
        print('selftest needs a repo with index.html'); sys.exit(2)
    html = open(idx).read()
    base = tempfile.mkdtemp(prefix='relcheck_selftest_')
    caught = 0
    total = 0
    def stage(name, html_new=None, ver_new=None, changelog_new=None, theme_new=None, chars_new=None,
              bal_new=None, lay_new=None, enh_new=None, dm_new=None, bio_new=None, mob_new=None,
              spr_new=None, html_toc_new=None, tree_new=None, gfx_inv_new=None, aud_inv_new=None):
        d = os.path.join(base, name)
        # PT1.11: stage the gate + harness into patch/ — the owner's reorganize
        # moved them out of tests/, and the staged DOCS TOC PAIR refuses
        # undeclared files in the mapped tests/ folder (the B5 selftest miss)
        os.makedirs(os.path.join(d, 'patch'), exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(html_new if html_new is not None else html)
        open(os.path.join(d, 'version.txt'), 'w').write(ver_new if ver_new is not None else open(os.path.join(root, 'version.txt')).read())
        cl = open(os.path.join(root, 'CHANGELOG.md')).read()
        open(os.path.join(d, 'CHANGELOG.md'), 'w').write(changelog_new if changelog_new is not None else cl)
        shutil.copy(os.path.abspath(__file__), os.path.join(d, 'patch', 'release_check.py'))
        shutil.copy(os.path.join(HERE, 'pt3_harness.py'), os.path.join(d, 'patch', 'pt3_harness.py'))
        # THEME (R2): the gate reads the builder, the settings file and src/
        shutil.copy(os.path.join(root, 'build.py'), os.path.join(d, 'build.py'))
        shutil.copytree(os.path.join(root, 'settings'), os.path.join(d, 'settings'), dirs_exist_ok=True)
        shutil.copytree(os.path.join(root, 'src'), os.path.join(d, 'src'), dirs_exist_ok=True)
        if theme_new is not None:
            open(os.path.join(d, 'settings', 'theme.yaml'), 'w').write(theme_new)
        if chars_new is not None:
            open(os.path.join(d, 'settings', 'characters.yaml'), 'w').write(chars_new)
        if bal_new is not None:
            open(os.path.join(d, 'settings', 'balance.yaml'), 'w').write(bal_new)
        if lay_new is not None:
            open(os.path.join(d, 'settings', 'layout.yaml'), 'w').write(lay_new)
        if enh_new is not None:
            open(os.path.join(d, 'settings', 'enhancements.yaml'), 'w').write(enh_new)
        if dm_new is not None:
            open(os.path.join(d, 'settings', 'dm_interventions.yaml'), 'w').write(dm_new)
        if bio_new is not None:
            open(os.path.join(d, 'settings', 'biomes.yaml'), 'w').write(bio_new)
        if mob_new is not None:
            open(os.path.join(d, 'settings', 'mobs.yaml'), 'w').write(mob_new)
        if spr_new is not None:
            open(os.path.join(d, 'settings', 'sprites.yaml'), 'w').write(spr_new)
        # DOCS TOC PAIR (R6): the gate reads both docs copies and walks the
        # tree registry — stage the real pair, then placeholder every other
        # declared REPO_TREE path (the gate existence-checks them; only the
        # two ToC copies are compared byte-for-byte)
        import importlib.util as _ilu
        docs_dir = os.path.join(d, 'tools', 'Docs')
        os.makedirs(docs_dir, exist_ok=True)
        html_toc_src = open(os.path.join(root, 'tools', 'Docs', 'Html Table Of Contents.txt')).read()
        tree_src = open(os.path.join(root, 'tools', 'Docs', 'Repo Tree Table Of Contents.txt')).read()
        open(os.path.join(docs_dir, 'Html Table Of Contents.txt'), 'w').write(
            html_toc_new if html_toc_new is not None else html_toc_src)
        open(os.path.join(docs_dir, 'Repo Tree Table Of Contents.txt'), 'w').write(
            tree_new if tree_new is not None else tree_src)
        # ASSETS INVENTORY (Dev-RPT0.3): the gate regenerates both docs from
        # the staged settings + src/ and byte-compares — stage the real pair
        # (the B37/B38 cases hand-edit one of the two)
        gfx_inv_src = open(os.path.join(root, 'tools', 'Docs', 'Game Graphics Inventory.txt')).read()
        aud_inv_src = open(os.path.join(root, 'tools', 'Docs', 'Game Audio Inventory.txt')).read()
        open(os.path.join(docs_dir, 'Game Graphics Inventory.txt'), 'w').write(
            gfx_inv_new if gfx_inv_new is not None else gfx_inv_src)
        open(os.path.join(docs_dir, 'Game Audio Inventory.txt'), 'w').write(
            aud_inv_new if aud_inv_new is not None else aud_inv_src)
        _spec = _ilu.spec_from_file_location('rt_build_st', os.path.join(d, 'build.py'))
        _b = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_b)
        for _p, _k, _desc in _b.REPO_TREE:
            _full = os.path.join(d, _p)
            if os.path.exists(_full):
                continue
            if _k == 'dir':
                os.makedirs(_full, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(_full), exist_ok=True)
                open(_full, 'w').close()
        return os.path.join(d, 'patch', 'release_check.py')

    def expect_caught(name, script, gate):
        nonlocal caught, total
        total += 1
        proc = subprocess.run([sys.executable, script], capture_output=True, text=True, timeout=560)
        out = proc.stdout + proc.stderr
        hit = (proc.returncode != 0) and (f'[{gate}]' in out)
        caught += 1 if hit else 0
        print(f"{'CAUGHT' if hit else 'MISSED'}  {name} — gate [{gate}]" +
              (f", exit {proc.returncode}" if not hit else ''))

    ver_now = open(os.path.join(root, 'version.txt')).read().strip()
    half = len(html) // 2
    theme_src = open(os.path.join(root, 'settings', 'theme.yaml')).read()
    expect_caught('B1 truncated build (no </html>)', stage('b1', html_new=html[:half]), 'RELEASE FILE')
    # PT1.1 fix: B2/B3 literals are DERIVED from version.txt — the R6-era
    # hardcoded strings went stale the moment PT0 shipped (the staged
    # "breakage" became a no-op replace, so the gate rightly passed the
    # intact file and the selftest reported a MISS; --selftest was last run
    # at R6, so nobody saw it drift).
    expect_caught('B2 stale in-game version (GAME.version bumped, version.txt not)',
                  stage('b2', html_new=html.replace(f"version: '{ver_now}',", "version: 'v99.99.99-PT9',", 1)), 'VERSION SYNC')
    expect_caught('B3 changelog missing the release section',
                  stage('b3', changelog_new=re.sub(r'^## \[' + re.escape(ver_now) + r'\][^\n]*\n', '## [v99.99.99-PT9] — filler\n',
                                                   open(os.path.join(root, 'CHANGELOG.md')).read(), count=1, flags=re.M)), 'CHANGELOG')
    expect_caught('B4 corrupted [SEC] banner (ToC out of sync)',
                  stage('b4', html_new=html.replace('// [SEC-16] GAME LOOP, INPUT & BOOT', '// [SEC-16X] GAME LOOP, INPUT & BOOT', 1)), 'TOC INTEGRITY')
    expect_caught('B5 silent balance edit slipped into the build (legend multiplier 0.12 -> 0.13)',
                  stage('b5', html_new=html.replace('1 + 0.12 * (Meta.stats.totalRuns || 0)', '1 + 0.13 * (Meta.stats.totalRuns || 0)', 1)), 'REGRESSIONS')
    expect_caught('B6 malformed theme setting (gold is not a hex color)',
                  stage('b6', theme_new=theme_src.replace("  gold: '#d4a942'", "  gold: '#12xz45'", 1)), 'THEME')
    expect_caught('B7 dead theme setting (zzz referenced by no token)',
                  stage('b7', theme_new=theme_src.replace("  gold: '#d4a942'", "  gold: '#d4a942'\n  zzz: '#123456'", 1)), 'THEME')
    chars_src = open(os.path.join(root, 'settings', 'characters.yaml')).read()
    expect_caught('B8 mistyped characters setting (king base_hp quoted as text)',
                  stage('b8', chars_new=chars_src.replace('    base_hp: 110', "    base_hp: '110'", 1)), 'CHARACTERS')
    expect_caught('B9 dead characters setting (pets.wolf.icon referenced by no token)',
                  stage('b9', chars_new=chars_src.replace("    name: 'Dire Wolf'", "    name: 'Dire Wolf'\n    icon: 'wolf'", 1)), 'CHARACTERS')
    expect_caught('B10 broken {ref} inside pets.wolf.requires',
                  stage('b10', chars_new=chars_src.replace("requires: '{characters.hero.name} Level 2'",
                                                          "requires: '{characters.hero.nmae} Level 2'", 1)), 'CHARACTERS')
    bal_src = open(os.path.join(root, 'settings', 'balance.yaml')).read()
    lay_src = open(os.path.join(root, 'settings', 'layout.yaml')).read()
    expect_caught('B11 mistyped balance setting (cooldowns.base quoted as text)',
                  stage('b11', bal_new=bal_src.replace('  base: 90                     # every class ability',
                                                      "  base: '90'                   # every class ability", 1)), 'BALANCE/LAYOUT')
    expect_caught('B12 dead layout setting (zzz referenced by no token)',
                  stage('b12', lay_new=lay_src.replace('  w: 640', '  w: 640\n  zzz: 1', 1)), 'BALANCE/LAYOUT')
    expect_caught('B13 renamed layout setting (stage.w -> stage.w2, src token dangles)',
                  stage('b13', lay_new=lay_src.replace('  w: 640', '  w2: 640', 1)), 'BALANCE/LAYOUT')
    # R5: the type schema — wrong type, wrong shape, undeclared, missing.
    expect_caught('B14 balance value of the wrong type (cooldowns.floor as quoted text)',
                  stage('b14', bal_new=bal_src.replace('  floor: 12 ', "  floor: 'twelve' ", 1)), 'BALANCE/LAYOUT')
    expect_caught('B15 layout anchor of the wrong type (hud.banners_top as a bare number)',
                  stage('b15', lay_new=lay_src.replace("  banners_top: '20%'", '  banners_top: 20', 1)), 'BALANCE/LAYOUT')
    expect_caught('B16 malformed array literal (raid_slots.x cut short)',
                  stage('b16', lay_new=lay_src.replace("'[266, 224, 182, 140, 98, 56, 14]'", "'[266, 224, 182'", 1)), 'BALANCE/LAYOUT')
    expect_caught('B17 undeclared balance setting (cooldowns.zzz absent from BAL_TYPES)',
                  stage('b17', bal_new=bal_src.replace('  base: 90 ', '  base: 90\n  zzz: 5 ', 1)), 'BALANCE/LAYOUT')
    expect_caught('B18 declared balance setting removed (hero.base_click_dmg gone)',
                  stage('b18', bal_new=bal_src.replace('  base_click_dmg: 2\n', '', 1)), 'BALANCE/LAYOUT')
    # R6: the docs ToC pair — a stale docs copy fails the gate.
    html_toc_src = open(os.path.join(root, 'tools', 'Docs', 'Html Table Of Contents.txt')).read()
    tree_src = open(os.path.join(root, 'tools', 'Docs', 'Repo Tree Table Of Contents.txt')).read()
    expect_caught('B19 stale Html ToC docs copy (version stamp not refreshed)',
                  stage('b19', html_toc_new=html_toc_src.replace(ver_now, ver_now + '-stale', 1)), 'DOCS TOC PAIR')
    expect_caught('B20 stale repo tree map (a row description hand-edited)',
                  stage('b20', tree_new=tree_src.replace('THE GAME — generated by build.py, never edit by hand',
                                                        'THE GAME — hand-edited and stale', 1)), 'DOCS TOC PAIR')
    # RPT0.1: the enhancements gate — mistyped field, dead setting, bad tier.
    enh_src = open(os.path.join(root, 'settings', 'enhancements.yaml')).read()
    expect_caught('B21 mistyped enhancement setting (forge.quickdraw.cost quoted as text)',
                  stage('b21', enh_new=enh_src.replace("    cost: 2\n", "    cost: '2'\n", 1)), 'ENHANCEMENTS')
    expect_caught('B22 dead enhancement setting (boons.dual.per referenced by no token)',
                  stage('b22', enh_new=enh_src.replace("    tier: 'iron'\n    desc: 'A blade in each hand",
                                                      "    tier: 'iron'\n    per: '+0 test'\n    desc: 'A blade in each hand", 1)), 'ENHANCEMENTS')
    expect_caught('B23 unknown boon tier (Battle Cadence moved to the silver tier)',
                  stage('b23', enh_new=enh_src.replace("    name: 'Battle Cadence'\n    tier: 'iron'",
                                                      "    name: 'Battle Cadence'\n    tier: 'silver'", 1)), 'ENHANCEMENTS')
    # RPT0.2: the dm gate — an unregistered outcome effect, a dangling buff
    # reference, an id that disagrees with its order.
    dm_src = open(os.path.join(root, 'settings', 'dm_interventions.yaml')).read()
    expect_caught('B24 unregistered DM outcome effect (the sneak success pays in gems)',
                  stage('b24', dm_new=dm_src.replace('          gold: 12\n', '          gems: 12\n', 1)), 'DM INTERVENTIONS')
    expect_caught('B25 dangling DM buff reference (Read the runes grants dread)',
                  stage('b25', dm_new=dm_src.replace("          buff: 'insight'\n", "          buff: 'dread'\n", 1)), 'DM INTERVENTIONS')
    expect_caught('B26 DM id disagrees with its order (dm_002 says order 5)',
                  stage('b26', dm_new=dm_src.replace("  - id: 'dm_002'\n    order: 2\n", "  - id: 'dm_002'\n    order: 5\n", 1)), 'DM INTERVENTIONS')
    bio_src = open(os.path.join(root, 'settings', 'biomes.yaml')).read()
    # RPT0.4: the pool vocabulary moved to mobs.yaml — a dangling pool
    # chassis is a CROSS-FILE break now, caught by the MOBS gate (load_mobs
    # cross-checks every biome mob_pool ref against the declared chassis)
    expect_caught('B27 dangling biome pool chassis (the Fungal Hollows fields a dragon — cross-checked by the MOBS gate)',
                  stage('b27', bio_new=bio_src.replace("      - 'mushroom'\n      - 'mushroom'\n",
                                                       "      - 'mushroom'\n      - 'dragon'\n", 1)), 'MOBS')
    expect_caught('B28 biome floor range gap (the Sunless Gate ends at 19)',
                  stage('b28', bio_new=bio_src.replace("      end: 20\n", "      end: 19\n", 1)), 'BIOMES')
    expect_caught('B29 unknown level art (the Fungal Hollows draws level_band9)',
                  stage('b29', bio_new=bio_src.replace("    background: 'level_band1'\n",
                                                       "    background: 'level_band9'\n", 1)), 'BIOMES')
    # RPT0.4: the mobs gate — a dangling model, an unregistered facing, a
    # band id that disagrees with biomes.yaml.
    mob_src = open(os.path.join(root, 'settings', 'mobs.yaml')).read()
    expect_caught('B30 dangling mob model (the Sporeback Brute wears mycc)',
                  stage('b30', mob_new=mob_src.replace("        name: 'Sporeback Brute'\n        sprite: 'myc'",
                                                       "        name: 'Sporeback Brute'\n        sprite: 'mycc'", 1)), 'MOBS')
    # RPT0.5: the facing vocabulary grew to west/east — a mobs.yaml 'east'
    # now passes load_mobs and is caught by the SPRITES gate's agreement
    # cross-check instead (the family 'bat' declares west: B16's sibling,
    # re-attributed exactly like B27 was in RPT0.4)
    expect_caught('B31 facing disagreement (the Abyssal Creep turns east — the family still ships west; cross-checked by the SPRITES gate)',
                  stage('b31', mob_new=mob_src.replace("  bat:\n    name: 'Abyssal Creep'\n    sprite: 'bat'\n    facing: 'west'",
                                                       "  bat:\n    name: 'Abyssal Creep'\n    sprite: 'bat'\n    facing: 'east'", 1)), 'SPRITES')
    expect_caught('B32 mobs band id disagrees with biomes.yaml (fungal_hollows misspelled)',
                  stage('b32', mob_new=mob_src.replace('  fungal_hollows:\n    foes:',
                                                       '  fungal_hollows2:\n    foes:', 1)), 'MOBS')
    # RPT0.5: the sprites gate — a dangling frame range, a family mobs.yaml
    # names that is not declared here, a broken statics closure, and a
    # model binding that names an undeclared family.
    spr_src = open(os.path.join(root, 'settings', 'sprites.yaml')).read()
    expect_caught('B33 dangling frame range (the bat idle clip claims 9 frames)',
                  stage('b33', spr_new=spr_src.replace('  bat:\n    idle:\n      frames: 8',
                                                       '  bat:\n    idle:\n      frames: 9', 1)), 'SPRITES')
    expect_caught('B34 family mobs.yaml names is undeclared (the Fungal Hollows roster loses myc)',
                  stage('b34', spr_new=spr_src.replace('  myc:\n    idle:\n      frames: 4\n      fps: 6\n    hurt:\n      frames: 3\n      fps: 12\n    death:\n      frames: 4\n      fps: 7\n', '', 1)), 'SPRITES')
    expect_caught('B35 broken statics closure (the declared static arrow missing from the catalog)',
                  stage('b35', spr_new=spr_src.replace('  arrow: true\n', '', 1)), 'SPRITES')
    expect_caught('B36 model binding names an undeclared family (the hero moves to player2)',
                  stage('b36', spr_new=spr_src.replace("  hero:\n    family: 'player'",
                                                       "  hero:\n    family: 'player2'", 1)), 'SPRITES')
    # Dev-RPT0.3: the assets inventory gate — a hand-edited doc is stale.
    gfx_inv_src = open(os.path.join(root, 'tools', 'Docs', 'Game Graphics Inventory.txt')).read()
    aud_inv_src = open(os.path.join(root, 'tools', 'Docs', 'Game Audio Inventory.txt')).read()
    expect_caught('B37 hand-edited graphics inventory (the clip count edited by hand)',
                  stage('b37', gfx_inv_new=gfx_inv_src.replace('48 families · 149 clips ·',
                                                                '48 families · 148 clips ·', 1)), 'ASSETS INVENTORY')
    expect_caught('B38 stale audio inventory (the pack size edited by hand)',
                  stage('b38', aud_inv_new=aud_inv_src.replace('16 keys · 2864 KB of base64 OGG.',
                                                                '16 keys · 2865 KB of base64 OGG.', 1)), 'ASSETS INVENTORY')
    shutil.rmtree(base, ignore_errors=True)
    print(f"\nselftest: {caught}/{total} deliberately broken builds caught by the right gate")
    sys.exit(0 if caught == total else 1)

if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    idx = None
    if '--index' in sys.argv:
        idx = sys.argv[sys.argv.index('--index') + 1]
    root = find_root()
    if idx is None:
        if root is None:
            print('repo root not found; pass --index PATH'); sys.exit(2)
        idx = os.path.join(root, 'index.html')
    run_all(idx)
