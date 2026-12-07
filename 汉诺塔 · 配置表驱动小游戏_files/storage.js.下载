/* 存档管理：localStorage 持久化，不可用时自动降级为内存存档。 */
(function (H) {
  'use strict';
  var KEY = 'hanoi.save.v1';
  var DEFAULT = { unlockedLevel: 1, best: {}, settings: { sound: true, debug: false }, custom: {} };

  class Save {
    constructor(cfg) {
      this.cfg = cfg;
      this.maxLevel = cfg.all('levels').length || 1;
      this.inMemory = false;
      this.data = this.load();
    }
    load() {
      try {
        var raw = localStorage.getItem(KEY);
        if (raw) {
          var o = JSON.parse(raw);
          return {
            unlockedLevel: o.unlockedLevel || DEFAULT.unlockedLevel,
            best: o.best || {},
            settings: Object.assign({}, DEFAULT.settings, o.settings || {}),
            custom: o.custom || {}
          };
        }
      } catch (e) { this.inMemory = true; }
      return JSON.parse(JSON.stringify(DEFAULT));
    }
    flush() {
      try { localStorage.setItem(KEY, JSON.stringify(this.data)); }
      catch (e) { this.inMemory = true; }
    }
    get(path, def) {
      var cur = this.data, parts = path.split('.');
      for (var i = 0; i < parts.length; i++) {
        if (cur == null || !(parts[i] in cur)) return def;
        cur = cur[parts[i]];
      }
      return cur;
    }
    set(path, val) {
      var parts = path.split('.'), cur = this.data;
      for (var i = 0; i < parts.length - 1; i++) {
        if (!cur[parts[i]]) cur[parts[i]] = {};
        cur = cur[parts[i]];
      }
      cur[parts[parts.length - 1]] = val;
      this.flush();
    }
    best(levelId) { return this.data.best[String(levelId)] || null; }
    recordWin(levelId, moves, seconds, stars) {
      var k = String(levelId), b = this.data.best[k] || {};
      if (!b.moves || moves < b.moves) b.moves = moves;
      if (!b.seconds || seconds < b.seconds) b.seconds = seconds;
      if (!b.stars || stars > b.stars) b.stars = stars;
      this.data.best[k] = b;
      this.data.unlockedLevel = Math.min(this.maxLevel, Math.max(this.data.unlockedLevel, levelId + 1));
      this.flush();
      return b;
    }
    reset() { this.data = JSON.parse(JSON.stringify(DEFAULT)); this.flush(); }
  }
  H.Save = Save;
})(window.Hanoi = window.Hanoi || {});
