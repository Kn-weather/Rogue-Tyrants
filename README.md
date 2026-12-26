# Critical Elements: Rogue Tyrants

[Critical Elements: Rogue Tyrants](https://kn-weather.github.io/Rogue-Tyrants).

A **D&D roguelite clicker** — roll the d20, delve the Tyrants' depths, draft eldritch boons, and grow your Guild Tavern between runs.

Standalone sibling of *Critical Elements: Tavern & Tyrants*. Where the first game was an endless idle climb, this one is **run-based**: every delve can be your last, and everything banked at the tavern makes the next hero stronger.

> **Play**: open `index.html` — one file, zero dependencies, works offline. (Or host it anywhere static, e.g. GitHub Pages.)

---

## The Delve (a run)

- **Click monsters** to attack. Every click rolls a **d20** that flavors your damage.
  - **Natural 20** → critical hit (×5 damage)
  - **Natural 1** → fumble: brief stun, combo lost
- **Hold** your click or touch — the Hero **raises his blade and holds** — then release to swipe: up to **+200% damage** and a wider crit range. Taps stay quick attacks. The charged strike then rests on the same **90s cooldown economy** as class abilities (level & boons trim it; Battle Fervor ticks it 2×).
- **10 phases per floor.** Phase 10 is the floor's **Tyrant** — kill it to clear the floor. Every 10th floor brings a **Major Boss**; every 20th floor, the **Zone Boss** heralds a new depth.
- **The depths change face every 20 floors** — six biomes, each with its own hand-built level art, foe roster and bosses: *The Sunless Gate* (torchlit stone), *The Fungal Hollows*, *The Frozen Hollows*, *The Ember Halls*, *The Void Sanctum* and *The Abyssal Court*.
- After each Tyrant: take an **Eldritch Boon** (1 of 3 — boons stack), then shop the **Dungeon Merchant** — blades, allies, armor, and **companions**.
- **Raid with a party of five plus a companion** — the **Knight** (Shield Wall), **Sentinel** (Arrow Rain), **Cleric** (Mass Mend & resurrection), **Seraph** (Arcane Nova), **Grenadier** (Cluster Bomb; bombs chests). Foes fight the raid line slot by slot; reposition members with **◀ ▶** or **drag a card to a new slot**.
- **Class abilities share a 90s base cooldown**, trimmed by the wielder's level, the **Battle Cadence** / **Quickened Sigils** boons and the **Battle Fervor** buff.
- **The left menu bar is always available** — peek at the **Forge, Tavern, Market, Guild or Records mid-run** (the raid pauses behind a translucent pane; the sword slot resumes it), and in town the same slot is **Delve**. Mute and Options live there too.
- **Eldritch Boons ride in the raid info frame** — a labeled pill under your gold that **expands on hover** to the full stack.
- **Saves anywhere**: Options (in-run or town) offers **Copy to clipboard, Import, and Export/Open save files**. Importing first **backs up your current save** — **Restore Backup** in town Options undoes an import — and a corrupt save is never auto-saved over. Testers get a `window.RT` console API (forced d20 rolls, pinned RNG, time travel) — see the v26.12.26-PT1 patch notes.
- **Companions are bought at the Dungeon Merchant** behind their own requirements — **Dire Wolf** (Hero L2), **Stone Golem** (Grenadier L3), **Shadow Phantom** (Hero L4 + Necromancy) — then summoned and swapped at the companion slot.
- If the Hero falls, the party fights on: a living **Cleric raises the fallen at the next floor** for 100% of their mana. No Cleric standing? The raid is lost — Renown and part of your gold persist in the Guild Tavern forever.
- The **Dungeon Master** intervenes now and then — pass his checks for loot, buffs and heals. A **golden d20** sometimes drifts by. Click it. Trust me.

## The Guild Tavern (the meta)

Between runs, the town at the mouth of the depths:

| Place | What it does |
| --- | --- |
| **Forge of Renown** | Spend Renown on permanent perks (crit range, HP, ally command…) |
| **The Lucky d20 Tavern** | Slots, Three-Card Dragon & d20 duels — gamble gold, win delve buffs (including **Battle Fervor**) |
| **Fighter Market** | Pit-brawler stocks with rank badges, price swings, purses and the Tavern Brawl Wire |
| **Guild Ventures** | Taproom, rigged slots, loaded dice… idle gold per second, even offline |
| **Records** | Run history and lifetime stats |

- **Offline earnings** — up to 8h (grows with tavern levels), with a "Welcome back" collection banner.
- **Legacy import** — if you played *Tavern & Tyrants* on the same site, your old Renown carries over automatically.
- **Runs save between floors** — quit mid-delve, resume at the start of your current floor (companions included).

## The D&D soul

d20 attack rolls, crits and fumbles, ability scores (STR/DEX/CON/CHA), combo windows, element-flavored boons, a Cleric with a resurrection oath, Renown prestige, a tavern that never closes — the DNA of *Critical Elements*, rebuilt as a roguelite.

## Tech

- **One self-contained HTML file** (~5.0 MB): game code + all pixel art and audio embedded as base64. No build, no dependencies, works from `file://` or any static host.
- **Installable** (PWA): Chrome/Edge *Install app*, iOS *Add to Home Screen*.
- UI styled after *Tavern & Tyrants*: antique-gold trim on warm bronze panels, Cinzel display type, JetBrains Mono numbers.
- All UI icons are embedded **game-icons.net** SVGs (CC BY 3.0).
- **Save format `critical_elements_rogue_v1`** (localStorage) — fully independent from the original game's save.
- Mobile & desktop friendly (16:9 responsive canvas + UI, drag-and-drop party works on touch).
- **Code map**: `index.html` opens with a fixed-width **TABLE OF CONTENTS** right under the DOCTYPE — every section carries a `[SEC-XX]` banner comment with exact, verified line ranges; the CSS, markup and JS parts of one feature share decimal sub-tags (e.g. `[SEC-09.x]` Monsters & Combat: data, run engine, spawning, combat core, run-end modal).
- **Zone-measured layout** (per the update plan): the raid info frame (party HP, boons pill, floor/zone plaques) rides **above the roof line** — both cards dock to the top edge inside the black roof band of the level art, clear of the cornice and wall; boss banners ride the wall over the Raid Arena, which spans ceiling→floor line (y≈192 on the 640×360 stage); the party formation tray and the combat log fill the Raid HUD band under the floor line; the menu bar lives in the left background screen — verified against Android landscape viewports, where the mobile view mirrors the desktop zones (one row of seven cards).

## Versioning

- Calendar versioning with a patch counter: **`vYY.MM.DD-PTn`** — the date the patch ships plus the patch number that day (PT1, PT2, …). Current version: **`v26.12.24-PT3.3`**.
- The current version lives in three places that always match: [`version.txt`](version.txt) (repo root), the game itself (town screen footer, Records snapshot, version badge), and the [releases page](https://github.com/Kn-weather/Rogue-Tyrants/releases).
- Every release is documented in [`CHANGELOG.md`](CHANGELOG.md).

## Credits

- **Pixel art, audio and upgrade-curve DNA**: [*Idle Clicker Template*](https://vegetato.itch.io/) by **Vegetato** (purchased license — assets embedded with credit, not for re-use outside this game).
- **UI icons**: [game-icons.net](https://game-icons.net/) — Lorc, Delapouite & friends, CC BY 3.0.
- Original game design, systems, code and balance: [Kn-weather](https://github.com/Kn-weather).
- A sibling project of [Critical Elements: Tavern & Tyrants](https://github.com/Kn-weather/Tavern-Tyrants).

---

*Roll well, hero. The Tyrants are waiting below.*
