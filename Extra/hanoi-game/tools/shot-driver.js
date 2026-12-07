/* 视觉截图驱动：?scene=menu|game，用于人工核对界面与选中态表现。 */
(function () {
  'use strict';
  var scene = new URLSearchParams(location.search).get('scene') || 'menu';
  setTimeout(function () {
    var H = window.Hanoi, app = H.app;
    if (!app || scene === 'menu') return;
    app.start('classic');
    setTimeout(function () {
      var s = app.session;
      var path = H.Solver.solve(s.towers, s.params.disks, s.params.goalPole, s.params.poleCount);
      path.slice(0, 4).forEach(function (mv) { s.tap(mv[0]); s.tap(mv[1]); });
      if (path[4]) s.tap(path[4][0]);   // 停在「已拿起」状态，便于核验选中高亮
    }, 120);
  }, 120);
})();
