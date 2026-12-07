/* 自动生成文件，请勿手改。源表: config/*.json，导表: tools/build_config.py */
window.HanoiConfig = {
  "meta": {
    "schemaVersion": 1,
    "generatedAt": "2026-11-24T06:10:36Z",
    "sources": [
      "levels.json",
      "modes.json",
      "rating.json",
      "theme.json",
      "text.json",
      "panel.json"
    ],
    "generator": "tools/build_config.py"
  },
  "levels": {
    "version": 1,
    "levels": [
      {
        "id": 1,
        "disks": 3,
        "title": "初识",
        "subtitle": "三层塔",
        "minSteps": 7,
        "ratingId": "default",
        "hintTextId": "hint.l1",
        "parSeconds": 20
      },
      {
        "id": 2,
        "disks": 4,
        "title": "渐入",
        "subtitle": "四层塔",
        "minSteps": 15,
        "ratingId": "default",
        "hintTextId": "hint.l2",
        "parSeconds": 45
      },
      {
        "id": 3,
        "disks": 5,
        "title": "熟练",
        "subtitle": "五层塔",
        "minSteps": 31,
        "ratingId": "default",
        "hintTextId": "hint.l3",
        "parSeconds": 90
      },
      {
        "id": 4,
        "disks": 6,
        "title": "挑战",
        "subtitle": "六层塔",
        "minSteps": 63,
        "ratingId": "default",
        "hintTextId": "hint.l4",
        "parSeconds": 180
      },
      {
        "id": 5,
        "disks": 7,
        "title": "高手",
        "subtitle": "七层塔",
        "minSteps": 127,
        "ratingId": "default",
        "hintTextId": "hint.l5",
        "parSeconds": 360
      },
      {
        "id": 6,
        "disks": 8,
        "title": "大师",
        "subtitle": "八层塔",
        "minSteps": 255,
        "ratingId": "default",
        "hintTextId": "hint.l6",
        "parSeconds": 720
      }
    ]
  },
  "modes": {
    "version": 1,
    "modes": [
      {
        "id": "classic",
        "nameKey": "mode.classic",
        "descKey": "mode.classic.desc",
        "timed": false,
        "stepLimited": false,
        "showPanel": false,
        "defaultLevelId": 1,
        "nextOnWin": true,
        "timeLimit": 0,
        "stepRatio": 0
      },
      {
        "id": "challenge",
        "nameKey": "mode.challenge",
        "descKey": "mode.challenge.desc",
        "timed": true,
        "stepLimited": true,
        "showPanel": false,
        "defaultLevelId": 2,
        "nextOnWin": true,
        "timeLimit": 90,
        "stepRatio": 1.6
      },
      {
        "id": "custom",
        "nameKey": "mode.custom",
        "descKey": "mode.custom.desc",
        "timed": false,
        "stepLimited": false,
        "showPanel": true,
        "defaultLevelId": 3,
        "nextOnWin": false,
        "timeLimit": 0,
        "stepRatio": 0
      }
    ]
  },
  "rating": {
    "version": 1,
    "rules": [
      {
        "id": "default",
        "stars": [
          {
            "star": 3,
            "maxMoveRatio": 1.0,
            "labelKey": "rating.perfect"
          },
          {
            "star": 2,
            "maxMoveRatio": 1.5,
            "labelKey": "rating.good"
          },
          {
            "star": 1,
            "maxMoveRatio": 999,
            "labelKey": "rating.pass"
          }
        ]
      }
    ]
  },
  "theme": {
    "version": 1,
    "design": {
      "width": 750,
      "height": 1624,
      "safeTop": 88,
      "safeBottom": 88,
      "minTouch": 88
    },
    "board": {
      "poleCount": 3,
      "poleLabels": [
        "A",
        "B",
        "C"
      ],
      "diskMinWidthRatio": 0.2,
      "diskMaxWidthRatio": 0.88,
      "diskHeightRatio": 0.052,
      "poleWidthRatio": 0.018
    },
    "palette": {
      "diskColors": [
        "#85B7EB",
        "#9FE1CB",
        "#FAC775",
        "#F0997B",
        "#AFA9EC",
        "#C0DD97",
        "#F4C0D1",
        "#B5D4F4"
      ],
      "diskText": "#2C2C2A",
      "accent": "#7F77DD",
      "star": "#EF9F27",
      "danger": "#E24B4A"
    },
    "animation": {
      "feedbackMs": 120,
      "transitionMs": 240,
      "moveMs": 180,
      "liftPx": 14,
      "staggerMs": 40,
      "particleMs": 900,
      "particleCount": 10,
      "toastMs": 1800,
      "easing": "cubic-bezier(0.22, 0.61, 0.36, 1)"
    },
    "audio": {
      "volume": 0.14,
      "waveform": "sine",
      "sfx": {
        "tap": {
          "notes": [
            {
              "freq": 520,
              "vol": 1
            }
          ],
          "gap": 0,
          "attack": 0.005,
          "duration": 0.06
        },
        "pick": {
          "notes": [
            {
              "freq": 660,
              "vol": 1
            }
          ],
          "gap": 0,
          "attack": 0.005,
          "duration": 0.08
        },
        "place": {
          "notes": [
            {
              "freq": 420,
              "vol": 1
            }
          ],
          "gap": 0,
          "attack": 0.005,
          "duration": 0.09
        },
        "invalid": {
          "notes": [
            {
              "freq": 180,
              "vol": 1
            }
          ],
          "gap": 0,
          "attack": 0.005,
          "duration": 0.14
        },
        "win": {
          "notes": [
            {
              "freq": 523,
              "vol": 1
            },
            {
              "freq": 659,
              "vol": 1
            },
            {
              "freq": 784,
              "vol": 1
            },
            {
              "freq": 1047,
              "vol": 1
            }
          ],
          "gap": 0.11,
          "attack": 0.01,
          "duration": 0.18
        },
        "lose": {
          "notes": [
            {
              "freq": 300,
              "vol": 1
            },
            {
              "freq": 220,
              "vol": 1
            }
          ],
          "gap": 0.13,
          "attack": 0.01,
          "duration": 0.2
        }
      }
    },
    "feedback": {
      "invalidVibrate": [
        30
      ],
      "winVibrate": [
        20,
        40,
        20
      ]
    },
    "autoDemo": {
      "stepMs": 620
    }
  },
  "text": {
    "app.title": "汉诺塔",
    "app.subtitle": "经典解谜 · 配置表驱动",
    "menu.classic": "经典闯关",
    "menu.classic.desc": "从 3 层起步，逐关解锁",
    "menu.challenge": "挑战模式",
    "menu.challenge.desc": "限时 + 限步，双重压力",
    "menu.custom": "自定义开局",
    "menu.custom.desc": "自由设定层数与规则",
    "menu.help": "玩法说明",
    "menu.settings": "设置",
    "menu.progress": "已解锁 {unlocked} / {total} 关",
    "panel.on": "开",
    "panel.off": "关",
    "board.goal": " · 目标",
    "board.pole": "{label} 柱",
    "mode.classic": "经典闯关",
    "mode.challenge": "挑战模式",
    "mode.custom": "自定义开局",
    "mode.classic.desc": "不限时、不限步",
    "mode.challenge.desc": "限时且限步",
    "mode.custom.desc": "参数由你决定",
    "hud.level": "第 {level} 关 · {title}",
    "hud.custom": "自定义 · {disks} 层",
    "hud.moves": "步数 {moves}",
    "hud.min": "最少 {min}",
    "hud.target": "目标 {pole} 柱",
    "hud.limit": "上限 {limit}",
    "hud.time": "{time}",
    "panel.title": "自定义开局",
    "panel.minSteps": "理论最少步数 {min}",
    "panel.disks": "圆盘层数",
    "panel.timed": "限时挑战",
    "panel.timeLimit": "时间上限（秒）",
    "panel.stepLimited": "限步挑战",
    "panel.stepLimit": "步数上限",
    "panel.goalPole": "目标柱",
    "panel.goalB": "B 柱",
    "panel.goalC": "C 柱",
    "panel.autoDemo": "自动演示",
    "panel.start": "开始游戏",
    "panel.back": "返回菜单",
    "panel.err.time": "时间上限至少 {min} 秒",
    "panel.err.step": "步数上限不能小于理论最少 {min} 步",
    "panel.err.range": "数值需在 {min} ~ {max} 之间",
    "game.pick": "已拿起顶部圆盘，点击目标柱落下",
    "game.empty": "这根柱子是空的",
    "game.cancel": "已放回原柱",
    "game.invalid": "不合法：大盘不能压在小盘上",
    "game.hint": "建议下一步：{from} → {to}",
    "game.hintDone": "当前局面已达成目标",
    "game.undo": "已撤销一步",
    "game.undoEmpty": "没有可撤销的步骤",
    "game.tip": "点击柱拿起 / 再点目标柱落下",
    "game.win": "通关",
    "game.lose": "挑战失败",
    "game.timeup": "时间到",
    "game.stepsUp": "步数用尽",
    "game.winDesc": "全部圆盘已移到目标柱",
    "result.moves": "步数 {moves}",
    "result.time": "用时 {time}",
    "result.min": "最少 {min}",
    "result.label.moves": "步数",
    "result.label.time": "用时",
    "result.label.min": "最少",
    "result.next": "下一关（{disks} 层）",
    "result.replay": "重玩本局",
    "result.menu": "返回菜单",
    "result.best": "历史最佳 {moves} 步 · {time}",
    "rating.perfect": "完美通关",
    "rating.good": "表现不错",
    "rating.pass": "成功通关",
    "btn.undo": "撤销",
    "btn.hint": "提示",
    "btn.restart": "重开",
    "btn.menu": "菜单",
    "btn.soundOn": "音效：开",
    "btn.soundOff": "音效：关",
    "btn.share": "复制链接",
    "btn.close": "关闭",
    "help.title": "玩法说明",
    "help.body": "目标：把 A 柱上的全部圆盘移到目标柱，保持原来的上下顺序。规则：每次只能移动最顶部的一个圆盘；大盘不能压在小盘上。操作：点一下柱子拿起顶部圆盘，再点目标柱落下；再点原柱可取消。提示会给出当前局面的最短路径下一步，自动演示会按最优解走完全程。",
    "settings.title": "设置",
    "settings.sound": "音效",
    "settings.debug": "调试面板",
    "settings.reset": "清除存档",
    "settings.resetDone": "存档已清除",
    "share.done": "链接已复制",
    "share.fail": "复制失败，请手动复制地址栏链接",
    "hint.l1": "先想清楚：3 层塔最少只要 7 步。",
    "hint.l2": "把上面 3 层先挪到 B 柱，再处理最大的圆盘。",
    "hint.l3": "递归思路：n 层 = 先移 n-1 层到辅助柱，再移最大盘，最后移回 n-1 层。",
    "hint.l4": "步数会变成 2 倍还多，别急着乱点，用提示找节奏。",
    "hint.l5": "127 步是最少解，撤销比硬走更省时间。",
    "hint.l6": "255 步，建议开自动演示看一遍完整路径。"
  },
  "panel": {
    "version": 1,
    "fields": [
      {
        "id": "disks",
        "type": "stepper",
        "labelKey": "panel.disks",
        "min": 3,
        "max": 8,
        "step": 1,
        "default": 3
      },
      {
        "id": "timed",
        "type": "toggle",
        "labelKey": "panel.timed",
        "default": false
      },
      {
        "id": "timeLimit",
        "type": "number",
        "labelKey": "panel.timeLimit",
        "min": 5,
        "max": 600,
        "default": 60,
        "visibleWhen": "timed",
        "minExpr": "staticMin"
      },
      {
        "id": "stepLimited",
        "type": "toggle",
        "labelKey": "panel.stepLimited",
        "default": false
      },
      {
        "id": "stepLimit",
        "type": "number",
        "labelKey": "panel.stepLimit",
        "min": 1,
        "max": 999,
        "default": 31,
        "visibleWhen": "stepLimited",
        "minExpr": "levelMinSteps"
      },
      {
        "id": "goalPole",
        "type": "select",
        "labelKey": "panel.goalPole",
        "default": 2,
        "options": [
          {
            "value": 1,
            "labelKey": "panel.goalB"
          },
          {
            "value": 2,
            "labelKey": "panel.goalC"
          }
        ]
      },
      {
        "id": "autoDemo",
        "type": "toggle",
        "labelKey": "panel.autoDemo",
        "default": false
      }
    ]
  }
};
