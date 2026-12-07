/* 配置加载器：加载导表产物，预建 id 索引，运行期做轻量一致性校验。
   数值全部来自配置表；本文件只写「怎么读」和「怎么验」，不写「算多少」。 */
(function (H) {
  'use strict';
  var LIST_KEY = { levels: 'levels', modes: 'modes', rating: 'rules', panel: 'fields' };
  var REQUIRED = ['meta', 'levels', 'modes', 'rating', 'theme', 'text', 'panel'];

  class Config {
    constructor(raw) { this.raw = raw || {}; this.index = {}; this.errors = []; this.buildIndex(); }
    buildIndex() {
      var self = this;
      Object.keys(LIST_KEY).forEach(function (table) {
        var arr = (self.raw[table] || {})[LIST_KEY[table]] || [];
        var m = new Map();
        arr.forEach(function (row) { if (row && row.id !== undefined) m.set(String(row.id), row); });
        self.index[table] = m;
      });
    }
    table(name) { return this.raw[name]; }
    get(table, id) { var m = this.index[table]; return m ? m.get(String(id)) : undefined; }
    all(table) { var k = LIST_KEY[table]; return k ? ((this.raw[table] || {})[k] || []) : []; }
    text(key, vars) {
      var s = (this.raw.text && this.raw.text[key]) || key;
      if (vars) Object.keys(vars).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
      return s;
    }
    validate() {
      var e = [], r = this.raw;
      REQUIRED.forEach(function (k) { if (!r[k]) e.push('缺少配置表: ' + k); });
      if (!e.length) {
        Object.keys(LIST_KEY).forEach(function (t) {
          var arr = (r[t] || {})[LIST_KEY[t]] || [], seen = new Set();
          arr.forEach(function (row) {
            if (!row || row.id === undefined) e.push(t + ' 存在无 id 行');
            else if (seen.has(String(row.id))) e.push(t + ' id 重复: ' + row.id);
            else seen.add(String(row.id));
          });
        });
        // 最少步数由规则公式 2^n-1 推出，作为表内冗余字段做一致性校验（非可调数值）
        this.all('levels').forEach(function (l) {
          var expect = Math.pow(2, l.disks) - 1;
          if (l.minSteps !== expect) e.push('关卡 ' + l.id + ' minSteps 与 2^disks-1 不符');
          if (!this.get('rating', l.ratingId)) e.push('关卡 ' + l.id + ' 引用不存在的 ratingId');
        }, this);
        this.all('modes').forEach(function (m) {
          if (m.defaultLevelId !== undefined && !this.get('levels', m.defaultLevelId)) {
            e.push('模式 ' + m.id + ' 引用不存在的 defaultLevelId');
          }
        }, this);
        this.all('panel').forEach(function (f) {
          if (f.type === 'select' && (!f.options || !f.options.length)) e.push('面板字段 ' + f.id + ' 缺少 options');
          if (f.min !== undefined && f.max !== undefined && f.min > f.max) e.push('面板字段 ' + f.id + ' min>max');
          if (f.labelKey && !r.text[f.labelKey]) e.push('面板字段 ' + f.id + ' 引用不存在的文案 key');
        });
      }
      this.errors = e;
      return { ok: e.length === 0, errors: e };
    }
  }
  H.Config = Config;
})(window.Hanoi = window.Hanoi || {});
