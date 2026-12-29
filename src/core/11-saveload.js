// [SEC-11] SAVE / LOAD · JS · saves, snapshots, export/import
/* ═══════════ SAVE SYSTEM ═══════════ */
function defaultMeta() {
  return {
    renown: 0, wallet: 0,
    perks: {}, ventures: {}, market: null,
    /* PT1.6: the persistent D&D build — scores, points granted, the
       milestone high-water ladder, and whether character creation has
       happened yet. clampAttrs() (in [SEC-14]) guards every load path. */
    attrs: attrDefaults(),
    /* PT1.9: the boss trophies — persistent collectibles, one per Major/Zone
       Boss victory (twelve total), keyed {major|zone}_{biome}. clampTrophies()
       ([SEC-14]) guards every load path; the shelf lives in Records. */
    trophies: {},
    /* PT1.10: the achievements — persistent milestones, keyed by the eight
       permanent ids in ACHIEVEMENTS ([SEC-15]), value = unlock timestamp.
       clampAchievements() ([SEC-15]) guards every load path; the shelf lives
       in Records beside the trophies. */
    achievements: {},
    /* RPT0.2: the Dungeon Master's story counter — how many tales the
       saga has told (the sequential selection mode resumes from it across
       delves). A plain count; tampered values clamp inside pickEncounter
       ([SEC-06.3]); pre-RPT0.2 saves adopt 0. */
    dmProgress: 0,
    tavernStats: { wagered:0, won:0, biggest:0, spins:0, duels:0, duelWins:0 },
    nextRunBuffs: [],
    history: [],
    stats: { totalRuns:0, totalKills:0, totalCrits:0, totalFumbles:0, bestFloor:0, totalGold:0, totalRenown:0 },
    legacy: { imported:false, renown:0 },
    settings: { master:1, music:0.5, sfx:0.8, tutorial:true, tutorialStep:0 },
    lastSeen: now(),
  };
}
let Meta = defaultMeta();
let Run = null;               // active run (null when in town)

let _lastRunSnap = null;   // last floor-boundary snapshot — kept across mid-combat autosaves

function saveGame(withSnapshot) {
  if (_saveLocked) return;   /* PT1 Phase 2: never overwrite a failed load —
                                hardReset()/importSave/restoreBackup unlock it */
  // meta always; the run is snapshotted only at calm floor boundaries (Run.snapshotOk).
  // Mid-combat autosaves PRESERVE the last floor-boundary snapshot, so quitting mid-floor
  // still resumes at the start of that floor; a run's end (or abandon) clears it.
  let runSnap = null;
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
  }
  const payload = { v: 1, savedAt: now(), meta: Meta, run: runSnap };
  try { localStorage.setItem(GAME.saveKey, JSON.stringify(payload)); } catch (e) { console.warn('save fail', e); }
}
let _saveLocked = false;   /* PT1 Phase 2: a failed load must not be overwritten */
function loadGame() {
  try {
    const raw = localStorage.getItem(GAME.saveKey);
    if (raw) {
      const p = JSON.parse(raw);
      Meta = Object.assign(defaultMeta(), p.meta || {});
      Meta.settings = Object.assign(defaultMeta().settings, (p.meta && p.meta.settings) || {});
      Meta.stats = Object.assign(defaultMeta().stats, (p.meta && p.meta.stats) || {});
      Meta.attrs = clampAttrs(Object.assign(attrDefaults(), (p.meta && p.meta.attrs) || {}));   /* PT1.6: old saves adopt the default 10s; edited scores are clamped */
      Meta.trophies = clampTrophies((p.meta && p.meta.trophies) || {});   /* PT1.9: foreign/edited keys never reach the shelf */
      Meta.achievements = clampAchievements((p.meta && p.meta.achievements) || {});   /* PT1.10: only the eight real ids survive */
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
}
function exportSave() {
  saveGame(true);
  return btoa(unescape(encodeURIComponent(JSON.stringify({ v:1, savedAt:now(), meta:Meta }))));
}
function downloadSave() {   /* PT3: export the save as a real file */
  const str = exportSave();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([str], { type: 'text/plain' }));
  a.download = `rogue-tyrants-save-${new Date().toISOString().slice(0, 10)}.txt`;
  a.click(); URL.revokeObjectURL(a.href);
}
function importSave(str, opts) {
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
  Meta.attrs = clampAttrs(Object.assign(attrDefaults(), p.meta.attrs || {}));   /* PT1.6: the imported build rides along, clamped */
  Meta.trophies = clampTrophies(p.meta.trophies || {});   /* PT1.9: the imported shelf rides along, clamped to the twelve real keys */
  Meta.achievements = clampAchievements(p.meta.achievements || {});   /* PT1.10: the imported unlocks ride along, clamped to the eight real ids */
  Run = null;
  _lastRunSnap = null;
  _saveLocked = false;   /* PT1: a confirmed import re-enables saving */
  UI._snapshot = null;   /* PT1 fix: the old run's resume card must die with it —
                            a stale UI._snapshot would re-persist the replaced
                            run over the imported save via the town resume path */
  retroAchvScan();   /* PT1.10: an imported pre-PT1.10 save pays its banked deeds
                        (trophies / best floor / delve history) exactly once */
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
    _saveLocked = false;
    Meta = defaultMeta(); Run = null; _lastRunSnap = null;
    UI._snapshot = loadGame();      /* mirrors boot(): resume card from the restored save */
    retroAchvScan();                /* PT1.10: the restored profile pays its banked deeds */
    UI.town(); UI.hud();
    UI.toast('Backup restored. The imported save is gone.', 'success');
    return true;
  } catch (e) { UI.toast('The backup copy could not be restored.', 'danger'); return false; }
}
function legacyImport() {
  if (Meta.legacy.imported) return null;
  try {
    const raw = localStorage.getItem(GAME.legacyKey);
    if (!raw) return null;
    const p = JSON.parse(raw);
    const state = p && p.state;
    if (!state) return null;
    let ren = 0, tav = 0;
    if (state.prestige && typeof state.prestige.renown === 'number') ren = Math.floor(state.prestige.renown);
    if (state.stats && typeof state.stats === 'object') {
      // bestWave proxy for a starting purse
      tav = 300;
    }
    Meta.legacy = { imported:true, renown:ren };
    Meta.renown += ren;
    Meta.wallet += 300 + Math.min(700, ren * 20);
    saveGame(true);
    return { renown: ren, gold: 300 + Math.min(700, ren * 20) };
  } catch (e) { return null; }
}
function hardReset() {
  localStorage.removeItem(GAME.saveKey);
  _saveLocked = false;      /* PT1 Phase 2: a confirmed wipe re-enables saving */
  Meta = defaultMeta(); Run = null; _lastRunSnap = null; UI._snapshot = null;
  UI.town();
}


