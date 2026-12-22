# Critical Elements: Rogue Tyrants

[Critical Elements: Rogue Tyrants](https://kn-weather.github.io/Rogue-Tyrants).

A **D&D roguelite clicker** — roll the d20, delve the Tyrants' depths, draft eldritch boons, and grow your Guild Tavern between runs.

Standalone sibling of *Critical Elements: Tavern & Tyrants*. Where the first game was an endless idle climb, this one is **run-based**: every delve can be your last, and everything you bank at the tavern makes the next hero stronger.

> 🎮 **Play**: open `index.html` — one file, zero dependencies, works offline. (Or host it anywhere static, e.g. GitHub Pages.)

---

## ⚔️ The Delve (a run)

- **Click monsters** to attack. Every click rolls a **d20** that flavors your damage.
  - **Natural 20** → critical hit (×5 damage)
  - **Natural 1** → fumble: brief stun, combo lost
- **10 phases per floor.** Phase 10 is the floor's **Tyrant** — kill it to clear the floor.
- **The depths change face every 20 floors** — six biomes, **each with its own hand-built level art** drawn in the template's `Level.png` style: *The Sunless Gate* (original torchlit stone, 1–20), *The Fungal Hollows* (mushroom pillars and big glowing fungi, 21–40), *The Frozen Hollows* (ice columns and icicles, 41–60), *The Ember Halls* (forge kilns and lava cracks, 61–80), *The Void Sanctum* (obsidian pillars and floating runes, 81–100) and *The Abyssal Court* (a bone-pillared throne room with crimson carpet, 101+). Each band keeps its own torchlight color, weather particles and vignette; a gold banner heralds each new depth. The five new backgrounds also ship as standalone PNGs in `levels/`.
- After each Tyrant: take an **Eldritch Boon** (1 of 3), then shop the **Dungeon Merchant**.
- Allies fight beside you: the **Archer** shoots, the **Cleric** heals, the **First Tyrant** slams everything near him.
- The **Dungeon Master** intervenes now and then — pass his checks for loot, buffs and heals.
- A **golden d20** sometimes drifts by. Click it. Trust me.
- **Death ends the run** — but Renown and part of your gold persist in the Guild Tavern forever.

## 🏰 The Guild Tavern (the meta)

Between runs, the town at the mouth of the depths:

| Place | What it does |
| --- | --- |
| 🔥 **Forge of Renown** | Spend Renown on permanent perks (crit range, HP, gold vault, ally command…) |
| 🎲 **The Lucky d20 Tavern** | Slots & d20 duels — gamble gold, win run buffs |
| 📈 **Fighter Market** | Live fighter prices that drift and brawl; own fighters, collect purses |
| 🏰 **Guild Ventures** | Taproom, rigged slots, loaded dice… idle gold per second, even offline |
| 📜 **Records** | Run history and lifetime stats |

- **Offline earnings** — up to 8h (grows with tavern levels), with a "Welcome back" collection banner.
- **Legacy import** — if you played *Tavern & Tyrants* on the same site, your old Renown carries over automatically.
- **Runs save between floors** — quit mid-delve, resume at the start of your current floor.

## 🎲 The D&D soul

d20 attack rolls, crits and fumbles, ability scores (STR/DEX/CON/CHA), combo windows, element-flavored boons, Renown prestige, a tavern that never closes — the DNA of *Critical Elements*, rebuilt as a roguelite.

## 🧙 Heroes, monsters & allies

Pixel-art knight vs skeletons, bats, mushrooms, orcs and floor Tyrants — with the Archer, the Cleric and a reformed Tyrant at your side. Bosses enrage. Chests burst with gold. Coins bounce and fly to you.

## 📦 Tech

- **One self-contained HTML file** (~3.5 MB): game code + all pixel art and audio embedded as base64. No build, no dependencies, works from `file://` or any static host.
- UI styled after *Tavern & Tyrants*: antique-gold trim on warm bronze panels, engraved floor plaques, gold corner rivets, Cinzel display type, JetBrains Mono numbers.
- **Save format `critical_elements_rogue_v1`** (localStorage) — fully independent from the original game's save.
- Mobile & desktop friendly (16:9 responsive canvas + UI).

## 🧾 Versioning

- Calendar versioning with a patch counter: **`vYY.MM.DD-PTn`** — the date the patch ships plus the patch number that day (PT1, PT2, …). Current version: **`v26.12.23-PT1`**.
- The current version lives in three places that always match: [`version.txt`](version.txt) (repo root), the game itself (town screen footer, Records snapshot, version badge), and the [releases page](https://github.com/Kn-weather/Rogue-Tyrants/releases).
- Every release is documented in [`CHANGELOG.md`](CHANGELOG.md).

## 🙏 Credits

- **Pixel art, audio and upgrade-curve DNA**: [*Idle Clicker Template*](https://vegetato.itch.io/) by **Vegetato** (purchased license — assets embedded with credit, not for re-use outside this game).
- Original game design, systems, code and balance: [Kn-weather](https://github.com/Kn-weather).
- A sibling project of [Critical Elements: Tavern & Tyrants](https://github.com/Kn-weather/Tavern-Tyrants).

---

*Roll well, hero. The Tyrants are waiting below.*
