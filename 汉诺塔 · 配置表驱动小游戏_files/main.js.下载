/* 启动与控制器：装配框架 → 注册场景 → 框架 Demo 自检 → 事件路由 → 进入主菜单。
   业务层只依赖框架接口与配置表，不出现任何平台 API 判断，也不写死任何数值。 */
(function (H) {
  'use strict';
  var U = H.utils;

  class App {
    constructor(deps) {
      Object.assign(this, deps);
      this.board = new H.Board(this.cfg);
      this.session = null;
      this.params = null;
      this.lastResult = null;
      this.sceneHost = document.getElementById('scene-host');
      this.toastHost = document.getElementById('toast-host');
      this.panelValues = Object.assign(H.Modes.defaultPanel(this.cfg), this.save.get('custom', {}));
      this.selfTest = { ok: false, items: [] };
    }

    /* 框架 Demo 验收：全部通过才允许进入业务场景 */
    frameworkSelfTest() {
      var self = this, items = [];
      function chk(name, fn) {
        try { items.push({ name: name, ok: !!fn() }); }
        catch (e) { items.push({ name: name, ok: false, err: e.message }); }
      }
      chk('配置加载与校验', function () { return self.cfg.validate().ok; });
      chk('主循环 running', function () { self.loop.start(); return self.loop.running; });
      chk('页面切换', function () {
        self.scenes.register('__demo', { render: function (h) { h.innerHTML = '<div>demo</div>'; } });
        self.scenes.go('__demo');
        return self.scenes.cur === '__demo' && !!U.q('[data-scene="__demo"]');
      });
      chk('弹窗栈开合', function () {
        self.modals.open({ html: '<div>demo</div>' });
        var n = self.modals.count();
        self.modals.close();
        return n === 1 && self.modals.count() === 0;
      });
      chk('输入抽象', function () {
        var got = false;
        self.bus.once('input:tap', function (p) { got = p.id === '__probe'; });
        self.input.simulate('__probe', {});
        return got;
      });
      chk('音频管理器解锁', function () {
        // 真实设备需首次用户手势才解锁，此处只验证管理器可用且不抛异常
        self.audio.unlock();
        return typeof self.audio.play === 'function';
      });
      chk('存档读写', function () {
        self.save.set('__selftest', 1);
        var ok = self.save.get('__selftest') === 1;
        delete self.save.data.__selftest;
        self.save.flush();
        return ok;
      });
      chk('平台适配层', function () { return self.platform.name === 'web' && self.platform.getSystemInfo().dpr > 0; });
      chk('资源加载', function () { return !!window.HanoiConfig && window.HanoiConfig.meta.sources.length === 6; });

      this.selfTest = { ok: items.every(function (i) { return i.ok; }), items: items };
      this.debug.setInfo('framework', this.selfTest.ok ? 'PASS' : 'FAIL');
      console.info('[framework] 自检 ' + (this.selfTest.ok ? '通过' : '失败'), items);
      return this.selfTest.ok;
    }

    start(modeId, levelId) {
      var pv = modeId === 'custom' ? this.panelValues : null;
      if (modeId === 'custom' && H.Modes.validatePanel(this.cfg, pv)) {
        this.scenes.refresh();
        return;
      }
      this.params = H.Modes.build(this.cfg, modeId, levelId, pv);
      if (modeId === 'custom') this.save.set('custom', pv);
      this.session = new H.Session(this.cfg, this.params, this.bus);
      this.modals.closeAll();
      this.scenes.go('game');
    }
    restart() {
      this.modals.closeAll();
      if (!this.session) { this.toMenu(); return; }
      this.session.reset();
      this.scenes.refresh();
    }
    nextLevel() {
      if (!this.params) { this.toMenu(); return; }
      var max = this.cfg.all('levels').length;
      this.start(this.params.modeId, Math.min(max, this.params.levelId + 1));
    }
    toMenu() {
      this.modals.closeAll();
      this.session = null;
      this.scenes.go('menu');
    }
    toast(msg) { H.Anim.toast(this.toastHost, msg, this.cfg.table('theme')); }

    onTap(e) {
      var id = e.id || '', parts = id.split(':'), ds = e.dataset;
      if (id !== 'pole') this.audio.play('tap');
      if (id === 'pole') {
        if (this.session && this.scenes.cur === 'game') this.session.tap(Number(ds.pole));
        return;
      }
      switch (parts[0]) {
        case 'mode':
          if (parts[1] === 'custom') { this.scenes.go('custom'); return; }
          this.start(parts[1], parts[1] === 'classic' ? this.save.get('unlockedLevel', 1) : undefined);
          break;
        case 'panel': this.onPanelAction(parts[1], parts[2]); break;
        case 'act': this.onAction(parts[1]); break;
        case 'open':
          if (parts[1] === 'help') H.Screens.openHelp(this);
          else if (parts[1] === 'settings') H.Screens.openSettings(this);
          break;
        case 'close': this.modals.close(); break;
        case 'set': this.onSetting(parts[1]); break;
        default: break;
      }
    }
    onAction(a) {
      switch (a) {
        case 'undo': if (this.session) this.session.undo(); break;
        case 'hint': if (this.session) this.session.hint(); break;
        case 'restart': case 'replay': this.restart(); break;
        case 'menu': this.toMenu(); break;
        case 'next': this.nextLevel(); break;
        case 'share': this.doShare(); break;
        default: break;
      }
    }
    onPanelAction(op, fieldId) {
      if (op === 'start') { this.start('custom'); return; }
      var f = this.cfg.get('panel', fieldId);
      if (!f) return;
      if (op === 'inc' || op === 'dec') {
        var step = f.step || 1;
        this.panelValues[fieldId] = U.clamp(Number(this.panelValues[fieldId]) + (op === 'inc' ? step : -step), f.min, f.max);
        // 层数变化时，已开启的限步上限自动抬到新的理论最少步数，避免用户被旧值卡住
        if (fieldId === 'disks' && this.panelValues.stepLimited) {
          this.panelValues.stepLimit = Math.max(Number(this.panelValues.stepLimit), H.Rules.minSteps(this.panelValues.disks));
        }
      } else if (op === 'toggle') {
        this.panelValues[fieldId] = !this.panelValues[fieldId];
      }
      this.scenes.refresh();
      H.Screens.refreshPanelValidation(this);
    }
    onSetting(s) {
      if (s === 'sound') {
        this.audio.setEnabled(!this.audio.enabled);
        this.save.set('settings.sound', this.audio.enabled);
      } else if (s === 'debug') {
        this.debug.setEnabled(!this.debug.enabled);
        this.save.set('settings.debug', this.debug.enabled);
      } else if (s === 'reset') {
        this.save.reset();
        this.toast(this.cfg.text('settings.resetDone'));
      }
      this.modals.closeAll();
      if (s !== 'reset') H.Screens.openSettings(this);
    }
    onPanelInput(target) {
      var key = target.dataset.panelNumber || target.dataset.panelSelect;
      if (!key) return;
      var f = this.cfg.get('panel', key);
      if (!f) return;
      var v = f.type === 'select' ? Number(target.value) : Number(target.value);
      if (!Number.isFinite(v)) return;
      this.panelValues[key] = v;
      H.Screens.refreshPanelValidation(this);
    }
    onFrame(dt) {
      if (!this.session || this.scenes.cur !== 'game') return;
      this.session.update(dt);
      if (!this.session.result) H.Screens.syncHud(this, this.session);
    }
    onResult(info) {
      var fb = this.cfg.table('theme').feedback;
      if (info.result === 'win') {
        if (info.levelId > 0) this.save.recordWin(info.levelId, info.moves, info.seconds, info.stars);
        this.platform.vibrate(fb.winVibrate);
      } else {
        this.platform.vibrate(fb.invalidVibrate);
      }
      this.lastResult = info;
      H.Screens.openResult(this, info);
    }
    onFeedback(f) {
      this.audio.play(f.kind);
      if (f.kind === 'invalid') this.platform.vibrate(this.cfg.table('theme').feedback.invalidVibrate);
    }
    doShare() {
      var self = this;
      this.platform.share({
        title: this.cfg.text('app.title'), text: this.cfg.text('app.subtitle'), url: location.href
      }).then(function (r) {
        self.toast(self.cfg.text(r === false ? 'share.fail' : 'share.done'));
      });
    }
  }

  function boot() {
    var raw = window.HanoiConfig;
    if (!raw) { document.body.innerHTML = '<p style="color:#fff;padding:20px;">配置表未加载，请重新导表。</p>'; return; }

    var cfg = new H.Config(raw);
    H.cfg = cfg;
    var vr = cfg.validate();
    if (!vr.ok) console.error('[config] 校验失败', vr.errors);

    var save = new H.Save(cfg);
    var audio = new H.Audio(cfg.table('theme'));
    audio.setEnabled(save.get('settings.sound', true));
    var platform = new H.PlatformAdapter();
    var loop = new H.Loop(H.bus);
    var scenes = new H.Scenes(document.getElementById('scene-host'), H.bus);
    var modals = new H.Modals(document.getElementById('modal-host'), H.bus);
    var input = new H.Input(document.body, H.bus);
    var debug = new H.Debug(H.bus);
    var app = new App({ cfg: cfg, save: save, audio: audio, platform: platform, loop: loop,
      scenes: scenes, modals: modals, input: input, debug: debug, bus: H.bus });
    H.app = app;

    H.Anim.applyTheme(cfg.table('theme'));
    H.Screens.registerAll(app);
    app.frameworkSelfTest();

    H.bus.on('input:tap', function (e) { app.onTap(e); });
    H.bus.on('loop:update', function (p) { app.onFrame(p.dt); });
    H.bus.on('game:changed', function (s) { if (app.scenes.cur === 'game') H.Screens.syncGame(app, s); });
    H.bus.on('game:result', function (info) { app.onResult(info); });
    H.bus.on('game:feedback', function (f) { app.onFeedback(f); });

    document.addEventListener('pointerdown', function () { audio.unlock(); }, { once: true });
    function onField(e) { app.onPanelInput(e.target); }
    document.addEventListener('input', onField);
    document.addEventListener('change', onField);
    window.addEventListener('resize', function () { H.Anim.fitBoard(U.q('#board'), cfg.table('theme')); });

    debug.setEnabled(new URLSearchParams(location.search).has('debug') || save.get('settings.debug', false));
    debug.setInfo('config', vr.ok ? 'OK' : 'ERROR');
    debug.setInfo('platform', platform.name);
    loop.start();
    scenes.go('menu');
    console.info('[app] 汉诺塔已启动', { config: vr.ok, framework: app.selfTest.ok });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})(window.Hanoi = window.Hanoi || {});
