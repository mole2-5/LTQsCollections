/* 动画与特效：把 theme 表的时长/缓动注入 CSS 变量；特效只动 transform 与 opacity，
   粒子数量受配置表上限约束，不使用 SVG filter / blur，移动端有降级空间。 */
(function (H) {
  'use strict';
  var Anim = {
    applyTheme: function (theme) {
      var r = document.documentElement.style;
      var d = theme.design, a = theme.animation, p = theme.palette;
      // 750×1624 为 2x 设计基准，88 设计单位 = 44 CSS px
      r.setProperty('--touch', (d.minTouch / 2) + 'px');
      r.setProperty('--feedback', a.feedbackMs + 'ms');
      r.setProperty('--transition', a.transitionMs + 'ms');
      r.setProperty('--move', a.moveMs + 'ms');
      r.setProperty('--particle', a.particleMs + 'ms');
      r.setProperty('--lift', a.liftPx + 'px');
      r.setProperty('--ease', a.easing);
      r.setProperty('--accent', p.accent);
      r.setProperty('--star', p.star);
      r.setProperty('--danger', p.danger);
    },
    fitBoard: function (boardEl, theme) {
      if (!boardEl) return;
      var h = boardEl.clientHeight;
      var dh = Math.max(14, Math.min(26, h * theme.board.diskHeightRatio));
      document.documentElement.style.setProperty('--disk-h', dh.toFixed(1) + 'px');
    },
    burst: function (host, theme) {
      if (!host) return;
      var a = theme.animation, colors = theme.palette.diskColors;
      var n = Math.min(a.particleCount, 12);
      for (var i = 0; i < n; i++) {
        var p = document.createElement('span');
        p.className = 'particle';
        var ang = (Math.PI * 2 * i) / n, dist = 58 + (i % 3) * 18;
        p.style.left = '50%'; p.style.top = '42%';
        p.style.background = colors[i % colors.length];
        p.style.setProperty('--dx', Math.round(Math.cos(ang) * dist) + 'px');
        p.style.setProperty('--dy', Math.round(Math.sin(ang) * dist - 20) + 'px');
        p.style.animationDelay = (i * a.staggerMs / 2) + 'ms';
        host.appendChild(p);
        (function (node, life) {
          setTimeout(function () { if (node.parentNode) node.parentNode.removeChild(node); }, life);
        })(p, a.particleMs + a.staggerMs * n + 200);
      }
    },
    toast: function (host, msg, theme) {
      if (!host) return;
      host.innerHTML = '<div class="toast">' + H.utils.esc(msg) + '</div>';
      var life = theme.animation.toastMs;
      setTimeout(function () { if (host.firstChild) host.innerHTML = ''; }, life);
    }
  };
  H.Anim = Anim;
})(window.Hanoi = window.Hanoi || {});
