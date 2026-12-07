/* 玩法逻辑自测：在 Node vm 中加载与浏览器完全相同的配置产物与游戏模块。
   运行: node tools/selftest.js */
'use strict';
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const PREVIEW = path.join(ROOT, 'preview');
const sandbox = { console: console, window: {} };
vm.createContext(sandbox);

function load(rel) {
  vm.runInContext(fs.readFileSync(path.join(PREVIEW, rel), 'utf8'), sandbox, { filename: rel });
}
[
  'config/generated/config.js',
  'js/core/utils.js',
  'js/core/config.js',
  'js/game/rules.js',
  'js/game/solver.js',
  'js/game/modes.js',
  'js/game/session.js'
].forEach(load);

const H = sandbox.window.Hanoi;
const raw = sandbox.window.HanoiConfig;
const cfg = new H.Config(raw);
const theme = cfg.table('theme');
const poleCount = theme.board.poleCount;

let pass = 0, fail = 0;
function ok(cond, label) {
  if (cond) { pass++; console.log('  PASS  ' + label); }
  else { fail++; console.log('  FAIL  ' + label); }
}
function eq(a, b, label) { ok(a === b, label + '  [got ' + a + ', expect ' + b + ']'); }

function makeParams(over) {
  return Object.assign({
    modeId: 'classic', levelId: 1, levelTitle: '测试', levelSubtitle: '', hintTextId: 'hint.l1',
    parSeconds: 20, ratingId: 'default', disks: 3, startPole: 0, goalPole: 2,
    poleCount: poleCount, minSteps: 7, timed: false, timeLimit: 0,
    stepLimited: false, stepLimit: 0, autoDemo: false, showPanel: false, nextOnWin: true
  }, over || {});
}

console.log('\n[1] 配置表运行期校验');
const vr = cfg.validate();
ok(vr.ok, '配置表零错误' + (vr.ok ? '' : ': ' + vr.errors.join('; ')));
eq(cfg.all('levels').length, 6, '关卡数量');
eq(cfg.all('modes').length, 3, '模式数量');
eq(cfg.all('panel').length, 7, '面板字段数量');
eq(raw.meta.sources.length, 6, '导表源文件数量');

console.log('\n[2] 最少步数公式与初始局面');
for (let n = 3; n <= 8; n++) {
  eq(H.Rules.minSteps(n), Math.pow(2, n) - 1, n + ' 层最少步数');
  const t = H.Rules.createTowers(n, 0, poleCount);
  eq(t[0].length, n, n + ' 层初始盘数');
  ok(t[0].every((d, i) => i === 0 || d < t[0][i - 1]), n + ' 层初始自底向上递减');
}

console.log('\n[3] 求解器：最优解长度与每步合法性（3~8 层）');
for (let n = 3; n <= 8; n++) {
  const t = H.Rules.createTowers(n, 0, poleCount);
  const path = H.Solver.solve(t, n, 2, poleCount);
  eq(path.length, Math.pow(2, n) - 1, n + ' 层最优解长度');
  let legal = true;
  path.forEach(([a, b]) => { if (!H.Rules.canMove(t, a, b, poleCount).ok) legal = false; else H.Rules.applyMove(t, a, b); });
  ok(legal, n + ' 层每步均合法');
  ok(H.Rules.isWin(t, n, 2), n + ' 层执行后到达目标柱');
}

console.log('\n[4] 非法移动拦截');
{
  const t = H.Rules.createTowers(3, 0, poleCount);
  H.Rules.applyMove(t, 0, 1);            // 盘 1 -> B
  ok(!H.Rules.canMove(t, 0, 1, poleCount).ok, '大盘不可压小盘');
  ok(!H.Rules.canMove(t, 2, 0, poleCount).ok, '空柱不可拿起');
  ok(!H.Rules.canMove(t, 0, 0, poleCount).ok, '同柱移动被拒');
  ok(!H.Rules.canMove(t, -1, 1, poleCount).ok, '越界柱被拒');
}

console.log('\n[5] 自定义目标柱 B 仍为最优解');
{
  const t = H.Rules.createTowers(4, 0, poleCount);
  const p = H.Solver.solve(t, 4, 1, poleCount);
  eq(p.length, 15, '目标 B 柱 4 层最优解长度');
  p.forEach(([a, b]) => H.Rules.applyMove(t, a, b));
  ok(H.Rules.isWin(t, 4, 1), '全部圆盘到达 B 柱');
}

console.log('\n[6] Session：通关 / 星级 / 提示 / 撤销');
{
  const params = makeParams({ disks: 4, minSteps: 15 });
  const s = new H.Session(cfg, params);
  const hint = s.hint();
  ok(Array.isArray(hint) && hint.length === 2, '提示返回合法一步');
  ok(s.messageKey === 'game.hint', '提示写入文案 key');
  const path = H.Solver.solve(s.towers, 4, 2, poleCount);
  path.forEach(([a, b]) => { s.tap(a); s.tap(b); });
  eq(s.result, 'win', '按最优解走完判通关');
  eq(s.moves, 15, '步数等于最少步数');
  eq(s.stars(), 3, '完美通关 3 星');
  eq(s.resultInfo().seconds, 0, '未推进时间则用时为 0');
}
{
  const s = new H.Session(cfg, makeParams({}));
  s.tap(0); s.tap(1);
  eq(s.moves, 1, '一次有效移动后步数为 1');
  ok(s.undo(), '撤销成功');
  eq(s.moves, 0, '撤销后步数归零');
  eq(s.towers[0].length, 3, '撤销后局面还原');
  ok(!s.hint() === false, '撤销后提示仍可用');
}

console.log('\n[7] 失败判定：限步 / 超时');
{
  const s = new H.Session(cfg, makeParams({ stepLimited: true, stepLimit: 5 }));
  for (let i = 0; i < 5 && !s.result; i++) { s.tap(0); s.tap(1); s.tap(1); s.tap(0); }
  eq(s.result, 'lose', '达到步数上限判负');
  eq(s.reasonKey, 'game.stepsUp', '失败原因为步数用尽');
}
{
  const s = new H.Session(cfg, makeParams({ timed: true, timeLimit: 2 }));
  s.update(2100);
  eq(s.result, 'lose', '超过时间上限判负');
  eq(s.reasonKey, 'game.timeup', '失败原因为时间到');
}

console.log('\n[8] 自动演示与星级阈值');
{
  const s = new H.Session(cfg, makeParams({ disks: 3, minSteps: 7, autoDemo: true }));
  for (let i = 0; i < 12 && !s.result; i++) s.update(theme.autoDemo.stepMs + 1);
  eq(s.result, 'win', '自动演示走完全程并通关');
  eq(s.moves, 7, '自动演示步数为最优步数');
  eq(s.stars(), 3, '自动演示满星');
}
{
  const s = new H.Session(cfg, makeParams({ disks: 3, minSteps: 7 }));
  s.moves = 10; s.result = 'win';
  eq(s.stars(), 2, '10/7 步落在 2 星阈值');
  s.moves = 30;
  eq(s.stars(), 1, '远超阈值仍保底 1 星');
}

console.log('\n[9] 模式组装与面板校验');
{
  const p = H.Modes.build(cfg, 'challenge');
  ok(p.timed && p.stepLimited, '挑战模式开启限时与限步');
  eq(p.stepLimit, Math.ceil(p.minSteps * cfg.get('modes', 'challenge').stepRatio), '步数上限由 stepRatio 推算');
  const pv = H.Modes.defaultPanel(cfg);
  ok(H.Modes.validatePanel(cfg, pv) === null, '默认面板取值合法');
  const bad = Object.assign({}, pv, { disks: 8, stepLimited: true, stepLimit: 31 });
  const err = H.Modes.validatePanel(cfg, bad);
  ok(err && err.fieldId === 'stepLimit' && err.min === 255, '8 层限步 31 被动态下限拦截');
  const bad2 = Object.assign({}, pv, { timed: true, timeLimit: 1 });
  ok(H.Modes.validatePanel(cfg, bad2) !== null, '时间上限低于静态下限被拦截');
  const custom = H.Modes.build(cfg, 'custom', null, Object.assign({}, pv, { disks: 6, goalPole: 1, timed: true, timeLimit: 120 }));
  eq(custom.disks, 6, '自定义层数覆盖生效');
  eq(custom.goalPole, 1, '自定义目标柱覆盖生效');
  eq(custom.minSteps, 63, '自定义最少步数随层数重算');
}

console.log('\n========================================');
console.log('  自测结果: ' + pass + ' 通过, ' + fail + ' 失败');
console.log('========================================');
process.exit(fail ? 1 : 0);
