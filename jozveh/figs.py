"""Inline SVG figures for the booklet (all labels kept simple; drawn LTR)."""
import itertools

_ids = itertools.count(1)

BLUE = "#34507f"
FILL = "#eef4fd"
RED = "#c0392b"
GREEN = "#1d7a4c"
GREY = "#f3f5f9"


class S:
    def __init__(self, w, h, cap=None):
        self.w, self.h, self.cap = w, h, cap
        self.id = f"f{next(_ids)}"
        self.el = []

    def marker(self, color):
        return f"{self.id}{color.strip('#')}"

    def rect(self, x, y, w, h, fill=FILL, stroke=BLUE, rx=5, sw=1.4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def text(self, x, y, t, size=13, anchor="middle", color="#1d2433", weight=400, family="Vazirmatn", rot=None):
        tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ""
        self.el.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" '
            f'font-weight="{weight}" font-family="{family}" dominant-baseline="middle"{tr}>{t}</text>'
        )

    def box(self, x, y, w, h, label, size=13, fill=FILL, stroke=BLUE, weight=500, color="#1d2433", sub=None):
        self.rect(x, y, w, h, fill, stroke)
        if sub:
            self.text(x + w / 2, y + h / 2 - 7, label, size, weight=weight, color=color)
            self.text(x + w / 2, y + h / 2 + 10, sub, size - 3, color="#5b6475")
        else:
            self.text(x + w / 2, y + h / 2 + 1, label, size, weight=weight, color=color)

    def line(self, pts, color=BLUE, sw=1.6, end=True, start=False, dash=None):
        mid = self.marker(color)
        p = " ".join(f"{x},{y}" for x, y in pts)
        me = f' marker-end="url(#{mid})"' if end else ""
        ms = f' marker-start="url(#{mid}s)"' if start else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}"{me}{ms}{d}/>')
        self._need = getattr(self, "_need", set())
        self._need.add(color)

    def arrow(self, x1, y1, x2, y2, **kw):
        self.line([(x1, y1), (x2, y2)], **kw)

    def fat(self, x1, y1, x2, y2, color="#c9d6ea", stroke=BLUE, both=True, w=14):
        """Fat double arrow (bus)."""
        import math

        ang = math.atan2(y2 - y1, x2 - x1)
        L = math.hypot(x2 - x1, y2 - y1)
        hw, hl = w / 2, 12
        pts = []
        if both:
            shape = [(0, 0), (hl, -hw - 5), (hl, -hw), (L - hl, -hw), (L - hl, -hw - 5), (L, 0),
                     (L - hl, hw + 5), (L - hl, hw), (hl, hw), (hl, hw + 5)]
        else:
            shape = [(0, -hw), (L - hl, -hw), (L - hl, -hw - 5), (L, 0), (L - hl, hw + 5), (L - hl, hw), (0, hw)]
        for px, py in shape:
            pts.append((x1 + px * math.cos(ang) - py * math.sin(ang), y1 + px * math.sin(ang) + py * math.cos(ang)))
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.el.append(f'<polygon points="{p}" fill="{color}" stroke="{stroke}" stroke-width="1.1"/>')

    def raw(self, s):
        self.el.append(s)

    def svg(self):
        defs = ""
        for c in getattr(self, "_need", set()):
            mid = self.marker(c)
            defs += (
                f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                f'<marker id="{mid}s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            )
        s = (
            f'<svg viewBox="0 0 {self.w} {self.h}" width="{self.w}" xmlns="http://www.w3.org/2000/svg" direction="ltr">'
            f"<defs>{defs}</defs>" + "".join(self.el) + "</svg>"
        )
        cap = f"<figcaption>{self.cap}</figcaption>" if self.cap else ""
        return f"<figure>{s}{cap}</figure>"


# ------------------------------------------------------------------ chapter 1
def vonneumann():
    s = S(520, 230, "شکل: ساختار کامپیوتر با برنامهٔ ذخیره‌شده (مدل فون‌نویمان)")
    s.rect(130, 10, 260, 210, GREY, "#8892a6")
    s.text(260, 205, "COMPUTER", 12, weight=700, color="#5b6475")
    s.box(200, 22, 120, 44, "MEMORY", 13, fill="#fff3c4", stroke="#b38f00", weight=700)
    s.rect(150, 96, 220, 92, "#fde0d6", "#b5523b")
    s.text(260, 110, "CPU", 13, weight=700)
    s.box(160, 124, 95, 52, "CONTROL UNIT", 11, fill="#c9f0c4", stroke="#3c8a34", weight=700)
    s.box(265, 124, 95, 52, "ALU", 12, fill="#c9f0c4", stroke="#3c8a34", weight=700, sub="Arithmetic/Logic")
    s.arrow(245, 66, 245, 96)
    s.arrow(275, 96, 275, 66)
    s.box(20, 126, 80, 40, "INPUT", 12, fill="#eee", stroke="#777")
    s.box(420, 126, 80, 40, "OUTPUT", 12, fill="#eee", stroke="#777")
    s.arrow(100, 146, 150, 146)
    s.arrow(370, 146, 420, 146)
    return s.svg()


def _flynn_base(s, cu_y):
    s.box(20, cu_y, 70, 46, "CU", 16)


def sisd():
    s = S(460, 150, "SISD: یک جریان دستور و یک جریان داده (همان ساختار پایهٔ فون‌نویمان)")
    s.box(20, 30, 80, 50, "CU", 17)
    s.box(190, 30, 80, 50, "PU", 17)
    s.box(360, 30, 80, 50, "MU", 17)
    s.arrow(100, 55, 190, 55, color=RED)
    s.text(145, 45, "IS", 11, color=RED, weight=700)
    s.line([(270, 55), (360, 55)], color=GREEN, start=True)
    s.text(315, 45, "DS", 11, color=GREEN, weight=700)
    s.line([(400, 80), (400, 115), (60, 115), (60, 80)], color=RED)
    s.text(230, 128, "IS", 11, color=RED, weight=700)
    return s.svg()


def simd():
    s = S(460, 230, "SIMD: یک جریان دستور، چند جریان داده (پردازنده‌های برداری و بیشتر ابررایانه‌های اولیه)")
    s.box(20, 85, 80, 50, "CU", 17)
    ys = [20, 80, 160]
    for i, y in enumerate(ys):
        lab = ["PU₁", "PU₂", "PUₙ"][i]
        s.box(200, y, 70, 42, lab, 15)
        s.line([(150, 110), (150, y + 21), (200, y + 21)], color=RED)
        s.line([(270, y + 21), (340, y + 21)], color=GREEN, start=True)
        s.text(305, y + 11, ["DS₁", "DS₂", "DSₙ"][i], 10, color=GREEN, weight=700)
    s.text(235, 140, "⋮", 18)
    s.arrow(100, 110, 150, 110, color=RED, end=False)
    s.text(125, 100, "IS", 11, color=RED, weight=700)
    s.box(340, 15, 80, 195, "MU", 17)
    s.line([(380, 210), (380, 222), (60, 222), (60, 135)], color=RED)
    return s.svg()


def misd():
    s = S(480, 250, "MISD: چند جریان دستور روی یک جریان داده (ساختارهای خط لوله‌ای / آرایه‌های سیستولیک)")
    s.box(20, 95, 80, 50, "CU", 17)
    s.rect(190, 15, 110, 200, GREY, "#9aa3b5")
    s.text(285, 160, "PU", 14, weight=700)
    ys = [30, 90, 165]
    labs = ["Sub PU₁", "Sub PU₂", "Sub PUₘ"]
    for i, y in enumerate(ys):
        s.box(205, y, 70, 38, labs[i], 11)
        s.line([(140, 120), (140, y + 19), (205, y + 19)], color=RED)
        s.text(172, y + 9, ["IS₁", "IS₂", "ISₘ"][i], 10, color=RED, weight=700)
    s.arrow(240, 68, 240, 90, color=GREEN)
    s.arrow(240, 128, 240, 150, color=GREEN)
    s.text(240, 140, "⋮", 14)
    s.arrow(100, 120, 140, 120, color=RED, end=False)
    s.box(370, 80, 80, 80, "MU", 17)
    s.line([(410, 80), (410, 8), (240, 8), (240, 30)], color=GREEN)
    s.line([(240, 203), (240, 225), (420, 225), (420, 160)], color=GREEN)
    s.text(330, 18, "DS", 10, color=GREEN, weight=700)
    s.line([(395, 160), (395, 240), (60, 240), (60, 145)], color=RED)
    return s.svg()


def mimd():
    s = S(500, 250, "MIMD: چند جریان دستور و چند جریان داده (چندکامپیوتری؛ تقریباً همهٔ ابررایانه‌های امروزی)")
    ys = [15, 75, 165]
    for i, y in enumerate(ys):
        k = ["₁", "₂", "ₙ"][i]
        s.rect(60, y - 5, 420, 52, "#eef8e8", "#b7d9a8")
        s.box(80, y, 60, 42, "CU" + k, 14)
        s.box(190, y, 60, 42, "PU" + k, 14)
        s.box(300, y, 70, 42, "Sub MU" + k, 11, fill="#dde3ec")
        s.text(430, y + 21, "Computer" + k, 12, color=GREEN, weight=700)
        s.arrow(140, y + 21, 190, y + 21, color=RED)
        s.line([(250, y + 21), (300, y + 21)], color=GREEN, start=True)
        s.line([(335, y + 42), (335, 230 - 4 * i), (30 + 10 * i, 230 - 4 * i), (30 + 10 * i, y + 21), (80, y + 21)], color=RED, sw=1.2)
    s.text(110, 140, "⋮", 18)
    s.text(220, 140, "⋮", 18)
    s.text(335, 140, "⋮", 18)
    return s.svg()


# ------------------------------------------------------------------ chapter 2
def computer_system():
    s = S(440, 230, "شکل: اجزای اصلی یک سیستم کامپیوتری در مدل فون‌نویمان")
    s.rect(30, 15, 140, 120, "#fff", BLUE)
    s.text(100, 32, "CPU", 14, weight=700)
    s.box(45, 50, 50, 70, "CU", 13)
    s.box(105, 50, 50, 70, "ALU", 13)
    s.box(270, 25, 130, 100, "Main Memory", 14, weight=700)
    s.fat(172, 75, 268, 75)
    s.box(70, 180, 330, 40, "Input / Output (I/O) Devices", 13, weight=700)
    s.fat(100, 137, 100, 178)
    s.fat(335, 127, 335, 178)
    return s.svg()


def memory_generic():
    s = S(470, 260, "شکل: دسترسی به حافظه از طریق MAR، رمزگشا (Decoder) و MBR")
    s.rect(30, 90, 34, 80, "#fff", BLUE)
    s.text(47, 185, "MAR", 12, weight=700)
    s.fat(66, 130, 120, 130, both=False)
    s.raw(f'<polygon points="122,40 152,55 152,205 122,220" fill="{FILL}" stroke="{BLUE}" stroke-width="1.4"/>')
    s.text(137, 130, "DECODER", 11, weight=700, rot=90)
    rows = [("0", 50), ("1", 70), ("M-2", 180), ("M-1", 200)]
    s.rect(230, 40, 110, 170, "#fff", BLUE, rx=0)
    for lab, y in rows:
        s.arrow(152, y, 230, y, sw=1)
        s.text(190, y - 7, lab, 9.5, color="#1f5fbf")
        s.raw(f'<line x1="230" y1="{y+10}" x2="340" y2="{y+10}" stroke="{BLUE}" stroke-width="1"/>')
    s.text(285, 125, "⋮", 18)
    s.arrow(400, 90, 342, 90)
    s.text(420, 90, "read", 11, anchor="start")
    s.arrow(400, 140, 342, 140)
    s.text(420, 140, "write", 11, anchor="start")
    s.fat(285, 212, 285, 236)
    s.rect(235, 238, 100, 18, "#fff", BLUE, rx=2)
    s.text(375, 247, "MBR", 12, weight=700)
    return s.svg()


def mem16(contents, mar=None, mbr=None, hl=None, cap=None, op=None):
    """16x16 memory with MAR (4 bits) / 4x16 decoder / MBR (16 bits)."""
    s = S(470, 330, cap)
    s.text(60, 45, "MAR", 12, weight=700)
    s.text(60, 60, "(4 bits)", 10, color="#5b6475")
    s.rect(45, 75, 30, 70, "#fff", BLUE)
    if mar is not None:
        s.text(60, 110, str(mar), 13, color=RED, weight=700)
    s.arrow(75, 110, 125, 110)
    s.text(100, 100, "4", 10)
    s.raw(f'<polygon points="125,20 160,38 160,292 125,310" fill="{FILL}" stroke="{BLUE}" stroke-width="1.4"/>')
    s.text(143, 165, "4x16 DECODER", 11, weight=700, rot=90)
    y0, rh = 30, 16.5
    for i in range(16):
        y = y0 + i * rh
        s.raw(f'<line x1="160" y1="{y+rh/2}" x2="250" y2="{y+rh/2}" stroke="{BLUE}" stroke-width=".8"/>')
        s.text(205, y + rh / 2 - 1, str(i), 10, color="#1f5fbf")
        fill = "#ffe3dc" if hl == i else "#fff"
        s.rect(250, y, 100, rh, fill, BLUE, rx=0, sw=1)
        s.text(300, y + rh / 2 + 1, str(contents[i]), 11, color=RED if hl == i else GREEN, weight=700 if hl == i else 400)
    s.arrow(410, 140, 352, 140)
    s.text(415, 140, "Read", 11, anchor="start", weight=700 if op == "r" else 400, color=RED if op == "r" else "#1d2433")
    s.arrow(410, 185, 352, 185)
    s.text(415, 185, "Write", 11, anchor="start", weight=700 if op == "w" else 400, color=RED if op == "w" else "#1d2433")
    s.line([(300, 295), (300, 300)], end=False)
    s.arrow(300, 297, 300, 302, start=True)
    s.rect(250, 304, 100, 20, "#fff", BLUE, rx=2)
    if mbr is not None:
        s.text(300, 314, str(mbr), 12, color=RED, weight=700)
    s.text(410, 314, "MBR (16 bits)", 10.5)
    return s.svg()


def banks(title_cap, cells=None, mark=None):
    """4-bank byte-addressable memory, 32-bit word, MAR 16 bits."""
    s = S(560, 270, title_cap)
    s.rect(28, 40, 26, 170, "#cfe8b8", "#5a8f3a", rx=2)
    s.text(41, 20, "MAR", 12, color=GREEN, weight=700)
    s.text(41, 32, "(16 bits)", 9.5, color=GREEN)
    s.raw('<line x1="28" y1="185" x2="54" y2="185" stroke="#5a8f3a" stroke-width="1.4"/>')
    s.arrow(54, 110, 100, 110)
    s.text(78, 95, "14 MSBs", 9.5)
    s.raw(f'<polygon points="100,45 125,58 125,200 100,213" fill="{FILL}" stroke="{BLUE}" stroke-width="1.3"/>')
    s.text(112, 130, "14-DEC", 10, weight=700, rot=90)
    s.line([(54, 197), (80, 197), (80, 232)], color="#5a8f3a")
    s.text(85, 240, "2 LSBs → Bank Select (00,01,10,11)", 9.5, anchor="start")
    rows_y = [60, 78, 96, 175]
    for b in range(4):
        x = 150 + b * 95
        s.text(x + 37, 45, f"Bank {b}", 11, weight=700)
        s.rect(x, 52, 75, 140, "#fff", BLUE, rx=0, sw=1.1)
        for r, y in enumerate(rows_y):
            s.raw(f'<line x1="{x}" y1="{y+9}" x2="{x+75}" y2="{y+9}" stroke="{BLUE}" stroke-width=".7"/>')
            if cells:
                lab = cells[r][b]
            else:
                lab = ["0", "4", "8", "2¹⁶-4"][r]
                lab = str(int(lab) + b) if r < 3 else f"2¹⁶-{4-b}"
            col = "#1f5fbf"
            if mark and (r, b) in mark:
                s.rect(x + 1, y - 8, 73, 17, "#ffe3dc", "none", rx=0)
                col = RED
            s.text(x + 37, y + 1, lab, 10, color=col, weight=700 if mark and (r, b) in mark else 400)
        s.text(x + 37, 140, "⋮", 14)
        s.line([(x + 37, 192), (x + 37, 212)], start=True)
        s.rect(x + 7, 214, 60, 16, "#cfe8b8", "#5a8f3a", rx=1)
    for r, y in enumerate(rows_y):
        s.arrow(125, y, 150, y, sw=0.8)
    s.text(530, 60, "Word 0", 9.5)
    s.text(530, 78, "Word 1", 9.5)
    s.text(530, 96, "Word 2", 9.5)
    s.text(530, 175, "Word 2¹⁴-1", 9.5)
    s.text(340, 250, "MBR (32 bits)", 11, color=GREEN, weight=700)
    return s.svg()


def internal_paths():
    s = S(420, 250, "شکل: مسیرهای داخلی ماشین")
    s.rect(40, 30, 130, 140, "#fff", BLUE)
    s.text(105, 20, "CPU", 13, weight=700)
    s.box(55, 45, 80, 40, "ALU", 13)
    s.box(55, 115, 80, 40, "CU", 13)
    s.box(270, 40, 120, 120, "Main Memory", 13, weight=700)
    s.fat(137, 62, 268, 62, color="#e4dca6")
    s.text(205, 62, "2", 11, weight=700)
    s.fat(268, 135, 137, 135, color="#f5c6c2", both=False)
    s.text(205, 135, "1", 11, weight=700)
    s.fat(70, 113, 70, 87, color="#7fa7ff", both=True, w=8)
    s.text(60, 100, "3", 11, weight=700, anchor="end")
    s.fat(115, 113, 115, 87, color="#e4dca6", both=False, w=10)
    s.text(125, 100, "4", 11, weight=700, anchor="start")
    s.box(40, 205, 350, 36, "Input / Output (I/O) Devices", 12, weight=700)
    s.fat(95, 157, 95, 203, color="#9ed37a")
    s.text(105, 182, "5", 11, weight=700, anchor="start")
    s.fat(330, 162, 330, 203, color="#9ed37a")
    s.text(342, 182, "6 (DMA)", 10, weight=700, anchor="start")
    return s.svg()


def flow_boxes(items, cap, w=300):
    """Vertical flow: list of (kind, text) where kind in box/ell."""
    h = 20 + 52 * len(items)
    s = S(w + 40, h, cap)
    y = 10
    cx = (w + 40) / 2
    for i, (kind, t) in enumerate(items):
        if kind == "box":
            s.box(cx - 120, y, 240, 36, t, 12)
        else:
            s.raw(f'<ellipse cx="{cx}" cy="{y+18}" rx="80" ry="18" fill="#8d9aa8" stroke="#6b7785"/>')
            s.text(cx, y + 19, t, 12, color="#fff", weight=700)
        if i < len(items) - 1:
            s.arrow(cx, y + 36, cx, y + 52, color="#e0a100", sw=3)
        y += 52
    return s, cx


def prog_flow():
    s, cx = flow_boxes(
        [("box", "برنامهٔ مبدأ به زبان سطح بالا"), ("ell", "Compiler"), ("box", "برنامه به زبان اسمبلی"),
         ("ell", "Assembler"), ("box", "برنامه به زبان ماشین")],
        "شکل: روند تبدیل برنامه تا زبان ماشین (کامپایلر می‌تواند مستقیماً کد ماشین هم تولید کند)",
    )
    s.raw('<path d="M 250 80 C 330 100, 330 230, 255 262" fill="none" stroke="#6b3fa0" stroke-width="4"/>')
    s.raw('<polygon points="255,262 268,250 268,268" fill="#6b3fa0"/>')
    return s.svg()


# ------------------------------------------------------------------ chapter 3
def _ff(s, x, y, n, q_out=True):
    s.rect(x, y, 62, 50, "#fff", BLUE, rx=2)
    s.text(x + 31, y + 9, "D", 9)
    s.text(x + 31, y + 23, "D-FF", 11, weight=700)
    s.text(x + 31, y + 36, f"#{n}", 10)
    s.text(x + 55, y + 44, "Q", 8.5)
    s.raw(f'<polyline points="{x},{y+28} {x+7},{y+32} {x},{y+36}" fill="none" stroke="{BLUE}" stroke-width="1"/>')


def register(kind):
    caps = {
        "pipo": "ثبات ۴ بیتی PIPO (ورود موازی، خروج موازی)",
        "sipo": "ثبات ۴ بیتی SIPO (ورود سریال، خروج موازی) — ثبات انتقالی",
        "piso": "ثبات ۴ بیتی PISO (ورود موازی، خروج سریال) — با مالتی‌پلکسر Load/Shift",
        "siso": "ثبات ۴ بیتی SISO (ورود سریال، خروج سریال)",
    }
    s = S(520, 205, caps[kind])
    xs = [100, 200, 300, 400]
    y = 75
    for i, x in enumerate(xs):
        _ff(s, x, y, 3 - i)
    # clock
    s.raw(f'<line x1="60" y1="{y+32}" x2="{xs[-1]}" y2="{y+32}" stroke="#555" stroke-width="1" stroke-dasharray="3,2"/>')
    s.text(40, y + 32, "Clock", 10, weight=700)
    par_in = kind in ("pipo", "piso")
    par_out = kind in ("pipo", "sipo")
    for i, x in enumerate(xs):
        if par_in:
            if kind == "piso" and i > 0:
                s.raw(f'<polygon points="{x+16},{y-30} {x+46},{y-30} {x+40},{y-16} {x+22},{y-16}" fill="{FILL}" stroke="{BLUE}"/>')
                s.text(x + 31, y - 23, "MUX", 7.5)
                s.arrow(x + 40, y - 52, x + 40, y - 30, sw=1.1)
                s.text(x + 40, y - 60, f"I{3-i}", 11, weight=700)
                s.arrow(x + 31, y - 16, x + 31, y, sw=1.1)
                # previous Q into mux input 0
                px = xs[i - 1]
                s.line([(px + 62, y + 44), (px + 72, y + 44), (px + 72, y - 40), (x + 22, y - 40), (x + 22, y - 30)], sw=1)
            else:
                s.arrow(x + 31, y - 40, x + 31, y, sw=1.2)
                s.text(x + 31, y - 50, f"I{3-i}", 11, weight=700)
        if par_out:
            s.arrow(x + 50, y + 50, x + 50, y + 80, sw=1.2)
            s.text(x + 50, y + 92, f"O{3-i}", 11, weight=700)
        if not par_in and i > 0:
            px = xs[i - 1]
            s.line([(px + 62, y + 44), (px + 78, y + 44), (px + 78, y - 12), (x + 31, y - 12), (x + 31, y)], sw=1.1)
    if kind == "piso":
        s.text(40, y - 23, "Load/Shift'", 9, weight=700)
        s.raw(f'<line x1="70" y1="{y-23}" x2="{xs[-1]+20}" y2="{y-23}" stroke="#a33" stroke-width=".8" stroke-dasharray="2,2"/>')
    if not par_in:
        s.line([(30, y - 12), (xs[0] + 31, y - 12), (xs[0] + 31, y)], sw=1.2)
        s.text(30, y - 24, "Serial In", 10, anchor="start", weight=700)
    if not par_out:
        s.arrow(xs[-1] + 62, y + 44, xs[-1] + 110, y + 44, sw=1.2)
        s.text(xs[-1] + 86, y + 58, "Serial Out", 10, weight=700)
    return s.svg()


def regfile():
    s = S(520, 200, "شکل: ثبات‌های یکپارچه (Register File) در برابر ثبات‌های مجزا (Isolated)")
    s.text(120, 15, "Integrated (Register File)", 12, weight=700)
    s.fat(10, 100, 50, 100, both=False)
    s.text(30, 80, "Reg#", 10)
    s.raw(f'<polygon points="52,40 76,52 76,158 52,170" fill="{FILL}" stroke="{BLUE}"/>')
    s.text(64, 105, "DECODER", 9, rot=90, weight=700)
    s.rect(110, 35, 90, 130, "#fff", BLUE, rx=0)
    for i, (lab, y) in enumerate([("R0", 45), ("R1", 63), ("R k-1", 150)]):
        s.arrow(76, y, 110, y, sw=.8)
        s.text(155, y, lab, 10, color="#1f5fbf")
    s.text(155, 105, "⋮", 16)
    s.fat(155, 167, 155, 192)
    s.text(205, 185, "Data (one at a time)", 9.5, anchor="start")
    s.text(400, 15, "Isolated", 12, weight=700)
    for i, x in enumerate([300, 370, 460]):
        s.fat(x + 25, 30, x + 25, 72, both=False, w=10)
        s.rect(x, 74, 50, 26, "#fff", BLUE, rx=2)
        s.text(x + 25, 88, ["R0", "R1", "R k-1"][i], 10, color="#1f5fbf")
        s.fat(x + 25, 102, x + 25, 142, both=False, w=10)
    s.text(440, 88, "⋯", 16)
    s.text(395, 160, "Data In / Data Out (parallel access)", 9.5)
    return s.svg()


def asm_flow():
    s = S(560, 330, "شکل: روند اجرای یک برنامهٔ اسمبلی: اسمبلر ← پیونددهنده ← بارکننده")
    Y = "#e0a100"
    s.box(80, 10, 150, 38, "Assembly program", 11.5)
    s.raw('<ellipse cx="330" cy="29" rx="55" ry="17" fill="#8d9aa8"/>')
    s.text(330, 30, "Compiler", 11, color="#fff", weight=700)
    s.box(420, 12, 130, 34, "High-level program", 11)
    s.arrow(420, 29, 387, 29, color="#6b3fa0", sw=3)
    s.arrow(273, 29, 232, 29, color="#6b3fa0", sw=3)
    s.raw('<ellipse cx="155" cy="85" rx="60" ry="17" fill="#8d9aa8"/>')
    s.text(155, 86, "Assembler", 11, color="#fff", weight=700)
    s.arrow(155, 48, 155, 67, color=Y, sw=3)
    s.box(10, 125, 100, 38, "Listing file", 11)
    s.box(130, 120, 150, 46, "Object file:", 11, sub="machine language module")
    s.box(300, 120, 170, 46, "Object file:", 11, sub="library routines")
    s.arrow(130, 100, 70, 124, color=Y, sw=3)
    s.arrow(180, 100, 200, 119, color=Y, sw=3)
    s.raw('<ellipse cx="290" cy="200" rx="55" ry="17" fill="#8d9aa8"/>')
    s.text(290, 201, "Linker", 11, color="#fff", weight=700)
    s.arrow(215, 166, 250, 186, color=Y, sw=3)
    s.arrow(380, 166, 330, 186, color=Y, sw=3)
    s.box(160, 232, 260, 30, "Executable file: machine language program", 11)
    s.arrow(290, 217, 290, 231, color=Y, sw=3)
    s.raw('<ellipse cx="290" cy="290" rx="50" ry="15" fill="#8d9aa8"/>')
    s.text(290, 291, "Loader", 11, color="#fff", weight=700)
    s.arrow(290, 262, 290, 274, color=Y, sw=3)
    s.box(330, 300, 220, 26, "Program in main memory", 11)
    s.arrow(340, 291, 360, 299, color=Y, sw=2)
    return s.svg()


def linker_fig():
    s = S(540, 250, "شکل: کار پیونددهنده — ترکیب فایل‌های شیء و رفع ارجاع‌های حل‌نشده")
    s.text(85, 15, "Object file", 10.5, weight=700)
    s.rect(40, 25, 95, 140, "#fff", BLUE, rx=0)
    for i, t in enumerate(["main:", "  jal ???", "  ⋮", "  jal ???"]):
        s.text(48, 40 + 20 * i, t, 10, anchor="start", family="JBMono")
    s.raw(f'<line x1="40" y1="120" x2="135" y2="120" stroke="{BLUE}"/>')
    s.text(48, 135, "call, sub", 9.5, anchor="start", family="JBMono")
    s.text(48, 152, "call, printf", 9.5, anchor="start", family="JBMono")
    s.text(5, 130, "Relocation", 8.5, anchor="start")
    s.text(5, 142, "records", 8.5, anchor="start")
    s.text(220, 15, "Object file", 10.5, weight=700)
    s.rect(185, 25, 70, 55, "#fff", BLUE, rx=0)
    s.text(195, 40, "sub:", 10, anchor="start", family="JBMono")
    s.text(220, 60, "⋮", 12)
    s.text(220, 178, "C library", 10.5, weight=700)
    s.rect(185, 188, 70, 55, "#fff", BLUE, rx=0)
    s.text(195, 203, "printf:", 10, anchor="start", family="JBMono")
    s.text(220, 225, "⋮", 12)
    s.raw(f'<rect x="290" y="100" width="100" height="44" rx="22" fill="{FILL}" stroke="{BLUE}"/>')
    s.text(340, 123, "Linker", 12, weight=700)
    s.arrow(135, 120, 290, 122)
    s.arrow(230, 80, 310, 101)
    s.arrow(230, 188, 310, 143)
    s.text(470, 15, "Executable file", 10.5, weight=700)
    s.rect(420, 25, 105, 215, "#fff", BLUE, rx=0)
    for i, t in enumerate(["main:", "  jal printf", "  ⋮", "  jal sub", "printf:", "  ⋮", "sub:", "  ⋮"]):
        s.text(428, 42 + 25 * i, t, 10, anchor="start", family="JBMono")
    s.arrow(390, 122, 420, 122)
    return s.svg()


def stack(items, sp, cap=None, mem=None, n=16, w=330, extra=None):
    """Hardware stack drawing: items list bottom->top (strings), sp pointer value."""
    h = 40 + n * 17
    s = S(w, h, cap)
    x = w - 140
    for i in range(n):
        y = h - 25 - (i + 1) * 17
        s.rect(x, y, 100, 17, "#fff", BLUE, rx=0, sw=.8)
        s.text(x + 110, y + 9, str(i), 9, anchor="start", color=GREEN)
        if i < len(items) and items[i] is not None:
            stale = i >= sp
            s.text(x + 50, y + 9, items[i], 10 if len(items[i]) < 14 else 8, color="#9aa3b5" if stale else "#1f5fbf")
    s.text(x + 50, 10, "Stack", 13, weight=700)
    ysp = h - 25 - sp * 17
    s.rect(20, h - 70, 60, 22, "#fff", BLUE, rx=2)
    s.text(50, h - 59, str(sp), 12, color="#1f5fbf", weight=700)
    s.text(50, h - 38, "SP (4 bits)", 9.5)
    s.arrow(80, h - 59, x - 2, ysp, color="#1f5fbf", sw=1)
    if mem:
        s.rect(20, 25, 120, 60, GREY, "#8892a6")
        s.text(80, 38, "Main Memory", 10, weight=700)
        s.rect(45, 50, 70, 20, "#fff", BLUE, rx=0)
        s.text(80, 61, mem, 11, color=RED, weight=700)
        s.text(80, 78, "Num", 9)
    return s.svg()


def stack_row(states, cap):
    """Several small stack snapshots side by side: list of (title, items, sp)."""
    n = 6
    colw = 118
    s = S(colw * len(states) + 10, 60 + n * 17, cap)
    for k, (title, items, sp) in enumerate(states):
        x = 10 + k * colw
        s.text(x + 50, 12, title, 10.5, weight=700, family="JBMono")
        for i in range(n):
            y = 40 + (n - 1 - i) * 17
            s.rect(x + 10, y, 80, 17, "#fff", BLUE, rx=0, sw=.8)
            s.text(x + 96, y + 9, str(i), 8, anchor="start", color=GREEN)
            if i < len(items) and items[i] is not None:
                s.text(x + 50, y + 9, items[i], 9.5, color="#9aa3b5" if i >= sp else "#1f5fbf",
                       weight=400 if i >= sp else 700)
        s.text(x + 50, 40 + n * 17 + 10, f"SP = {sp}", 10, color=RED, weight=700, family="JBMono")
    return s.svg()


# ------------------------------------------------------------------ chapter 4
def wheel():
    import math

    s = S(520, 300, "شکل: نمایش پیمانه‌ای (دایره‌ای) اعداد ۴ بیتی — مکمل دو (چپ) و بدون علامت (راست)")

    def ring(cx, cy, vals, title):
        r = 105
        s.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BLUE}" stroke-width="1.6"/>')
        for k in range(16):
            ang = -math.pi / 2 + 2 * math.pi * k / 16
            x1, y1 = cx + (r - 5) * math.cos(ang), cy + (r - 5) * math.sin(ang)
            x2, y2 = cx + (r + 5) * math.cos(ang), cy + (r + 5) * math.sin(ang)
            s.raw(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{BLUE}"/>')
            bx, by = cx + (r + 22) * math.cos(ang), cy + (r + 22) * math.sin(ang)
            s.text(bx, by, format(k, "04b"), 9, family="JBMono", color="#5b6475")
            vx, vy = cx + (r - 22) * math.cos(ang), cy + (r - 22) * math.sin(ang)
            v = vals[k]
            s.text(vx, vy, v, 11, weight=700, color=RED if v.startswith("-") else "#1f5fbf")
        s.text(cx, cy, title, 12, weight=700)

    ring(140, 155, [str(k if k < 8 else k - 16) for k in range(16)], "Two's Comp.")
    ring(390, 155, [str(k) for k in range(16)], "Unsigned")
    return s.svg()


# ------------------------------------------------------------------ chapter 5
def segment_fig():
    s = S(420, 230, "شکل: آدرس‌دهی قطعه‌ای — آدرس فیزیکی = محتوای ثبات قطعه + آدرس منطقی")
    s.text(90, 15, "Segment Register", 11, weight=700)
    s.rect(30, 25, 120, 24, "#cfe8b8", "#5a8f3a", rx=2)
    s.text(90, 37, "Segment Address", 10)
    s.text(300, 40, "Address generated in CU", 10)
    s.text(300, 55, "(logical address)", 10)
    s.fat(90, 50, 90, 118, color="#b5523b", both=False, w=16)
    s.fat(300, 65, 300, 118, color="#38b6ff", both=False, w=16)
    s.box(60, 120, 270, 44, "Adder  (+)", 16, weight=700)
    s.fat(195, 166, 195, 200, color="#2fae4b", both=False, w=16)
    s.text(195, 215, "Final (physical) address for memory", 10.5)
    return s.svg()


def page_fig():
    s = S(420, 230, "شکل: آدرس‌دهی صفحه‌ای — آدرس فیزیکی = (ثبات صفحه) ‖ (آدرس منطقی)؛ الحاق بیت‌ها، بدون جمع")
    s.text(90, 15, "Page Register", 11, weight=700)
    s.rect(30, 25, 120, 24, "#cfe8b8", "#5a8f3a", rx=2)
    s.text(90, 37, "Page address", 10)
    s.text(300, 40, "Address generated in CU", 10)
    s.text(300, 55, "(logical address)", 10)
    s.fat(90, 50, 175, 130, color="#a31515", both=False, w=16)
    s.fat(300, 65, 215, 130, color="#38b6ff", both=False, w=16)
    s.text(105, 105, "M−P bits", 10, anchor="end")
    s.text(285, 105, "P bits", 10, anchor="start")
    s.raw('<polygon points="150,135 240,135 240,160 260,160 195,195 130,160 150,160" fill="#7b3fb5" stroke="#5b2a8a"/>')
    s.text(195, 158, "M bits", 11, color="#fff", weight=700)
    s.text(195, 215, "Final (physical) address for memory", 10.5)
    return s.svg()


def multiuser():
    s = S(400, 190, "شکل: سیستم چندکاربره — سیستم‌عامل منابع را میان کاربران فعال تقسیم می‌کند")
    for i, (x, t) in enumerate([(60, "User #1"), (150, "User #2"), (330, "User #N")]):
        s.raw(f'<circle cx="{x}" cy="35" r="28" fill="#1f6fc4"/>')
        s.text(x, 36, t, 10.5, color="#fff", weight=700)
        s.fat(x, 63, 190 + (i - 1) * 25, 105, color="#4fb3ec", both=False, w=10)
    s.text(240, 35, "⋯", 22)
    s.raw('<ellipse cx="200" cy="120" rx="60" ry="18" fill="#2fbf5a"/>')
    s.text(200, 121, "Operating System", 10.5, color="#fff", weight=700)
    s.fat(200, 138, 200, 152, color="#8bd16b", both=False, w=10)
    s.box(140, 153, 120, 32, "Computer System", 11.5, weight=700)
    return s.svg()


def data_tree():
    s = S(520, 250, "شکل: دسته‌بندی اطلاعات در کامپیوتر")
    def node(x, y, t, w=96):
        s.box(x, y, w, 26, t, 11)
    def edge(x1, y1, x2, y2):
        s.arrow(x1, y1, x2, y2, sw=1.1)
    node(10, 110, "Information", 90)
    node(130, 40, "Code (per IF)", 100)
    node(130, 170, "Data", 70)
    edge(100, 123, 130, 53)
    edge(100, 123, 130, 183)
    node(240, 110, "Non-numerical", 100)
    node(240, 205, "Numerical", 90)
    edge(200, 183, 240, 123)
    edge(200, 183, 240, 218)
    node(380, 85, "Bit-string")
    node(380, 120, "Characters")
    edge(340, 123, 380, 98)
    edge(340, 123, 380, 133)
    node(380, 160, "Signed / Unsigned", 130)
    node(380, 192, "Binary / Decimal", 130)
    node(380, 224, "Integer / Real", 130)
    for y in (173, 205, 237):
        edge(330, 218, 380, y)
    s.text(450, 248, "Real: Fixed-point / Floating-point", 9.5, color="#5b6475")
    return s.svg()


def ascii_table():
    ctrl = ["NUL", "SOH", "STX", "ETX", "EOT", "ENQ", "ACK", "BEL", "BS", "HT", "LF", "VT", "FF", "CR", "SO", "SI",
            "DLE", "DC1", "DC2", "DC3", "DC4", "NAK", "SYN", "ETB", "CAN", "EM", "SUB", "ESC", "FS", "GS", "RS", "US"]
    import html as _h
    head = "".join(f"<th>{c:03b}</th>" for c in range(8))
    rows = []
    for r in range(16):
        cells = []
        for c in range(8):
            code = c * 16 + r
            if code < 32:
                t = ctrl[code]
            elif code == 32:
                t = "SP"
            elif code == 127:
                t = "DEL"
            else:
                t = _h.escape(chr(code))
            style = ' style="background:#ffe3dc;font-weight:700"' if code == 65 else ""
            cells.append(f'<td{style}>{t}</td>')
        rows.append(f"<tr><th>{r:04b}</th>" + "".join(cells) + "</tr>")
    return ('<table class="ltrt small" style="font-family:JBMono;font-size:.8em"><thead><tr><th>LSBs \\ MSBs</th>'
            + head + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
            '<div class="tcap">جدول کد ASCII هفت‌بیتی: ستون = ۳ بیت پرارزش، سطر = ۴ بیت کم‌ارزش. مثلاً \'A\' = 100 0001 = 65 = 41h</div>')


# ------------------------------------------------------------------ IBM 360 (chapters 6-8)
def regs360():
    s = S(560, 300, "شکل: ثبات‌های IBM 360 — ۱۶ ثبات همه‌منظورهٔ ۳۲ بیتی (جفت زوج-فرد)، ۴ ثبات ممیز شناور ۶۴ بیتی و PSW")
    s.rect(10, 20, 90, 260, "#cfe8b8", "#5a8f3a")
    s.text(55, 135, "MAIN", 13, weight=700, color="#2f5d1c")
    s.text(55, 155, "MEMORY", 13, weight=700, color="#2f5d1c")
    s.text(55, 180, "2²⁴ bytes", 11, color="#2f5d1c")
    s.fat(102, 150, 135, 150)
    s.rect(138, 10, 412, 280, "#f7fbff", BLUE)
    s.text(344, 26, "CPU", 14, weight=700)
    s.text(250, 48, "General Purpose Registers (32 bits each)", 10.5, weight=700)
    for i in range(8):
        y = 58 + i * 17
        s.text(165, y + 8, f"R{2*i}", 9.5, anchor="end", family="JBMono")
        s.rect(170, y, 80, 15, "#e9eef6", BLUE, rx=0, sw=0.8)
        s.rect(250, y, 80, 15, "#e9eef6", BLUE, rx=0, sw=0.8)
        s.text(335, y + 8, f"R{2*i+1}", 9.5, anchor="start", family="JBMono")
    s.text(250, 207, "even–odd pair = 64 bits (for MR, DR, M, D)", 9.5, color="#5b6475")
    s.text(470, 48, "Floating-Point Registers (64 bits)", 10.5, weight=700)
    for i in range(4):
        y = 58 + i * 20
        s.text(405, y + 9, f"FP{2*i}", 9.5, anchor="end", family="JBMono")
        s.rect(410, y, 120, 17, "#eaf6e1", "#5a8f3a", rx=0, sw=0.8)
    s.text(470, 230, "", 9)
    s.text(250, 235, "Program Status Word (PSW) — 64 bits", 10.5, weight=700)
    s.rect(170, 245, 330, 18, "#efe8c8", "#9a8a40", rx=0)
    s.text(335, 254, "… CC (bits 34–35) … PC = instruction address (bits 40–63)", 9.5)
    s.raw('<polygon points="420,150 520,150 500,190 440,190" fill="#2b2f3a"/>')
    s.text(470, 172, "ALU", 13, color="#fff", weight=700)
    return s.svg()


def psw360():
    s = S(560, 120, "شکل: کلمهٔ وضعیت برنامه (PSW) در 360 — کد شرط در بیت‌های ۳۴ و ۳۵ و نشانی دستور بعد (PC) در بیت‌های ۴۰ تا ۶۳")
    parts = [(0, 8, "system mask", "#eef4fd"), (8, 12, "key", "#eef4fd"), (12, 16, "AMWP", "#eef4fd"),
             (16, 32, "interruption code", "#eef4fd"), (32, 34, "ILC", "#fff0d0"), (34, 36, "CC", "#ffd36b"),
             (36, 40, "prog mask", "#fff0d0"), (40, 64, "instruction address (PC, 24 bits)", "#dff3e6")]
    x0, W = 20, 520
    for a, b, lab, col in parts:
        x = x0 + W * a / 64
        w = W * (b - a) / 64
        s.rect(x, 30, w, 32, col, BLUE, rx=0, sw=1)
        if w > 40:
            s.text(x + w / 2, 46, lab, 9, weight=700 if lab in ("CC",) else 400)
        else:
            s.text(x + w / 2, 20, lab, 8.5, weight=700 if lab == "CC" else 400, color=RED if lab == "CC" else "#1d2433")
        s.text(x, 74, str(a), 8.5, color="#5b6475", family="JBMono")
    s.text(x0 + W, 74, "63", 8.5, color="#5b6475", family="JBMono")
    s.text(x0 + W * 35 / 64, 95, "CC: 00 = 0 · 01 < 0 · 10 > 0 · 11 overflow", 10, color=RED, weight=700)
    return s.svg()


def basedisp360(index=False):
    cap = ("شکل: نشانی مؤثر در RX = D2 + (B2) + (X2) با جمع‌کنندهٔ ۲۴ بیتی" if index else
           "شکل: آدرس‌دهی پایه-جابه‌جایی — نشانی = (ثبات پایه) + جابه‌جایی ۱۲ بیتی")
    s = S(460, 250, cap)
    cols = [("Base register", "(R0–R15)", "32 bits", "#1f3fbf", 80)]
    if index:
        cols.append(("Index register", "(X2)", "32 bits", "#6b3fa0", 230))
        cols.append(("Displacement", "(D2)", "12 bits", "#17a34a", 370))
    else:
        cols.append(("Displacement", "", "12 bits", "#17a34a", 330))
    for name, sub, bits, col, x in cols:
        s.text(x, 18, name, 11, weight=700, color=col)
        if sub:
            s.text(x, 33, sub, 10, color=col)
        s.raw(f'<polygon points="{x-30},45 {x+30},45 {x+30},95 {x+45},95 {x},130 {x-45},95 {x-30},95" fill="{col}"/>')
        s.text(x, 80, bits, 9.5, color="#fff", weight=700, rot=-90)
    s.rect(40, 132, 380 if index else 340, 48, "#0f2a57", "#0f2a57", rx=0)
    s.text(230 if index else 210, 156, "24-bit Adder (R0 → contributes 0)", 12.5, color="#fff", weight=700)
    xm = 230 if index else 210
    s.raw(f'<polygon points="{xm-26},182 {xm+26},182 {xm+26},205 {xm+40},205 {xm},240 {xm-40},205 {xm-26},205" fill="#2a8bd8"/>')
    s.text(xm + 50, 222, "24-bit storage address", 10.5, anchor="start", weight=700)
    return s.svg()


def align360():
    s = S(560, 230, "شکل: هم‌ترازی در 360 — نیم‌کلمه در نشانی زوج، کلمه در مضرب ۴ و کلمهٔ مضاعف در مضرب ۸ (هر سطر ۸ بایت)")
    x0, y0, cw, rh = 110, 30, 50, 26
    for c in range(8):
        s.text(x0 + c * cw + cw / 2, y0 - 10, f"+{c}", 9.5, color="#5b6475", family="JBMono")
    rows = [("210000h", [("doubleword (8)", 0, 8, "#dff3e6")]),
            ("210008h", [("word", 0, 4, "#e4edfb"), ("word", 4, 8, "#e4edfb")]),
            ("210010h", [("half", 0, 2, "#fff0d0"), ("half", 2, 4, "#fff0d0"), ("half", 4, 6, "#fff0d0"), ("half", 6, 8, "#fff0d0")]),
            ("210018h", [("byte", k, k + 1, "#f3eefa") for k in range(8)]),
            ("210020h", [("word ✗ (at 210022h)", 2, 6, "#fbe2e0")])]
    for r, (addr, cells) in enumerate(rows):
        y = y0 + r * (rh + 8)
        s.text(x0 - 10, y + rh / 2, addr, 10, anchor="end", family="JBMono")
        s.rect(x0, y, 8 * cw, rh, "#fff", "#c9d3e3", rx=0, sw=0.8)
        for lab, a, b, col in cells:
            s.rect(x0 + a * cw + 1, y + 1, (b - a) * cw - 2, rh - 2, col, BLUE, rx=2, sw=1)
            s.text(x0 + (a + b) * cw / 2, y + rh / 2, lab, 9.5)
    s.text(x0 + 4 * cw, y0 + 5 * (rh + 8) + 8, "unaligned word → two memory rows → specification exception in 360", 9.5, color=RED)
    return s.svg()


def bcmux360(rr=False):
    cap = ("شکل: سخت‌افزار BCR — بیت‌های ماسک M1 ورودی‌های MUX‌اند و CC انتخاب‌کننده؛ خروجی، اجازهٔ بارشدن PC با (R2) است" if rr else
           "شکل: سخت‌افزار BC — CC یکی از چهار بیت ماسک را انتخاب می‌کند؛ اگر ۱ باشد PC با نشانی مؤثر بار می‌شود")
    s = S(520, 260, cap)
    s.rect(80, 10, 420, 26, "#eaf6e1", "#7fb36a", rx=0)
    s.text(60, 23, "IR", 11, weight=700)
    s.rect(90, 13, 80, 20, "#efe8c8", "#9a8a40", rx=0)
    s.text(130, 23, "07 (BCR)" if rr else "47 (BC)", 10)
    s.rect(170, 13, 40, 20, "#ffd36b", "#9a8a40", rx=0)
    s.text(190, 23, "M1", 10, weight=700)
    if rr:
        s.rect(210, 13, 40, 20, "#9fd28a", "#5a8f3a", rx=0)
        s.text(230, 23, "R2", 10)
    else:
        s.rect(210, 13, 160, 20, "#dfe8f6", BLUE, rx=0)
        s.text(290, 23, "X2  B2  D2", 10)
    for k in range(4):
        xb = 176 + k * 9
        s.line([(xb, 33), (150 + k * 22, 110)], color="#333", sw=0.8)
    s.raw('<polygon points="135,112 240,112 225,160 150,160" fill="#2b2f3a"/>')
    s.text(188, 142, "MUX", 13, color="#fff", weight=700)
    for k in range(4):
        s.text(152 + k * 22, 121, str(k), 9, color="#ffd36b", weight=700)
    s.rect(20, 60, 30, 190, "#eaf6e1", "#7fb36a", rx=0)
    s.text(35, 240, "PSW", 9, weight=700)
    s.text(35, 120, "CC", 10, weight=700)
    s.line([(50, 128), (140, 128)], color="#333", sw=1)
    s.line([(50, 136), (140, 136)], color="#333", sw=1)
    s.line([(188, 160), (188, 210)], color="#333", sw=1.2)
    s.text(196, 190, "Load Enable", 9, anchor="start")
    s.rect(180, 212, 300, 24, "#eaf6e1", "#7fb36a", rx=0)
    s.text(470, 224, "PC", 11, weight=700, anchor="end")
    s.raw('<ellipse cx="400" cy="100" rx="58" ry="26" fill="#9aa3b5"/>')
    s.text(400, 101, "(R2)" if rr else "address calc", 10.5, color="#fff", weight=700)
    s.line([(300 if not rr else 240, 36), (385, 76)], color="#1f5fbf", sw=3)
    s.line([(400, 126), (400, 210)], color="#1f5fbf", sw=4)
    return s.svg()


def formats360():
    rows = [("RR", "2 bytes", [("op 00xxxxxx", 8, "#efe8c8"), ("r1", 4, "#ffd36b"), ("r2", 4, "#f6c6ef")]),
            ("RX", "4 bytes", [("op 01xxxxxx", 8, "#efe8c8"), ("r1", 4, "#ffd36b"), ("X2", 4, "#a6dd8b"), ("B2", 4, "#7ec8f0"), ("D2", 12, "#b48ae0")]),
            ("RS", "4 bytes", [("op 10xxxxxx", 8, "#efe8c8"), ("r1", 4, "#ffd36b"), ("r3", 4, "#d8c7b4"), ("B2", 4, "#7ec8f0"), ("D2", 12, "#b48ae0")]),
            ("SI", "4 bytes", [("op 10xxxxxx", 8, "#efe8c8"), ("I2", 8, "#a6dd8b"), ("B1", 4, "#c9a77e"), ("D1", 12, "#6b8cf0")]),
            ("SS1", "6 bytes", [("op 11xxxxxx", 8, "#efe8c8"), ("L − 1", 8, "#cdd3e0"), ("B1", 4, "#c9a77e"), ("D1", 12, "#6b8cf0"), ("B2", 4, "#7ec8f0"), ("D2", 12, "#b48ae0")]),
            ("SS2", "6 bytes", [("op 11xxxxxx", 8, "#efe8c8"), ("L1−1", 4, "#cdd3e0"), ("L2−1", 4, "#9cc4e8"), ("B1", 4, "#c9a77e"), ("D1", 12, "#6b8cf0"), ("B2", 4, "#7ec8f0"), ("D2", 12, "#b48ae0")])]
    s = S(560, 300, "شکل: شش قالب دستور 360؛ دو بیت اول کد عمل طول دستور را مشخص می‌کند (00 ⇒ ۲، 01 و 10 ⇒ ۴، 11 ⇒ ۶ بایت)")
    unit = 9.2
    for i, (name, ln, fields) in enumerate(rows):
        y = 12 + i * 47
        s.text(8, y + 14, name, 12, anchor="start", weight=700, color="#0f2a57")
        s.text(8, y + 30, ln, 9, anchor="start", color="#5b6475")
        x = 70
        for lab, bits, col in fields:
            w = bits * unit
            s.rect(x, y + 4, w, 22, col, "#555", rx=0, sw=0.8)
            s.text(x + w / 2, y + 15, lab, 9 if w > 40 else 8.5)
            s.text(x + w / 2, y + 34, f"{bits} bits", 8, color="#5b6475")
            x += w
    return s.svg()


# ------------------------------------------------------------------ chapters 9-10 (lectures 9 and 10)
def layout360():
    """Memory map of example 1 of lecture 9: the two 6-byte boxes, R12 = 6 and the displacements."""
    s = S(600, 300, "شکل: نقشهٔ حافظهٔ مثال ۱ — دو جعبهٔ ۶ بایتی (شروع و بازگشت)، R12 = 6 و جابه‌جایی هر نماد = نشانی − 6")
    x, w = 200, 180
    rows = [("000000", "STM 14,12,12(13)", 22, "#efe8c8", "4 B"),
            ("000004", "BALR 12,0", 22, "#efe8c8", "2 B"),
            ("000006", "LA / XR / XR", 26, "#e4edfb", "8 B"),
            ("00000E", "LOP: A / LA / BCT / ST", 30, "#e4edfb", "16 B"),
            ("00001E", "LM 14,12,12(13) ; BR 14", 24, "#efe8c8", "6 B"),
            ("000024", "ARR  DS 100F", 70, "#dff3e6", "400 B"),
            ("0001B4", "SUM  DC F'0'", 22, "#fff0d0", "4 B")]
    y = 18
    ys = {}
    for addr, lab, h, col, size in rows:
        s.rect(x, y, w, h, col, BLUE, rx=0, sw=1.1)
        s.text(x + w / 2, y + h / 2, lab, 10.5, family="JBMono")
        s.text(x - 8, y + 1, addr, 9.5, anchor="end", family="JBMono", color="#5b6475")
        s.text(x + w + 6, y + h / 2, size, 9, anchor="start", color="#5b6475")
        ys[addr] = y
        y += h
    s.text(x - 8, y + 1, "0001B8", 9.5, anchor="end", family="JBMono", color="#5b6475")
    # brackets for the two 6-byte boxes
    for top, bot, lab in ((ys["000000"], ys["000006"], "6 bytes: base register"), (ys["00001E"], ys["000024"], "6 bytes: return to OS")):
        s.line([(x - 56, top + 1), (x - 60, top + 1), (x - 60, bot - 1), (x - 56, bot - 1)], color="#9a6200", sw=1.2, end=False)
        s.text(x - 66, (top + bot) / 2, lab, 9, anchor="end", color="#9a6200")
    # R12 arrow
    yr = ys["000006"]
    s.rect(480, yr - 12, 110, 24, "#fdeeee", RED, rx=3)
    s.text(535, yr, "R12 = 000006", 10.5, color=RED, weight=700, family="JBMono")
    s.arrow(480, yr, x + w + 2, yr, color=RED)
    # displacements
    for addr, txt in (("00000E", "LOP: 00E − 006 = 008"), ("000024", "ARR: 024 − 006 = 01E"), ("0001B4", "SUM: 1B4 − 006 = 1AE")):
        yy = ys[addr]
        s.text(430, yy + 14 + (20 if addr == "000024" else 0), txt, 10, anchor="start", family="JBMono", color=GREEN)
    s.text(x + w / 2, y + 22, "USING *,12  ⇒  every symbol = (R12) + D", 10.5, color="#0f2a57", family="JBMono")
    return s.svg()


def saveconv360():
    """OS/360 linkage: the OS calls the program with BALR 14,15; R13 points to an 18-word save area."""
    s = S(600, 330, "شکل: قرارداد پیوند OS/360 — سیستم‌عامل برنامه را مثل یک زیربرنامه صدا می‌زند؛ STM ثبات‌ها را در ناحیهٔ ذخیره‌ای که R13 نشان می‌دهد می‌گذارد و LM آن‌ها را برمی‌گرداند")
    # caller
    s.box(10, 20, 150, 62, "OS (caller)", 12, fill="#f3f5f9", sub="BALR 14,15")
    s.text(12, 100, "R15 = entry, R14 = return", 9.5, anchor="start", color="#5b6475")
    s.text(12, 114, "R13 = save area", 9.5, anchor="start", color="#5b6475")
    # program
    s.rect(200, 20, 170, 140, "#e4edfb", BLUE, rx=4)
    s.text(285, 34, "program", 11.5, weight=700)
    for k, t in enumerate(("STM 14,12,12(13)", "BALR 12,0", "USING *,12", "…  body  …", "LM 14,12,12(13)", "BR 14")):
        s.text(285, 56 + k * 17, t, 10, family="JBMono", color="#9a6200" if k in (0, 1, 4, 5) else "#1d2433")
    s.arrow(160, 45, 198, 45)
    s.line([(200, 150), (150, 150), (150, 84)], color=GREEN)
    s.text(160, 172, "BR 14: back to OS", 9, color=GREEN)
    # save area
    x0, y0, cw, ch = 430, 22, 150, 15.5
    labels = ["(unused)", "back chain", "forward chain", "R14", "R15", "R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8",
              "R9", "R10", "R11", "R12"]
    for k, lab in enumerate(labels):
        col = "#fff0d0" if k >= 3 else "#f3f5f9"
        s.rect(x0, y0 + k * ch, cw, ch, col, "#9aa3b5", rx=0, sw=0.8)
        s.text(x0 + cw / 2, y0 + k * ch + ch / 2 + 0.5, lab, 9, family="JBMono")
        s.text(x0 - 4, y0 + k * ch + ch / 2 + 0.5, f"+{4 * k}", 8.5, anchor="end", color="#5b6475", family="JBMono")
    s.text(x0 + cw / 2, y0 + 18 * ch + 12, "save area: 18 words = 72 bytes", 9.5, color="#5b6475")
    s.rect(400, y0 - 2, 0.1, 0.1, "#fff", "#fff")
    s.text(392, y0 - 10, "R13 →", 10, anchor="end", color=RED, weight=700, family="JBMono")
    s.line([(394, y0 - 10), (x0 - 2, y0 + 2)], color=RED, sw=1.2)
    # STM bracket
    ya, yb = y0 + 3 * ch, y0 + 18 * ch
    s.line([(x0 + cw + 4, ya), (x0 + cw + 9, ya), (x0 + cw + 9, yb), (x0 + cw + 4, yb)], color="#9a6200", sw=1.2, end=False)
    s.text(x0 + cw + 13, (ya + yb) / 2, "15 regs", 9, anchor="start", color="#9a6200", rot=90)
    s.line([(370, 56), (x0 - 2, ya + 4)], color="#9a6200", sw=1.2, dash="4 3")
    s.text(285, 186, "12(13) = address (R13) + 12", 10, family="JBMono", color="#0f2a57")
    s.text(285, 204, "R14, R15, R0, …, R12 (wraps around)", 10, family="JBMono", color="#0f2a57")
    s.text(285, 222, "R13 itself is not saved: it points here", 10, color="#0f2a57")
    return s.svg()


def signext360():
    """Sign extension of a half-word (LH / AH / SH / CH / MH) and truncation by STH."""
    s = S(600, 250, "شکل: گسترش علامت — LH بیت ۱۵ نیم‌کلمه را در ۱۶ بیت بالای ثبات کپی می‌کند؛ STH فقط ۱۶ بیت پایین ثبات را می‌نویسد")
    def bits(x, y, groups, cols, cw=13):
        k = 0
        for g, col in zip(groups, cols):
            for ch in g:
                s.rect(x + k * cw, y, cw, 18, col, "#9aa3b5", rx=0, sw=0.6)
                s.text(x + k * cw + cw / 2, y + 9.5, ch, 9.5, family="JBMono")
                k += 1
        return x + k * cw
    # LH example: FF85
    s.text(20, 40, "memory half-word  FF85h (= −123)", 10.5, anchor="start", weight=700)
    bits(372, 30, ["1111111110000101"], ["#e4edfb"])
    s.text(20, 78, "register after LH  FFFFFF85h", 10.5, anchor="start", weight=700)
    bits(164, 86, ["1111111111111111", "1111111110000101"], ["#fdeeee", "#e4edfb"])
    s.arrow(378, 49, 175, 84, color=RED)
    s.text(200, 36, "copy bit 15 (sign) into bits 31…16", 9.5, anchor="start", color=RED)
    s.line([(476, 49), (476, 84)], color=BLUE)
    # positive example
    s.text(20, 128, "0085h (= +133) ⇒ 00000085h ; 8000h (= −32768) ⇒ FFFF8000h ; 7FFFh ⇒ 00007FFFh", 10, anchor="start",
           family="JBMono", color="#3c4556")
    # STH example
    s.text(20, 160, "register 00011170h (= 70000)", 10.5, anchor="start", weight=700)
    bits(164, 168, ["0000000000000001", "0001000101110000"], ["#f3f5f9", "#dff3e6"])
    s.text(20, 214, "after STH: memory 1170h (= 4464!)", 10.5, anchor="start", weight=700)
    bits(372, 222, ["0001000101110000"], ["#dff3e6"])
    s.arrow(476, 187, 476, 220, color=GREEN)
    s.text(268, 205, "bits 31…16 are simply dropped", 9.5, color="#9a6200")
    return s.svg()


# ------------------------------------------------------------------ chapter 11 (RS: shifts, BXLE/BXH, multiply)
def _bin(s, x, y):
    """A small 'bit bucket' (waste bin) centred at x, top at y."""
    s.raw(f'<path d="M{x - 13},{y} L{x + 13},{y} L{x + 9},{y + 20} L{x - 9},{y + 20} Z" fill="#f3f5f9" stroke="#8892a6" stroke-width="1.2"/>')
    s.raw(f'<line x1="{x - 16}" y1="{y}" x2="{x + 16}" y2="{y}" stroke="#8892a6" stroke-width="2"/>')
    s.text(x, y + 30, "bin", 8.5, color="#8892a6")


def shift360():
    """The four single-register shifts and the register-pair shifts."""
    s = S(600, 372, "شکل: چهار شیفت تک‌ثباتی و شیفت جفت ثبات — شیفت منطقی همیشه 0 وارد می‌کند؛ شیفت حسابی بیت علامت را ثابت نگه می‌دارد (به چپ: 0 وارد می‌شود و اگر بیتی مخالف علامت بیرون برود سرریز است؛ به راست: کپی علامت وارد می‌شود)")
    x0, w, h = 190, 300, 28
    rows = [("SLL", "89", "left, logical", False, True), ("SRL", "88", "right, logical", False, False),
            ("SLA", "8B", "left, arithmetic", True, True), ("SRA", "8A", "right, arithmetic", True, False)]
    for k, (mn, op, desc, arith, left) in enumerate(rows):
        y = 18 + k * 66
        s.text(12, y + 9, f"{mn} r1,D2(B2)", 11.5, anchor="start", weight=700, family="JBMono")
        s.text(12, y + 26, f"opcode {op}h · {desc}", 9.5, anchor="start", color="#5b6475")
        if arith:
            s.rect(x0, y, 26, h, "#fdeeee", RED, rx=0, sw=1.2)
            s.text(x0 + 13, y + h / 2 + 1, "S", 12, weight=700, color=RED, family="JBMono")
            s.rect(x0 + 26, y, w - 26, h, FILL, BLUE, rx=0, sw=1.2)
            s.text(x0 + 26 + (w - 26) / 2, y + h / 2 + 1, "bits 30 … 0", 11, family="JBMono")
        else:
            s.rect(x0, y, w, h, FILL, BLUE, rx=0, sw=1.2)
            s.text(x0 + w / 2, y + h / 2 + 1, "bits 31 … 0", 11, family="JBMono")
        ym = y + h / 2
        if left:
            s.text(x0 + w + 46, ym + 1, "0", 13, weight=700, color=GREEN, family="JBMono")
            s.arrow(x0 + w + 38, ym, x0 + w + 3, ym, color=GREEN)
            if arith:
                s.line([(x0 + 40, y), (x0 + 40, y - 7), (x0 - 40, y - 7), (x0 - 40, y + 4)], color="#8892a6")
                _bin(s, x0 - 40, y + 6)
                s.text(x0 + w + 20, y + h + 12, "bit lost ≠ S  ⇒  overflow, CC = 11", 9, color=RED, anchor="end")
            else:
                s.arrow(x0 - 3, ym, x0 - 26, ym, color="#8892a6")
                _bin(s, x0 - 40, ym - 8)
        else:
            s.arrow(x0 + w + 3, ym, x0 + w + 28, ym, color="#8892a6")
            _bin(s, x0 + w + 42, ym - 8)
            if arith:
                s.line([(x0 + 13, y + h), (x0 + 13, y + h + 8), (x0 + 40, y + h + 8), (x0 + 40, y + h + 2)], color=RED)
                s.text(x0 + 46, y + h + 10, "copy of S enters", 9, anchor="start", color=RED)
            else:
                s.text(x0 - 40, ym + 1, "0", 13, weight=700, color=GREEN, family="JBMono")
                s.arrow(x0 - 32, ym, x0 - 3, ym, color=GREEN)
    # direction hints
    for k, left in enumerate((True, False, True, False)):
        y = 18 + k * 66 - 9
        if left:
            s.arrow(x0 + 200, y, x0 + 130, y, color=BLUE, sw=1.2)
        else:
            s.arrow(x0 + 130, y, x0 + 200, y, color=BLUE, sw=1.2)
    # register pair
    y = 286
    s.text(12, y + 9, "SLDL SRDL SLDA SRDA", 11, anchor="start", weight=700, family="JBMono")
    s.text(12, y + 26, "opcodes 8D 8C 8F 8E · r1 even", 9.5, anchor="start", color="#5b6475")
    s.rect(x0, y, w / 2, h, FILL, BLUE, rx=0, sw=1.2)
    s.rect(x0 + w / 2, y, w / 2, h, "#dff3e6", GREEN, rx=0, sw=1.2)
    s.text(x0 + w / 4, y + h / 2 + 1, "r1 (even)", 11, family="JBMono")
    s.text(x0 + 3 * w / 4, y + h / 2 + 1, "r1+1 (odd)", 11, family="JBMono")
    s.text(x0 + w / 2, y + h + 14, "one 64-bit number: bit 63 = sign (for SLDA / SRDA)", 9.5, color="#5b6475")
    s.text(300, y + h + 40, "amount = low 6 bits of D2 + (B2)  ·  even opcode = right, odd opcode = left", 10, color="#0f2a57",
           family="JBMono")
    return s.svg()


def bx360():
    """Register roles of BXLE / BXH."""
    s = S(600, 214, "شکل: نقش ثبات‌ها در BXLE و BXH — r1 اندیس، r3 گام و ثبات فرد جفت r3 (یعنی r3|1) حد مقایسه است؛ اگر r3 فرد باشد همان یک ثبات هم گام است و هم حد")
    def reg(x, y, name, role, col, stroke):
        s.rect(x, y, 120, 40, col, stroke)
        s.text(x + 60, y + 14, name, 12, weight=700, family="JBMono")
        s.text(x + 60, y + 30, role, 9.5, color="#5b6475")
    reg(20, 30, "r1", "index", "#fff3c4", "#b38f00")
    reg(190, 30, "r3", "increment", FILL, BLUE)
    reg(360, 30, "r3 | 1", "comparand (limit)", "#dff3e6", GREEN)
    s.text(300, 92, "1)  r1 ← (r1) + (r3)", 12, family="JBMono", color="#0f2a57")
    s.text(300, 114, "2)  compare the new (r1) with (r3|1)", 11, family="JBMono", color="#0f2a57")
    s.rect(40, 134, 245, 38, "#fdeeee", RED)
    s.text(162, 147, "BXLE (87h): branch if r1 ≤ limit", 11, weight=700, family="JBMono")
    s.text(162, 163, "count up: step > 0", 9.5, color="#5b6475")
    s.rect(315, 134, 245, 38, "#fdeeee", RED)
    s.text(437, 147, "BXH (86h): branch if r1 > limit", 11, weight=700, family="JBMono")
    s.text(437, 163, "count down: step < 0", 9.5, color="#5b6475")
    s.text(300, 194, "r3 even ⇒ step = (r3), limit = (r3+1)    ·    r3 odd ⇒ step = limit = (r3)", 10, color="#5b6475",
           family="JBMono")
    return s.svg()


def mult360():
    """Add-and-shift multiplier data path (slide 'Binary Multiplication')."""
    s = S(600, 262, "شکل: مسیر دادهٔ ضرب‌کنندهٔ جمع و شیفت — در هر گام اگر b0 = 1 باشد DFF:X ← X + A، سپس DFF:X:B یک بیت به راست شیفت می‌خورد و شمارنده یکی کم می‌شود؛ در پایان X:B حاصل‌ضرب ۲n بیتی است")
    y = 44
    s.box(30, y, 40, 40, "DFF", 10.5, fill="#fdeeee", stroke=RED, weight=700)
    s.box(70, y, 150, 40, "X  (n bits)", 12, fill="#fff3c4", stroke="#b38f00", weight=700)
    s.box(220, y, 150, 40, "B  (n bits)", 12, fill=FILL, stroke=BLUE, weight=700)
    s.box(450, y, 130, 40, "A  (n bits)", 12, fill="#dff3e6", stroke=GREEN, weight=700)
    s.text(295, y - 9, "multiplier", 9.5, color="#5b6475")
    s.text(515, y - 9, "multiplicand", 9.5, color="#5b6475")
    s.text(145, y - 9, "high half of product", 9.5, color="#5b6475")
    # shift arrow
    s.arrow(42, 18, 360, 18, color=BLUE, sw=1.3)
    s.text(200, 10, "shift right DFF:X:B by 1 bit", 9.5, color=BLUE)
    # bits leaving B fall into the bin
    s.arrow(372, y + 20, 392, y + 20, color="#8892a6")
    _bin(s, 408, y + 12)
    # adder
    s.raw('<path d="M100,140 L320,140 L290,184 L130,184 Z" fill="#f3f5f9" stroke="#34507f" stroke-width="1.4"/>')
    s.text(210, 164, "n-bit adder", 12, weight=700)
    s.arrow(145, y + 40, 145, 139, color="#b38f00")
    s.line([(515, y + 40), (515, 116), (280, 116), (280, 139)], color=GREEN)
    s.line([(210, 184), (210, 206), (14, 206), (14, y + 20), (29, y + 20)], color=RED)
    s.text(24, 220, "carry : sum  →  DFF : X   (only when b0 = 1)", 9.5, anchor="start", color=RED)
    # control
    s.line([(362, y + 40), (362, 160), (428, 160)], color=BLUE)
    s.text(368, 104, "b0", 10, color=BLUE, weight=700, anchor="start", family="JBMono")
    s.rect(430, 132, 150, 66, GREY, "#8892a6")
    s.text(505, 148, "control", 11, weight=700)
    s.text(505, 166, "counter = n … 0", 9.5, family="JBMono")
    s.text(505, 182, "Z = 1  ⇒  end", 9.5, family="JBMono")
    s.text(300, 246, "start: X ← 0, DFF ← 0, A ← multiplicand, B ← multiplier, counter ← n", 10, color="#0f2a57",
           family="JBMono")
    return s.svg()


# ------------------------------------------------------------------ chapter 12 (characters)
def charmem360():
    """Memory map of the slide's byte variables (location counter = 0FFh)."""
    s = S(600, 262, "شکل: نقشهٔ حافظهٔ متغیرهای بایتی اسلاید (شمارندهٔ مکان = 0FFh) — نویسه‌ها هیچ هم‌ترازی ندارند و پشت سر هم می‌نشینند")
    mem = {0x102: "F1F2F3F4", 0x106: "04C0B104C0B1", 0x10C: "C8C1D4C8C1D4F3F3F3F3F35C5C5C"}
    val = {}
    for a, h in mem.items():
        for k in range(len(h) // 2):
            val[a + k] = h[2 * k:2 * k + 2]
    vars_ = [("VAR1", 0xFF, 3, "#fff3c4", "#b38f00", "DS 3C"), ("VAR2", 0x102, 4, FILL, BLUE, "DC C'1234'"),
             ("VAR3", 0x106, 6, "#dff3e6", GREEN, "DC 2X'4C0B1'"),
             ("VAR4", 0x10C, 14, "#fde0e8", "#b5523b", "DC 2C'HAM',5X'F3',C'***'"),
             ("VAR5", 0x11A, 8, "#ece7f8", "#6b4fa0", "DS 8X")]
    owner = {}
    for name, a, n, f, st, _ in vars_:
        for k in range(n):
            owner[a + k] = (f, st)
    x0, y0, cw, ch = 96, 14, 44, 22
    for r in range(10):
        base = 0xFC + 4 * r
        s.text(x0 - 10, y0 + r * ch + ch / 2 + 1, f"{base:06X}h", 10, anchor="end", family="JBMono", color="#5b6475")
        for k in range(4):
            a = base + k
            if a > 0x121:
                continue
            f, st = owner.get(a, ("#ffffff", "#c3cad6"))
            s.rect(x0 + k * cw, y0 + r * ch, cw, ch, f, "#9aa3b5", rx=0, sw=0.7)
            s.text(x0 + k * cw + cw / 2, y0 + r * ch + ch / 2 + 1, val.get(a, "--"), 10.5, family="JBMono",
                   color="#1d2433" if a in val else "#9aa3b5")
    lx = 320
    s.text(lx, y0 + 4, "Symbol   Address   definition", 10, anchor="start", family="JBMono", weight=700)
    for i, (name, a, n, f, st, d) in enumerate(vars_):
        y = y0 + 22 + i * 30
        s.rect(lx, y, 14, 14, f, st, rx=2)
        s.text(lx + 22, y + 7.5, f"{name}   {a:06X}h   {d}", 10, anchor="start", family="JBMono")
        s.text(lx + 22, y + 21, f"{n} bytes: {a:03X}h … {a + n - 1:03X}h", 9, anchor="start", color="#5b6475")
    s.text(lx, y0 + 186, "X'4C0B1' has 5 hex digits ⇒ a 0 is added on the left", 9.5, anchor="start", color="#9a6200")
    s.text(lx, y0 + 202, "⇒ 04 C0 B1; the factor 2 repeats it", 9.5, anchor="start", color="#9a6200")
    s.text(lx, y0 + 222, "C'1234' ⇒ F1 F2 F3 F4 (EBCDIC digits)", 9.5, anchor="start", color="#9a6200")
    return s.svg()


def mvcprop360():
    """Overlapping MVC: MVC VAR1+1(40),VAR1 propagates the first byte."""
    s = S(600, 196, "شکل: MVC هم‌پوشان — MVC بایت‌به‌بایت از چپ به راست کپی می‌کند؛ پس هر بایتی که می‌نویسد، منبعِ بایت بعدی می‌شود و بایت اول در کل ناحیه پخش می‌شود")
    before = ["00", "C0", "F2", "F3", "F4", "F3", "F4", "FF", "FF"]
    x0, cw, y1, y2, h = 90, 52, 52, 136, 24
    s.text(20, y1 + h / 2, "before", 10.5, anchor="start", weight=700)
    s.text(20, y2 + h / 2, "after", 10.5, anchor="start", weight=700)
    for k, v in enumerate(before):
        s.rect(x0 + k * cw, y1, cw, h, "#fff3c4" if k == 0 else FILL, "#9aa3b5", rx=0, sw=0.7)
        s.text(x0 + k * cw + cw / 2, y1 + h / 2 + 1, v, 11, family="JBMono")
        s.rect(x0 + k * cw, y2, cw, h, "#fff3c4", "#9aa3b5", rx=0, sw=0.7)
        s.text(x0 + k * cw + cw / 2, y2 + h / 2 + 1, "00", 11, family="JBMono")
        s.text(x0 + k * cw + cw / 2, y2 + h + 11, f"{0xFF + k:03X}", 8.5, family="JBMono", color="#5b6475")
    s.text(x0 + 9 * cw + 18, y1 + h / 2, "…", 14)
    s.text(x0 + 9 * cw + 18, y2 + h / 2, "…", 14)
    for k in range(4):
        xa, xb = x0 + k * cw + cw / 2, x0 + (k + 1) * cw + cw / 2
        s.raw(f'<path d="M{xa},{y1} C{xa + 6},{y1 - 26} {xb - 6},{y1 - 26} {xb},{y1 - 2}" fill="none" stroke="{RED}" stroke-width="1.3"/>')
        s.arrow(xb - 1, y1 - 7, xb, y1 - 1, color=RED, sw=1.3)
        s.text((xa + xb) / 2, y1 - 26, f"step {k + 1}", 8.5, color=RED)
    s.text(x0 + 4 * cw + 70, y1 - 26, "…  40 steps", 9.5, anchor="start", color=RED)
    s.text(300, y1 + h + 22, "MVC VAR1+1(40),VAR1 :  M[100h + i] ← M[0FFh + i],  i = 0, 1, …, 39  (in this order)", 10,
           family="JBMono", color="#0f2a57")
    return s.svg()


# ------------------------------------------------------------------ chapter 13 (decimal)
def _nib(s, x, y, txt, fill, w=22, h=24, color="#1d2433"):
    s.rect(x, y, w, h, fill, "#9aa3b5", rx=0, sw=0.7)
    s.text(x + w / 2, y + h / 2 + 1, txt, 11.5, family="JBMono", color=color)


def zonedpacked360():
    """-37084 in zoned and packed decimal, nibble by nibble."""
    s = S(600, 230, "شکل: عدد ‎−37084 در دو قالب دهدهی — منطقه‌ای: هر رقم یک بایت با نیم‌بایت ناحیه (F)، علامت به‌جای ناحیهٔ بایت آخر؛ فشرده: هر بایت دو رقم و نیم‌بایت آخر علامت (C مثبت، D منفی)")
    ZF, DF, SF = "#f3f5f9", "#e4edfb", "#fde0e8"
    s.text(20, 22, "zoned (unpacked) decimal: 5 bytes", 11, anchor="start", weight=700)
    x = 40
    for k, d in enumerate("37084"):
        z = "D" if k == 4 else "F"
        _nib(s, x, 34, z, SF if k == 4 else ZF, color=RED if k == 4 else "#5b6475")
        _nib(s, x + 22, 34, d, DF)
        s.text(x + 22, 70, ["F3", "F7", "F0", "F8", "D4"][k], 9.5, family="JBMono", color="#5b6475")
        x += 56
    s.text(330, 40, "zone nibble F (1111)", 10, anchor="start", color="#5b6475")
    s.text(330, 56, "digit nibble 0…9", 10, anchor="start", color=BLUE)
    s.text(330, 72, "last zone = sign: C (+), D (−)", 10, anchor="start", color=RED)
    s.text(20, 110, "packed decimal: 3 bytes", 11, anchor="start", weight=700)
    x = 40
    for k, d in enumerate("37084D"):
        _nib(s, x, 122, d, SF if k == 5 else DF, color=RED if k == 5 else "#1d2433")
        x += 22 + (12 if k % 2 else 0)
    for k, b in enumerate(["37", "08", "4D"]):
        s.text(62 + k * 56, 158, b, 9.5, family="JBMono", color="#5b6475")
    s.text(330, 128, "two digits per byte", 10, anchor="start", color=BLUE)
    s.text(330, 144, "sign in the last nibble", 10, anchor="start", color=RED)
    s.text(330, 160, "n digits ⇒ ⌈(n + 1) / 2⌉ bytes", 10, anchor="start", color="#0f2a57", family="JBMono")
    s.text(20, 196, "+1374  ⇒  zoned F1 F3 F7 C4  ·  packed 01 37 4C (a leading 0 fills the first nibble)", 10.5, anchor="start",
           family="JBMono", color="#3c4556")
    s.text(20, 216, "+374   ⇒  zoned F3 F7 C4 (prints as \"37D\"!)  ·  packed 37 4C", 10.5, anchor="start", family="JBMono",
           color="#3c4556")
    return s.svg()


def decflow360():
    """The two ways of decimal computation (slide 'Decimal Numbers Processing')."""
    s = S(600, 300, "شکل: دو راه محاسبهٔ دهدهی — مستقیم: PACK، دستورهای دهدهی (AP، SP، MP، DP، …)، UNPK؛ غیرمستقیم: PACK و CVB به دودویی، محاسبهٔ دودویی و برگشت با CVD و UNPK")
    C1, C2, C3 = "#fff3c4", "#e4edfb", "#dff3e6"
    s.box(20, 20, 150, 48, "input (characters)", 11, fill=C1, stroke="#b38f00", sub="zoned decimal")
    s.box(225, 20, 150, 48, "packed decimal", 11, fill=C2, stroke=BLUE, sub="2 digits / byte")
    s.box(430, 20, 150, 48, "binary", 11, fill=C3, stroke=GREEN, sub="register (32 bits)")
    s.arrow(170, 44, 223, 44)
    s.text(196, 34, "PACK", 10, weight=700, family="JBMono")
    s.arrow(375, 44, 428, 44)
    s.text(402, 34, "CVB", 10, weight=700, family="JBMono")
    s.box(225, 116, 150, 58, "decimal arithmetic", 11, fill=C2, stroke=BLUE, sub="ZAP AP SP MP DP CP")
    s.box(430, 116, 150, 58, "binary arithmetic", 11, fill=C3, stroke=GREEN, sub="A S M D AR SR MR DR AH …")
    s.arrow(300, 68, 300, 114)
    s.arrow(505, 68, 505, 114)
    s.box(20, 228, 150, 48, "output (characters)", 11, fill=C1, stroke="#b38f00", sub="zoned + OI X'F0'")
    s.box(225, 228, 150, 48, "packed result", 11, fill=C2, stroke=BLUE)
    s.box(430, 228, 150, 48, "binary result", 11, fill=C3, stroke=GREEN)
    s.arrow(300, 174, 300, 226)
    s.arrow(505, 174, 505, 226)
    s.arrow(428, 252, 377, 252)
    s.text(402, 242, "CVD", 10, weight=700, family="JBMono")
    s.arrow(223, 252, 172, 252)
    s.text(196, 242, "UNPK", 10, weight=700, family="JBMono")
    s.text(300, 200, "direct", 10, color=BLUE, anchor="start", weight=700)
    s.text(512, 200, "indirect", 10, color=GREEN, anchor="start", weight=700)
    return s.svg()


def pack360():
    """PACK and UNPK nibble movement."""
    s = S(600, 236, "شکل: PACK و UNPK — PACK نیم‌بایت‌های ناحیه را دور می‌ریزد و فقط در بایت آخر دو نیم‌بایت را جابه‌جا می‌کند؛ UNPK برعکس، جلوی هر رقم F می‌گذارد. هر دو از راست به چپ کار می‌کنند و اگر جا کم بیاید رقم‌های چپ حذف و اگر جا زیاد باشد با صفر پر می‌شود")
    ZF, DF, SF = "#f3f5f9", "#e4edfb", "#fde0e8"
    s.text(20, 20, "PACK NUM1(5),NUM2(4)", 11, anchor="start", weight=700, family="JBMono")
    # source zoned F1 F2 F3 D4 at x 330..
    xs = 330
    for k, (z, d) in enumerate([("F", "1"), ("F", "2"), ("F", "3"), ("D", "4")]):
        _nib(s, xs + k * 60, 36, z, SF if z == "D" else ZF, color=RED if z == "D" else "#9aa3b5")
        _nib(s, xs + k * 60 + 22, 36, d, DF)
    s.text(xs - 10, 48, "NUM2 =", 10.5, anchor="end", family="JBMono")
    xd = 60
    res = ["0", "0", "0", "0", "0", "1", "2", "3", "4", "D"]
    for k, d in enumerate(res):
        fill = SF if d == "D" else (DF if k >= 5 else "#ffffff")
        _nib(s, xd + k * 22 + (k // 2) * 8, 104, d, fill, color=RED if d == "D" else ("#1d2433" if k >= 5 else "#9aa3b5"))
    s.text(xd - 10, 116, "NUM1 =", 10.5, anchor="end", family="JBMono")
    # arrows digits
    targets = {0: 5, 1: 6, 2: 7}
    for k, t in targets.items():
        x1 = xs + k * 60 + 33
        x2 = xd + t * 22 + (t // 2) * 8 + 11
        s.arrow(x1, 60, x2, 102, color=BLUE, sw=1)
    s.arrow(xs + 3 * 60 + 33, 60, xd + 8 * 22 + 32 + 11, 102, color=BLUE, sw=1)
    s.arrow(xs + 3 * 60 + 11, 60, xd + 9 * 22 + 32 + 11, 102, color=RED, sw=1)
    s.text(470, 84, "swap in the last byte", 9.5, anchor="start", color=RED)
    s.text(150, 140, "zeros on the left", 9.5, color="#9aa3b5")
    # UNPK
    s.text(20, 170, "UNPK OUT(5),P(3)   with P = 01 23 4D", 11, anchor="start", weight=700, family="JBMono")
    x = 330
    for k, (z, d) in enumerate([("F", "0"), ("F", "1"), ("F", "2"), ("F", "3"), ("D", "4")]):
        _nib(s, x + k * 52, 186, z, SF if z == "D" else ZF, color=RED if z == "D" else "#5b6475")
        _nib(s, x + k * 52 + 22, 186, d, DF)
    s.text(x - 10, 198, "OUT =", 10.5, anchor="end", family="JBMono")
    s.text(x + 130, 226, "F0 F1 F2 F3 D4  (OI X'F0' on the last byte ⇒ printable \"01234\")", 9.5, color="#5b6475")
    return s.svg()


# ------------------------------------------------------------------ chapter 14 (TR, ICM/STCM/CLM, EX)
def tr360():
    """TR A(5),=C'0123456789': every byte is replaced by table[byte]."""
    s = S(600, 220, "شکل: TR هر بایت عملوند اول را «اندیس» جدول (عملوند دوم) می‌گیرد و آن را با خانهٔ متناظر جدول عوض می‌کند: M[S1+i] ← M[S2 + M[S1+i]]، از چپ به راست")
    arg = ["09", "01", "07", "03", "00"]
    out = ["F9", "F1", "F7", "F3", "F0"]
    x0, cw = 70, 46
    s.text(20, 40, "A", 12, weight=700, family="JBMono")
    s.text(20, 190, "A", 12, weight=700, family="JBMono")
    for k, v in enumerate(arg):
        _nib(s, x0 + k * cw, 28, v, "#fff3c4", w=cw, h=24)
        _nib(s, x0 + k * cw, 178, out[k], "#dff3e6", w=cw, h=24)
    s.text(x0 + 2.5 * cw, 16, "before: 09 01 07 03 00", 9.5, color="#5b6475")
    s.text(x0 + 2.5 * cw, 214, "after: C'91730'", 9.5, color="#5b6475")
    # table
    tx, tw = 330, 26
    s.text(tx - 6, 108, "table", 10.5, anchor="end", weight=700)
    for k in range(10):
        hi = k in (9, 1, 7, 3, 0)
        _nib(s, tx + k * tw, 96, f"F{k}", "#e4edfb" if hi else "#f3f5f9", w=tw, h=24)
        s.text(tx + k * tw + tw / 2, 132, str(k), 8.5, family="JBMono", color="#5b6475")
    s.text(tx + 5 * tw, 148, "=C'0123456789'  (offset 0 … 9)", 9.5, color="#5b6475", family="JBMono")
    for k, v in enumerate(arg):
        i = int(v, 16)
        xa = x0 + k * cw + cw / 2
        xt = tx + i * tw + tw / 2
        s.line([(xa, 52), (xt, 95)], color=BLUE, sw=0.9)
        s.line([(xt, 121), (xa, 177)], color=GREEN, sw=0.9)
    return s.svg()


def icm360():
    """ICM / STCM / CLM: the mask selects register bytes; memory bytes are consecutive."""
    s = S(600, 214, "شکل: ICM، STCM و CLM — هر بیت ماسک M3 = m3m2m1m0 یک بایت ثبات را انتخاب می‌کند؛ بایت‌های انتخاب‌شده به ترتیب با بایت‌های پشت سر هم حافظه از S2 جفت می‌شوند (مثال ICM 2,5,ARR)")
    s.text(20, 36, "mask 5 = 0101", 11, anchor="start", weight=700, family="JBMono")
    xr, cw = 200, 64
    bits = ["0", "1", "0", "1"]
    before = ["FF", "FF", "FF", "FF"]
    after = ["FF", "12", "FF", "34"]
    for k in range(4):
        sel = bits[k] == "1"
        s.text(xr + k * cw + cw / 2, 22, f"m{3 - k} = {bits[k]}", 10, family="JBMono", color=RED if sel else "#9aa3b5")
        _nib(s, xr + k * cw, 30, before[k], "#f3f5f9", w=cw, h=24)
        _nib(s, xr + k * cw, 150, after[k], "#fde0e8" if sel else "#f3f5f9", w=cw, h=24, color=RED if sel else "#1d2433")
        s.text(xr + k * cw + cw / 2, 186, ["31…24", "23…16", "15…8", "7…0"][k], 8.5, family="JBMono", color="#5b6475")
    s.text(xr - 8, 42, "R2 before", 10, anchor="end", family="JBMono")
    s.text(xr - 8, 162, "R2 after", 10, anchor="end", family="JBMono")
    xm = 230
    mem = ["12", "34", "56", "78"]
    for k in range(4):
        _nib(s, xm + k * 46, 92, mem[k], "#e4edfb" if k < 2 else "#ffffff", w=46, h=24, color="#1d2433" if k < 2 else "#9aa3b5")
    s.text(xm - 8, 104, "ARR", 10, anchor="end", family="JBMono")
    s.text(xm + 4 * 46 + 8, 104, "only 2 bytes used (two 1-bits)", 9.5, anchor="start", color="#5b6475")
    s.arrow(xm + 23, 116, xr + cw + cw / 2, 148, color=RED, sw=1.1)
    s.arrow(xm + 69, 116, xr + 3 * cw + cw / 2, 148, color=RED, sw=1.1)
    s.text(300, 206, "STCM: the same bytes go the other way (register → memory);  CLM: compared, CC as CLC", 9.5,
           color="#0f2a57")
    return s.svg()


def ex360():
    """EX r1,S2: execute a modified copy of the target instruction."""
    s = S(600, 236, "شکل: EX — دستور هدف (این‌جا MVC با طول 0) از حافظه کپی می‌شود، بایت دوم آن با بایت پایین r1 OR می‌شود و همین نسخهٔ تغییرکرده اجرا می‌شود؛ خود حافظه تغییر نمی‌کند و اجرا از دستور بعد از EX ادامه می‌یابد")
    s.rect(20, 20, 200, 160, "#f3f5f9", "#9aa3b5", rx=4)
    s.text(120, 34, "program", 10.5, weight=700)
    rows = [("EX 4,MOVE", "#fdeeee"), ("next instruction", "#ffffff"), ("…", "#ffffff"), ("MOVE: MVC DST(0),SRC", "#fff3c4")]
    for k, (t, f) in enumerate(rows):
        s.rect(32, 44 + k * 28, 176, 22, f, "#9aa3b5", rx=2, sw=0.8)
        s.text(120, 55 + k * 28, t, 10, family="JBMono")
    s.text(120, 166, "code: D2 00 | B1 D1 | B2 D2", 9.5, family="JBMono", color="#9a6200")
    s.rect(290, 40, 120, 34, "#dff3e6", GREEN)
    s.text(350, 52, "R4 = 0000000A", 10, family="JBMono")
    s.text(350, 66, "low byte 0A", 9, color="#5b6475")
    s.rect(270, 120, 300, 44, "#e4edfb", BLUE)
    s.text(420, 134, "temp:  D2 00 OR 0A  =  D2 0A …", 10.5, family="JBMono", weight=700)
    s.text(420, 152, "MVC DST(11),SRC  is executed", 10, family="JBMono")
    s.line([(208, 139), (240, 139), (240, 142), (268, 142)], color="#9a6200")
    s.text(244, 104, "copy", 9.5, color="#9a6200", anchor="start")
    s.arrow(350, 74, 380, 118, color=GREEN)
    s.text(372, 92, "OR into byte 1", 9.5, color=GREEN, anchor="start")
    s.line([(420, 164), (420, 200), (10, 200), (10, 83), (30, 83)], color=RED)
    s.text(300, 214, "then continue after EX (unless the target branched)", 9.5, color=RED)
    return s.svg()


def bases360():
    """Three base registers R12, R11, R9 cover three consecutive 4 KB windows."""
    s = S(600, 214, "شکل: سه ثبات پایه برای یک برنامهٔ ۱۲ کیلوبایتی — <code>USING *,12,11,9</code> پنجره‌های ۴۰۹۶ بایتی پشت سر هم را به R12، R11 و R9 می‌دهد؛ اسمبلر برای هر نماد ثبات پنجرهٔ خودش را برمی‌گزیند (برنامهٔ ۱۵-۱)")
    x0, y0, w, h = 40, 70, 520, 34
    segs = [("R12 = base = 2", "2 … 1001h", "#e4edfb", BLUE), ("R11 = base + 4096 = 1002h", "1002h … 2001h", "#dff3e6", GREEN),
            ("R9 = base + 8192 = 2002h", "2002h … 3001h", "#fff0d0", "#9a6200")]
    sw = w / 3
    for k, (lab, rng, fill, col) in enumerate(segs):
        s.rect(x0 + k * sw, y0, sw, h, fill, col, rx=0, sw=1.2)
        s.text(x0 + k * sw + sw / 2, y0 - 26, lab, 10, family="JBMono", color=col, weight=700)
        s.text(x0 + k * sw + sw / 2, y0 - 12, rng, 9.5, family="JBMono", color="#5b6475")
        s.line([(x0 + k * sw + 2, y0 - 4), (x0 + k * sw + 2, y0 + 1)], color=col, sw=1.2)
    s.text(x0 - 6, y0 + h / 2, "0", 9.5, anchor="end", family="JBMono", color="#5b6475")
    marks = [("NEAR (20h)", 0x20, "ST 2,NEAR", "5020 C01E", BLUE), ("FAR1 (1028h)", 0x1028, "L 2,FAR1", "5820 B026", GREEN),
             ("FAR2 (2030h)", 0x2030, "A 2,FAR2", "5A20 902E", "#9a6200")]
    for lab, adr, ins, code, col in marks:
        x = x0 + adr / 0x3002 * w
        s.rect(x - 3, y0 + 4, 6, h - 8, col, col, rx=1, sw=0.8)
        s.text(x + 6, y0 + h / 2, lab, 9.5, anchor="start", family="JBMono")
        s.arrow(x, y0 + h + 2, x, y0 + h + 26, color=col)
        s.text(x, y0 + h + 38, ins, 10, family="JBMono", weight=700)
        s.text(x, y0 + h + 53, code, 10, family="JBMono", color=col)
    s.text(300, 186, "D = address − (base register)   e.g.  1028h − 1002h = 026", 10, family="JBMono", color="#0f2a57")
    return s.svg()


def savechain360():
    """Save-area chain: MAIN → ADDER → FACT (terminal)."""
    s = S(600, 330, "شکل: زنجیرهٔ ناحیه‌های ذخیره در مثال ۳ — هر برنامه ثبات‌های فراخواننده را در ناحیهٔ <b>فراخواننده</b> ذخیره می‌کند (STM 14,12,12(13))، ناحیهٔ خودش را می‌سازد و نشانی ناحیهٔ قبلی را در کلمهٔ دوم آن می‌گذارد (+4)؛ FACT پایانی است و ناحیه ندارد")
    progs = [("OS", "BALR 14,15", "#f3f5f9", "#9aa3b5"), ("MAIN", "L 15,=V(ADDER)", "#e4edfb", BLUE),
             ("ADDER", "L 15,=V(FACT)", "#e4edfb", BLUE), ("FACT", "terminal", "#fdeeee", RED)]
    xs = [20, 165, 310, 455]
    for x, (name, sub, fill, col) in zip(xs, progs):
        s.rect(x, 18, 125, 44, fill, col, rx=4)
        s.text(x + 62, 33, name, 11.5, weight=700, family="JBMono")
        s.text(x + 62, 50, sub, 9.5, family="JBMono", color="#5b6475")
    for k in range(3):
        s.arrow(xs[k] + 125, 32, xs[k + 1] - 2, 32, color=BLUE)
        s.line([(xs[k + 1], 50), (xs[k] + 127, 50)], color=GREEN)
    s.text(152, 10, "call: BALR 14,15", 9, color=BLUE)
    s.text(152, 74, "return: BR 14", 9, color=GREEN)
    areas = [("OS area", "OS regs"), ("MAIN.SAVEA", "MAIN regs"), ("ADDER.SAVEA", "ADDER regs")]
    ay, rh = 120, 22
    for k, (name, regs) in enumerate(areas):
        x = xs[k]
        s.text(x + 70, ay - 12, name, 10.5, weight=700, family="JBMono")
        rows = [("+0", "—", "#f3f5f9"), ("+4", "back chain" if k else "…", "#e4edfb" if k else "#f3f5f9"),
                ("+8", "(forward)", "#f3f5f9"), ("+12…+71", regs, "#fff0d0")]
        for j, (off, lab, fill) in enumerate(rows):
            hh = rh * (2.6 if j == 3 else 1)
            yy = ay + j * rh
            s.rect(x + 34, yy, 91, hh, fill, "#9aa3b5", rx=0, sw=0.8)
            s.text(x + 30, yy + rh / 2, off, 8.5, anchor="end", family="JBMono", color="#5b6475")
            s.text(x + 79, yy + hh / 2, lab, 9, family="JBMono")
    # back chain arrows: area k word +4 -> area k-1
    for k in (1, 2):
        x = xs[k]
        s.line([(x + 34, ay + rh * 1.5), (x - 4, ay + rh * 1.5), (x - 4, ay - 26), (xs[k - 1] + 112, ay - 26), (xs[k - 1] + 112, ay - 2)],
               color=BLUE, sw=1.3)
    # who writes the registers (STM of the callee)
    for k in range(3):
        x = xs[k]
        s.line([(xs[k + 1] + 62, 64), (xs[k + 1] + 62, 92), (x + 120, ay + rh * 3 + 8)], color="#9a6200", sw=1.1, dash="4 3")
    s.text(482, 176, "STM 14,12,12(13)", 9, family="JBMono", color="#9a6200", anchor="start")
    s.text(482, 189, "of the callee", 9, color="#9a6200", anchor="start")
    s.text(300, 250, "while ADDER runs: R13 = ADDER.SAVEA ; FACT saves ADDER's registers there", 10, family="JBMono", color="#0f2a57")
    s.text(300, 268, "return: L 13,SAVEA+4 (back chain) before LM 14,12,12(13) ; BR 14", 10, family="JBMono", color="#0f2a57")
    s.text(300, 292, "the first word of each area is used by PL/I; forward chain (+8) is optional in the slides", 9.5, color="#5b6475")
    return s.svg()
