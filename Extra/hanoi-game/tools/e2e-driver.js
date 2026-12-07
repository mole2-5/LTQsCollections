/* 浏览器 e2e 驱动：通过真实 pointer 事件走完整界面流程，结果写入 #e2e-result 供 dump-dom 读取。 */
(function () {
  'use strict';
  function q(sel) { return document.querySelector(sel); }
  function tapEl(el) {
    if (!el) throw new Error('找不到目标元素');
    var r = el.getBoundingClientRect();
    var x = r.left + r.width / 2, y = r.top + r.height / 2;
    var opt = { bubbles: true, cancelable: true, clientX: x, clientY: y, pointerId: 1, pointerType: 'mouse' };
    el.dispatchEvent(new PointerEvent('pointerdown', opt));
    el.dispatchEvent(new PointerEvent('pointerup', opt));
  }
  function setNumber(sel, value) {
    var el = q(sel);
    if (!el) throw new Error('找不到数字输入 ' + sel);
    el.value = String(value);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function run() {
    var H = window.Hanoi, app = H.app, R = [];
    function t(name, fn) {
      try { R.push({ name: name, ok: !!fn() }); }
      catch (e) { R.push({ name: name, ok: false, err: e.message }); }
    }

    window.__layout = (function () {
      var ar = document.getElementById('app').getBoundingClientRect();
      var card = document.querySelector('.mode-card');
      var cr = card ? card.getBoundingClientRect() : null;
      return {
        innerW: window.innerWidth, innerH: window.innerHeight,
        scrollW: document.documentElement.scrollWidth,
        appLeft: Math.round(ar.left), appRight: Math.round(ar.right), appW: Math.round(ar.width),
        cardLeft: cr ? Math.round(cr.left) : null, cardRight: cr ? Math.round(cr.right) : null
      };
    })();

    t('框架自检全部通过', function () { return app.selfTest.ok; });
    t('主菜单左右边距对称', function () {
      // max-width:480 会在宽视口下居中，因此校验左右留白相等，而不是左边距为 0
      var ar = document.getElementById('app').getBoundingClientRect();
      return Math.abs(ar.left - (window.innerWidth - ar.right)) < 1;
    });
    t('配置表运行期零错误', function () { return app.cfg.validate().ok; });
    t('主菜单已渲染', function () { return app.scenes.cur === 'menu' && !!q('.mode-card'); });
    t('启动无运行时错误', function () { return app.debug.errors.length === 0; });

    tapEl(q('[data-tap="open:help"]'));
    t('说明弹窗打开', function () { return app.modals.count() === 1 && !!q('.modal-card'); });
    tapEl(q('.modal-card [data-tap="close:modal"]'));
    t('说明弹窗关闭', function () { return app.modals.count() === 0; });

    tapEl(q('[data-tap="mode:custom"]'));
    t('进入自定义面板', function () { return app.scenes.cur === 'custom' && !!q('#panel-start'); });
    t('面板字段由配置表生成', function () { return document.querySelectorAll('.field-row').length >= 5; });
    tapEl(q('[data-tap="panel:inc:disks"]'));
    t('层数步进生效', function () { return app.panelValues.disks === 4; });
    tapEl(q('[data-tap="panel:toggle:stepLimited"]'));
    t('限步开关生效', function () { return app.panelValues.stepLimited === true; });
    setNumber('[data-panel-number="stepLimit"]', 1);
    t('非法步数上限禁用开始', function () { return q('#panel-start').disabled === true; });
    setNumber('[data-panel-number="stepLimit"]', 15);
    t('合法步数上限恢复开始', function () { return q('#panel-start').disabled === false; });
    tapEl(q('#panel-start'));
    t('自定义开局进入游戏', function () { return app.scenes.cur === 'game' && app.session.params.disks === 4; });
    t('盘面渲染 3 根柱', function () { return document.querySelectorAll('.pole').length === 3; });
    t('移动端无横向溢出', function () {
      return document.documentElement.scrollWidth <= window.innerWidth + 1;
    });
    t('最小热区达标（≥44px）', function () {
      var btns = document.querySelectorAll('.actions .btn');
      return btns.length === 4 && Array.prototype.every.call(btns, function (b) {
        return b.getBoundingClientRect().height >= 44;
      });
    });
    t('柱点击区宽度达标', function () {
      var ps = document.querySelectorAll('.pole');
      return ps.length === 3 && Array.prototype.every.call(ps, function (p) {
        return p.getBoundingClientRect().width >= 44;
      });
    });
    t('viewport 与安全区契约', function () {
      var m = document.querySelector('meta[name="viewport"]');
      return !!m && m.content.indexOf('viewport-fit=cover') >= 0;
    });
    t('touch-action 防双击缩放', function () {
      return getComputedStyle(document.body).touchAction === 'manipulation';
    });
    t('SVG 图标引用正确', function () {
      var imgs = Array.prototype.slice.call(document.querySelectorAll('.actions img'));
      window.__iconDiag = imgs.map(function (i) {
        return { src: i.getAttribute('src'), complete: i.complete, w: i.naturalWidth };
      });
      return imgs.length === 4 && imgs.every(function (i) {
        return (i.getAttribute('src') || '').indexOf('assets/svg/ui_icon_') === 0;
      });
    });

    var s = app.session;
    var path = H.Solver.solve(s.towers, s.params.disks, s.params.goalPole, s.params.poleCount);
    path.forEach(function (mv) {
      tapEl(q('.pole[data-pole="' + mv[0] + '"]'));
      tapEl(q('.pole[data-pole="' + mv[1] + '"]'));
    });
    t('按最优解走完通关', function () { return app.session.result === 'win'; });
    t('步数等于最少步数', function () { return app.session.moves === 15; });
    t('结算弹窗出现', function () { return !!q('#result-card'); });
    t('满星 3 颗', function () { return document.querySelectorAll('.stars img.on').length === 3; });
    t('自定义模式无下一关按钮', function () { return !q('.modal-card [data-tap="act:next"]'); });

    tapEl(q('.modal-card [data-tap="act:menu"]'));
    t('结算返回主菜单', function () { return app.scenes.cur === 'menu' && app.modals.count() === 0; });
    tapEl(q('[data-tap="mode:classic"]'));
    t('经典闯关开局', function () { return app.scenes.cur === 'game' && app.session.params.disks === 3; });
    var s2 = app.session;
    tapEl(q('.pole[data-pole="0"]')); tapEl(q('.pole[data-pole="1"]'));
    t('两次点击完成一次移动', function () { return s2.moves === 1; });
    tapEl(q('.actions [data-tap="act:undo"]'));
    t('撤销还原局面', function () { return s2.moves === 0 && s2.towers[0].length === 3; });
    tapEl(q('.actions [data-tap="act:hint"]'));
    t('提示写入消息', function () { return s2.messageKey === 'game.hint'; });

    tapEl(q('.actions [data-tap="act:menu"]'));
    tapEl(q('[data-tap="mode:challenge"]'));
    var s3 = app.session;
    s3.update(200000);
    t('挑战模式超时判负', function () { return s3.result === 'lose' && s3.reasonKey === 'game.timeup'; });
    t('失败结算弹窗出现', function () { return !!q('#result-card'); });

    tapEl(q('.modal-card [data-tap="act:menu"]'));
    tapEl(q('[data-tap="mode:custom"]'));
    tapEl(q('[data-tap="panel:toggle:autoDemo"]'));
    tapEl(q('#panel-start'));
    var s4 = app.session;
    for (var i = 0; i < 24 && !s4.result; i++) s4.update(app.cfg.table('theme').autoDemo.stepMs + 1);
    t('自动演示走完全程通关', function () { return s4.result === 'win'; });
    t('全流程结束仍无运行时错误', function () { return app.debug.errors.length === 0; });

    var pre = document.createElement('pre');
    pre.id = 'e2e-result';
    pre.textContent = JSON.stringify({
      ok: R.every(function (r) { return r.ok; }),
      results: R, errors: app.debug.errors, framework: app.selfTest,
      iconDiag: window.__iconDiag || [], layout: window.__layout || null
    });
    document.body.appendChild(pre);
  }
  setTimeout(run, 80);
})();
