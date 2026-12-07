# -*- coding: utf-8 -*-
"""视觉截图：起本地服务，用无头 Chrome 截取主菜单与游戏盘面，供人工核对。"""
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT)))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        for scene in ("menu", "game"):
            url = "http://127.0.0.1:%d/tools/shot.html?scene=%s" % (port, scene)
            out = ROOT / "tools" / ("shot-" + scene + ".png")
            p = subprocess.run([
                CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--force-device-scale-factor=1", "--window-size=500,900",
                "--virtual-time-budget=5000", "--screenshot=" + str(out), url
            ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
            print("%s -> %s (exit %s, %d bytes)" % (scene, out.name, p.returncode,
                                                    out.stat().st_size if out.exists() else 0))
    finally:
        srv.shutdown()


if __name__ == "__main__":
    main()
