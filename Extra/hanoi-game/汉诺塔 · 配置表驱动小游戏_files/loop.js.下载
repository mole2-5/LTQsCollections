/* 主循环：单一 rAF 驱动，输出 loop:update(dt, fps)，计时与动画统一走这里。 */
(function (H) {
  'use strict';
  class Loop {
    constructor(bus) {
      this.bus = bus; this.last = 0; this.acc = 0; this.frames = 0;
      this.fps = 0; this.running = false; this.raf = null;
      this.tick = this.tick.bind(this);
    }
    start() {
      if (this.running) return;
      this.running = true; this.last = 0; this.acc = 0; this.frames = 0;
      this.raf = requestAnimationFrame(this.tick);
    }
    tick(t) {
      if (!this.running) return;
      var dt = this.last ? Math.min(100, t - this.last) : 0;
      this.last = t; this.acc += dt; this.frames++;
      if (this.acc >= 1000) {
        this.fps = Math.round(this.frames * 1000 / this.acc);
        this.frames = 0; this.acc = 0;
      }
      this.bus.emit('loop:update', { dt: dt, fps: this.fps });
      this.raf = requestAnimationFrame(this.tick);
    }
    stop() { this.running = false; if (this.raf) cancelAnimationFrame(this.raf); }
  }
  H.Loop = Loop;
})(window.Hanoi = window.Hanoi || {});
