#!/usr/bin/env python3
"""v26.12.24-PT3.1 builder — the fix pass after PT3 (which "was not fully finished").

Chain: committed v26.12.24-PT3 index.html  →  this patch  →  v26.12.24-PT3.1 index.html

The plan (11:50 PM 12/23/2026, Pending/Planning):
  1. DM-intervention + tavern-duel dice reskinned to the TRUE golden d20
     texture (T&T Index v26.12.22-W-7 reference art) with emerald/red outcome
     tints, served from shared SVG defs.
  2. The raid info frame (party HP card, boss banners, zone/biome + floor
     card) moves BELOW the roof line and crosses into the raid arena zone.
  3. The raid party frame grows into a full-width formation tray that fills
     the blank black area under the floor line.
  4. Zones verified on desktop + Android landscape; the Android mobile view
     now mirrors the desktop zones, optimized for phones (single-row tray).

Every edit is a one-match asserted replacement on the PT3 build.
"""
import json, os, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index_pt31.html'
ART_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pt31_w7_d20_art.json')

data = open(SRC, encoding='utf-8').read()
art = json.load(open(ART_FILE, encoding='utf-8'))
DEFS, GOLD, EMERALD, RED = art['defs'], art['gold'], art['emerald'], art['red']
for s in (GOLD, EMERALD, RED):
    assert "'" not in s and '\\' not in s and '`' not in s and '${' not in s, 'unsafe chars for JS string'

edits = []

def sub1(old, new, what):
    global data
    n = data.count(old)
    assert n == 1, f'{what}: expected 1 match, found {n}'
    data = data.replace(old, new, 1)
    edits.append(what)

# ─────────────────────────────────────────────────────────────────────────────
# 1. VERSION STRINGS (header comment, source banner, GAME.version)
# ─────────────────────────────────────────────────────────────────────────────
sub1('<!-- v26.12.24-PT3 · Built on the Idle Clicker Template by Vegetato',
     '<!-- v26.12.24-PT3.1 · Built on the Idle Clicker Template by Vegetato',
     'version: header comment')

sub1('This build ships the PT3 zone-layout update: measured zone boundaries',
     'PT3.1 fix pass: the Dungeon Master &amp; tavern-duel dice wear the TRUE golden\n'
     '     icosahedron (T&amp;T v26.12.22-W-7 reference art, emerald/red outcome tints), the\n'
     '     raid info frame (party HP card, boss banners, floor/zone card) drops BELOW\n'
     '     the roof line into the raid arena zone, the party frame grows into a\n'
     '     full-width formation tray that fills the black under-floor band (one row on\n'
     '     Android landscape — the mobile view now mirrors the desktop zones), and all\n'
     '     zones are re-verified for desktop + Android. Before it, the PT3 zone-layout\n'
     '     update: measured zone boundaries',
     'header: PT3.1 description')

sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.1',
     'version: source banner')

sub1("version: 'v26.12.24-PT3',",
     "version: 'v26.12.24-PT3.1',",
     'version: GAME.version')

# ─────────────────────────────────────────────────────────────────────────────
# 2. THE GOLDEN D20 TEXTURE — DM interventions + tavern duel (W-7 reference)
# ─────────────────────────────────────────────────────────────────────────────
OLD_DICE_CSS = """  /* dice — PT2: reskinned to the Tavern & Tyrants d20 (gold icosahedron face) */
  /* PT3: the modal dice wear the same golden icosahedron as the arena d20 —
     six shaded faces around a bright front face (hexagon silhouette, engraved
     edges + shade, the number centered on the front-face centroid). */
  .d20big{width:74px;height:74px;font-family:'Cinzel',serif;font-size:22px;font-weight:900;color:#fff;
    background:
      linear-gradient(160deg, rgba(60,20,0,0) 39%, rgba(60,20,0,0.34) 40% 62%, rgba(60,20,0,0) 63%),
      linear-gradient(20deg, rgba(60,20,0,0) 39%, rgba(60,20,0,0.30) 40% 60%, rgba(60,20,0,0) 61%),
      radial-gradient(circle at 50% 46%, #fef3c7 0%, #fbbf24 38%, #d97706 72%, #b45309 100%);
    border:2px solid #92400e;border-radius:0;
    clip-path:polygon(50% 0%, 90% 25%, 90% 75%, 50% 100%, 10% 75%, 10% 25%);
    display:flex;align-items:center;justify-content:center;
    filter:drop-shadow(0 0 10px rgba(253,230,138,0.4));
    text-shadow:0 2px 3px #5c2a0a, 0 0 10px #fde68a88;}
  .d20big>span{display:block;transform:translateY(14%);}   /* the number rides the front-face centroid */
  .d20big.rolling{animation:diceroll .09s linear infinite;color:#fff7e0;}
  @keyframes diceroll{0%{transform:rotate(-9deg) scale(1.06);}50%{transform:rotate(9deg) scale(.96);}100%{transform:rotate(-9deg) scale(1.06);}}
  .d20big.crit{filter:brightness(1.35) saturate(1.3);animation:winflash .4s 4;}
  .d20big.fail{filter:grayscale(.55) brightness(.8);}"""

NEW_DICE_CSS = """  /* dice — PT3.1: the modal dice (Dungeon Master interventions, tavern duel)
     now wear the TRUE golden icosahedron — the same six-face vector art as the
     arena's wandering golden d20, traced from the T&T v26.12.22-W-7 reference:
     engraved facet lines, shaded faces, bright front face, grain + glint, all
     served from the shared SVG defs at the end of <body>. The tray is the W-7
     d20-tray (round, inset-shadowed); outcome tints swap the faces — emerald
     for a winning crit, red for a failure — exactly like T&T's DM rolls. */
  .d20big{position:relative;width:88px;height:88px;font-family:'Cinzel',serif;
    border-radius:50%;display:grid;place-items:center;
    background:radial-gradient(ellipse at 50% 62%, rgba(0,0,0,0.72), rgba(0,0,0,0.18) 58%, transparent 72%);
    box-shadow:inset 0 4px 10px rgba(0,0,0,0.55), inset 0 -1px 0 rgba(255,255,255,0.05), 0 1px 0 rgba(255,255,255,0.04);}
  .d20big .die-art{position:absolute;inset:11px;opacity:0;transition:opacity .25s;pointer-events:none;}
  .d20big .die-art svg{display:block;width:100%;height:100%;overflow:visible;
    filter:drop-shadow(0 4px 6px rgba(0,0,0,0.5)) drop-shadow(0 0 9px rgba(251,191,36,0.35));}
  .d20big .die-gold{opacity:1;}
  .d20big.crit .die-gold,.d20big.fail .die-gold{opacity:0;}
  .d20big.crit .die-emerald{opacity:1;}
  .d20big.fail .die-red{opacity:1;}
  .d20big.crit .die-emerald svg{filter:drop-shadow(0 0 9px rgba(52,211,153,0.65));animation:winflash .4s 4;}
  .d20big.fail .die-red svg{filter:drop-shadow(0 0 9px rgba(239,68,68,0.6));}
  .d20big>span:first-child{position:relative;z-index:2;font-weight:900;font-size:26px;line-height:1;color:#fff;
    text-shadow:0 1px 2px rgba(0,0,0,0.55);font-variant-numeric:tabular-nums;}
  .d20big.rolling>span:first-child{color:#fff7e0;}
  .d20big.rolling .die-art svg{animation:diceroll .09s linear infinite;}
  @keyframes diceroll{0%{transform:rotate(-9deg) scale(1.06);}50%{transform:rotate(9deg) scale(.96);}100%{transform:rotate(-9deg) scale(1.06);}}"""

sub1(OLD_DICE_CSS, NEW_DICE_CSS, 'd20: .d20big CSS reskin')

D20_ART_JS = (
    "/* ═══ PT3.1: the golden icosahedron die art — T&T v26.12.22-W-7 reference ═══\n"
    "   The shared SVG <defs> (face gradients, hex clip, grain filter, glint) are\n"
    "   mounted at the end of <body>. D20_ART drops the three outcome variants\n"
    "   (gold / emerald / red) into every modal .d20big AFTER the number span —\n"
    "   die.firstChild.textContent keeps working, and .crit/.fail swap the faces. */\n"
    "const D20_ART = '<span class=\"die-art die-gold\">' + '" + GOLD + "' + '</span>' +\n"
    "  '<span class=\"die-art die-emerald\">' + '" + EMERALD + "' + '</span>' +\n"
    "  '<span class=\"die-art die-red\">' + '" + RED + "' + '</span>';\n\n"
)

sub1('const ENCOUNTERS = [',
     D20_ART_JS + 'const ENCOUNTERS = [',
     'd20: D20_ART constant')

sub1('<div class="d20big" id="dm-die"><span>?</span></div>',
     '<div class="d20big" id="dm-die"><span>?</span>${D20_ART}</div>',
     'd20: DM die markup')

# PT3 bug surfacing in verification: on a WINNING (non-nat-20) DM roll the die
# got classList.add('') — which throws DOMTokenList SyntaxError, killing the
# rest of the roll callback (math/result/audio never rendered). Outcome-driven
# tint now: win → emerald, loss → red (matches the W-7 DM dice behavior).
sub1("die.classList.add(out.roll === 20 ? 'crit' : (out.win ? '' : 'fail'));",
     "die.classList.add(out.win ? 'crit' : 'fail');   /* PT3.1: never an empty token — the old '' threw and froze a winning roll */",
     'd20: DM die empty-class crash fix')

sub1('<div class="d20big" id="duel-me"><span>?</span></div>',
     '<div class="d20big" id="duel-me"><span>?</span>${D20_ART}</div>',
     'd20: duel-me markup')

sub1('<div class="d20big" id="duel-keeper"><span>?</span></div>',
     '<div class="d20big" id="duel-keeper"><span>?</span>${D20_ART}</div>',
     'd20: duel-keeper markup')

TAIL = '\n</body>\n</html>'
assert data.rstrip('\n').endswith(TAIL.strip()), 'unexpected file tail'
DEFS_BLOCK = ('<!-- PT3.1: shared SVG defs for the golden icosahedron dice (DM interventions,\n'
              '     tavern duel) — traced from the T&T v26.12.22-W-7 reference build. -->\n'
              + DEFS + '\n</body>\n</html>')
sub1('</script>\n</body>\n</html>', '</script>\n' + DEFS_BLOCK, 'd20: SVG defs before </body>')

# ─────────────────────────────────────────────────────────────────────────────
# 3. THE RAID INFO FRAME GOES BELOW THE ROOF LINE (into the raid arena zone)
# ─────────────────────────────────────────────────────────────────────────────
OLD_PARTY_CSS = """  /* ---------- PT5: horizontal party HUD (right of the event log) ---------- */
  /* PT3: the party frame fills the Raid HUD zone — the stage band under the
     floor line (y≥192 in stage units). Cards anchor to the stage bottom edge
     and grow with the frame; nothing rides up over the wall art. */
  #party-hud{position:absolute;left:max(23%, calc(1.6% + 312px));right:1.6%;bottom:1.2%;display:flex;gap:5px;
    align-items:flex-end;align-content:flex-end;flex-wrap:wrap;z-index:6;
    max-height:40%;}   /* 40% of the 360-unit stage ≈ the under-floor band (y 216–360) */"""

NEW_PARTY_CSS = """  /* ---------- PT5: horizontal party HUD (right of the event log) ---------- */
  /* PT3.1 — the raid info frame goes BELOW the roof line: both HUD cards now
     sit on the wall band of the level art (top:18% ≈ stage y 65, under every
     band's ceiling cornice) and cross into the Raid Arena zone, per the
     v26.12.24-PT3.1 plan. */
  .hud-tl{left:1.6%;top:18%;padding:7px 12px;min-width:196px;}
  .hud-tr{right:1.6%;top:18%;padding:7px 14px;text-align:right;}
  /* PT3.1 — the party frame fills the under-floor band (the blank black area
     below the floor line): anchored from just under the walking ground
     (top:62% ≈ stage y 223) to the stage bottom; the seven slots flex equally
     into a formation tray that stretches edge-to-edge on every viewport —
     desktop AND Android landscape keep ONE row (mobile mirrors desktop). */
  #party-hud{position:absolute;left:calc(1.6% + 312px);right:1.6%;top:62%;bottom:1.2%;display:flex;gap:5px;
    align-items:stretch;flex-wrap:nowrap;z-index:6;}"""

sub1(OLD_PARTY_CSS, NEW_PARTY_CSS, 'zones: info frame + party tray CSS')

sub1('<div class="px-3 py-2 flex flex-col gap-0.5" id="log-lines" style="min-height:64px;width:280px;"></div>',
     '<div class="px-3 py-2 flex flex-col gap-0.5" id="log-lines" style="min-height:64px;flex:1 1 auto;width:280px;overflow:hidden;"></div>',
     'log: lines flex-fill the tray')

sub1('while (box.children.length > 6) box.firstChild.remove();',
     'while (box.children.length > 12) box.firstChild.remove();   /* PT3.1: the log tray is tall now — keep a longer fading history */',
     'log: 12-line history')

LOG_CSS_ANCHOR = """  #party-hud{position:absolute;left:calc(1.6% + 312px);right:1.6%;top:62%;bottom:1.2%;display:flex;gap:5px;
    align-items:stretch;flex-wrap:nowrap;z-index:6;}"""
sub1(LOG_CSS_ANCHOR,
     LOG_CSS_ANCHOR + """
  /* PT3.1 — the log tray fills the under-floor band alongside the party tray
     (top anchor shared with #party-hud; portrait keeps its old bottom-docked
     log via its own override). */
  #log-box{top:62%;display:flex;flex-direction:column;}
  #log-lines{justify-content:flex-end;}   /* PT3.1: chat-style — the newest line sits at the tray bottom */""",
     'log: tray fill CSS')

sub1('<div class="hud-bar rivets" style="left:1.6%;top:2.2%;padding:7px 12px;min-width:196px;">',
     '<div class="hud-bar rivets hud-tl">',
     'zones: left info card markup')

sub1('<div class="hud-bar rivets" style="right:1.6%;top:2.2%;padding:7px 14px;text-align:right;">',
     '<div class="hud-bar rivets hud-tr">',
     'zones: right info card markup')

# boss / zone / biome banners join the info frame below the roof line
sub1('.banner-boss{position:absolute;top:16%;left:50%;',
     '.banner-boss{position:absolute;top:20%;left:50%;',
     'zones: boss banner below roof line')
sub1('.banner-zone{position:absolute;top:14%;left:50%;',
     '.banner-zone{position:absolute;top:20%;left:50%;',
     'zones: zone banner below roof line')
sub1('.banner-biome{position:absolute;top:14%;left:50%;',
     '.banner-biome{position:absolute;top:20%;left:50%;',
     'zones: biome banner below roof line')

# zone map comment (in-code documentation)
sub1("""Zones (page CSS): Raid info frame = above the roof; Raid Arena = ceiling→floor;
   Raid HUD = below the floor line, inside the stage; Menu Bar = the left
   background screen (outside the 16:9 stage). */""",
     """Zones (page CSS, PT3.1): Raid info frame = BELOW the roof line — the cards
   sit on the wall band and cross into the Raid Arena (top:18% ≈ stage y 65);
   Raid Arena = ceiling→floor; Raid HUD = the full under-floor band (top:62%
   ≈ stage y 223 → the stage bottom) — the party formation tray fills it;
   Menu Bar = the left background screen (outside the 16:9 stage). */""",
     'zones: ZONES comment update')

# ─────────────────────────────────────────────────────────────────────────────
# 4. THE PARTY FRAME GROWS INTO A FORMATION TRAY (fills the black band)
# ─────────────────────────────────────────────────────────────────────────────
OLD_PHCARD = """.ph-card{width:78px;padding:4px 5px 4px;border-radius:.5rem;position:relative;
    background:linear-gradient(180deg,#1e1710f0,#130e08f0);border:1px solid #c9a13b26;font-size:10px;
    transition:border-color .12s;}
  .ph-card.empty{width:12px;min-height:20px;border:1px dashed #c9a13b22;background:#120c0666;}"""

NEW_PHCARD = """.ph-card{flex:1 1 0;min-width:0;min-height:0;padding:5px 6px 6px;border-radius:.5rem;position:relative;
    display:flex;flex-direction:column;gap:3px;
    background:linear-gradient(180deg,#1e1710f0,#130e08f0);border:1px solid #c9a13b26;font-size:10px;
    transition:border-color .12s;}
  .ph-card.empty{min-height:0;border:1px dashed #c9a13b22;background:#120c0666;align-items:center;justify-content:center;}
  .ph-card.empty::after{content:"S" attr(data-s);font-family:'JetBrains Mono',monospace;font-size:8px;color:#8a722066;letter-spacing:.08em;}
  .ph-top{margin-top:auto;}   /* PT3.1: the card's spare air splits evenly above the
    content block and above the ability button — content centers, button pins */"""

sub1(OLD_PHCARD, NEW_PHCARD, 'tray: .ph-card flex column')

sub1('<div class="ph-card empty" data-slot="${s}" title="Slot ${slotNum} — empty (drag a member here)"></div>',
     '<div class="ph-card empty" data-slot="${s}" data-s="${slotNum}" title="Slot ${slotNum} — empty (drag a member here)"></div>',
     'tray: empty slot ghost number')

sub1('.ph-face{width:22px;height:22px;image-rendering:pixelated;border-radius:4px;border:1px solid #8a722066;',
     '.ph-face{width:36px;height:36px;flex-shrink:0;image-rendering:pixelated;border-radius:4px;border:1px solid #8a722066;',
     'tray: bigger portrait')

sub1('.ph-ab{margin-top:2.5px;height:16px;border-radius:4px;display:flex;align-items:center;justify-content:center;',
     '.ph-ab{margin-top:auto;height:26px;border-radius:4px;display:flex;align-items:center;justify-content:center;',
     'tray: ability button pinned to the card bottom')

sub1("font-size:9px;cursor:pointer;color:#f0d68a;background:linear-gradient(180deg,#8a7220,#5c4712);",
     "font-size:11px;cursor:pointer;color:#f0d68a;background:linear-gradient(180deg,#8a7220,#5c4712);",
     'tray: ability button font')

sub1(".ph-meta{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:7px;",
     ".ph-meta{display:flex;justify-content:space-between;font-family:'JetBrains Mono',monospace;font-size:8px;",
     'tray: meta row font')

# ── PT2 override block: fixed widths retire, the tray owns sizing ──
sub1(".ph-card{width:92px;cursor:grab;touch-action:none;}",
     ".ph-card{cursor:grab;touch-action:none;}",
     'tray: PT2 override width retire')
sub1(".ph-card.empty{width:34px;min-height:38px;}",
     ".ph-card.empty{min-height:0;}",
     'tray: PT2 override empty retire')
sub1(".ph-face{width:30px;height:30px;}",
     ".ph-face{width:36px;height:36px;}",
     'tray: PT2 override portrait')
sub1(".ph-ab{height:21px;font-size:11px;}",
     ".ph-ab{height:26px;font-size:11px;}",
     'tray: PT2 override ability button')
sub1(".ph-name b{font-size:9px;}",
     ".ph-name b{font-size:10px;}",
     'tray: PT2 override name font')

# ─────────────────────────────────────────────────────────────────────────────
# 5. ANDROID LANDSCAPE: the desktop-mirror tiers (one row, fills the band)
#    PT3.1 cascade fix: the old ≤480/≤400 blocks sat BEFORE the base rules and
#    never won the cascade (cards stayed desktop-sized and wrapped on phones).
#    The menu-bar rules stay where they are; the party/log/card tiers move to
#    the END of the stylesheet so they actually apply.
# ─────────────────────────────────────────────────────────────────────────────
OLD_480 = """@media (max-height:480px) and (orientation:landscape) {
    #menu-bar{left:2px;width:40px;padding:4px 0;gap:2px;border-radius:10px;}
    #menu-bar .mb-btn{width:32px;height:28px;}
    #menu-bar .mb-btn .gi{width:14px;height:14px;}
    #menu-bar .mb-sep{margin:1px 0;}
    #party-hud{max-height:36%;}
    .ph-card{width:82px;}
    #log-lines{min-height:40px;width:230px !important;}
    .log-line{font-size:9px;}
  }"""

NEW_480 = """@media (max-height:480px) and (orientation:landscape) {
    #menu-bar{left:2px;width:40px;padding:4px 0;gap:2px;border-radius:10px;}
    #menu-bar .mb-btn{width:32px;height:28px;}
    #menu-bar .mb-btn .gi{width:14px;height:14px;}
    #menu-bar .mb-sep{margin:1px 0;}
  }"""

sub1(OLD_480, NEW_480, 'android: old ≤480 block → menu-bar only')

OLD_400 = """@media (max-height:400px) and (orientation:landscape) {
    .ph-card{width:74px;padding:3px 4px;}
    .ph-face{width:24px;height:24px;}
    .ph-ab{height:18px;font-size:9.5px;}
    #party-hud{max-height:34%;}
  }"""

NEW_400 = """@media (max-height:400px) and (orientation:landscape) {
    #menu-bar .mb-btn{width:30px;height:26px;}
  }"""

sub1(OLD_400, NEW_400, 'android: old ≤400 block → menu-bar only')

# the real tiers — appended AFTER every base/override rule, right before the
# portrait block, so the cascade order is: base → PT2 → PT3.1 tiers → portrait
TIERS = """  /* ═══ PT3.1: Android landscape tiers — placed AFTER the base + PT2 rules so
     they actually win the cascade (the old ≤480/≤400 blocks sat before the
     base rules and never applied — that is why phone cards wrapped into two
     rows). Same zones as desktop, phone-sized parts: the log slims so all
     seven formation slots keep ONE row in the under-floor band; the tray
     fills the band edge to edge — the mobile view mirrors the desktop. ═══ */
  @media (max-height:480px) and (orientation:landscape) {
    #log-lines{width:150px !important;}
    .log-line{font-size:8px;}
    #party-hud{left:calc(1.6% + 178px);gap:4px;}
    .ph-card{padding:3px 4px 4px;gap:2px;}
    .ph-face{width:24px;height:24px;}
    .ph-name{gap:2px;}
    .ph-name b{font-size:7.5px;}
    .ph-lvl{font-size:6.5px;}
    .ph-slot{display:none;}
    .ph-meta{font-size:6.5px;}
    .ph-ab{height:18px;font-size:9.5px;}
    .pa-btn{width:12px;height:9px;font-size:6px;}
    .ph-swap{width:13px;height:11px;}
    .ph-card.empty::after{font-size:6px;}
    .hud-tl{min-width:150px;padding:5px 8px;}
    .hud-tr{padding:5px 10px;}
  }
  @media (max-height:400px) and (orientation:landscape) {
    /* PT3.1: the small-phone tier (≤360px-tall viewports) — still ONE row. */
    .ph-card{padding:2px 3px 3px;gap:1.5px;}
    .ph-face{width:20px;height:20px;}
    .ph-name b{font-size:7px;}
    .ph-meta{font-size:6px;}
    .ph-ab{height:16px;font-size:9px;}
    #log-lines{width:132px !important;}
    .log-line{font-size:7.5px;}
    #party-hud{left:calc(1.6% + 158px);gap:3px;}
  }
  @media (max-aspect-ratio: 4/5) {"""

sub1('@media (max-aspect-ratio: 4/5) {', TIERS, 'android: PT3.1 tiers appended (cascade-correct)')

# portrait: the band geometry differs (the battle strip letterboxes inside a
# full-height frame) — keep the party tray + log docked to the bottom there
OLD_PORTRAIT_RULES = """#party-hud{left:2%;right:2%;bottom:1.2%;max-height:30vh;gap:3px;}
    .ph-card{width:84px;}
    .ph-card.empty{width:28px;}
    .ph-face{width:27px;height:27px;}
    .ph-ab{height:21px;font-size:10.5px;}"""

NEW_PORTRAIT_RULES = """#party-hud{left:2%;right:2%;top:auto;bottom:1.2%;gap:3px;flex-wrap:wrap;}
    #log-box{top:auto;}
    .ph-card{flex:1 1 80px;padding:3px 4px 4px;gap:1.5px;}
    .ph-card.empty{min-height:0;flex:1 1 80px;}
    .ph-slot{display:none;}
    .ph-face{width:22px;height:22px;}
    .pa-btn{width:11px;height:8px;font-size:5.5px;}
    .ph-name b{font-size:8px;}
    .ph-meta{font-size:6.5px;}
    .ph-ab{height:16px;font-size:9px;}
    .ph-card.empty::after{font-size:6px;}"""

sub1(OLD_PORTRAIT_RULES, NEW_PORTRAIT_RULES, 'android: portrait tier')

# ─────────────────────────────────────────────────────────────────────────────
# 6. MENU BAR VISIBILITY BUG — layoutMenuBar ran before the run state existed
#    (Run was still null / the HUD still hidden), so the bar stayed .hidden for
#    the whole run on Android landscape until a window resize happened to fire.
#    Re-run the layout AFTER newRun/hud are live.
# ─────────────────────────────────────────────────────────────────────────────
sub1("""  syncMenuBar(); layoutMenuBar();   /* PT3: Delve flips to Retreat for the run */
  document.getElementById('hud').style.display = '';""",
     """  document.getElementById('hud').style.display = '';""",
     'menubar: drop the too-early layout call')

sub1("""  UI.hud(); Coach.show(0);
  saveGame(true);
}""",
     """  UI.hud(); Coach.show(0);
  syncMenuBar(); layoutMenuBar();   /* PT3.1 fix: lay the bar out AFTER the run state
     is live — the old early call ran before Run/hud existed, so the menu bar
     stayed hidden for the entire run until a window resize fired the layout. */
  saveGame(true);
}""",
     'menubar: layout after run start (visibility fix)')

# ─────────────────────────────────────────────────────────────────────────────
open(DST, 'w', encoding='utf-8').write(data)
print(f'OK — {len(edits)} asserted edits applied')
for i, e in enumerate(edits, 1):
    print(f'  {i:2d}. {e}')
print(f'size: {len(data):,} bytes (was {os.path.getsize(SRC):,})')
print(f'wrote {DST}')
