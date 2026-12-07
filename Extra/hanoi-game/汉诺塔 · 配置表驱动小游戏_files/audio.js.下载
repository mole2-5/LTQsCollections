/* 音频管理：WebAudio 合成音效，无外部音频资源；首次用户手势解锁。
   频率、时长、音量、波形全部来自 theme.audio 配置表。 */
(function (H) {
  'use strict';
  class Audio {
    constructor(theme) {
      this.theme = theme;
      this.ctx = null;
      this.enabled = true;
      this.unlocked = false;
    }
    unlock() {
      if (!this.ctx) {
        try { this.ctx = new (window.AudioContext || window.webkitAudioContext)(); }
        catch (e) { return false; }
      }
      if (this.ctx.state === 'suspended') this.ctx.resume();
      this.unlocked = true;
      return true;
    }
    setEnabled(on) { this.enabled = !!on; }
    play(name) {
      if (!this.enabled || !this.ctx || !this.unlocked) return;
      var a = this.theme.audio, sfx = (a.sfx || {})[name];
      if (!sfx) return;
      var t0 = this.ctx.currentTime;
      sfx.notes.forEach(function (n, i) {
        var osc = this.ctx.createOscillator(), gain = this.ctx.createGain();
        osc.type = a.waveform || 'sine';
        osc.frequency.setValueAtTime(n.freq, t0 + i * sfx.gap);
        gain.gain.setValueAtTime(0.0001, t0 + i * sfx.gap);
        gain.gain.exponentialRampToValueAtTime(a.volume * (n.vol || 1), t0 + i * sfx.gap + sfx.attack);
        gain.gain.exponentialRampToValueAtTime(0.0001, t0 + i * sfx.gap + sfx.duration);
        osc.connect(gain); gain.connect(this.ctx.destination);
        osc.start(t0 + i * sfx.gap); osc.stop(t0 + i * sfx.gap + sfx.duration + 0.02);
      }, this);
    }
  }
  H.Audio = Audio;
})(window.Hanoi = window.Hanoi || {});
