/* 盘面渲染：尺寸、颜色、柱数、圆盘宽度区间全部来自 theme.board / theme.palette。
   sync 只替换各柱的圆盘容器，避免整页重绘打断动画；仅新落下的圆盘播放入场关键帧。 */
(function (H) {
  'use strict';
  var U = H.utils;

  class Board {
    constructor(cfg) { this.cfg = cfg; this.theme = cfg.table('theme'); }
    disksHtml(session, col) {
      var b = this.theme.board, colors = this.theme.palette.diskColors;
      var disks = session.params.disks, arr = session.towers[col];
      var isDropTarget = session.lastMove && session.lastMove[1] === col && session.selected === null;
      var h = '';
      for (var i = 0; i < arr.length; i++) {
        var d = arr[i];
        var ratio = disks > 1
          ? b.diskMinWidthRatio + (b.diskMaxWidthRatio - b.diskMinWidthRatio) * (d - 1) / (disks - 1)
          : b.diskMaxWidthRatio;
        var cls = 'disk';
        if (session.selected === col && i === arr.length - 1) cls += ' lifted';
        else if (isDropTarget && i === arr.length - 1) cls += ' drop';
        h += '<div class="' + cls + '" style="width:' + (ratio * 100).toFixed(1) +
          '%;background:' + colors[(d - 1) % colors.length] + ';color:' + this.theme.palette.diskText + ';">' + d + '</div>';
      }
      return h;
    }
    html(session) {
      var b = this.theme.board, poles = session.params.poleCount, h = '<div class="board" id="board">';
      for (var c = 0; c < poles; c++) {
        var sel = session.selected === c, goal = c === session.params.goalPole;
        h += '<div class="pole' + (sel ? ' selected' : '') + (goal ? ' goal' : '') +
          '" data-tap="pole" data-pole="' + c + '" role="button" aria-label="' +
          U.esc(this.cfg.text('board.pole', { label: b.poleLabels[c] })) + '">';
        h += '<div class="pole-stick"></div><div class="pole-base"></div>';
        h += '<div class="pole-disks">' + this.disksHtml(session, c) + '</div>';
        h += '<div class="pole-label">' + U.esc(b.poleLabels[c]) +
          (goal ? U.esc(this.cfg.text('board.goal')) : '') + '</div></div>';
      }
      return h + '</div>';
    }
    sync(host, session) {
      var board = U.q('#board', host);
      if (!board) return;
      var poles = U.qa('.pole', board);
      for (var c = 0; c < poles.length; c++) {
        U.q('.pole-disks', poles[c]).innerHTML = this.disksHtml(session, c);
        poles[c].classList.toggle('selected', session.selected === c);
        poles[c].classList.toggle('goal', c === session.params.goalPole);
      }
      H.Anim.fitBoard(board, this.theme);
    }
  }
  H.Board = Board;
})(window.Hanoi = window.Hanoi || {});
