/* 模式参数组装：三种模式只是不同的开局参数组合，统一输出一份 SessionParams。
   所有数值来自配置表；本文件只做「取哪一格、怎么覆盖」，不写死任何数值。 */
(function (root) {
  'use strict';
  var H = root.Hanoi = root.Hanoi || {};

  var Modes = {
    // 面板字段的运行时下限表达式：静态下限用字段自身 min，动态下限用 2^disks-1
    dynamicMin: function (field, values) {
      if (field.minExpr === 'levelMinSteps') return H.Rules.minSteps(values.disks);
      return field.min;
    },

    // 校验面板取值，返回错误描述（null 表示通过）
    validatePanel: function (cfg, values) {
      var fields = cfg.all('panel');
      for (var i = 0; i < fields.length; i++) {
        var f = fields[i];
        if (f.type !== 'stepper' && f.type !== 'number') continue;
        // 被 visibleWhen 隐藏的字段不参与校验（其默认值可能已随层数变化而失效）
        if (f.visibleWhen && !values[f.visibleWhen]) continue;
        var v = Number(values[f.id]);
        var lo = Modes.dynamicMin(f, values);
        if (!Number.isFinite(v) || v < lo || v > f.max) {
          return { fieldId: f.id, min: lo, max: f.max };
        }
      }
      return null;
    },

    defaultPanel: function (cfg) {
      var out = {};
      cfg.all('panel').forEach(function (f) { out[f.id] = f.default; });
      return out;
    },

    build: function (cfg, modeId, levelId, panelValues) {
      var mode = cfg.get('modes', modeId);
      var level = cfg.get('levels', levelId || mode.defaultLevelId);
      var theme = cfg.table('theme');
      var poleCount = theme.board.poleCount;
      var minSteps = H.Rules.minSteps(level.disks);

      var p = {
        modeId: mode.id,
        levelId: level.id,
        levelTitle: level.title,
        levelSubtitle: level.subtitle,
        hintTextId: level.hintTextId,
        parSeconds: level.parSeconds,
        ratingId: level.ratingId,
        disks: level.disks,
        startPole: 0,
        goalPole: poleCount - 1,
        poleCount: poleCount,
        minSteps: minSteps,
        timed: mode.timed,
        timeLimit: mode.timeLimit,
        stepLimited: mode.stepLimited,
        stepLimit: mode.stepLimited ? Math.ceil(minSteps * mode.stepRatio) : 0,
        autoDemo: false,
        showPanel: mode.showPanel,
        nextOnWin: mode.nextOnWin
      };

      // 自定义面板覆盖：只覆盖表里声明过的字段，避免散落常量
      if (mode.showPanel && panelValues) {
        cfg.all('panel').forEach(function (f) {
          var v = panelValues[f.id];
          if (v === undefined) return;
          switch (f.id) {
            case 'disks': p.disks = Number(v); break;
            case 'goalPole': p.goalPole = Number(v); break;
            case 'timed': p.timed = !!v; break;
            case 'timeLimit': p.timeLimit = Number(v); break;
            case 'stepLimited': p.stepLimited = !!v; break;
            case 'stepLimit': p.stepLimit = Number(v); break;
            case 'autoDemo': p.autoDemo = !!v; break;
            default: break;
          }
        });
        p.minSteps = H.Rules.minSteps(p.disks);
        p.levelId = 0;
        p.levelTitle = cfg.text('mode.custom');
      }
      return p;
    }
  };

  H.Modes = Modes;
})(typeof window !== 'undefined' ? window : globalThis);
