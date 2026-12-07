/* 调试面板：收集运行时错误、FPS、当前场景、配置校验结果。
   默认关闭，可通过 URL ?debug=1 或设置弹窗开启；属于框架能力，不参与业务逻辑。 */
(function (H) {
  'use strict';
  class Debug {
    constructor(bus) {
      this.bus = bus; this.enabled = false; this.errors = []; this.info = {};
      var self = this;
      window.addEventListener('error', function (e) { self.push('error', e.message); });
      window.addEventListener('unhandledrejection', function (e) { self.push('rejection', String(e.reason)); });
      var orig = console.error;
      console.error = function () {
        self.push('console', Array.prototype.map.call(arguments, String).join(' '));
        orig.apply(console, arguments);
      };
      this.el = document.createElement('div');
      this.el.id = 'debug-panel';
      this.el.style.display = 'none';
      document.body.appendChild(this.el);
      bus.on('loop:update', function (p) { self.info.fps = p.fps; });
      bus.on('scene:change', function (p) { self.info.scene = p.name; });
    }
    push(type, msg) {
      this.errors.push({ type: type, msg: msg, t: new Date().toLocaleTimeString() });
      if (this.errors.length > 30) this.errors.shift();
      this.paint();
    }
    setEnabled(on) {
      this.enabled = !!on;
      this.el.style.display = this.enabled ? 'block' : 'none';
      this.paint();
    }
    setInfo(k, v) { this.info[k] = v; this.paint(); }
    paint() {
      if (!this.enabled) return;
      var self = this;
      var rows = Object.keys(this.info).map(function (k) {
        return '<div>' + H.utils.esc(k) + ': ' + H.utils.esc(String(self.info[k])) + '</div>';
      }).join('');
      var errs = this.errors.slice(-6).reverse().map(function (e) {
        return '<div class="dbg-err">[' + e.t + '] ' + H.utils.esc(e.type) + ' ' + H.utils.esc(e.msg) + '</div>';
      }).join('');
      this.el.innerHTML = '<div class="dbg-title">调试面板</div>' + rows +
        '<div class="dbg-title">最近错误 ' + this.errors.length + '</div>' + (errs || '<div>无</div>');
    }
  }
  H.Debug = Debug;
})(window.Hanoi = window.Hanoi || {});
