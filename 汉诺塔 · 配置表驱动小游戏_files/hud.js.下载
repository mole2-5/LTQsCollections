/* HUD：数值与文案全部走 text 表；限时模式显示剩余时间，其余显示已用时间。
   每帧只更新 #hud 的 innerHTML，不触碰盘面 DOM，避免打断动画。 */
(function (H) {
  'use strict';
  var U = H.utils;

  function chip(cfg, key, vars, warn) {
    return '<span class="chip' + (warn ? ' warn' : '') + '">' + U.esc(cfg.text(key, vars)) + '</span>';
  }

  H.Hud = {
    html: function (cfg, session, save) {
      var p = session.params, labels = cfg.table('theme').board.poleLabels;
      var out = [];
      out.push(chip(cfg, p.modeId === 'custom' ? 'hud.custom' : 'hud.level',
        { level: p.levelId, title: p.levelTitle, disks: p.disks }));
      out.push(chip(cfg, 'hud.moves', { moves: session.moves },
        p.stepLimited && session.moves >= p.stepLimit - 2));
      out.push(chip(cfg, 'hud.min', { min: p.minSteps }));
      out.push(chip(cfg, 'hud.target', { pole: labels[p.goalPole] }));
      if (p.timed) {
        var left = Math.max(0, p.timeLimit - session.elapsed);
        out.push('<span class="chip' + (left <= 10 ? ' warn' : '') + '">' +
          U.esc(cfg.text('hud.time', { time: U.fmtTime(left) })) + '</span>');
      } else {
        out.push(chip(cfg, 'hud.time', { time: U.fmtTime(session.elapsed) }));
      }
      if (p.stepLimited) out.push(chip(cfg, 'hud.limit', { limit: p.stepLimit }));
      var best = (save && p.levelId > 0) ? save.best(p.levelId) : null;
      if (best) out.push('<span class="chip">' +
        U.esc(cfg.text('result.best', { moves: best.moves, time: U.fmtTime(best.seconds) })) + '</span>');
      return out.join('');
    },
    sync: function (host, cfg, session, save) {
      var el = U.q('#hud', host);
      if (el) el.innerHTML = H.Hud.html(cfg, session, save);
    }
  };
})(window.Hanoi = window.Hanoi || {});
