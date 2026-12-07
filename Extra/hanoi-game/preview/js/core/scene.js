/* 场景管理 + 弹窗栈：页面路由与层级状态，转场由 CSS 的 transform/opacity 负责。 */
(function (H) {
  'use strict';
  class Scenes {
    constructor(host, bus) {
      this.host = host; this.bus = bus; this.defs = {}; this.cur = null; this.params = {};
    }
    register(name, def) { this.defs[name] = def; }
    go(name, params) {
      var def = this.defs[name];
      if (!def) throw new Error('未知场景: ' + name);
      if (this.cur && this.defs[this.cur] && this.defs[this.cur].exit) this.defs[this.cur].exit();
      this.cur = name; this.params = params || {};
      this.host.innerHTML = '';
      var wrap = document.createElement('div');
      wrap.className = 'scene scene-enter';
      wrap.dataset.scene = name;
      this.host.appendChild(wrap);
      if (def.render) def.render(wrap, this.params);
      requestAnimationFrame(function () { wrap.classList.remove('scene-enter'); });
      if (def.enter) def.enter(wrap, this.params);
      this.bus.emit('scene:change', { name: name, params: this.params });
    }
    update(dt) { var d = this.defs[this.cur]; if (d && d.update) d.update(dt, this.params); }
    refresh() { if (this.cur) this.go(this.cur, this.params); }
  }
  class Modals {
    constructor(host, bus) { this.host = host; this.bus = bus; this.stack = []; }
    open(opts) {
      var layer = document.createElement('div');
      layer.className = 'modal-layer modal-enter';
      layer.innerHTML = opts.html;
      this.host.appendChild(layer);
      this.stack.push(layer);
      requestAnimationFrame(function () { layer.classList.remove('modal-enter'); });
      this.bus.emit('modal:open', { count: this.stack.length });
      return layer;
    }
    close() {
      var layer = this.stack.pop();
      if (layer) layer.parentNode.removeChild(layer);
      this.bus.emit('modal:close', { count: this.stack.length });
    }
    closeAll() { while (this.stack.length) this.close(); }
    count() { return this.stack.length; }
  }
  H.Scenes = Scenes;
  H.Modals = Modals;
})(window.Hanoi = window.Hanoi || {});
