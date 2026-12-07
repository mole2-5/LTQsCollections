/* 事件总线：所有跨模块通信只走这里，业务层不互相直接调用。 */
(function (H) {
  'use strict';
  class EventBus {
    constructor() { this.handlers = new Map(); }
    on(key, fn) {
      if (!this.handlers.has(key)) this.handlers.set(key, new Set());
      this.handlers.get(key).add(fn);
      return () => this.off(key, fn);
    }
    off(key, fn) { var s = this.handlers.get(key); if (s) s.delete(fn); }
    once(key, fn) { var off = this.on(key, function (p) { off(); fn(p); }); return off; }
    emit(key, payload) {
      var s = this.handlers.get(key);
      if (s) Array.from(s).forEach(function (fn) {
        try { fn(payload); } catch (e) { console.error('[bus] ' + key, e); }
      });
    }
    clear(key) { if (key) this.handlers.delete(key); else this.handlers.clear(); }
  }
  H.EventBus = EventBus;
  H.bus = new EventBus();
})(window.Hanoi = window.Hanoi || {});
