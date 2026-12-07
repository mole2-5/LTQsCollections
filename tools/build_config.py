# -*- coding: utf-8 -*-
"""配置表导表与校验脚本。

用法:
    python tools/build_config.py            # 校验并导出 config/generated/config.js
    python tools/build_config.py --check   # 只校验，不写文件

校验内容: 唯一 id / 字段类型 / 取值范围 / 引用完整性 / 文案 key 存在性 /
        最少步数公式一致性 / 主题资源容量 / 音效参数完整性。
改数值只改 config/*.json，然后重跑本脚本，不需要碰任何 JS。
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "preview" / "config"
OUT = CFG / "generated" / "config.js"
SOURCES = ["levels", "modes", "rating", "theme", "text", "panel"]
FIELD_TYPES = {"stepper", "toggle", "number", "select"}
MIN_EXPRS = {"staticMin", "levelMinSteps"}


def load(name):
    path = CFG / (name + ".json")
    if not path.exists():
        raise ValueError("缺少源表文件: " + str(path))
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def validate(d):
    errs = []
    text = d["text"]
    levels = d["levels"]["levels"]
    modes = d["modes"]["modes"]
    rules = d["rating"]["rules"]
    fields = d["panel"]["fields"]
    theme = d["theme"]
    panel_ids = {f["id"] for f in fields}
    disk_field = next((f for f in fields if f["id"] == "disks"), None)
    dmin = disk_field["min"] if disk_field else 3
    dmax = disk_field["max"] if disk_field else 8

    for name in SOURCES:
        if name == "text":
            # 文案表是扁平 key-value 字典，无 version 字段
            if not isinstance(d[name], dict) or not d[name]:
                errs.append("表 text 必须是非空字典")
            continue
        if not isinstance(d[name].get("version"), int):
            errs.append("表 %s 缺少整数 version" % name)

    def has_text(key):
        if key not in text:
            errs.append("引用了不存在的文案 key: " + str(key))

    # levels: 唯一 id、层数范围、最少步数公式、rating 引用、提示文案引用
    seen = set()
    for lv in levels:
        if lv["id"] in seen:
            errs.append("levels id 重复: %s" % lv["id"])
        seen.add(lv["id"])
        if not (dmin <= lv["disks"] <= dmax):
            errs.append("关卡 %s disks=%s 超出面板允许范围 %s~%s" % (lv["id"], lv["disks"], dmin, dmax))
        expect = 2 ** lv["disks"] - 1
        if lv["minSteps"] != expect:
            errs.append("关卡 %s minSteps=%s 与 2^disks-1=%s 不符" % (lv["id"], lv["minSteps"], expect))
        if lv["ratingId"] not in {r["id"] for r in rules}:
            errs.append("关卡 %s 引用不存在的 ratingId: %s" % (lv["id"], lv["ratingId"]))
        has_text(lv["hintTextId"])
        if lv["parSeconds"] <= 0:
            errs.append("关卡 %s parSeconds 必须为正" % lv["id"])

    # modes: 引用完整性、参数约束
    seen = set()
    for m in modes:
        if m["id"] in seen:
            errs.append("modes id 重复: %s" % m["id"])
        seen.add(m["id"])
        if m["defaultLevelId"] not in {lv["id"] for lv in levels}:
            errs.append("模式 %s 引用不存在的 defaultLevelId: %s" % (m["id"], m["defaultLevelId"]))
        has_text(m["nameKey"])
        has_text(m["descKey"])
        if m["timed"] and not (isinstance(m["timeLimit"], (int, float)) and m["timeLimit"] > 0):
            errs.append("模式 %s 开启限时但 timeLimit 非正数" % m["id"])
        if m["stepLimited"] and not (isinstance(m["stepRatio"], (int, float)) and m["stepRatio"] >= 1):
            errs.append("模式 %s 开启限步但 stepRatio < 1" % m["id"])

    # rating: 星级降序且阈值递增
    seen = set()
    for r in rules:
        if r["id"] in seen:
            errs.append("rating id 重复: %s" % r["id"])
        seen.add(r["id"])
        stars = r["stars"]
        if [s["star"] for s in stars] != sorted([s["star"] for s in stars], reverse=True):
            errs.append("rating %s 的 star 必须降序排列" % r["id"])
        ratios = [s["maxMoveRatio"] for s in stars]
        if ratios != sorted(ratios):
            errs.append("rating %s 的 maxMoveRatio 必须随星级降序递增" % r["id"])
        for s in stars:
            has_text(s["labelKey"])

    # panel: 字段类型、范围、引用、表达式白名单
    seen = set()
    for f in fields:
        if f["id"] in seen:
            errs.append("panel 字段 id 重复: %s" % f["id"])
        seen.add(f["id"])
        if f["type"] not in FIELD_TYPES:
            errs.append("panel 字段 %s 类型未知: %s" % (f["id"], f["type"]))
        has_text(f["labelKey"])
        if f["type"] in ("stepper", "number"):
            if f["min"] > f["max"]:
                errs.append("panel 字段 %s min>max" % f["id"])
            if not (f["min"] <= f["default"] <= f["max"]):
                errs.append("panel 字段 %s default 不在取值范围内" % f["id"])
            if f.get("minExpr") and f["minExpr"] not in MIN_EXPRS:
                errs.append("panel 字段 %s 使用未知 minExpr: %s" % (f["id"], f["minExpr"]))
        if f.get("visibleWhen") and f["visibleWhen"] not in panel_ids:
            errs.append("panel 字段 %s 的 visibleWhen 指向不存在字段" % f["id"])
        if f["type"] == "select":
            if not f.get("options"):
                errs.append("panel 字段 %s 缺少 options" % f["id"])
            poles = theme["board"]["poleLabels"]
            for o in f.get("options", []):
                has_text(o["labelKey"])
                if not (0 <= o["value"] < len(poles)):
                    errs.append("panel 字段 %s 选项 value 越界: %s" % (f["id"], o["value"]))

    # theme: 设计契约、颜色容量、动画预算、音效参数
    design = theme["design"]
    if design["minTouch"] < 44:
        errs.append("theme.design.minTouch 过小")
    colors = theme["palette"]["diskColors"]
    if len(colors) < dmax:
        errs.append("theme.palette.diskColors 数量 %s 少于最大圆盘数 %s" % (len(colors), dmax))
    anim = theme["animation"]
    if anim["feedbackMs"] > 150:
        errs.append("动画红线: 反馈时长 %sms 超过 150ms" % anim["feedbackMs"])
    audio = theme["audio"]
    if not (0 < audio["volume"] <= 1):
        errs.append("theme.audio.volume 需在 (0, 1]")
    for name, sfx in audio["sfx"].items():
        for k in ("notes", "gap", "attack", "duration"):
            if k not in sfx:
                errs.append("音效 %s 缺少字段 %s" % (name, k))
        for n in sfx.get("notes", []):
            if "freq" not in n or n["freq"] <= 0:
                errs.append("音效 %s 含非法频率" % name)

    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只校验不导出")
    args = ap.parse_args()

    try:
        data = {name: load(name) for name in SOURCES}
    except (ValueError, json.JSONDecodeError) as e:
        print("[FAIL] 读取源表失败: %s" % e)
        return 1

    errs = validate(data)
    if errs:
        print("[FAIL] 配置表校验未通过，共 %d 项:" % len(errs))
        for e in errs:
            print("  - " + e)
        return 1

    print("[OK] 配置表校验通过: 6 张表, %d 关卡, %d 模式, %d 面板字段" %
          (len(data["levels"]["levels"]), len(data["modes"]["modes"]), len(data["panel"]["fields"])))
    if args.check:
        return 0

    payload = {"meta": {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": [s + ".json" for s in SOURCES],
        "generator": "tools/build_config.py"
    }}
    payload.update(data)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, ensure_ascii=False, indent=2)
    OUT.write_text(
        "/* 自动生成文件，请勿手改。源表: config/*.json，导表: tools/build_config.py */\n"
        "window.HanoiConfig = " + body + ";\n",
        encoding="utf-8")
    print("[OK] 已导出 %s (%d bytes)" % (OUT, OUT.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
