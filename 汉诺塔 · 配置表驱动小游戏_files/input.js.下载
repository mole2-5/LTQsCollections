/* 输入抽象：pointer 事件统一鼠标 / 触摸 / 笔，输出唯一的 input:tap 事件。
   过滤滑动误触，业务层只认 data-tap 标识，不接触任何平台输入 API。 */
(function (H) {
  'use strict';
  class Input {
    constructor(root, bus) {
      this.root = root; this.bus = bus; this.down = null; this.threshold = 18;
      var self = this;
      root.addEventListener('pointerdown', function (e) {
        var node = e.target.closest ? e.target.closest('[data-tap]') : null;
        self.down = node ? { x: e.clientX, y: e.clientY, node: node } : null;
      });
      root.addEventListener('pointerup', function (e) {
        var d = self.down; self.down = null;
        if (!d) return;
        if (Math.abs(e.clientX - d.x) > self.threshold || Math.abs(e.clientY - d.y) > self.threshold) return;
        var node = e.target.closest ? e.target.closest('[data-tap]') : null;
        if (!node || node !== d.node) return;
        var ds = {};
        Object.keys(node.dataset).forEach(function (k) { ds[k] = node.dataset[k]; });
        self.bus.emit('input:tap', { id: ds.tap, dataset: ds, node: node });
      });
      root.addEventListener('pointercancel', function () { self.down = null; });
    }
    // 供框架自检与自动演示复用同一条输入路径
    simulate(id, dataset) { this.bus.emit('input:tap', { id: id, dataset: dataset || {}, node: null }); }
  }
  H.Input = Input;
})(window.Hanoi = window.Hanoi || {});
