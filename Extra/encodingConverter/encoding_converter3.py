# -*- coding: utf-8 -*-
"""GBK / UTF-8 双向转码器（Tkinter 图形界面）

界面布局：上方「输入」区域，下方「输出」区域，输入即时转换。

三种用法
--------
1. 自动识别（默认）：把乱码还原成可读中文，兼容 GBK / UTF-8 两类典型错乱：
      · UTF-8 字节被当成 GBK 解码      ->  "娴嬭瘯" / "杞?鐮?"
      · GBK 字节被当成 latin-1 解码    ->  "×ªÂëÆ÷"
2. 指定源编码 + 目标编码：做真正的字节级转码（UTF-8 <-> GBK <-> GB18030），
   可把结果按目标编码另存为文件。
3. 输出形式：文本 / 十六进制 / 转义 —— 用来"看见"编码差异。

重要概念
--------
UTF-8 和 GBK 都是中文的编码方式，同一段中文在两种编码下**屏幕显示完全一样**，
区别只在字节。因此"UTF-8 转 GBK"之后文本看不出变化是正常的：
要验证结果，请切到「十六进制」视图，或用「另存」导出目标编码的文件。
"""

import queue
import threading
import tkinter as tk
from tkinter import filedialog, ttk

# --------------------------------------------------------------------------
# 一、配色与字体
# --------------------------------------------------------------------------
BG = "#f4f6fa"
CARD = "#ffffff"
BORDER = "#dfe4ec"
FG = "#1f2328"
MUTED = "#6b7280"
ACCENT = "#2f6feb"
ERROR = "#c0392b"
OK = "#1f7a3d"

FONT_TITLE = ("Microsoft YaHei UI", 15, "bold")
FONT_SECTION = ("Microsoft YaHei UI", 11, "bold")
FONT_UI = ("Microsoft YaHei UI", 10)
FONT_HINT = ("Microsoft YaHei UI", 9)
FONT_TEXT = ("Microsoft YaHei UI", 11)
FONT_MONO = ("Consolas", 9)

# --------------------------------------------------------------------------
# 二、编码基础数据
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

SRC_ENCODINGS = ("gbk", "gb18030", "latin-1", "cp1252")   # 取回原始字节时尝试
DST_ENCODINGS = ("utf-8", "gbk", "gb18030")               # 重新解码时尝试

SCORE_SAMPLE_LIMIT = 4096      # 超过此长度的单行，评分改用抽样
MAX_VIEW_BYTES = 65536         # 十六进制视图最多展示的字节数
MAX_ESCAPE_BYTES = 16384       # 转义视图最多展示的字节数


def _build_safe_chars():
    """收集所有「单字符可信度 >= 0」的字符。

    一行文本若完全由这些字符组成，它的每个字符都不带乱码特征，
    自动识别不可能把它改写成更可信的形式 —— 因此可以整行跳过。
    用集合运算（C 级）替代逐字符 Python 评分，长文本才能秒级完成。
    """
    safe = set(chr(c) for c in range(0x20, 0x7F))         # 可见 ASCII
    safe.update("\t\r\n")
    safe.update(HANZI_L1)                                 # 常用 + 次常用汉字
    safe.update(HANZI_L2)
    safe.update(CN_PUNCT)
    safe.update(chr(c) for c in range(0x3000, 0x3040))    # CJK 标点、全角空格
    safe.update(chr(c) for c in range(0xFF00, 0xFFF0))    # 全角符号
    return frozenset(safe)


SAFE_CHARS = _build_safe_chars()

# 除制表符外的控制字符；回车/换行是正常换行符，不算数据损坏
BAD_CONTROLS = frozenset(chr(c) for c in range(0x20) if c not in (0x09, 0x0A, 0x0D))


def _has_bad_control(line):
    """行内是否含真正的控制字符（回车换行除外）。集合交集，C 级速度。"""
    return bool(set(line) & BAD_CONTROLS)


# --------------------------------------------------------------------------
# 三、乱码自动识别
# --------------------------------------------------------------------------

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
    """整行可信度 = 字符平均分。

    超长行改用「头 / 中 / 尾」抽样评分：单行几十万字符时，
    每个候选都全量遍历一轮会让转码时间随长度线性爆炸，
    而乱码特征是均匀分布的，抽样足以做出同样的判断。
    """
    n = len(text)
    if not n:
        return 0.0
    if n > SCORE_SAMPLE_LIMIT:
        seg = SCORE_SAMPLE_LIMIT // 3
        mid = (n - seg) // 2
        text = text[:seg] + text[mid:mid + seg] + text[-seg:]
        n = len(text)
    total = 0.0
    for ch in text:
        total += _char_score(ch)
    return total / n


def _looks_clean(line):
    """快速判断：这一行看起来就已经是正常文本了吗。"""
    return "\ufffd" not in line and _score(line) >= 2.0


def _candidates(line, loose=False):
    """穷举「取回字节 -> 重新解码」的可能路径，逐个产出 (描述, 结果文本)。

    以生成器形式产出、并只用哈希记录已出现的候选，
    这样即使单行非常长，也不会同时持有十几个完整副本导致内存飙升。
    """
    enc_mode = "replace" if loose else "strict"
    dec_mode = "replace" if loose else "strict"

    seen = {hash(line)}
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
            if not cand:
                continue
            key = hash(cand)
            if key in seen:
                continue
            seen.add(key)
            yield ("%s → %s" % (src.upper(), dst.upper()), cand)


def fix_line(line, src_enc=None, dst_enc="utf-8"):
    """修复单行。

    src_enc 为 None  ->  自动识别：在候选路径里挑可信度最高的
    src_enc 非 None  ->  强制「误读还原」：把文本当作 src_enc 字节被 dst_enc 误读的结果
    返回 (结果文本, 命中路径描述, 可信度)
    """
    if not line.strip():
        return line, "", _score(line)

    base = _score(line)

    if src_enc:
        try:
            cand = line.encode(src_enc, "strict").decode(dst_enc, "strict")
            return cand, "%s → %s" % (src_enc.upper(), dst_enc.upper()), _score(cand)
        except (UnicodeError, LookupError):
            return line, "%s → %s（解码失败，已原样保留）" % (
                src_enc.upper(), dst_enc.upper()), base

    if _looks_clean(line):
        return line, "", base

    best_text, best_path, best_score = line, "", base

    # 第一轮：严格解码，完全可逆的还原
    for path, cand in _candidates(line):
        sc = _score(cand)
        if sc > best_score + 0.25:      # 必须明显更可信，防止误伤生僻字文本
            best_text, best_path, best_score = cand, path, sc
            if sc >= 2.9:               # 已接近满分（数字/常用字为 3.0），无需再看
                break
    if best_path:
        return best_text, best_path, best_score

    # 第二轮：原始字节已有丢失（替换符或控制字符），只能尽力还原
    if "\ufffd" in line or _has_bad_control(line):
        for path, cand in _candidates(line, loose=True):
            sc = _score(cand)
            if sc > best_score + 0.5:
                best_text, best_path, best_score = cand, path + "（部分字节已丢失，尽力还原）", sc
        if best_path:
            return best_text, best_path, best_score
        return line, "原文含无法还原的字节，建议用原始文件按正确编码重新读取", base

    return line, "", base


def translate(text, src_mode="自动识别", dst_enc="UTF-8"):
    """自动识别模式：逐行修复乱码。

    返回 (转换结果, 命中的路径列表, 发生变化的行数)

    性能要点：整段文本若完全由可信字符组成，逐行处理的结果必然等于原文，
    直接返回；否则只对「含乱码特征字符」的行做候选还原。
    """
    forced = None
    if src_mode not in ("自动识别", "Auto", "auto", ""):
        forced = src_mode.lower()
    dst = dst_enc.lower()

    if not forced and set(text) <= SAFE_CHARS:      # 快速通道
        return text, [], 0

    out_lines = []
    paths = []
    changed = 0
    for line in text.split("\n"):
        if forced or (line and not set(line) <= SAFE_CHARS):
            fixed, path, _ = fix_line(line, forced, dst)
            out_lines.append(fixed)
            if path and path not in paths:
                paths.append(path)
            if fixed != line:
                changed += 1
        else:
            out_lines.append(line)
    return "\n".join(out_lines), paths, changed


# --------------------------------------------------------------------------
# 四、真正的编码转码（按「输入编码 -> 输出编码」）
# --------------------------------------------------------------------------

def encodable_bad_chars(text, enc):
    """返回文本中无法用 enc 表示的字符列表（按首次出现排序，去重）。"""
    bad = []
    seen = set()
    try:
        text.encode(enc, "strict")
        return []
    except (UnicodeEncodeError, LookupError):
        pass
    for ch in text:
        if ch in seen:
            continue
        seen.add(ch)
        try:
            ch.encode(enc, "strict")
        except (UnicodeEncodeError, LookupError):
            bad.append(ch)
    return bad


def transcode(text, src_enc, dst_enc):
    """把整段文本从「源编码」转成「目标编码」。

    文本在内存里本来就是 Unicode，所以转码的实际动作是：
        校验源编码能否表示这些字符  ->  按目标编码编码成字节
    返回字典：text（目标编码解码回来的文本）、data（目标编码字节）、
              lost（被替换为 ? 的字符数）、bad（目标编码无法表示的字符）、
              src_bad（源编码无法表示的字符）
    """
    try:
        data = text.encode(dst_enc, "replace")
    except LookupError:
        return {"text": text, "data": b"", "lost": 0, "bad": [],
                "src_bad": [], "error": "未知编码 %s" % dst_enc}
    try:
        out = data.decode(dst_enc, "replace")
    except (UnicodeDecodeError, LookupError):
        out = text

    lost = 0
    bad = []
    if out != text:
        bad = encodable_bad_chars(text, dst_enc)
        for ch in bad:
            lost += text.count(ch)

    src_bad = [] if src_enc.lower() == "utf-8" else encodable_bad_chars(text, src_enc)

    return {"text": out, "data": data, "lost": lost, "bad": bad,
            "src_bad": src_bad, "error": None}


def source_note(text):
    """对「这段文本的原编码可能是什么」给出可验证的判断（不含猜测成分）。"""
    bad_gbk = encodable_bad_chars(text, "gbk")
    if bad_gbk:
        shown = " ".join(bad_gbk[:3])
        if len(bad_gbk) > 3:
            shown += " …"
        return ("含 %d 种 GBK 无法表示的字符（%s），源码只能是 UTF-8 系"
                % (len(bad_gbk), shown))
    return "全部字符 UTF-8 与 GBK 均可表示，互转无损"


def to_hex(data, limit=MAX_VIEW_BYTES, per_line=16):
    """字节 -> 十六进制文本（每行 per_line 字节）。"""
    if not data:
        return "（空）"
    view = data[:limit]
    lines = [" ".join("%02X" % b for b in view[i:i + per_line])
             for i in range(0, len(view), per_line)]
    if len(data) > limit:
        lines.append("… 仅显示前 %d 字节，实际共 %d 字节" % (limit, len(data)))
    return "\n".join(lines)


def to_escaped(data, limit=MAX_ESCAPE_BYTES):
    """字节 -> \\xNN 转义文本。"""
    if not data:
        return "（空）"
    view = data[:limit]
    text = "".join("\\x%02x" % b for b in view)
    if len(data) > limit:
        text += "…（仅显示前 %d 字节，实际共 %d 字节）" % (limit, len(data))
    return text


def hex_preview(data, limit=24):
    """字节序列的单行预览，用于状态区。"""
    if not data:
        return "（空）"
    head = " ".join("%02X" % b for b in data[:limit])
    if len(data) > limit:
        head += " …"
    return head


# --------------------------------------------------------------------------
# 五、图形界面
# --------------------------------------------------------------------------
class ConverterApp:
    SRC_CHOICES = ("自动识别", "UTF-8", "GBK", "GB18030")
    DST_CHOICES = ("GBK", "UTF-8", "GB18030")
    VIEW_CHOICES = ("文本", "十六进制", "转义")

    def __init__(self, root):
        self.root = root
        self._job = None
        # 后台转码状态：任务号丢弃过期结果；busy/pending 保证同时只跑一个线程
        self._task_id = 0
        self._busy = False
        self._pending = False
        self._results = queue.Queue()
        self._last_out = None
        self._last_len = 0
        # 当前结果（供切换输出形式、另存文件使用）
        self._result_text = ""
        self._result_data = b""
        self._result_dst = "GBK"
        self._last_view = None

        root.title("GBK / UTF-8 转码器")
        root.geometry("1040x820")
        root.minsize(760, 560)
        root.configure(bg=BG)

        self.var_src = tk.StringVar(value="自动识别")
        self.var_dst = tk.StringVar(value="GBK")
        self.var_view = tk.StringVar(value="文本")

        self._init_style()
        self._build()
        self._bind()
        self._refresh()
        self.root.after(60, self._poll)

    # ---------- 外观 ----------
    def _init_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "TButton", font=FONT_UI, padding=(12, 6), relief="flat",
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
            undo=not readonly, maxundo=50,
        )
        text.grid(row=1, column=0, sticky="nsew")
        if readonly:
            text.configure(state="disabled", bg="#fbfcfd")

        bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        bar.grid(row=1, column=1, sticky="ns")
        text.configure(yscrollcommand=bar.set)
        return frame, text, top

    def _build(self):
        root = self.root

        head = tk.Frame(root, bg=BG)
        head.pack(fill="x", padx=16, pady=(14, 4))
        tk.Label(head, text="GBK / UTF-8 转码器", font=FONT_TITLE,
                 bg=BG, fg=FG).pack(side="left")
        tk.Label(head, text="自动识别乱码 · 双向字节转码 · 以中文和数字为主",
                 font=FONT_HINT, bg=BG, fg=MUTED).pack(
            side="left", padx=(12, 0), pady=(6, 0))

        # 工具栏
        bar = tk.Frame(root, bg=BG)
        bar.pack(fill="x", padx=16, pady=(4, 8))

        tk.Label(bar, text="源编码", font=FONT_UI, bg=BG, fg=FG).pack(side="left")
        ttk.Combobox(bar, textvariable=self.var_src, values=self.SRC_CHOICES,
                     state="readonly", width=9, font=FONT_UI).pack(
            side="left", padx=(6, 14))

        tk.Label(bar, text="目标编码", font=FONT_UI, bg=BG, fg=FG).pack(side="left")
        ttk.Combobox(bar, textvariable=self.var_dst, values=self.DST_CHOICES,
                     state="readonly", width=9, font=FONT_UI).pack(
            side="left", padx=(6, 18))

        ttk.Button(bar, text="清空", width=6, command=self._clear).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="复制", width=6, command=self._copy).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="另存", width=6, command=self._save).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="示例", width=6, command=self._demo).pack(side="left")

        # 状态栏先固定到底部，避免窗口变小时被上方区域挤出
        foot = tk.Frame(root, bg=BG)
        foot.pack(side="bottom", fill="x", padx=16, pady=(2, 10))
        foot.columnconfigure(0, weight=1)
        self.lbl_status = tk.Label(foot, text="", font=FONT_UI,
                                   bg=BG, fg=MUTED, anchor="w")
        self.lbl_status.grid(row=0, column=0, sticky="w")
        self.lbl_count = tk.Label(foot, text="", font=FONT_UI,
                                  bg=BG, fg=MUTED, anchor="e")
        self.lbl_count.grid(row=0, column=1, sticky="e", padx=(12, 0))

        # 上下两个区域
        self.paned = ttk.Panedwindow(root, orient="vertical")
        self.paned.pack(fill="both", expand=True, padx=16, pady=(0, 4))

        f_in, self.txt_in, _ = self._make_pane(
            "输入", "粘贴或输入内容，支持多行；修改即刻转换")
        f_out, self.txt_out, out_top = self._make_pane(
            "输出", "转码结果（只读，可选中复制）", readonly=True)

        # 输出区标题行右侧：显示形式（下拉先打包，才会落在最右边）
        ttk.Combobox(out_top, textvariable=self.var_view, values=self.VIEW_CHOICES,
                     state="readonly", width=8, font=FONT_UI).pack(side="right")
        tk.Label(out_top, text="显示形式", font=FONT_HINT,
                 bg=BG, fg=MUTED).pack(side="right", padx=(0, 6))

        self.lbl_bytes = tk.Label(f_out, text="", font=FONT_MONO,
                                  bg=BG, fg=MUTED, anchor="w", justify="left")
        self.lbl_bytes.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(4, 6))

        self.paned.add(f_in, weight=1)
        self.paned.add(f_out, weight=1)

    def _bind(self):
        self.txt_in.bind("<<Modified>>", self._on_modified)
        self.var_src.trace_add("write", lambda *_: self._schedule())
        self.var_dst.trace_add("write", lambda *_: self._schedule())
        self.var_view.trace_add("write", lambda *_: self._render())

    # ---------- 事件 ----------
    def _on_modified(self, _event=None):
        if not self.txt_in.edit_modified():
            return
        self.txt_in.edit_modified(False)
        self._schedule()

    def _schedule(self):
        if self._job is not None:
            self.root.after_cancel(self._job)
        # 文本越长，合并窗口越大；这里用上次的长度，不再重读全文
        delay = 400 if self._last_len > 50_000 else 120
        self._job = self.root.after(delay, self._refresh)

    # ---------- 转换调度（主线程只调度，计算放后台） ----------
    def _refresh(self):
        self._job = None
        text = self.txt_in.get("1.0", "end-1c")
        self._last_len = len(text)
        src_mode = self.var_src.get()
        dst = self.var_dst.get()

        if not text or text.isspace():      # isspace 是 C 级扫描，不复制字符串
            self._task_id += 1
            self._busy = False
            self._pending = False
            self._last_out = None
            self._result_text = ""
            self._result_data = b""
            self._set_output("")
            self.lbl_bytes.configure(text="")
            self.lbl_status.configure(text="等待输入……", fg=MUTED)
            self.lbl_count.configure(text="")
            return

        if self._busy:
            self._pending = True
            return

        self._task_id += 1
        tid = self._task_id
        self._busy = True
        if len(text) > 200_000:
            self.lbl_status.configure(
                text="文本较长（%d 字符），正在后台处理……" % len(text), fg=MUTED)
        else:
            self.lbl_status.configure(text="正在处理……", fg=MUTED)

        threading.Thread(
            target=self._worker, args=(tid, text, src_mode, dst), daemon=True
        ).start()

    def _worker(self, tid, text, src_mode, dst):
        """后台线程：只做纯计算，绝不触碰控件（Tk 非线程安全）。"""
        try:
            if src_mode == "自动识别":
                fixed, paths, changed = translate(text, "自动识别", dst)
                payload = {
                    "text": fixed,
                    "data": fixed.encode(dst.lower(), "replace"),
                    "lossy": False,
                    "paths": paths,
                    "changed": changed,
                    "mode": "auto",
                }
            else:
                res = transcode(text, src_mode, dst)
                payload = {
                    "text": res["text"],
                    "data": res["data"],
                    "lossy": res["lost"] > 0,
                    "bad": res["bad"],
                    "lost": res["lost"],
                    "src_bad": res["src_bad"],
                    "paths": [],
                    "changed": 0,
                    "mode": "transcode",
                }
            err = None
        except Exception as exc:            # 兜住 MemoryError 等极端情况
            payload, err = None, exc
        self._results.put((tid, text, dst, payload, err))

    def _poll(self):
        """主线程轮询结果，只接受最新任务。"""
        try:
            while True:
                item = self._results.get_nowait()
                if item[0] == self._task_id:
                    self._apply(*item[1:])
        except queue.Empty:
            pass
        self.root.after(60, self._poll)

    def _apply(self, text, dst, payload, err):
        self._busy = False

        if err is not None or payload is None:
            self._set_output("")
            self._last_out = None
            self._result_text = ""
            self._result_data = b""
            self.lbl_bytes.configure(text="")
            self.lbl_status.configure(text="处理失败：%s" % err, fg=ERROR)
            self.lbl_count.configure(text="输入 %d 字符 · 本次未完成" % len(text))
            self._finish_pending()
            return

        self._result_text = payload["text"]
        self._result_data = payload["data"]
        self._result_dst = dst
        self._render()
        self._describe(text, dst, payload)
        self._finish_pending()

    def _finish_pending(self):
        if self._pending:
            self._pending = False
            self._schedule()

    def _render(self):
        """按当前「显示形式」把结果写进输出区。"""
        view = self.var_view.get()
        text = self._result_text
        data = self._result_data

        if view == "十六进制":
            display = to_hex(data)
        elif view == "转义":
            display = to_escaped(data)
        else:
            display = text

        if display != self._last_out:
            self._set_output(display)
            self._last_out = display

        self.lbl_bytes.configure(
            text="字节（%s，共 %d 字节）：%s"
                 % (self._result_dst, len(data), hex_preview(data)))

    def _describe(self, text, dst, payload):
        """状态栏与统计信息。"""
        if payload["mode"] == "auto":
            paths = payload["paths"]
            if paths:
                shown = "  /  ".join(paths[:3])
                if len(paths) > 3:
                    shown += "  …"
                self.lbl_status.configure(
                    text="识别乱码：%s · 修复 %d 行" % (shown, payload["changed"]),
                    fg=ACCENT)
            else:
                self.lbl_status.configure(
                    text="未检出乱码 · %s" % source_note(text), fg=OK)
            self.lbl_count.configure(
                text="%d 字符 · %d 字节（%s）"
                     % (len(payload["text"]), len(payload["data"]), dst))
            return

        # 转码模式
        src = self.var_src.get().upper()
        same = payload["text"] == text
        if payload["lossy"]:
            bad = payload["bad"]
            shown = " ".join(bad[:4])
            if len(bad) > 4:
                shown += " …"
            self.lbl_status.configure(
                text="%s → %s：%d 个字符无法表示，已替换为 ?（%s）"
                     % (src, dst, payload["lost"], shown), fg=ERROR)
        else:
            msg = "%s → %s 转码完成 · 无损" % (src, dst)
            if same:
                msg += " · 显示相同，差异在字节"
            self.lbl_status.configure(text=msg, fg=OK)

        self.lbl_count.configure(
            text="%d 字符 · %d 字节（%s）"
                 % (len(text), len(payload["data"]), dst))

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
        self._task_id += 1
        self._busy = False
        self._pending = False
        self._last_out = None
        self._result_text = ""
        self._result_data = b""
        self._set_output("")
        self.lbl_bytes.configure(text="")
        self.lbl_status.configure(text="等待输入……", fg=MUTED)
        self.lbl_count.configure(text="")

    def _copy(self):
        text = self.txt_out.get("1.0", "end-1c")
        if not text:
            self._toast("输出为空，没有可复制的内容")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self._toast("已复制 %d 个字符到剪贴板" % len(text))

    def _save(self):
        data = self._result_data
        if not data:
            self._toast("没有可保存的内容")
            return
        dst = self._result_dst
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="按 %s 编码保存" % dst,
            defaultextension=".txt",
            initialfile="converted_%s.txt" % dst.lower().replace("-", ""),
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "wb") as fh:
                fh.write(data)
        except OSError as exc:
            self._toast("保存失败：%s" % exc)
            return
        import os
        self._toast("已按 %s 保存 %d 字节：%s"
                    % (dst, len(data), os.path.basename(path)))

    def _demo(self):
        demo = "\n".join([
            "这一段是正常的 UTF-8 中文，转成 GBK 后文本显示不变，差异在字节。",
            "下面两行是乱码，自动识别会把它们还原：",
            "测试 UTF-8 乱码 12345".encode("utf-8").decode("latin-1"),
            "转码器 GBK 乱码 67890".encode("gbk").decode("latin-1"),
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

        self.root.after(1800, restore)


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
