/* 最短路径求解器：BFS 遍历 3^n 个局面（n<=8 时最多 6561 个状态）。
   用于「提示」（下一步）与「自动演示」（完整最优路径）；不修改任何局面。 */
(function (root) {
  'use strict';
  var H = root.Hanoi = root.Hanoi || {};
  var Rules = H.Rules;

  var Solver = {
    // 返回从当前局面到目标柱的最短移动序列 [[from,to], ...]；已达成或无解返回 [] / null
    solve: function (towers, disks, goalPole, poleCount) {
      var start = Rules.encode(towers, disks, poleCount);
      var goal = new Array(disks).fill(goalPole).join('');
      if (start === goal) return [];

      var queue = [start], head = 0;
      var prev = new Map();
      prev.set(start, null);

      while (head < queue.length) {
        var cur = queue[head++];
        if (cur === goal) break;
        var pos = cur.split('').map(Number);           // pos[d-1] = 圆盘 d 所在柱
        var tops = [];
        for (var c = 0; c < poleCount; c++) {
          var smallest = 0;
          for (var d = 1; d <= disks; d++) {
            if (pos[d - 1] === c && (smallest === 0 || d < smallest)) smallest = d;
          }
          tops[c] = smallest;                           // 0 表示该柱为空
        }
        for (var a = 0; a < poleCount; a++) {
          if (tops[a] === 0) continue;
          for (var b = 0; b < poleCount; b++) {
            if (a === b) continue;
            if (tops[b] !== 0 && tops[b] < tops[a]) continue;  // 大盘不可压小盘
            var next = pos.slice();
            next[tops[a] - 1] = b;
            var key = next.join('');
            if (!prev.has(key)) { prev.set(key, [cur, a, b]); queue.push(key); }
          }
        }
      }

      if (!prev.has(goal)) return null;
      var path = [], node = goal;
      while (prev.get(node)) {
        var p = prev.get(node);
        path.push([p[1], p[2]]);
        node = p[0];
      }
      return path.reverse();
    },

    nextMove: function (towers, disks, goalPole, poleCount) {
      var path = Solver.solve(towers, disks, goalPole, poleCount);
      return path && path.length ? path[0] : null;
    }
  };

  H.Solver = Solver;
})(typeof window !== 'undefined' ? window : globalThis);
