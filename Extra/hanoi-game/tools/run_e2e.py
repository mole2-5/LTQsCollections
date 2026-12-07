# -*- coding: utf-8 -*-
"""浏览器级 e2e 验收：起本地静态服务 -> 无头 Chrome 真实点击 -> 解析 #e2e-result。

运行: python tools/run_e2e.py
不依赖任何第三方库；测试页面位于 tools/，不进入 preview/ 部署目录。
"""
import html
import json
import re
import subprocess
import sys
import threading
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


ASSETS = [
    "ui_icon_undo", "ui_icon_hint", "ui_icon_restart", "ui_icon_menu",
    "ui_icon_sound_on", "ui_icon_sound_off", "ui_icon_close", "ui_icon_share",
    "result_star_active", "result_star_inactive"
]


def check_assets(port):
    """通过 HTTP 验证 10 份 SVG 素材真实可达且内容合法。"""
    ok = True
    for name in ASSETS:
        url = "http://127.0.0.1:%d/preview/assets/svg/%s.svg" % (port, name)
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                body = r.read(256).decode("utf-8", "replace")
                good = r.status == 200 and "<svg" in body
        except Exception:
            good = False
        print("  %s  SVG 资源 %s.svg" % ("PASS " if good else "FAIL ", name))
        ok = ok and good
    return ok


def main():
    if not Path(CHROME).exists():
        print("[FAIL] 未找到 Chrome: " + CHROME)
        return 1
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/tools/e2e.html" % port
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--disable-dev-shm-usage", "--no-first-run", "--hide-scrollbars",
           "--force-device-scale-factor=1", "--window-size=390,844",
           "--virtual-time-budget=12000", "--dump-dom", url]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=150,
                           encoding="utf-8", errors="replace")
        asset_ok = check_assets(port)
    finally:
        srv.shutdown()

    out = p.stdout or ""
    m = re.search(r'<pre id="e2e-result">(.*?)</pre>', out, re.S)
    if not m:
        print("[FAIL] 未捕获 e2e 结果，Chrome 退出码 %s" % p.returncode)
        print("---- stdout 尾部 ----")
        print(out[-2500:])
        print("---- stderr 尾部 ----")
        print((p.stderr or "")[-1500:])
        return 1

    data = json.loads(html.unescape(m.group(1)))
    print("\n浏览器 e2e 验收（无头 Chrome）")
    print("----------------------------------------")
    for r in data["results"]:
        mark = "  PASS  " if r["ok"] else "  FAIL  "
        extra = ("  -> " + r["err"]) if r.get("err") else ""
        print(mark + r["name"] + extra)
    print("----------------------------------------")
    print("  框架自检: %s" % ("PASS" if data["framework"]["ok"] else "FAIL"))
    print("  运行时错误: %d" % len(data["errors"]))
    for e in data["errors"][:5]:
        print("    [%s] %s %s" % (e["t"], e["type"], e["msg"][:120]))
    print("  布局测量: " + json.dumps(data.get("layout"), ensure_ascii=False))
    print("  图标加载诊断: " + json.dumps(data.get("iconDiag", []), ensure_ascii=False))
    total = len(data["results"])
    passed = sum(1 for r in data["results"] if r["ok"])
    print("  结果: %d/%d 通过，SVG 素材 %s" % (passed, total, "全部可达" if asset_ok else "有缺失"))
    return 0 if (data["ok"] and asset_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
