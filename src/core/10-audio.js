// [SEC-10] AUDIO ENGINE · JS · WebAudio SFX + music
/* ═══════════ AUDIO ENGINE ═══════════ */
const AudioSys = {
  ctx:null, master:null, musicBus:null, sfxBus:null, musicSrc:null, current:null,
  buffers:{}, ready:false,
  init() {
    if (this.ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.connect(this.ctx.destination);
    this.musicBus = this.ctx.createGain();
    this.musicBus.connect(this.master);
    this.sfxBus = this.ctx.createGain();
    this.sfxBus.connect(this.master);
    this.applyVolumes();
    // decode everything once
    const jobs = Object.entries(ASSETS.audio || {}).map(([k, uri]) =>
      fetch(uri).then(r => r.arrayBuffer()).then(b => this.ctx.decodeAudioData(b)).then(buf => { this.buffers[k] = buf; }));
    Promise.all(jobs).then(() => { this.ready = true; }).catch(e => console.warn('audio decode fail', e));
  },
  applyVolumes() {
    if (!this.ctx) return;
    const s = Meta.settings;
    this.master.gain.value = s.master ?? 1;
    this.musicBus.gain.value = s.music ?? 0.5;
    this.sfxBus.gain.value = s.sfx ?? 0.8;
  },
  play(name, rate) {
    if (!this.ctx || !this.buffers[name]) return;
    const src = this.ctx.createBufferSource();
    src.buffer = this.buffers[name];
    if (rate) src.playbackRate.value = rate;
    src.connect(this.sfxBus);
    src.start();
  },
  music(name) {
    if (!this.ctx || this.current === name) return;
    if (this.musicSrc) { try { this.musicSrc.stop(); } catch (e) {} this.musicSrc = null; }
    if (!name || !this.buffers[name]) { this.current = null; return; }
    const src = this.ctx.createBufferSource();
    src.buffer = this.buffers[name];
    src.loop = true;
    src.connect(this.musicBus);
    src.start();
    this.musicSrc = src; this.current = name;
  },
};

