/* 通用工具：DOM 查询、转义、数值与时间格式化。不含任何游戏数值。 */
(function (H) {
  'use strict';
  var U = {};
  U.q = function (sel, root) { return (root || document).querySelector(sel); };
  U.qa = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  U.esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ESC[c]; }); };
  U.clamp = function (v, lo, hi) { return Math.min(hi, Math.max(lo, v)); };
  U.fmtTime = function (sec) {
    var s = Math.max(0, Math.floor(sec));
    return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  };
  U.mix = function (a, b, t) { return a + (b - a) * t; };
  H.utils = U;
})(window.Hanoi = window.Hanoi || {});
