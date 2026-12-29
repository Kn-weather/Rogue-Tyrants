#!/usr/bin/env python3
"""v26.12.24-PT3.2 builder — the raid info frame rides ABOVE the roof line.

Chain: v26.12.24-PT3.1 index.html  →  this patch  →  v26.12.24-PT3.2 index.html

The plan (PT3.2): "move Raid Info frames ABOVE ROOF LINE not under — move it
above its current location so the bottom of the raid info frames are above the
top of its current location, in the black area."

Measured against the PT3 ZONES map (640×360 stage): the black roof band is
stage y 0–48 in every biome (near-black, brightness 5–18); the bright ceiling
cornice is y 48–64; PT3.1 parked both cards at top:18% ≈ stage y 65, hanging
on the wall art. PT3.2 docks both cards to the top edge (top:0.6%) inside the
black band:

  · Desktop (720p, band 96px): the left card re-flows into three rows —
    HP / gold+combo / buffs+boons share the third row — 87px tall, bottom at
    stage y ≈ 46: fully inside the black band, above the old spot (y 65).
  · Android landscape (412px-tall, band 55px): the phone tiers flatten the
    card into two flow lines (HP+gold+combo inline, then buffs+boons) ≈ 44px,
    bottom at stage y ≈ 41. The ≤360px-tall tier slims one more step (≈35px,
    stage y ≈ 37).
  · Toasts drop from top:9% (they would sit on the docked right card) to
    top:24% — over the arena wall, clear of the banners' center column.
  · Portrait phones: the two cards STACK (the PT3.1 tier left both at the same
    top and they overlapped each other on 412px-wide screens).

Every edit is a one-match asserted replacement on the PT3.1 build. The output
is written only after all asserts pass.
"""
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DST = sys.argv[2] if len(sys.argv) > 2 else 'index.html'

data = open(SRC, encoding='utf-8').read()
edits = []

def sub1(old, new, what):
    global data
    n = data.count(old)
    assert n == 1, f'{what}: expected 1 match, found {n}'
    data = data.replace(old, new, 1)
    edits.append(what)

# ─────────────────────────────────────────────────────────────────────────────
# 1. VERSION STRINGS
# ─────────────────────────────────────────────────────────────────────────────
sub1('<!-- v26.12.24-PT3.1 · Built on the Idle Clicker Template by Vegetato',
     '<!-- v26.12.24-PT3.2 · Built on the Idle Clicker Template by Vegetato',
     'version: header comment')

sub1('PT3.1 fix pass: the Dungeon Master &amp; tavern-duel dice wear the TRUE golden',
     'PT3.2 fix pass: the raid info frame rides ABOVE the roof line again — both\n'
     '     HUD cards dock to the top edge and live entirely inside the black roof\n'
     '     band of the level art (stage y 0–48, bottoms above the top of their\n'
     '     PT3.1 wall spot at y≈65); the left card re-flows so the buff chips and\n'
     '     the Eldritch Boons pill share one row, phone tiers flatten it to two\n'
     '     lines, toasts drop below the band, and portrait phones stack the two\n'
     '     cards (they used to overlap). Before it, the PT3.1 fix pass: the Dungeon\n'
     '     Master &amp; tavern-duel dice wear the TRUE golden',
     'header: PT3.2 description')

sub1('CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.1',
     'CRITICAL ELEMENTS: ROGUE TYRANTS · v26.12.24-PT3.2',
     'version: source banner')

sub1("version: 'v26.12.24-PT3.1',",
     "version: 'v26.12.24-PT3.2',",
     'version: GAME.version')

# ─────────────────────────────────────────────────────────────────────────────
# 2. ZONES COMMENT — the page-zone map
# ─────────────────────────────────────────────────────────────────────────────
sub1("""Zones (page CSS, PT3.1): Raid info frame = BELOW the roof line — the cards
   sit on the wall band and cross into the Raid Arena (top:18% ≈ stage y 65);
   Raid Arena = ceiling→floor; Raid HUD = the full under-floor band (top:62%
   ≈ stage y 223 → the stage bottom) — the party formation tray fills it;
   Menu Bar = the left background screen (outside the 16:9 stage). */""",
     """Zones (page CSS, PT3.2): Raid info frame = ABOVE the roof line — both cards
   dock to the top edge inside the black roof band (top:0.6%, bottoms < y 48,
   above the top of their PT3.1 wall spot at y≈65); Raid Arena = ceiling→floor
   (the boss/zone banners ride the wall at top:20%, toasts at top:24%);
   Raid HUD = the full under-floor band (top:62% ≈ stage y 223 → the stage
   bottom) — the party formation tray fills it; Menu Bar = the left
   background screen (outside the 16:9 stage). */""",
     'ZONES: page-zone map comment')

# ─────────────────────────────────────────────────────────────────────────────
# 3. THE RAID INFO FRAME — dock both cards above the roof line
# ─────────────────────────────────────────────────────────────────────────────
sub1("""  /* PT3.1 — the raid info frame goes BELOW the roof line: both HUD cards now
     sit on the wall band of the level art (top:18% ≈ stage y 65, under every
     band's ceiling cornice) and cross into the Raid Arena zone, per the
     v26.12.24-PT3.1 plan. */
  .hud-tl{left:1.6%;top:18%;padding:7px 12px;min-width:196px;}
  .hud-tr{right:1.6%;top:18%;padding:7px 14px;text-align:right;}""",
     """  /* PT3.2 — the raid info frame rides ABOVE the roof line: both HUD cards
     dock to the top edge and live entirely inside the black roof band of the
     level art (stage y 0–48 — measured near-black in all six biomes), their
     bottoms ABOVE the top of their PT3.1 wall-band spot (stage y ≈ 65), per
     the v26.12.24-PT3.2 plan. The left card re-flows into a wrap-friendly
     column — HP / gold+combo / buffs+boons — and every part slims so the
     card stays a low strip inside the band on every viewport (≈88px at 720p
     against the 96px band); the short-window and phone tiers flatten it
     further. */
  .hud-tl{left:1.6%;top:0.6%;padding:5px 9px;min-width:196px;}
  .hud-tr{right:1.6%;top:0.6%;padding:5px 12px;text-align:right;}
  .hud-flow{display:flex;flex-direction:column;gap:4px;}
  .hud-xrow{display:flex;align-items:center;gap:8px;flex-wrap:wrap;}
  .hud-tl .hp-shell{height:16px;}
  .hud-tl .gold-pill{padding:2px 10px 2px 6px;}
  .hud-tl .buff-chip{font-size:9.5px;padding:1.5px 7px;}
  /* PT3.2: short landscape windows (600–640px tall — the roof band shrinks
     below 86px) get one more slim step so the cards never leave the band. */
  @media (max-height:640px) and (orientation:landscape) {
    .hud-tl{padding:3px 8px;}
    .hud-flow{gap:3px;}
    .hud-tl .hp-shell{height:14px;}
    .hud-tl .gold-pill img{width:13px;height:13px;}
    .hud-tr{padding:3px 10px;}
    .hud-tr .floor-plaque{font-size:10px;padding:2px 8px;}
  }""",
     'CSS: dock both info cards in the roof band + flow layout')

# markup: wrap the rows in the flow container
sub1("""    <div class="hud-bar rivets hud-tl">
      <div class="flex items-center gap-2">
        <div class="hp-shell flex-1">""",
     """    <div class="hud-bar rivets hud-tl">
      <div class="hud-flow">
      <div class="flex items-center gap-2">
        <div class="hp-shell flex-1">""",
     'markup: open the hud-flow container')

sub1("""      <div class="flex items-center gap-2 mt-1.5">
        <div class="gold-pill" id="gold-pill">""",
     """      <div class="flex items-center gap-2">
        <div class="gold-pill" id="gold-pill">""",
     'markup: gold row joins the flow (gap replaces the margin)')

sub1("""      <div class="flex items-center gap-1.5 mt-1.5" id="buff-row"></div>
      <div class="mt-1.5" id="boon-row"><!-- PT3: the Eldritch Boons pill mounts here --></div>
    </div>""",
     """      <div class="hud-xrow"><div class="flex items-center gap-1.5 flex-wrap" id="buff-row"></div>
      <div id="boon-row"><!-- PT3: the Eldritch Boons pill mounts here --></div></div>
      </div>
    </div>""",
     'markup: buffs + boons share the hud-xrow; close the flow')

# ─────────────────────────────────────────────────────────────────────────────
# 4. TOASTS — they would sit on the docked right card; drop them below the band
# ─────────────────────────────────────────────────────────────────────────────
sub1('<div id="toast-root" style="position:absolute;top:9%;right:1.8%;',
     '<div id="toast-root" style="position:absolute;top:24%;right:1.8%;',
     'toasts: drop below the roof band (was top:9%)')

# ─────────────────────────────────────────────────────────────────────────────
# 5. PHONE TIER ≤480px-tall landscape — flatten the cards into the 55px band
# ─────────────────────────────────────────────────────────────────────────────
sub1("""    .hud-tl{min-width:150px;padding:5px 8px;}
    .hud-tr{padding:5px 10px;}
  }""",
     """    /* PT3.2: the info cards flatten into the black roof band (≤55px tall at
       412px-tall phones): the flow turns into a wrapping row — HP + gold +
       combo inline, then the buff chips + Eldritch Boons pill — and every
       part slims to phone scale. Bottom lands at stage y ≈ 41. */
    .hud-tl{min-width:0;padding:3px 7px;}
    .hud-tl .hp-shell{flex:0 0 92px;height:12px;}
    .hud-tl #hp-text{font-size:8.5px;}
    .hud-tl .gold-pill{padding:1.5px 6px 1.5px 4px;gap:4px;}
    .hud-tl .gold-pill img{width:11px;height:11px;}
    .hud-tl .combo-track{width:56px;}
    .hud-tl .buff-chip{font-size:8px;padding:1px 6px;}
    .hud-tl #boon-pill{font-size:8px;letter-spacing:.1em;padding:1.5px 8px;}
    .hud-flow{flex-direction:row;flex-wrap:wrap;align-items:center;column-gap:8px;row-gap:4px;}
    .hud-xrow{gap:6px;}
    .hud-tr{padding:3px 8px;}
    .hud-tr .floor-plaque{font-size:9px;padding:1.5px 6px;}
    .hud-tr .pip{width:8px;height:4px;}
    #depth-tag{font-size:7.5px;margin-top:2px;}
  }""",
     'phone ≤480 tier: two-line cards inside the band')

# ─────────────────────────────────────────────────────────────────────────────
# 6. PHONE TIER ≤400px-tall landscape — the band is only 48px: slim one more step
# ─────────────────────────────────────────────────────────────────────────────
sub1("""    #party-hud{left:calc(1.6% + 158px);gap:3px;}
  }""",
     """    #party-hud{left:calc(1.6% + 158px);gap:3px;}
    /* PT3.2: the ≤360px-tall roof band is only 48px — one more slim step
       (the right card is the binding one: its plaque + pips + depth tag stack
       ≈44px; the depth tag loses its margin and the plaque shrinks to 8px). */
    .hud-tl{padding:2px 6px;}
    .hud-tl .hp-shell{flex-basis:78px;height:10px;}
    .hud-tl .gold-pill{padding:1px 5px 1px 3px;}
    .hud-tl .gold-pill img{width:9px;height:9px;}
    .hud-tl .buff-chip{font-size:7.5px;padding:1px 5px;}
    .hud-tl #boon-pill{font-size:7.5px;padding:1px 6px;}
    .hud-flow{row-gap:3px;column-gap:6px;}
    .hud-tr{padding:2px 7px;}
    .hud-tr .floor-plaque{font-size:8px;padding:1px 5px;}
    .hud-tr .pip{width:7px;height:3px;}
    #depth-tag{font-size:7px;margin-top:0;}
  }""",
     'phone ≤400 tier: slimmest cards inside the 48px band')

# ─────────────────────────────────────────────────────────────────────────────
# 7. PORTRAIT — stack the two cards (PT3.1 left them overlapping at one top)
# ─────────────────────────────────────────────────────────────────────────────
sub1("""    .banner-biome .bb-name{font-size:15px;}
  }""",
     """    .banner-biome .bb-name{font-size:15px;}
    /* PT3.2: the portrait letterbox STACKS the two info cards — the PT3.1
       tier left both at the same top and they overlapped on 412px screens.
       The left card takes the phone flat layout (two flow lines ≈ 60px), the
       floor card docks under it, and both stay above the letterboxed arena
       art's roof line (bottoms well above the old spot). */
    .hud-tl{left:2%;top:0.6%;min-width:0;width:96%;padding:3px 8px;box-sizing:border-box;}
    .hud-flow{flex-direction:row;flex-wrap:wrap;align-items:center;column-gap:8px;row-gap:4px;}
    .hud-tl .hp-shell{flex:0 0 110px;height:12px;}
    .hud-tl .gold-pill{padding:1.5px 7px 1.5px 5px;}
    .hud-tl .gold-pill img{width:11px;height:11px;}
    .hud-tl .combo-track{width:64px;}
    .hud-tl .buff-chip{font-size:8px;padding:1px 6px;}
    .hud-tl #boon-pill{font-size:8px;padding:1.5px 8px;}
    .hud-xrow{gap:6px;}
    .hud-tr{left:2%;right:auto;top:calc(0.6% + 68px);text-align:left;padding:3px 8px;}
    .hud-tr .floor-plaque{font-size:9px;padding:1.5px 6px;}
    .hud-tr .pip{width:8px;height:4px;}
    #depth-tag{font-size:7.5px;margin-top:2px;}
    #toast-root{top:28%;}
  }""",
     'portrait tier: stack the info cards, drop the toasts')

# ─────────────────────────────────────────────────────────────────────────────
open(DST, 'w', encoding='utf-8').write(data)
print(f'v26.12.24-PT3.2 build written → {DST}')
print(f'{len(edits)} asserted edits:')
for e in edits:
    print('  ✓', e)
