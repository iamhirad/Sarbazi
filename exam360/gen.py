"""Generated parts of the two exam documents: reference tables built from instr.py and machine code / traces produced by
the course assembler and simulator (patterns/verify/ibm360.py).  Nothing numeric in these tables is typed by hand."""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "patterns" / "verify"))
sys.path.insert(0, str(ROOT))
import ibm360  # noqa: E402
from ibm360 import CPU, assemble, ebcdic  # noqa: E402
import programs360  # noqa: E402
import exam360_progs  # noqa: E402
from instr import INSTR, BRANCH_ALIASES  # noqa: E402

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
PERSIAN = re.compile(r"[؀-ۿ]")
BASE12 = 0x10000


def fa(n):
    return str(n).translate(FA_DIGITS)


def esc(s):
    return html.escape(str(s), quote=False)


def m(s):
    return f'<span class="m">{s}</span>'


# ------------------------------------------------------------------ assembling one example line
BASES = {12: 0x10000, 11: 0x20000, 10: 0x30000, 9: 0x40000}   # the bases the slide examples assume


def encode(line, syms=None, base12=BASE12):
    presym = {f"B{r}": v for r, v in BASES.items()}
    presym["B12"] = base12
    presym.update(syms or {})
    src = ("T        START X'8000'\n" + "".join(f"         USING B{r},{r}\n" for r in BASES)
           + "         " + line + "\n         END")
    a = assemble(src, presym)
    row = [r for r in a.rows if r["kind"] == "ins"][0]
    return row["obj"].hex().upper(), row


def fields(row):
    return " ".join(f'{esc(n)}={esc(v)}' for n, v in row["fields"])


# ------------------------------------------------------------------ mini table language
def cell(v, head=False):
    tag = "th" if head else "td"
    v = v.strip()
    cls = []
    if v.startswith("!"):           # highlighted cell
        cls.append("hi")
        v = v[1:]
    if PERSIAN.search(re.sub(r"<[^>]+>", "", v)):
        cls.append("fa")
    else:
        cls.append("mo")
        v = v.replace("⇐", "⇒")      # the cell is laid out left to right: "gives" points right
    return f'<{tag} class="{" ".join(cls)}">{v}</{tag}>'


def lt_block(mt):
    """<lt [cls="..."] [cap="..."]> header | ... / rows </lt>: an LTR table, monospace cells, Persian cells RTL."""
    attrs, body = mt.group(1) or "", mt.group(2)
    cls = re.search(r'cls="([^"]*)"', attrs)
    cap = re.search(r'cap="([^"]*)"', attrs)
    lines = [ln for ln in body.strip("\n").split("\n") if ln.strip()]
    rows = []
    for k, ln in enumerate(lines):
        if ln.strip() == "--":
            rows.append('<tr class="gap"><td colspan="40"></td></tr>')
            continue
        cells = ln.split(" | ") if " | " in ln else ln.split("|")
        rows.append("<tr>" + "".join(cell(c, head=(k == 0)) for c in cells) + "</tr>")
    head, rest = rows[0], rows[1:]
    out = f'<table class="lt {cls.group(1) if cls else ""}"><thead>{head}</thead><tbody>{"".join(rest)}</tbody></table>'
    if cap:
        out += f'<p class="tcap">{cap.group(1)}</p>'
    return out


def bytes_block(mt):
    """<bytes start="106" [dir="←"] [cap=".."]> label | b0 b1 ... </bytes>: memory strip, low address on the left.
    Cells that differ from the row above are bold.  '..' = undefined (DS), '--' = outside the example."""
    attrs, body = mt.group(1) or "", mt.group(2)
    start = int(re.search(r'start="([0-9A-Fa-f]+)"', attrs).group(1), 16)
    d = re.search(r'dir="([^"]*)"', attrs)
    cap = re.search(r'cap="([^"]*)"', attrs)
    rows, prev, n = [], None, 0
    for ln in [x for x in body.strip("\n").split("\n") if x.strip()]:
        label, data = ln.split("|", 1)
        cells = data.split()
        n = max(n, len(cells))
        tds = []
        for k, c in enumerate(cells):
            hi = prev is not None and k < len(prev) and prev[k] != c
            cl = "hi" if hi else ""
            if c in ("..", "??"):
                c, cl = "??", cl + " un"
            if c == "--":
                cl += " out"
            tds.append(f'<td class="{cl.strip()}">{c}</td>')
        rows.append(f'<tr><th class="lab">{label.strip()}</th>{"".join(tds)}</tr>')
        prev = cells
    head = '<tr><th class="lab">Address →</th>' + "".join(f"<th>{start + k:X}</th>" for k in range(n)) + "</tr>"
    arrow = f'<span class="dir">{d.group(1)}</span>' if d else ""
    out = f'<table class="bytes"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
    out = f'<div class="bwrap">{out}{arrow}</div>'
    if cap:
        out += f'<p class="tcap">{cap.group(1)}</p>'
    return out


# ------------------------------------------------------------------ traced execution of one instruction
class TraceCPU(CPU):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.log, self.tracing = [], False

    def byte(self, a):
        v = super().byte(a)
        if self.tracing:
            self.log.append(("R", a & 0xFFFFFF, v))
        return v

    def put(self, a, v):
        super().put(a, v)
        if self.tracing:
            self.log.append(("W", a & 0xFFFFFF, v & 0xFF))

    def wr(self, a, v, n=4):
        super().wr(a, v, n)
        if self.tracing:
            for k in range(n):
                self.log.append(("W", (a + k) & 0xFFFFFF, self.mem[a + k]))

    def execute(self, ins, nxt, under_ex=False):
        self.tracing = True
        try:
            super().execute(ins, nxt, under_ex)
        finally:
            self.tracing = False


def traced(line, raw, syms=None, regs=None, base12=0):
    presym = {"B12": base12}
    presym.update(syms or {})
    src = "T        START X'8000'\n         USING B12,12\n" + line + "\n         END"
    a = assemble(src, presym)
    row = [r for r in a.rows if r["kind"] == "ins"][-1]
    R = {12: base12}
    R.update(regs or {})
    cpu = TraceCPU(a.image, R)
    for adr, data in raw.items():
        for k, b in enumerate(bytes.fromhex(data.replace(" ", ""))):
            cpu.mem[adr + k] = b
    cpu.pc = row["loc"]
    cpu.step()
    return cpu, row


def trace_table(spec):
    """Step table of one SS instruction: every write with the reads that preceded it, and the region after it."""
    line, raw, region = spec["line"], spec["raw"], spec["region"]
    cpu, row = traced(line, raw, spec.get("syms"), spec.get("regs"))
    start, n = region
    mem0 = {}
    for adr, data in raw.items():
        for k, b in enumerate(bytes.fromhex(data.replace(" ", ""))):
            mem0[adr + k] = b
    cur = dict(mem0)

    def strip(mark=None):
        cells = []
        for k in range(n):
            v = cur.get(start + k)
            txt = "??" if v is None else f"{v:02X}"
            cl = "hi" if start + k == mark else ""
            cells.append(f'<td class="{cl}">{txt}</td>')
        return "".join(cells)

    rows = [f'<tr><td class="st">0</td><td class="rd">—</td><td class="wr">قبل</td>{strip()}</tr>']
    reads, step = [], 0
    for kind, a, v in cpu.log:
        if kind == "R":
            reads.append(f"{a:X}={v:02X}")
            continue
        step += 1
        cur[a] = v
        rows.append(f'<tr><td class="st">{step}</td><td class="rd">{" ".join(reads) or "—"}</td>'
                    f'<td class="wr">{a:X}←{v:02X}</td>{strip(a)}</tr>')
        reads = []
    if reads:
        rows.append(f'<tr><td class="st">·</td><td class="rd">{" ".join(reads)}</td><td class="wr">—</td>{strip()}</tr>')
    head = ('<tr><th>#</th><th>read</th><th>write</th>' + "".join(f"<th>{start + k:X}</th>" for k in range(n)) + "</tr>")
    code = row["obj"].hex().upper()
    cap = spec.get("cap", "")
    cc = f" ، CC={ibm360.CCSTR[cpu.cc]}" if spec.get("cc") else ""
    title = f'<p class="trt"><code>{esc(line.strip())}</code> ⇒ <code>{code}</code>{cc} {cap}</p>'
    return title + f'<table class="trace"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


TRACES = {
    # session 12: MVC / XC overlap
    "mvc_prop": dict(line="         MVC   A+1(5),A", raw={0x100: "41 42 43 44 45 46 47"}, region=(0x100, 7),
                     syms={"A": 0x100}, cap="(انتشار بایت A به جلو)"),
    "mvc_left": dict(line="         MVC   A(5),A+1", raw={0x100: "41 42 43 44 45 46 47"}, region=(0x100, 7),
                     syms={"A": 0x100}, cap="(شیفت یک بایت به چپ)"),
    "xc_prop": dict(line="         XC    A+1(4),A", raw={0x100: "0F 33 55 FF 00 77"}, region=(0x100, 6),
                    syms={"A": 0x100}, cc=True, cap="(XC با مقصد یک خانه جلوتر)"),
    "oc_back": dict(line="         OC    A(4),A+1", raw={0x100: "01 02 04 08 10 20"}, region=(0x100, 6),
                    syms={"A": 0x100}, cc=True, cap="(OC با مقصد یک خانه عقب‌تر: هر بایت از مبدأ دست‌نخورده می‌خواند)"),
    "tr_ovl": dict(line="         TR    ARR(2),ARR", raw={0x100: "01 00 03"}, region=(0x100, 3), syms={"ARR": 0x100},
                   cap="(جدول = خود ARR)"),
    # session 13: PACK / UNPK overlap (lecture data)
    "pack_ovl": dict(line="         PACK  A(2),A(3)", raw={0x100: "F1 F2 C3"}, region=(0x100, 3), syms={"A": 0x100},
                     cap="(مبدأ و مقصد از یک آدرس)"),
    "unpk_ok": dict(line="         UNPK  ARR(3),ARR(2)", raw={0x100: "12 3C 00 00 00"}, region=(0x100, 5), syms={"ARR": 0x100},
                    cap="(هم‌پوشانی بی‌خطر)"),
    "unpk_bad": dict(line="         UNPK  ARR(3),ARR+1(3)", raw={0x100: "00 12 34 5C"}, region=(0x100, 4), syms={"ARR": 0x100},
                     cap="(هم‌پوشانی مخرب)"),
    "unpk_ham7": dict(line="         UNPK  HAM(7),HAM+2(5)", raw={0x106: "F0 C0 1D 00 10 0C 00 34 5D"}, region=(0x106, 9),
                      syms={"HAM": 0x106}, cap="(اسلاید ج۱۳ اس۲۰-۲۱، حافظهٔ جاری همان مرحله)"),
    "unpk_num2": dict(line="         UNPK  NUM2(6),NUM2(3)", raw={0x115: "77 7C 77 7C 77 7C"}, region=(0x115, 6),
                      syms={"NUM2": 0x115}, cap="(داده‌ای که واقعاً در آن مرحله است)"),
    "unpk_num2s": dict(line="         UNPK  NUM2(6),NUM2(3)", raw={0x115: "F7 F7 C7 7C 77 7C"}, region=(0x115, 6),
                       syms={"NUM2": 0x115}, cap="(داده‌ای که جدول اسلاید ۲۱ پیش از این دستور نشان می‌دهد)"),
    "pack_seq5": dict(line="         PACK  NUM2+5(7),NUM1+2(4)", raw={0xFD: "00 23 4D 01 23 4D F1 F2 F3 D4 00 39 1C F3 F9 C1 00 04 5F F4 F5"},
                      region=(0xFF, 15), syms={"NUM1": 0xFD, "NUM2": 0x102}, cap="(اسلاید ج۱۳ اس۱۳-۱۴)"),
}


# ------------------------------------------------------------------ program listings
def prog(pid):
    if pid in programs360.P360:
        return programs360.P360[pid]
    return exam360_progs.EP[pid]


def lst(pid, comments=True, small=False):
    """Compact listing: Loc | Object code | source statement | (comment)."""
    title, src = prog(pid)
    a = assemble(src)
    rows = []
    for r in a.rows:
        if r["kind"] == "comment":
            continue
        lab, mn, ops = esc(r.get("label") or ""), esc(r.get("mn") or ""), esc(r.get("ops") or "")
        cm = esc(r.get("comment", "")) if comments else ""
        if PERSIAN.search(cm):
            cm = f'<span class="fa">{cm}</span>'
        if r["kind"] in ("dir", "equ"):
            loc = "%06X" % r["loc"] if r["mn"] in ("START", "EQU", "USING") else ""
            if r["mn"] in ("USING", "DROP", "END", "LTORG"):
                loc = ""
            code = ""
        else:
            loc = "%06X" % r["loc"]
            obj = r.get("obj", b"")
            code = obj.hex().upper()
            if r["kind"] in ("dc", "ds") and len(code) > 12:
                code = code[:12] + "…"
            if r["kind"] == "ds":
                code = ""
            elif r["kind"] == "ins":
                code = " ".join(code[i:i + 4] for i in range(0, len(code), 4))
        stm = f"{lab:<8} {mn:<5} {ops}".rstrip()
        rows.append(f'<tr><td class="ad">{loc}</td><td class="mc">{code}</td><td class="sr">{stm}</td>'
                    + (f'<td class="cm">{cm}</td>' if comments else "") + "</tr>")
    cls = "lst small" if small else "lst"
    return f'<table class="{cls}"><tbody>{"".join(rows)}</tbody></table>'


def srccode(pid):
    title, src = prog(pid)
    out = []
    for ln in src.strip("\n").split("\n"):
        out.append(esc(ln.rstrip()))
    return '<pre class="code">' + "\n".join(out) + "</pre>"


def symtab(pid, names=None):
    title, src = prog(pid)
    a = assemble(src)
    syms = a.sym if hasattr(a, "sym") else {}
    items = [(k, v) for k, v in syms.items() if (names is None or k in names) and not k.startswith("=")]
    cells = " ".join(f'<span class="kv">{esc(k)} = {v.v if hasattr(v, "v") else v:06X}</span>' for k, v in items)
    return f'<div class="ltr symt">{cells}</div>'


# ------------------------------------------------------------------ reference tables
def instr_table(fmts=None, compact=False, idp="i", names=None):
    rows = []
    for d in INSTR:
        if fmts and d["fmt"] not in fmts:
            continue
        if names and d["mn"] not in names:
            continue
        code, row = encode(d["ex"][0], d["ex"][1])
        ex = f'<code>{esc(d["ex"][0])}</code><br><code class="mc">{code}</code>'
        cc = esc(d["cc"])
        if d.get("cc_real"):
            cc += f'<div class="real">واقعی: {esc(d["cc_real"])}</div>'
        lim = d.get("lim", "")
        al = d.get("align", "—")
        rid = f'{idp}-{d["mn"]}'
        if compact:
            rows.append(
                f'<tr><td class="mn"><span id="{rid}">{d["mn"]}</span></td><td class="op">{d["op"]:02X}</td><td class="fm">{d["fmt"]}</td>'
                f'<td class="sy">{esc(d["syn"])}</td><td class="ef">{esc(d["eff"])}</td><td class="cc">{cc}</td>'
                f'<td class="ex">{ex}</td><td class="tp">{esc(al) if al != "—" else ""}{("<br>" if al != "—" and (lim or d.get("trap")) else "")}'
                f'{esc(lim)}{(" " if lim else "")}{esc(d.get("trap", ""))}</td></tr>')
        else:
            rows.append(
                f'<tr><td class="mn"><span id="{rid}">{d["mn"]}</span><div class="ref">{esc(d["ref"])}</div></td><td class="op">{d["op"]:02X}</td>'
                f'<td class="fm">{d["fmt"]}</td><td class="sy">{esc(d["syn"])}</td><td class="ef">{esc(d["eff"])}</td>'
                f'<td class="cc">{cc}</td><td class="al">{esc(al)}</td><td class="ex">{ex}<div class="fd">{esc(fields(row))}</div></td>'
                f'<td class="tp">{esc(lim)}{"<br>" if lim else ""}{esc(d.get("trap", ""))}</td></tr>')
    if compact:
        head = ("<tr><th>Mn</th><th>Op</th><th>Fmt</th><th>Syntax</th><th>اثر</th><th>CC</th><th>مثال ⇐ کد</th>"
                "<th>هم‌ترازی، محدودیت، دام</th></tr>")
    else:
        head = ("<tr><th>Mn</th><th>Op</th><th>Fmt</th><th>Syntax</th><th>اثر</th><th>CC</th><th>Align</th>"
                "<th>مثال ⇐ کد ماشین</th><th>استثنا و دام امتحانی</th></tr>")
    cls = "itab compact" if compact else "itab"
    return f'<table class="{cls}"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


def opcode_index(idp="i"):
    items = sorted(INSTR, key=lambda d: d["op"])
    cells = "".join(f'<a class="oi" href="#{idp}-{d["mn"]}"><b>{d["op"]:02X}</b> {d["mn"]}<small>{d["fmt"]}</small></a>' for d in items)
    return f'<div class="opidx">{cells}</div>'


def alpha_index(pages=None, idp="i"):
    names = sorted([d["mn"] for d in INSTR])
    out = []
    for n in names:
        pg = fa(pages.get(f"{idp}-{n}", "")) if pages else "۰"
        out.append(f'<a class="ai" href="#{idp}-{n}"><span>{n}</span><span class="pg">{pg}</span></a>')
    return f'<div class="alidx">{"".join(out)}</div>'


def index_ids(idp="i"):
    return [f"{idp}-{d['mn']}" for d in INSTR]


def mask_table():
    names = {}
    for a, k in BRANCH_ALIASES:
        names.setdefault(k, []).append(a)
    arith = ["صفر", "منفی", "مثبت", "سرریز"]
    comp = ["=", "<", ">", "—"]
    tm = ["همه 0", "مخلوط", "—", "همه 1"]
    rows = []
    for k in range(16):
        ccs = [c for c in range(4) if k & (8 >> c)]
        al = "/".join(names.get(k, [])) or "—"
        alr = "/".join(x + "R" for x in names.get(k, []) if x != "NOP") or ("NOPR" if k == 0 else "—")
        code, _ = encode(f"BC {k},0(0,12)")
        rows.append(f'<tr><td class="mo">{k}</td><td class="mo">{k:04b}</td><td class="mo">{",".join(f"{c:02b}" for c in ccs) or "∅"}</td>'
                    f'<td class="fa">{"، ".join(arith[c] for c in ccs) or "هرگز"}</td>'
                    f'<td class="mo">{" ".join(comp[c] for c in ccs if comp[c] != "—") or "—"}</td>'
                    f'<td class="fa">{"، ".join(tm[c] for c in ccs if tm[c] != "—") or "—"}</td>'
                    f'<td class="mo">{al}</td><td class="mo">{alr}</td><td class="mo">{code}</td></tr>')
    head = ("<tr><th>M</th><th>bits 8 4 2 1</th><th>CCها</th><th>بعد حساب</th><th>بعد مقایسه</th><th>بعد TM</th>"
            "<th>BC alias</th><th>BCR alias</th><th>BC M,0(0,12)</th></tr>")
    return f'<table class="lt mask"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


def ebcdic_table():
    groups = [("0-9", "0123456789"), ("A-I", "ABCDEFGHI"), ("J-R", "JKLMNOPQR"), ("S-Z", "STUVWXYZ"),
              ("a-i", "abcdefghi"), ("j-r", "jklmnopqr"), ("s-z", "stuvwxyz")]
    rows = []
    for name, chars in groups:
        codes = ebcdic(chars).hex().upper()
        cells = "".join(f"<td>{c}<small>{codes[2 * k:2 * k + 2]}</small></td>" for k, c in enumerate(chars))
        rows.append(f'<tr><th>{name}</th>{cells}</tr>')
    sp = " .<(+|&!$*);-/,%_>?:#@'=\""
    cells = "".join(f"<td>{esc(c) if c != ' ' else 'SP'}<small>{ebcdic(c).hex().upper()}</small></td>" for c in sp)
    rows.append(f'<tr><th>ویژه</th>{cells}</tr>')
    return f'<table class="ebc"><tbody>{"".join(rows)}</tbody></table>'


def formats_table():
    ex = [("RR", "AR 2,7", {}), ("RX", "L 2,ARR(4)", {"ARR": 0x10123}), ("RS", "LM 13,3,6(5)", {}),
          ("SI", "MVI VAR1,C'A'", {"VAR1": 0x100C8}), ("SS1", "MVC 10(9,9),1(7)", {}), ("SS2", "AP 2(2,2),3(3,3)", {})]
    lay = {"RR": "OP₈ r1₄ r2₄", "RX": "OP₈ r1₄ X2₄ B2₄ D2₁₂", "RS": "OP₈ r1₄ r3/M3₄ B2₄ D2₁₂", "SI": "OP₈ I2/M2₈ B1₄ D1₁₂",
           "SS1": "OP₈ (L−1)₈ B1₄ D1₁₂ B2₄ D2₁₂", "SS2": "OP₈ (L1−1)₄ (L2−1)₄ B1₄ D1₁₂ B2₄ D2₁₂"}
    top = {"RR": "00", "RX": "01", "RS": "10", "SI": "10", "SS1": "11", "SS2": "11"}
    ln = {"RR": 2, "RX": 4, "RS": 4, "SI": 4, "SS1": 6, "SS2": 6}
    ea = {"RR": "—", "RX": "(B2)+(X2)+D2", "RS": "(B2)+D2", "SI": "(B1)+D1", "SS1": "(B1)+D1 ، (B2)+D2", "SS2": "(B1)+D1 ، (B2)+D2"}
    rows = []
    for f, line, syms in ex:
        code, row = encode(line, syms)
        rows.append(f'<tr><td>{f}</td><td>{lay[f]}</td><td>{ln[f]}</td><td>{top[f]}xxxxxx</td><td>{ea[f]}</td>'
                    f'<td>{esc(line)}</td><td>{code}</td><td>{esc(fields(row))}</td></tr>')
    head = "<tr><th>Fmt</th><th>fields (bits)</th><th>bytes</th><th>opcode</th><th>EA</th><th>example</th><th>code</th><th>fields</th></tr>"
    return f'<table class="lt fmts"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


def savearea_table(compact=False):
    regs = ["(PL/I)", "back ← R13 قبلی", "forward → SA بعدی"] + [f"R{r}" for r in (14, 15)] + [f"R{r}" for r in range(0, 13)]
    rows = []
    for k in range(18):
        off = 4 * k
        who = regs[k]
        note = ""
        if k == 0:
            note = "رزرو (استفادهٔ PL/I طبق اسلاید)"
        elif k == 1:
            note = "callee: ST 13,SA+4 (آدرس SA فراخواننده)"
        elif k == 2:
            note = "در برنامه‌های اسلاید پر نمی‌شود"
        elif k == 3:
            note = "لینک بازگشت؛ STM 14,12,12(13) از اینجا"
        elif k == 17:
            note = "پایهٔ فراخواننده؛ آخرین بایت 71 (47h)"
        elif k == 6:
            note = "R1 خروجی: با LM 14,2 / LM 3,12 دور زده می‌شود"
        rows.append(f'<tr><td class="mo">{k}</td><td class="mo">+{off}</td><td class="mo">+{off:02X}h</td>'
                    f'<td class="mo">{who}</td><td class="fa">{note}</td></tr>')
    head = "<tr><th>خانه</th><th>offset (dec)</th><th>hex</th><th>محتوا</th><th>نکته</th></tr>"
    return f'<table class="lt sa{" compact" if compact else ""}"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


def call_trace(pid="x15save", poo=False):
    """Run a program with nested calls and tabulate every linkage step: R12-R15 after it and the words it stored."""
    title, src = prog(pid)
    a = assemble(src)
    byloc = {r["loc"]: r for r in a.rows if r["kind"] == "ins"}
    cpu = TraceCPU(a.image, poo=poo)
    cpu.R[13], cpu.R[14] = programs360.SAVE, programs360.RET
    cpu.mem[programs360.RET], cpu.mem[programs360.RET + 1] = 0x0A, 0x0E
    areas = sorted([(v[0], k) for k, v in a.sym.items() if k.startswith("SAVE")] + [(programs360.SAVE, "OS-SA")])

    def sym(adr):
        best = None
        for base, name in areas:
            if base <= adr < base + 72:
                best = (name, adr - base)
        return f"{best[0]}+{best[1]}" if best else f"{adr:X}"

    rows, pc = [], a.entry if a.entry is not None else a.start
    cpu.pc = pc
    for _ in range(500):
        r = byloc.get(cpu.pc)
        loc = cpu.pc
        cpu.log = []
        try:
            cpu.step()
        except ibm360.Halt:
            break
        if r is None:
            continue
        mn, ops = r["mn"], r["ops"]
        if not (mn in ("STM", "LM", "BALR", "BR") or re.match(r"(13|14|15),", ops)):
            continue
        writes = sorted({w[1] for w in cpu.log if w[0] == "W"})
        mem = ""
        if writes:
            lo, hi = writes[0], writes[-1]
            mem = f"{sym(lo)}..{sym(hi)}" if hi - lo > 3 else f"{sym(lo)} = {cpu.rd(lo) & 0xFFFFFF:06X}"
            if mn == "STM":
                mem += " ← R14..R12"
        who = r.get("label") or ""
        rows.append(f'<tr><td>{loc:03X}</td><td class="sr">{esc(who):<5} {mn} {esc(ops)}</td>'
                    + "".join(f"<td>{cpu.R[k] & 0xFFFFFF:06X}</td>" for k in (12, 13, 14, 15))
                    + f'<td class="mem">{mem}</td></tr>')
    head = "<tr><th>Loc</th><th>statement</th><th>R12</th><th>R13</th><th>R14</th><th>R15</th><th>written</th></tr>"
    syms = " ".join(f'{n} = {b:X}h' for b, n in areas)
    return (f'<table class="lt calltr"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
            f'<p class="tcap ltr">{syms}؛ RET = {programs360.RET:X}h</p>')


GEN = {
    "calltr": call_trace,
    "instr": lambda: instr_table(),
    "instr_c": lambda: instr_table(compact=True, idp="c"),
    "opidx": lambda: opcode_index(),
    "opidx_c": lambda: opcode_index("c"),
    "masks": mask_table,
    "ebcdic": ebcdic_table,
    "formats": formats_table,
    "savearea": lambda: savearea_table(),
    "savearea_c": lambda: savearea_table(True),
}


ENC_LOG = []          # (instruction, slide code, assembled code) for the QA report


def group_code(code):
    return " ".join(code[i:i + 4] for i in range(0, len(code), 4))


def enc_block(mt):
    """<enc [cap=".."]> ASM | SYM=hex,SYM=hex | slide code | note </enc>: assemble each line (bases R12=10000h, R11=20000h,
    R10=30000h, R9=40000h unless B12=... is given), print code + fields and compare with the code the slide shows."""
    attrs, body = mt.group(1) or "", mt.group(2)
    cap = re.search(r'cap="([^"]*)"', attrs)
    rows = []
    for ln in [x for x in body.strip("\n").split("\n") if x.strip()]:
        parts = [c.strip() for c in ln.split("|")]
        parts += [""] * (4 - len(parts))
        line, syms, slide, note = parts[:4]
        sy, b12 = {}, BASE12
        for kv in [x for x in syms.split(",") if x.strip()]:
            k, v = kv.split("=")
            if k.strip() == "B12":
                b12 = int(v, 16)
            else:
                sy[k.strip()] = int(v, 16)
        code, row = encode(line, sy, b12)
        ok = ""
        if slide:
            ENC_LOG.append((line, slide, code))
            ok = "✓" if slide.replace(" ", "").upper() == code else f"≠ اسلاید: {slide}"
        notec = f'<td class="fa">{note}</td>' if note else '<td></td>'
        rows.append(f'<tr><td class="mo l">{esc(line)}</td><td class="mo"><b>{group_code(code)}</b></td>'
                    f'<td class="mo small">{esc(fields(row))}</td><td class="mo">{ok}</td>{notec}</tr>')
    head = "<tr><th>Assembly</th><th>Machine code</th><th>fields</th><th>اسلاید</th><th>نکته</th></tr>"
    out = f'<table class="lt enc"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
    if cap:
        out += f'<p class="tcap">{cap.group(1)}</p>'
    return out


PAIR = {"MR", "DR", "M", "D", "SLDL", "SRDL", "SLDA", "SRDA"}


def parse_val(v):
    v = v.strip()
    if v.lower().endswith("h"):
        return int(v[:-1], 16) & 0xFFFFFFFF
    return int(v) & 0xFFFFFFFF


def run_line(line, ctx, poo):
    from ibm360_tests import one
    regs, raw, syms, cc = ctx
    return one("         " + line, regs=dict(regs), raw=dict(raw), syms=dict(syms), cc=cc, poo=poo)


def run_block(mt):
    """<run [cap=".."] [show="mem:ADDR:N"]> ASM | R2=-33,R7=5,@10100=0012,SYM=10100,CC=0 | slide says | show </run>
    Executes each line in the course mode and in the real-machine mode; prints r1 (and r1+1 for even-odd pairs) or the
    requested registers/bytes after execution and both condition codes."""
    attrs, body = mt.group(1) or "", mt.group(2)
    cap = re.search(r'cap="([^"]*)"', attrs)
    rows = []
    for ln in [x for x in body.strip("\n").split("\n") if x.strip()]:
        parts = [c.strip() for c in ln.split("|")]
        parts += [""] * (4 - len(parts))
        line, setup, slide, show = parts[:4]
        regs, raw, syms, cc = {}, {}, {}, 0
        for tok in [t.strip() for t in setup.split(",") if t.strip()]:
            k, v = tok.split("=")
            if re.fullmatch(r"R\d+", k):
                regs[int(k[1:])] = parse_val(v)
            elif k.startswith("@"):
                raw[int(k[1:], 16)] = v.replace(" ", "")
            elif k == "CC":
                cc = int(v, 2) if len(v) == 2 else int(v)
            else:
                syms[k] = int(v, 16)
        ctx = (regs, raw, syms, cc)
        res = []
        for poo in (False, True):
            try:
                code, cpu, row = run_line(line, ctx, poo)
                res.append((code, cpu, row, None))
            except ibm360.Halt as h:
                res.append((None, None, None, str(h).split(":")[0]))
        code = res[0][0] or res[1][0] or encode(line, syms)[0]
        mn = line.split()[0]
        def items_of(cpu, row):
            items = []
            if show:
                for it in show.split(","):
                    it = it.strip()
                    if it.startswith("@"):
                        a, n = it[1:].split(":")
                        a, n = int(a, 16), int(n)
                        items.append(f"M[{a:X}]=" + " ".join(f"{cpu.mem.get(a + k, 0):02X}" for k in range(n)))
                    elif it == "PC":
                        items.append(f"PC={cpu.pc:06X}")
                    else:
                        r = int(it[1:])
                        items.append(f"R{r}={cpu.R[r]:08X} ({ibm360.s32(cpu.R[r])})")
            else:
                fl = row["fields"]
                r1 = fl[1][1] if len(fl) > 1 and fl[1][0] == "r1" else None
                try:
                    r1 = int(r1, 16)
                except (TypeError, ValueError):
                    r1 = None
                if r1 is not None:
                    rr = [r1, r1 + 1] if mn in PAIR else [r1]
                    items = [f"R{r}={cpu.R[r]:08X} ({ibm360.s32(cpu.R[r])})" for r in rr]
                if cpu.pc != row["loc"] + len(row["obj"]):
                    items.append(f"PC←{cpu.pc:06X}")
            return items

        if res[0][1] is None:
            after, ccc = f'<span class="fa">استثنا: {esc(res[0][3])}</span>', "—"
        else:
            cpu = res[0][1]
            items = items_of(cpu, res[0][2])
            after = "<br>".join(items)
            if res[1][1] is not None:
                real = items_of(res[1][1], res[1][2])
                if real != items:
                    after += '<div class="real">واقعی: ' + "<br>".join(real) + "</div>"
            elif res[1][3]:
                after += f'<div class="real">واقعی: استثنا ({esc(res[1][3])})</div>'
            ccc = ibm360.CCSTR[cpu.cc] if cpu.cc != cc or mn not in NOCC else "—"
        if res[1][1] is None:
            ccr = f'<span class="fa">استثنا</span>' if res[0][1] is not None else "—"
        else:
            ccr = ibm360.CCSTR[res[1][1].cc] if res[1][1].cc != cc or mn not in NOCC else "—"
            if mn in NOCC_REAL and res[1][1].cc == cc:
                ccr = "بدون تغییر"
        same = "" if ccc == ccr or res[0][1] is None else ' class="hi"'
        rows.append(f'<tr><td class="mo l">{esc(line)}</td><td class="mo small">{esc(setup).replace(",", ",<wbr>")}</td><td class="mo">{group_code(code)}</td>'
                    f'<td class="mo l">{after}</td><td class="mo">{ccc}</td><td class="mo"{same}>{ccr}</td>'
                    f'<td class="fa">{slide}</td></tr>')
    head = ("<tr><th>Assembly</th><th>پیش از اجرا</th><th>کد</th><th>پس از اجرا</th><th>CC درس</th><th>CC واقعی</th>"
            "<th>اسلاید / نکته</th></tr>")
    out = f'<table class="lt run"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
    if cap:
        out += f'<p class="tcap">{cap.group(1)}</p>'
    return out


NOCC = {"LR", "L", "ST", "LA", "LM", "STM", "BCTR", "BCT", "BC", "BCR", "BAL", "BALR", "LH", "STH", "IC", "STC", "MVC", "MVI",
        "SLL", "SRL", "SLDL", "SRDL", "BXLE", "BXH", "STCM", "CVB", "CVD", "PACK", "UNPK", "TR", "EX"}
NOCC |= {a for a, _ in BRANCH_ALIASES} | {a + "R" for a, _ in BRANCH_ALIASES}
NOCC_REAL = {"MR", "DR", "M", "D", "MH", "MP", "DP"}


def dff_trace(a, b, n=4):
    """Add-and-shift multiplier of lecture 11 (slides 33-35): DFF:X:B, counter n, rows like the slide."""
    m = (1 << n) - 1
    dff, x, bb, cnt = 0, 0, b & m, n
    rows = []

    def row(op):
        rows.append(f'<tr><td>{dff}</td><td>{x:0{n}b}</td><td>{bb:0{n}b}</td><td>{bb & 1}</td><td>{cnt}</td><td class="fa">{op}</td></tr>')
    while cnt:
        if bb & 1:
            row("Add: DFF:X ← X + A")
            t = x + (a & m)
            dff, x = t >> n, t & m
        row("Shift: DFF:X:B ≫ 1")
        full = (dff << (2 * n)) | (x << n) | bb
        full >>= 1
        dff, x, bb = 0, (full >> n) & m, full & m
        cnt -= 1
    row("پایان")
    res = (x << n) | bb
    assert res == (a & m) * (b & m)
    head = "<tr><th>DFF</th><th>X</th><th>B</th><th>b0</th><th>Counter</th><th>عمل بعدی</th></tr>"
    return (f'<table class="lt dff"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
            f'<p class="tcap">A = {a & m:0{n}b} ({a & m})، B = {b & m:0{n}b} ({b & m}) ⇐ X:B = {res:0{2 * n}b} = {res}</p>')


SEQS = {
    # lecture 12 slides 2-10: chained MVC examples on the slide's data (LC = 0FFh before VAR1)
    "mvc12": dict(
        lines=["MVC VAR1(4),VAR3", "MVC VAR1+2(3),VAR3-3", "MVC VAR5(7),=C'ABCDEFG'", "MVC VAR3(3),=F'-1'",
               "MVC VAR1(1),=H'0'", "MVC VAR1+1(40),VAR1"],
        syms={"VAR1": 0xFF, "VAR2": 0x102, "VAR3": 0x106, "VAR4": 0x10C, "VAR5": 0x11A},
        raw={0x102: "F1 F2 F3 F4 04 C0 B1 04 C0 B1 C8 C1 D4 C8 C1 D4 F3 F3 F3 F3 F3 5C 5C 5C"},
        region=(0xFC, 44), split=16),
    # lecture 13 slides 9-14: chained PACK examples on the zoned data of slide 5 (LC = 0FDh before NUM1)
    "pack13": dict(
        lines=["PACK NUM1(5),NUM2(4)", "PACK NUM4(3),NUM4+3(2)", "PACK NUM3(3),NUM3+3(3)", "PACK NUM1(2),NUM2(4)",
               "PACK NUM2+5(7),NUM1+2(4)"],
        syms={"NUM1": 0xFD, "NUM2": 0x102, "NUM3": 0x106, "NUM4": 0x10C},
        raw={0x102: "F1 F2 F3 D4 F3 F9 C1 F3 F9 C1 F1 F2 F3 F4 F5"},
        region=(0xFC, 24), split=12),
    # lecture 13 slides 17-22: chained UNPK examples on the packed data of slide 6 (LC = 0FEh before PN1)
    "unpk13": dict(
        lines=["UNPK PN1-2(6),NUM(4)", "UNPK NUM2-5(5),P4+1(2)", "UNPK HAM(2),HAM+3(3)", "UNPK HAM(7),HAM+2(5)",
               "UNPK NUM2(6),NUM2(3)"],
        syms={"PN1": 0xFE, "NUM": 0x102, "HAM": 0x106, "P4": 0x10C, "NUM2": 0x115},
        raw={0xFE: "12 3D 73 2C 00 00 00 0C 1D 1D 1D 00 10 0C 00 34 5D", 0x115: "77 7C 77 7C 77 7C"},
        region=(0xFC, 32), split=16),
    # lecture 13 slides 25-28: chained AP examples on the same packed data
    "ap13": dict(
        lines=["AP PN1(2),PN1+2(2)", "AP NUM(4),NUM2+4(2)", "AP HAM(1),P4(3)"],
        syms={"PN1": 0xFE, "NUM": 0x102, "HAM": 0x106, "P4": 0x10C, "NUM2": 0x115},
        raw={0xFE: "12 3D 73 2C 00 00 00 0C 1D 1D 1D 00 10 0C 00 34 5D", 0x115: "77 7C 77 7C 77 7C"},
        region=(0xFC, 32), split=16),
}


def seq_mem(name):
    """Run a chained sequence one statement at a time and draw the memory region after each step (low address left;
    ?? = never defined; bold = changed by that step)."""
    sp = SEQS[name]
    presym = {"B12": 0, "B11": 0x8000}
    presym.update(sp["syms"])
    src = ("T        START X'8000'\n         USING B12,12\n         USING B11,11\n"
           + "".join("         " + ln + "\n" for ln in sp["lines"]) + "         EOJ\n         END")
    a = assemble(src, presym)
    cpu = TraceCPU(a.image, {12: 0, 11: 0x8000})
    known = set()
    for adr, data in sp["raw"].items():
        for k, b in enumerate(bytes.fromhex(data.replace(" ", ""))):
            cpu.mem[adr + k] = b
            known.add(adr + k)
    start, n = sp["region"]
    snaps = [("پیش از اجرا", {k: cpu.mem.get(k) for k in known})]
    for r in [r for r in a.rows if r["kind"] == "ins"][:len(sp["lines"])]:
        cpu.log = []
        cpu.pc = r["loc"]
        cpu.step()
        known |= {w[1] for w in cpu.log if w[0] == "W"}      # every byte the instruction stored is now defined
        snaps.append((f'{r["mn"]} {r["ops"]}', {k: cpu.mem.get(k) for k in known}))
    out = []
    split = sp.get("split", n)
    for s0 in range(start, start + n, split):
        cols = list(range(s0, min(start + n, s0 + split)))
        head = '<tr><th class="lab">Address →</th>' + "".join(f"<th>{c:X}</th>" for c in cols) + "</tr>"
        rows, prev = [], None
        for label, mem in snaps:
            tds = []
            for c in cols:
                v = mem.get(c)
                txt = "??" if v is None else f"{v:02X}"
                cl = "un" if v is None else ""
                if prev is not None and prev.get(c) != v:
                    cl += " hi"
                tds.append(f'<td class="{cl.strip()}">{txt}</td>')
            rows.append(f'<tr><th class="lab"><code>{esc(label)}</code></th>{"".join(tds)}</tr>')
            prev = mem
        out.append(f'<div class="bwrap"><table class="bytes seq"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>')
    return "".join(out)


def cite(mt):
    """{{s:13:20}} or {{s:13:20-21}} -> [ج۱۳ اس۲۰ · ص۱۰]: session, printed slide(s), PDF page (two slides a page)."""
    ses, sl = mt.group(1), mt.group(2)
    a, _, b = sl.partition("-")
    pa, pb = (int(a) + 1) // 2, (int(b or a) + 1) // 2
    pg = fa(pa) if pa == pb else f"{fa(pa)}-{fa(pb)}"
    return f'<span class="src">[ج{fa(ses)} اس{fa(sl)} · ص{pg}]</span>'


def expand(body, pages=None):
    body = re.sub(r"\{\{s:(\d+):([\d-]+)\}\}", cite, body)
    body = re.sub(r"\{\{seq:(\w+)\}\}", lambda mt: seq_mem(mt.group(1)), body)
    body = re.sub(r"\{\{dff:(\d+):(\d+)\}\}", lambda mt: dff_trace(int(mt.group(1)), int(mt.group(2))), body)
    body = re.sub(r"<lt([^>]*)>(.*?)</lt>", lt_block, body, flags=re.S)
    body = re.sub(r"<bytes([^>]*)>(.*?)</bytes>", bytes_block, body, flags=re.S)
    body = re.sub(r"<enc([^>]*)>(.*?)</enc>", enc_block, body, flags=re.S)
    body = re.sub(r"<run([^>]*)>(.*?)</run>", run_block, body, flags=re.S)
    body = re.sub(r"\{\{tr:(\w+)\}\}", lambda mt: trace_table(TRACES[mt.group(1)]), body)
    body = re.sub(r"\{\{lst:(\w+)\}\}", lambda mt: lst(mt.group(1)), body)
    body = re.sub(r"\{\{lsts:(\w+)\}\}", lambda mt: lst(mt.group(1), comments=False, small=True), body)
    body = re.sub(r"\{\{src:(\w+)\}\}", lambda mt: srccode(mt.group(1)), body)
    body = re.sub(r"\{\{tbl:(\w+)\}\}", lambda mt: GEN[mt.group(1)](), body)
    # {{itab:L,ST,A:h8}} reference rows of the named instructions, anchors h8-L, h8-ST, ...
    body = re.sub(r"\{\{itab:([\w,]+):(\w+)\}\}",
                  lambda mt: instr_table(names=mt.group(1).split(","), idp=mt.group(2)), body)
    # {{ifmt:RR,RX:i}} the reference rows of some formats (a table that runs past ~9 pages loses its PDF anchors)
    body = re.sub(r"\{\{ifmt:([\w,]+):(\w+)\}\}",
                  lambda mt: instr_table(fmts=mt.group(1).split(","), idp=mt.group(2)), body)
    body = re.sub(r"\{\{alidx:(\w+)\}\}", lambda mt: alpha_index(pages, mt.group(1)), body)
    return body
