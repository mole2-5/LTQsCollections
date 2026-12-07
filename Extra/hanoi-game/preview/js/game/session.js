/* 会话状态机：一局游戏的全部运行时状态。计时与自动演示统一由主循环的 dt 驱动，
   不额外开定时器，便于测试与暂停。业务层只发事件，不直接操作 DOM。 */
(function (root) {
  'use strict';
  var H = root.Hanoi = root.Hanoi || {};
  var Rules = H.Rules, Solver = H.Solver;
  var NOOP_BUS = { emit: function () {} };

  class Session {
    constructor(cfg, params, bus) {
      this.cfg = cfg;
      this.params = params;
      this.bus = bus || NOOP_BUS;
      this.theme = cfg.table('theme');
      this.reset();
    }
    reset() {
      this.towers = Rules.createTowers(this.params.disks, this.params.startPole, this.params.poleCount);
      this.moves = 0;
      this.history = [];
      this.selected = null;
      this.elapsed = 0;
      this.result = null;
      this.reasonKey = null;
      this.messageKey = null;
      this.messageVars = {};
      this.autoPath = [];
      this.autoAcc = 0;
      this.lastMove = null;
      if (this.params.autoDemo) this.startAuto();
      this.bus.emit('game:changed', this);
    }
    changed() { this.bus.emit('game:changed', this); }
    setMessage(key, vars) { this.messageKey = key; this.messageVars = vars || {}; }

    tap(pole) {
      if (this.result) return { type: 'ignored' };
      if (this.selected === null) {
        if (!this.towers[pole].length) {
          this.setMessage('game.empty');
          this.bus.emit('game:feedback', { kind: 'invalid' });
          this.changed(); return { type: 'message' };
        }
        this.selected = pole;
        this.setMessage('game.pick');
        this.bus.emit('game:feedback', { kind: 'pick' });
        this.changed(); return { type: 'pick' };
      }
      if (this.selected === pole) {
        this.selected = null;
        this.setMessage('game.cancel');
        this.changed(); return { type: 'cancel' };
      }
      var from = this.selected;
      var chk = Rules.canMove(this.towers, from, pole, this.params.poleCount);
      if (!chk.ok) {
        this.setMessage('game.invalid');
        this.bus.emit('game:feedback', { kind: 'invalid' });
        this.changed(); return { type: 'invalid' };
      }
      Rules.applyMove(this.towers, from, pole);
      this.history.push([from, pole]);
      this.moves++;
      this.lastMove = [from, pole];
      this.selected = null;
      this.messageKey = null;
      this.autoPath = [];
      this.bus.emit('game:feedback', { kind: 'place' });
      this.bus.emit('game:moved', { from: from, to: pole });
      this.checkResult();
      this.changed();
      return { type: 'moved' };
    }

    checkResult() {
      if (Rules.isWin(this.towers, this.params.disks, this.params.goalPole)) {
        this.finish('win', null); return;
      }
      if (this.params.stepLimited && this.moves >= this.params.stepLimit) {
        this.finish('lose', 'game.stepsUp');
      }
    }
    finish(result, reasonKey) {
      if (this.result) return;
      this.result = result;
      this.reasonKey = reasonKey;
      this.autoPath = [];
      this.bus.emit('game:feedback', { kind: result === 'win' ? 'win' : 'lose' });
      this.bus.emit('game:result', this.resultInfo());
    }
    undo() {
      if (this.result) return false;
      if (!this.history.length) { this.setMessage('game.undoEmpty'); this.changed(); return false; }
      var p = this.history.pop();
      Rules.undoMove(this.towers, p[0], p[1]);
      this.moves--;
      this.selected = null;
      this.autoPath = [];
      this.lastMove = null;
      this.setMessage('game.undo');
      this.changed();
      return true;
    }
    hint() {
      if (this.result) return null;
      var nx = Solver.nextMove(this.towers, this.params.disks, this.params.goalPole, this.params.poleCount);
      if (!nx) { this.setMessage('game.hintDone'); this.changed(); return null; }
      var labels = this.theme.board.poleLabels;
      this.setMessage('game.hint', { from: labels[nx[0]], to: labels[nx[1]] });
      this.changed();
      return nx;
    }
    startAuto() {
      var path = Solver.solve(this.towers, this.params.disks, this.params.goalPole, this.params.poleCount);
      this.autoPath = path || [];
      this.autoAcc = 0;
    }
    stopAuto() { this.autoPath = []; }

    update(dt) {
      if (this.result) return;
      this.elapsed += dt / 1000;
      if (this.autoPath.length) {
        this.autoAcc += dt;
        if (this.autoAcc >= this.theme.autoDemo.stepMs) {
          this.autoAcc = 0;
          var mv = this.autoPath.shift();
          if (mv) {
            Rules.applyMove(this.towers, mv[0], mv[1]);
            this.history.push(mv);
            this.moves++;
            this.lastMove = mv;
            this.bus.emit('game:moved', { from: mv[0], to: mv[1] });
            this.checkResult();
            this.changed();
          }
        }
      }
      if (this.params.timed && this.elapsed >= this.params.timeLimit) this.finish('lose', 'game.timeup');
    }
    stars() {
      if (this.result !== 'win') return 0;
      var rule = this.cfg.get('rating', this.params.ratingId) || { stars: [] };
      var ratio = this.moves / this.params.minSteps;
      for (var i = 0; i < rule.stars.length; i++) {
        if (ratio <= rule.stars[i].maxMoveRatio) return rule.stars[i].star;
      }
      return 1;
    }
    resultInfo() {
      return {
        result: this.result, reasonKey: this.reasonKey, moves: this.moves,
        seconds: Math.floor(this.elapsed), minSteps: this.params.minSteps,
        stars: this.stars(), ratingId: this.params.ratingId,
        levelId: this.params.levelId, modeId: this.params.modeId
      };
    }
  }
  H.Session = Session;
})(typeof window !== 'undefined' ? window : globalThis);
