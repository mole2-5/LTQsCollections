/* 汉诺塔规则：纯函数，零 DOM 依赖，可在 Node 中直接单测。
   towers[c] 为柱 c 的圆盘数组，索引 0 是底部，末尾是顶部；圆盘编号越大体积越大。 */
(function (root) {
  'use strict';
  var H = root.Hanoi = root.Hanoi || {};

  var Rules = {
    minSteps: function (disks) { return Math.pow(2, disks) - 1; },

    createTowers: function (disks, startPole, poleCount) {
      var towers = [];
      for (var c = 0; c < poleCount; c++) towers.push([]);
      for (var d = disks; d >= 1; d--) towers[startPole].push(d);
      return towers;
    },

    top: function (towers, col) {
      var t = towers[col];
      return t.length ? t[t.length - 1] : null;
    },

    canMove: function (towers, from, to, poleCount) {
      if (from === to) return { ok: false, reason: 'same' };
      if (from < 0 || from >= poleCount || to < 0 || to >= poleCount) return { ok: false, reason: 'range' };
      if (!towers[from].length) return { ok: false, reason: 'empty' };
      var disk = towers[from][towers[from].length - 1];
      var topTarget = Rules.top(towers, to);
      if (topTarget !== null && topTarget < disk) return { ok: false, reason: 'bigOnSmall' };
      return { ok: true, disk: disk };
    },

    applyMove: function (towers, from, to) {
      var disk = towers[from].pop();
      towers[to].push(disk);
      return disk;
    },

    undoMove: function (towers, from, to) {
      var disk = towers[to].pop();
      towers[from].push(disk);
      return disk;
    },

    isWin: function (towers, disks, goalPole) {
      return towers[goalPole].length === disks;
    },

    // 局面编码：按圆盘编号 1..n 记录所在柱，供求解器做状态去重
    encode: function (towers, disks, poleCount) {
      var pos = [];
      for (var d = 1; d <= disks; d++) {
        var col = 0;
        for (var c = 0; c < poleCount; c++) {
          if (towers[c].indexOf(d) !== -1) { col = c; break; }
        }
        pos.push(col);
      }
      return pos.join('');
    },

    cloneTowers: function (towers) {
      return towers.map(function (t) { return t.slice(); });
    }
  };

  H.Rules = Rules;
})(typeof window !== 'undefined' ? window : globalThis);
