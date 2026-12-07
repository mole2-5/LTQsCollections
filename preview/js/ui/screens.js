/* 界面层：三个场景 + 四类弹窗。所有文案、字段、图标路径来自配置表；
   交互只发 data-tap 意图，逻辑由 main.js 的控制器统一处理。 */
(function (H) {
  'use strict';
  var U = H.utils;

  function ico(name) { return '<img src="assets/svg/ui_icon_' + name + '.svg" alt="">'; }
  function metric(cfg, labelKey, value) {
    return '<div class="metric"><div class="k">' + U.esc(cfg.text(labelKey)) +
      '</div><div class="v">' + U.esc(String(value)) + '</div></div>';
  }
  function panelError(cfg, values) {
    var err = H.Modes.validatePanel(cfg, values);
    if (!err) return '';
    if (err.fieldId === 'stepLimit') return cfg.text('panel.err.step', { min: err.min });
    if (err.fieldId === 'timeLimit') return cfg.text('panel.err.time', { min: err.min });
    return cfg.text('panel.err.range', { min: err.min, max: err.max });
  }
  function fieldHtml(cfg, f, values) {
    var v = values[f.id], label = cfg.text(f.labelKey), ctrl = '';
    if (f.type === 'stepper') {
      ctrl = '<button class="step-btn" data-tap="panel:dec:' + f.id + '">−</button>' +
        '<span class="step-val">' + U.esc(String(v)) + '</span>' +
        '<button class="step-btn" data-tap="panel:inc:' + f.id + '">+</button>';
    } else if (f.type === 'toggle') {
      ctrl = '<button class="toggle' + (v ? ' on' : '') + '" data-tap="panel:toggle:' + f.id + '">' +
        U.esc(cfg.text(v ? 'panel.on' : 'panel.off')) + '</button>';
    } else if (f.type === 'number') {
      ctrl = '<input class="field-input" type="number" inputmode="numeric" data-panel-number="' +
        f.id + '" min="' + f.min + '" max="' + f.max + '" value="' + U.esc(String(v)) + '">';
    } else if (f.type === 'select') {
      ctrl = '<select class="field-select" data-panel-select="' + f.id + '">' + f.options.map(function (o) {
        return '<option value="' + o.value + '"' + (Number(v) === o.value ? ' selected' : '') + '>' +
          U.esc(cfg.text(o.labelKey)) + '</option>';
      }).join('') + '</select>';
    }
    return '<div class="field-row"><span class="field-label">' + U.esc(label) +
      '</span><span class="field-ctrl">' + ctrl + '</span></div>';
  }

  // 菜单装饰塔：颜色取 theme.palette，随配置表变化，不额外引入图片资源
  function decoHtml(cfg) {
    var theme = cfg.table('theme'), c = theme.palette.diskColors, accent = theme.palette.accent;
    var h = '<svg viewBox="0 0 240 140" width="240" height="140" aria-hidden="true">';
    [40, 120, 200].forEach(function (x) {
      h += '<rect x="' + (x - 2) + '" y="20" width="4" height="92" rx="2" fill="' + accent + '" opacity="0.3"/>';
      h += '<rect x="' + (x - 30) + '" y="110" width="60" height="4" rx="2" fill="' + accent + '" opacity="0.3"/>';
    });
    var stacks = [
      [40, [68, 58, 48, 38]],
      [120, [58, 48]],
      [200, [68]]
    ];
    stacks.forEach(function (st) {
      st[1].forEach(function (w, i) {
        var y = 98 - i * 14;
        h += '<rect x="' + (st[0] - w / 2) + '" y="' + y + '" width="' + w + '" height="12" rx="4" fill="' +
          c[i % c.length] + '"/>';
      });
    });
    return h + '</svg>';
  }

  function menuHtml(app) {
    var cfg = app.cfg, total = cfg.all('levels').length;
    var h = '<div class="head"><h1>' + U.esc(cfg.text('app.title')) + '</h1><p>' +
      U.esc(cfg.text('app.subtitle')) + '</p></div><div class="list">';
    ['classic', 'challenge', 'custom'].forEach(function (id) {
      var m = cfg.get('modes', id);
      h += '<button class="btn mode-card" data-tap="mode:' + id + '"><span class="t">' +
        U.esc(cfg.text(m.nameKey)) + '</span><span class="d">' + U.esc(cfg.text(m.descKey)) + '</span></button>';
    });
    h += '</div><div class="menu-deco">' + decoHtml(cfg) + '</div>';
    h += '<div class="menu-foot"><div class="caption" style="margin-bottom:10px;">' +
      U.esc(cfg.text('menu.progress', { unlocked: app.save.get('unlockedLevel', 1), total: total })) +
      '</div><div class="btn-row">' +
      '<button class="btn ghost" data-tap="open:help">' + U.esc(cfg.text('menu.help')) + '</button>' +
      '<button class="btn ghost" data-tap="open:settings">' + U.esc(cfg.text('menu.settings')) + '</button>' +
      '</div></div>';
    return h;
  }

  function panelHtml(app) {
    var cfg = app.cfg, values = app.panelValues;
    var h = '<div class="head"><h1 style="font-size:22px;">' + U.esc(cfg.text('panel.title')) + '</h1>' +
      '<p id="panel-min">' + U.esc(cfg.text('panel.minSteps', { min: H.Rules.minSteps(values.disks) })) + '</p></div>';
    h += '<div class="panel-scroll">';
    cfg.all('panel').forEach(function (f) {
      if (f.visibleWhen && !values[f.visibleWhen]) return;
      h += fieldHtml(cfg, f, values);
    });
    h += '</div><div class="err" id="panel-err">' + U.esc(panelError(cfg, values)) + '</div>';
    h += '<button class="btn primary" id="panel-start" data-tap="panel:start" style="width:100%;margin-bottom:8px;"' +
      (panelError(cfg, values) ? ' disabled' : '') + '>' + U.esc(cfg.text('panel.start')) + '</button>';
    h += '<button class="btn ghost" data-tap="act:menu" style="width:100%;">' + U.esc(cfg.text('panel.back')) + '</button>';
    return h;
  }

  function gameActions(cfg) {
    function b(tap, icon, key) {
      return '<button class="btn sm" data-tap="' + tap + '">' + ico(icon) + U.esc(cfg.text(key)) + '</button>';
    }
    return '<div class="actions">' + b('act:undo', 'undo', 'btn.undo') + b('act:hint', 'hint', 'btn.hint') +
      b('act:restart', 'restart', 'btn.restart') + b('act:menu', 'menu', 'btn.menu') + '</div>';
  }

  function resultHtml(app, info) {
    var cfg = app.cfg, win = info.result === 'win';
    var rule = cfg.get('rating', info.ratingId) || { stars: [] };
    var matched = rule.stars.filter(function (s) { return s.star === info.stars; })[0];
    var desc = win ? (matched ? cfg.text(matched.labelKey) : cfg.text('game.winDesc'))
      : cfg.text(info.reasonKey || 'game.lose');
    var h = '<div class="modal-card" id="result-card"><h2>' + U.esc(cfg.text(win ? 'game.win' : 'game.lose')) +
      '</h2><p>' + U.esc(desc) + '</p><div class="stars">';
    for (var i = 1; i <= 3; i++) {
      h += '<img class="' + (i <= info.stars ? 'on' : '') + '" src="assets/svg/result_star_' +
        (i <= info.stars ? 'active' : 'inactive') + '.svg" alt="">';
    }
    h += '</div><div class="metrics">' + metric(cfg, 'result.label.moves', info.moves) +
      metric(cfg, 'result.label.time', U.fmtTime(info.seconds)) +
      metric(cfg, 'result.label.min', info.minSteps) + '</div>';
    var best = (win && info.levelId > 0) ? app.save.best(info.levelId) : null;
    if (best) h += '<p style="text-align:center;">' +
      U.esc(cfg.text('result.best', { moves: best.moves, time: U.fmtTime(best.seconds) })) + '</p>';
    var levels = cfg.all('levels');
    if (win && app.params.nextOnWin && app.params.levelId > 0 && app.params.levelId < levels.length) {
      h += '<button class="btn primary" style="width:100%;margin-bottom:8px;" data-tap="act:next">' +
        U.esc(cfg.text('result.next', { disks: cfg.get('levels', app.params.levelId + 1).disks })) + '</button>';
    }
    h += '<button class="btn" style="width:100%;margin-bottom:8px;" data-tap="act:replay">' +
      U.esc(cfg.text('result.replay')) + '</button><div class="btn-row">' +
      '<button class="btn ghost" data-tap="act:share">' + ico('share') + U.esc(cfg.text('btn.share')) + '</button>' +
      '<button class="btn ghost" data-tap="act:menu">' + U.esc(cfg.text('result.menu')) + '</button></div></div>';
    return h;
  }

  function helpHtml(cfg) {
    return '<div class="modal-card"><h2>' + U.esc(cfg.text('help.title')) + '</h2><p>' +
      U.esc(cfg.text('help.body')) + '</p><button class="btn primary" style="width:100%;" data-tap="close:modal">' +
      U.esc(cfg.text('btn.close')) + '</button></div>';
  }
  function settingsHtml(app) {
    var cfg = app.cfg, sound = app.audio.enabled, dbg = app.debug.enabled;
    return '<div class="modal-card"><h2>' + U.esc(cfg.text('settings.title')) + '</h2>' +
      '<div class="field-row"><span class="field-label">' + U.esc(cfg.text('settings.sound')) + '</span>' +
      '<button class="toggle' + (sound ? ' on' : '') + '" data-tap="set:sound">' +
      U.esc(cfg.text(sound ? 'btn.soundOn' : 'btn.soundOff')) + '</button></div>' +
      '<div class="field-row"><span class="field-label">' + U.esc(cfg.text('settings.debug')) + '</span>' +
      '<button class="toggle' + (dbg ? ' on' : '') + '" data-tap="set:debug">' +
      U.esc(cfg.text(dbg ? 'panel.on' : 'panel.off')) + '</button></div>' +
      '<button class="btn ghost" style="width:100%;margin-bottom:8px;" data-tap="set:reset">' +
      U.esc(cfg.text('settings.reset')) + '</button>' +
      '<button class="btn primary" style="width:100%;" data-tap="close:modal">' +
      U.esc(cfg.text('btn.close')) + '</button></div>';
  }

  H.Screens = {
    registerAll: function (app) {
      app.scenes.register('menu', { render: function (host) { host.innerHTML = menuHtml(app); } });
      app.scenes.register('custom', { render: function (host) { host.innerHTML = panelHtml(app); } });
      app.scenes.register('game', {
        render: function (host) {
          host.innerHTML = '<div class="hud" id="hud"></div>' + app.board.html(app.session) +
            '<div class="msg" id="game-msg"></div>' + gameActions(app.cfg);
          H.Hud.sync(host, app.cfg, app.session, app.save);
          H.Screens.syncGame(app, app.session);
        },
        enter: function (host) { H.Anim.fitBoard(U.q('#board', host), app.cfg.table('theme')); }
      });
    },
    syncGame: function (app, session) {
      var host = app.sceneHost;
      app.board.sync(host, session);
      var msg = U.q('#game-msg', host);
      if (msg) {
        var key = session.messageKey || 'game.tip';
        msg.textContent = app.cfg.text(key, session.messageVars);
        msg.classList.toggle('bad', key === 'game.invalid' || key === 'game.empty');
      }
    },
    syncHud: function (app, session) { H.Hud.sync(app.sceneHost, app.cfg, session, app.save); },
    refreshPanelValidation: function (app) {
      var host = app.sceneHost, err = panelError(app.cfg, app.panelValues);
      var e = U.q('#panel-err', host), b = U.q('#panel-start', host), m = U.q('#panel-min', host);
      if (e) e.textContent = err;
      if (b) b.disabled = !!err;
      if (m) m.textContent = app.cfg.text('panel.minSteps', { min: H.Rules.minSteps(app.panelValues.disks) });
    },
    openResult: function (app, info) {
      app.modals.closeAll();
      app.modals.open({ html: resultHtml(app, info) });
      if (info.result === 'win') H.Anim.burst(U.q('#result-card'), app.cfg.table('theme'));
    },
    openHelp: function (app) { app.modals.open({ html: helpHtml(app.cfg) }); },
    openSettings: function (app) { app.modals.open({ html: settingsHtml(app) }); },
    settingsHtml: settingsHtml
  };
})(window.Hanoi = window.Hanoi || {});
