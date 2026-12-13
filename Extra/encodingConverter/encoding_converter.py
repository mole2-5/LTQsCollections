# -*- coding: utf-8 -*-
"""GBK / UTF-8 双向转码器（Tkinter 图形界面）

界面布局：上方「输入」区域，下方「输出」区域，输入即时转换。

核心能力
--------
1. 自动识别：判断输入文本当前处于哪种编码状态，并把乱码还原成可读的中文 + 数字。
   可以修复的两类典型错乱：
       · UTF-8 字节被当成 GBK 解码    ->  "æµ‹è¯•" / "娴嬭瘯" 之类
       · GBK 字节被当成拉丁系编码解码 ->  "×ªÂëÆ÷" 之类
2. 手动模式：在工具栏指定「源编码」和「目标编码」（UTF-8 / GBK / GB18030），
   执行严格的双向转码。
3. 输出区展示还原后的文本，底部给出该文本在目标编码下的字节序列，便于核对。

作者说明：无第三方依赖，只用标准库 tkinter。
"""

import tkinter as tk
from tkinter import ttk

# --------------------------------------------------------------------------
# 一、通用配色与字体
# --------------------------------------------------------------------------
BG = "#f4f6fa"
CARD = "#ffffff"
BORDER = "#dfe4ec"
FG = "#1f2328"
MUTED = "#6b7280"
ACCENT = "#2f6feb"

FONT_TITLE = ("Microsoft YaHei UI", 15, "bold")
FONT_SECTION = ("Microsoft YaHei UI", 11, "bold")
FONT_UI = ("Microsoft YaHei UI", 10)
FONT_HINT = ("Microsoft YaHei UI", 9)
FONT_TEXT = ("Microsoft YaHei UI", 11)
FONT_MONO = ("Consolas", 9)

# --------------------------------------------------------------------------
# 二、编码识别与转码核心逻辑（与界面无关，可单独复用）
# --------------------------------------------------------------------------

def _build_hanzi_levels():
    """从 GB2312 字库自动提取常用汉字等级。

    GB2312 一级字库（16~55 区）是按拼音排列的最常用 3755 字，
    二级字库（56~87 区）为次常用 3008 字。
    判据：乱码还原后基本都是常用字；而乱码本身往往落在 GBK 扩展区的生僻字上。
    """
    level1, level2 = set(), set()
    for b1 in range(0xB0, 0xF8):
        for b2 in range(0xA1, 0xFF):
            try:
                ch = bytes((b1, b2)).decode("gb2312")
            except UnicodeDecodeError:
                continue
            (level1 if b1 <= 0xD7 else level2).add(ch)
    return frozenset(level1), frozenset(level2)


HANZI_L1, HANZI_L2 = _build_hanzi_levels()

# 中文标点（乱码文本里几乎不会出现，正常中文里很常见）
CN_PUNCT = frozenset("，。、；：？！“”‘’（）《》【】〈〉…—～·￥％＋－×÷＝　")

# 候选还原路径中尝试的「取回原始字节」编码
SRC_ENCODINGS = ("gbk", "gb18030", "latin-1", "cp1252")
# 候选还原路径中尝试的「重新解码」编码
DST_ENCODINGS = ("utf-8", "gbk", "gb18030")


def _char_score(ch):
    """给单个字符打可信度分：越像正常中文/数字，分越高。"""
    o = ord(ch)
    if ch in "\n\r\t":
        return 2.0
    if ch.isdigit():
        return 3.0
    if "a" <= ch <= "z" or "A" <= ch <= "Z":
        return 2.0
    if ch == "\ufffd":                      # 替换字符：信息已丢失
        return -10.0
    if o < 0x20:                            # 其它控制字符
        return -8.0
    if o == 0x7F:
        return -6.0
    if 0x4E00 <= o <= 0x9FFF:               # CJK 统一表意文字
        if ch in HANZI_L1:                  # 最常用字
            return 3.0
        if ch in HANZI_L2:                  # 次常用字
            return 1.0
        return -1.0                         # 生僻 / GBK 扩展区，乱码高发区
    if ch in CN_PUNCT:
        return 2.0
    if o < 0x7F:                            # 其它可见 ASCII
        return 1.0
    if 0xFF00 <= o <= 0xFFEF:               # 全角符号
        return 2.0
    if 0x3000 <= o <= 0x303F:               # CJK 标点区
        return 2.0
    if 0xE000 <= o <= 0xF8FF:               # 私有使用区
        return -6.0
    if 0x0080 <= o <= 0x024F:               # 拉丁扩展：mojibake 的典型特征
        return -4.0
    if 0x0370 <= o <= 0x04FF:               # 希腊 / 西里尔
        return -3.0
    if 0x2000 <= o <= 0x206F:               # 通用标点、零宽字符等
        return -2.0
    if 0x2100 <= o <= 0x25FF:               # 符号区（乱码常落在这一带）
        return -3.0
    return -1.0


def _score(text):
    """整行可信度 = 字符平均分。"""
    if not text:
        return 0.0
    total = 0.0
    for ch in text:
        total += _char_score(ch)
    return total / len(text)


def _looks_clean(line):
    """快速判断：这一行看起来就已经是正常文本了吗。"""
    return "\ufffd" not in line and _score(line) >= 2.0


def _candidates(line, loose=False):
    """穷举「取回字节 -> 重新解码」的可能路径，返回 (描述, 结果文本) 列表。

    loose=True 时允许有损处理（用 ? 和 替代无法映射的字符），
    用于原始字节已经丢失、只能尽力还原的场合。
    """
    enc_mode = "replace" if loose else "strict"
    dec_mode = "replace" if loose else "strict"

    results = []
    seen = {line}
    raw_list = []
    for src in SRC_ENCODINGS:
        try:
            raw_list.append((src, line.encode(src, enc_mode)))
        except (UnicodeEncodeError, LookupError):
            continue
    for src, raw in raw_list:
        for dst in DST_ENCODINGS:
            if dst == src:
                continue
            try:
                cand = raw.decode(dst, dec_mode)
            except (UnicodeDecodeError, LookupError):
                continue
            if not cand or cand in seen:
                continue
            seen.add(cand)
            results.append(("%s → %s" % (src.upper(), dst.upper()), cand))
    return results


def fix_line(line, src_enc=None, dst_enc="utf-8"):
    """修复单行。

    src_enc 为 None  ->  自动识别模式：在所有候选路径里挑可信度最高的
    src_enc 非 None  ->  强制模式：严格按 src_enc -> dst_enc 转码
    返回 (结果文本, 命中路径描述, 可信度)
    """
    if not line.strip():
        return line, "", _score(line)

    base = _score(line)

    # 强制模式：不做猜测，直接按用户指定的编码走一遍
    if src_enc:
        try:
            cand = line.encode(src_enc, "strict").decode(dst_enc, "strict")
            return cand, "%s → %s" % (src_enc.upper(), dst_enc.upper()), _score(cand)
        except (UnicodeError, LookupError):
            return line, "%s → %s（解码失败，已原样保留）" % (
                src_enc.upper(), dst_enc.upper()), base

    # 自动模式：已经正常就不动它，避免把正确文本改坏
    if _looks_clean(line):
        return line, "", base

    best_text, best_path, best_score = line, "", base

    # 第一轮：严格解码，完全可逆的还原
    for path, cand in _candidates(line):
        sc = _score(cand)
        # 必须明显更可信才替换，防止误伤生僻字文本
        if sc > best_score + 0.25:
            best_text, best_path, best_score = cand, path, sc
    if best_path:
        return best_text, best_path, best_score

    # 第二轮：原始字节已有丢失（出现 替换符），只能尽力还原
    if "\ufffd" in line or any(ord(c) < 0x20 and c not in "\t" for c in line):
        for path, cand in _candidates(line, loose=True):
            sc = _score(cand)
            if sc > best_score + 0.5:
                best_text, best_path, best_score = cand, path + "（部分字节已丢失，尽力还原）", sc
        if best_path:
            return best_text, best_path, best_score
        return line, "原文含无法还原的字节，建议用原始文件按正确编码重新读取", base

    return line, "", base


def translate(text, src_mode="自动识别", dst_enc="UTF-8"):
    """逐行转码整段文本。

    返回 (转换结果, 命中的路径列表, 发生变化的行数)
    """
    forced = None
    if src_mode not in ("自动识别", "Auto", "auto", ""):
        forced = src_mode.lower()
    dst = dst_enc.lower()

    out_lines = []
    paths = []
    changed = 0
    for line in text.split("\n"):
        fixed, path, _ = fix_line(line, forced, dst)
        out_lines.append(fixed)
        if path and path not in paths:
            paths.append(path)
        if fixed != line:
            changed += 1
    return "\n".join(out_lines), paths, changed


def hex_preview(data, limit=36):
    """把字节序列转成可读的十六进制预览。"""
    if not data:
        return "（空）"
    head = " ".join("%02X" % b for b in data[:limit])
    if len(data) > limit:
        head += " …"
    return "%s（共 %d 字节）" % (head, len(data))


# --------------------------------------------------------------------------
# 三、图形界面
# --------------------------------------------------------------------------
class ConverterApp:
    SRC_CHOICES = ("自动识别", "GBK", "UTF-8", "GB18030")
    DST_CHOICES = ("UTF-8", "GBK", "GB18030")

    def __init__(self, root):
        self.root = root
        self._job = None

        root.title("GBK / UTF-8 转码器")
        root.geometry("960x800")
        root.minsize(700, 540)
        root.configure(bg=BG)

        self.var_src = tk.StringVar(value="自动识别")
        self.var_dst = tk.StringVar(value="UTF-8")

        self._init_style()
        self._build()
        self._bind()
        self._refresh()

    # ---------- 外观 ----------
    def _init_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "TButton", font=FONT_UI, padding=(14, 6), relief="flat",
            background="#ffffff", foreground=FG,
            bordercolor=BORDER, lightcolor="#ffffff", darkcolor="#ffffff",
        )
        style.map(
            "TButton",
            background=[("active", "#e8efff"), ("pressed", "#dbe6ff")],
            foreground=[("disabled", MUTED)],
        )
        style.configure("TCombobox", padding=(6, 4), arrowsize=14)
        style.map("TCombobox", fieldbackground=[("readonly", "#ffffff")])
        style.configure("TPanedwindow", background=BG)

    def _make_pane(self, title, hint, readonly=False):
        frame = tk.Frame(self.paned, bg=BG)
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        top = tk.Frame(frame, bg=BG)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(8, 4))
        tk.Label(top, text=title, font=FONT_SECTION, bg=BG, fg=ACCENT).pack(side="left")
        tk.Label(top, text=hint, font=FONT_HINT, bg=BG, fg=MUTED).pack(
            side="left", padx=(10, 0), pady=(2, 0))

        text = tk.Text(
            frame, height=8, wrap="word", font=FONT_TEXT,
            bg=CARD, fg=FG, insertbackground=ACCENT,
            relief="flat", highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=ACCENT,
            padx=12, pady=10, spacing1=2, spacing3=2,
            undo=not readonly,
        )
        text.grid(row=1, column=0, sticky="nsew")
        if readonly:
            text.configure(state="disabled", bg="#fbfcfd")

        bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        bar.grid(row=1, column=1, sticky="ns")
        text.configure(yscrollcommand=bar.set)
        return frame, text

    def _build(self):
        root = self.root

        # 标题栏
        head = tk.Frame(root, bg=BG)
        head.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head, text="GBK / UTF-8 转码器", font=FONT_TITLE,
                 bg=BG, fg=FG).pack(side="left")
        tk.Label(head, text="自动识别编码 · 双向互转 · 以中文和数字为主",
                 font=FONT_HINT, bg=BG, fg=MUTED).pack(
            side="left", padx=(12, 0), pady=(6, 0))

        # 工具栏
        bar = tk.Frame(root, bg=BG)
        bar.pack(fill="x", padx=16, pady=(4, 8))

        tk.Label(bar, text="源编码", font=FONT_UI, bg=BG, fg=FG).pack(side="left")
        ttk.Combobox(bar, textvariable=self.var_src, values=self.SRC_CHOICES,
                     state="readonly", width=10, font=FONT_UI).pack(
            side="left", padx=(6, 16))

        tk.Label(bar, text="目标编码", font=FONT_UI, bg=BG, fg=FG).pack(side="left")
        ttk.Combobox(bar, textvariable=self.var_dst, values=self.DST_CHOICES,
                     state="readonly", width=10, font=FONT_UI).pack(
            side="left", padx=(6, 18))

        ttk.Button(bar, text="清空", command=self._clear).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="复制输出", command=self._copy).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="示例", command=self._demo).pack(side="left")

        # 状态栏（先固定到底部，避免窗口变小时被上方区域挤出）
        foot = tk.Frame(root, bg=BG)
        foot.pack(side="bottom", fill="x", padx=16, pady=(2, 10))
        self.lbl_status = tk.Label(foot, text="", font=FONT_UI,
                                   bg=BG, fg=MUTED, anchor="w")
        self.lbl_status.pack(side="left")
        self.lbl_count = tk.Label(foot, text="", font=FONT_UI,
                                  bg=BG, fg=MUTED, anchor="e")
        self.lbl_count.pack(side="right")

        # 上下两个区域：输入 / 输出
        self.paned = ttk.Panedwindow(root, orient="vertical")
        self.paned.pack(fill="both", expand=True, padx=16, pady=(0, 4))

        f_in, self.txt_in = self._make_pane(
            "输入", "粘贴或输入待转码的内容，支持多行；修改即刻转换")
        f_out, self.txt_out = self._make_pane(
            "输出", "转码结果（只读，可选中后 Ctrl+C 复制）", readonly=True)

        self.lbl_bytes = tk.Label(f_out, text="", font=FONT_MONO,
                                  bg=BG, fg=MUTED, anchor="w", justify="left")
        self.lbl_bytes.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(4, 6))

        self.paned.add(f_in, weight=1)
        self.paned.add(f_out, weight=1)

    def _bind(self):
        self.txt_in.bind("<<Modified>>", self._on_modified)
        self.var_src.trace_add("write", lambda *_: self._schedule())
        self.var_dst.trace_add("write", lambda *_: self._schedule())

    # ---------- 事件 ----------
    def _on_modified(self, _event=None):
        if not self.txt_in.edit_modified():
            return
        self.txt_in.edit_modified(False)
        self._schedule()

    def _schedule(self):
        if self._job is not None:
            self.root.after_cancel(self._job)
        self._job = self.root.after(90, self._refresh)

    # ---------- 转换 ----------
    def _refresh(self):
        self._job = None
        text = self.txt_in.get("1.0", "end-1c")
        src_mode = self.var_src.get()
        dst = self.var_dst.get()

        if not text.strip():
            self._set_output("")
            self.lbl_bytes.configure(text="")
            self.lbl_status.configure(text="等待输入……", fg=MUTED)
            self.lbl_count.configure(text="")
            return

        out, paths, changed = translate(text, src_mode, dst)
        self._set_output(out)

        try:
            raw = out.encode(dst.lower(), "replace")
            self.lbl_bytes.configure(
                text="字节视图（%s）: %s" % (dst.upper(), hex_preview(raw)))
        except LookupError:
            self.lbl_bytes.configure(text="")

        if paths:
            shown = "  /  ".join(paths[:3])
            if len(paths) > 3:
                shown += "  …"
            self.lbl_status.configure(text="识别并转码： " + shown, fg=ACCENT)
        else:
            self.lbl_status.configure(
                text="未检测到编码错乱，文本已按原样输出", fg=MUTED)

        self.lbl_count.configure(
            text="输入 %d 字符 · 输出 %d 字符 · 变化 %d 行" %
                 (len(text), len(out), changed))

    def _set_output(self, text):
        self.txt_out.configure(state="normal")
        self.txt_out.delete("1.0", "end")
        if text:
            self.txt_out.insert("1.0", text)
        self.txt_out.configure(state="disabled")

    # ---------- 按钮 ----------
    def _clear(self):
        self.txt_in.delete("1.0", "end")
        self.txt_in.edit_modified(False)
        self._refresh()

    def _copy(self):
        text = self.txt_out.get("1.0", "end-1c")
        if not text:
            self._toast("输出为空，没有可复制的内容")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self._toast("已复制 %d 个字符到剪贴板" % len(text))

    def _demo(self):
        # 用 latin-1 误读生成乱码，保证完全可逆，方便演示自动识别
        demo = "\n".join([
            "测试 UTF-8 乱码 12345".encode("utf-8").decode("latin-1"),
            "转码器 GBK 乱码 67890".encode("gbk").decode("latin-1"),
            "正常中文 normal 2026 应当原样保留",
        ])
        self.txt_in.delete("1.0", "end")
        self.txt_in.insert("1.0", demo)
        self.txt_in.edit_modified(False)
        self._schedule()

    def _toast(self, msg):
        prev_text = self.lbl_status.cget("text")
        prev_fg = self.lbl_status.cget("fg")
        self.lbl_status.configure(text=msg, fg=ACCENT)

        def restore():
            try:
                self.lbl_status.configure(text=prev_text, fg=prev_fg)
            except tk.TclError:
                pass

        self.root.after(1600, restore)


def main():
    try:  # 高 DPI 屏幕下字体更清晰
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    root = tk.Tk()
    ConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
