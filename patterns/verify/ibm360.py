"""IBM System/360 model for the course: a two-pass assembler and a simulator of the instructions of lectures 6-15.

Assembler: START / END / USING (one or several base registers) / DROP / EQU / DC / DS, literals (=F'..', =H'..',
=C'..', =P'..', =V(..), placed after the program), length attributes (implicit lengths of SS operands), DC/DS types
F H D C X B P A V with duplication factors and explicit lengths (Ln: no alignment; C is cut on the right, numbers on
the left), base-displacement resolution and every RR / RX / RS / SI / SS format of the course.  Several programs
(START ... END) in one source are assembled separately and linked: each listing starts at its own START address, the
loader puts the programs one after another (each on a double-word boundary), relocates A(..) constants and fills the
V(..) constants with the address of the named program.

Condition code follows the COURSE convention (lecture 7):
  arithmetic / logical-bitwise / multiply / divide : 00 result = 0, 01 result < 0, 10 result > 0, 11 overflow
  add/subtract logical (unsigned)                  : 00 result = 0, 10 result != 0, 11 carry / borrow
  compare                                          : 00 equal, 01 first < second, 10 first > second
  LR, L, ST, LA, BCT, BCTR, BALR, BAL, LH, STH, IC, STC, STCM, logical shifts, MVC, MVI, TR, PACK, UNPK, CVB, CVD
  do not change CC.
Half-words (lecture 10): LH/AH/SH/CH sign-extend the 16-bit operand; STH stores bits 15-0 of r1; MH follows the slide:
  r1 <- (r1)15-0 x M_HW and sets CC like an arithmetic result (real hardware: low 32 bits of the whole r1, CC kept).
Lecture 11: shift amount = low 6 bits of D2+(B2) (the slides say 5 bits for single-register shifts; this matters only
  for amounts >= 32); SLA/SRA/SLDA/SRDA set CC (11 when a bit unlike the sign leaves a left shift); the pair shifts
  need an even r1.  BXLE/BXH: increment = (r3), comparand = (r3) if r3 is odd, else (r3+1); both are read before r1
  is updated.
Lecture 12: IC/STC move one byte; SS1 instructions work left to right one byte at a time (an overlapping MVC therefore
  propagates); NC/OC/XC/NI/OI/XI: CC 00 result all zero, 01 not zero; CLC/CLI compare unsigned.
Lecture 13: PACK/UNPK work right to left one byte at a time, each result byte stored right after the source bytes it
  needs are fetched (the hardware rule for overlapping fields); AP/SP/ZAP: CC 00/01/10 by the sign, 11 on decimal
  overflow (the result is then cut on the left); CP compares; MP/DP set CC from the sign like the slides (real
  hardware leaves CC unchanged and asks MP's multiplicand for L2 bytes of leading zeros, not checked here); CVB/CVD use
  an aligned double-word.  Plus signs A C E F, minus signs B D; results get C or D.
Lecture 14: TR, TM (00 selected bits all 0, 01 mixed, 11 all 1), ICM (CC as on the hardware: 00 inserted bits all 0,
  01 leftmost inserted bit 1, 10 otherwise), STCM, CLM, EX (OR the low byte of r1 into the second byte of the target,
  execute it, continue after the EX unless it branched).
Lecture 15: BAL r1,S2: r1 <- address of the next instruction, PC <- S2.

CPU(..., poo=True) switches to the behaviour documented for the real System/360 (Principles of Operation) where the
course convention differs: NR/OR/XR/N/O/X give CC 00 zero / 01 not zero; ALR/AL/SLR/SL give CC 0..3 from (carry,
non-zero); MR/M/DR/D/MH/MP/DP leave CC unchanged; MH multiplies the whole 32-bit r1 (low 32 bits kept); MP needs L2
leading zero bytes in the multiplicand (data exception); products, quotients and remainders keep their algebraic
sign even when zero (a zero AP/SP/ZAP result is positive unless digits were lost: packed() keeps the true sign then,
in both modes); BAL/BALR put
ILC/CC/program mask in the high byte of the link.
"""
import re

# ---------------------------------------------------------------- opcodes
RR = {"LR": 0x18, "LCR": 0x13, "LNR": 0x11, "LPR": 0x10, "AR": 0x1A, "SR": 0x1B, "MR": 0x1C, "DR": 0x1D,
      "ALR": 0x1E, "SLR": 0x1F, "NR": 0x14, "OR": 0x16, "XR": 0x17, "CR": 0x19, "CLR": 0x15, "BCTR": 0x06,
      "BCR": 0x07, "BALR": 0x05}
RX = {"L": 0x58, "ST": 0x50, "A": 0x5A, "S": 0x5B, "M": 0x5C, "D": 0x5D, "AL": 0x5E, "SL": 0x5F, "C": 0x59,
      "CL": 0x55, "N": 0x54, "O": 0x56, "X": 0x57, "LA": 0x41, "BCT": 0x46, "BC": 0x47,
      "LH": 0x48, "STH": 0x40, "AH": 0x4A, "SH": 0x4B, "MH": 0x4C, "CH": 0x49,
      "IC": 0x43, "STC": 0x42, "EX": 0x44, "BAL": 0x45, "CVB": 0x4F, "CVD": 0x4E}
RS = {"LM": 0x98, "STM": 0x90, "SLL": 0x89, "SRL": 0x88, "SLA": 0x8B, "SRA": 0x8A, "SLDL": 0x8D, "SRDL": 0x8C,
      "SLDA": 0x8F, "SRDA": 0x8E, "BXLE": 0x87, "BXH": 0x86, "ICM": 0xBF, "STCM": 0xBE, "CLM": 0xBD}
SHIFTS = {"SLL", "SRL", "SLA", "SRA", "SLDL", "SRDL", "SLDA", "SRDA"}
MASKED = {"ICM", "STCM", "CLM"}
SI = {"MVI": 0x92, "OI": 0x96, "NI": 0x94, "XI": 0x97, "CLI": 0x95, "TM": 0x91}
SS1 = {"MVC": 0xD2, "OC": 0xD6, "NC": 0xD4, "XC": 0xD7, "CLC": 0xD5, "TR": 0xDC}
SS2 = {"AP": 0xFA, "SP": 0xFB, "ZAP": 0xF8, "CP": 0xF9, "MP": 0xFC, "DP": 0xFD, "PACK": 0xF2, "UNPK": 0xF3}

# extended branch mnemonics -> mask
EXT = {"B": 15, "NOP": 0, "BO": 1, "BH": 2, "BP": 2, "BL": 4, "BM": 4, "BNE": 7, "BNZ": 7, "BE": 8, "BZ": 8,
       "BNL": 11, "BNM": 11, "BNH": 13, "BNP": 13, "BNO": 14}
EXTR = {k + "R": v for k, v in EXT.items() if k not in ("NOP",)}
EXTR["NOPR"] = 0

NO_OPERANDS = {"EOJ"}
ALIGN = {"F": 4, "H": 2, "D": 8, "A": 4, "V": 4}
TLEN = {"F": 4, "H": 2, "D": 8, "A": 4, "V": 4}


class AsmError(Exception):
    pass


class Halt(Exception):
    pass


def ebcdic(s):
    return s.encode("cp037")


# ---------------------------------------------------------------- expressions
class Val:
    """Value of an expression: number + relocatable flag (label-based or absolute)."""

    def __init__(self, v, rel):
        self.v, self.rel = v, rel


def term(tok, sym, lc):
    tok = tok.strip()
    m = re.fullmatch(r"([XBOC])'(.*)'", tok, re.I)
    if m:
        t, body = m.group(1).upper(), m.group(2)
        if t == "X":
            return Val(int(body, 16), False)
        if t == "B":
            return Val(int(body, 2), False)
        if t == "O":
            return Val(int(body, 8), False)
        return Val(int.from_bytes(ebcdic(body), "big"), False)
    if tok == "*":
        return Val(lc, True)
    if re.fullmatch(r"\d+", tok):
        return Val(int(tok), False)
    if tok in sym:
        v, rel = sym[tok]
        return Val(v, rel)
    raise KeyError(tok)


def expr(s, sym, lc):
    s = re.sub(r"('[^']*')|\s+", lambda m: m.group(1) or "", s)
    parts = re.findall(r"[+-]?(?:[XBOC]'[^']*'|\*|[^+-]+)", s)
    total, rel = 0, 0
    for p in parts:
        sign = -1 if p.startswith("-") else 1
        t = term(p.lstrip("+-"), sym, lc)
        total += sign * t.v
        rel += sign * (1 if t.rel else 0)
    return Val(total, rel == 1)


def split_ops(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if ch == "'":
            q = not q
        if not q and ch == "(":
            depth += 1
        elif not q and ch == ")":
            depth -= 1
        if ch == "," and depth == 0 and not q:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [o.strip() for o in out]


def split_paren(op):
    """'D(X,B)' -> ('D', ['X','B']);  'S' -> ('S', None)."""
    op = op.strip()
    depth, q = 0, False
    for i, ch in enumerate(op):
        if ch == "'":
            q = not q
        if not q and ch == "(" and depth == 0:
            if op.endswith(")"):
                inner = op[i + 1:-1]
                return op[:i], [x.strip() for x in inner.split(",")]
        if not q and ch == "(":
            depth += 1
        elif not q and ch == ")":
            depth -= 1
    return op, None


# ---------------------------------------------------------------- source parsing
def parse_line(raw):
    """Columns: label at column 1, then mnemonic, operands, comment (separated by blanks)."""
    if not raw.strip():
        return None
    if raw.startswith("*"):
        return ("comment", None, None, None, raw[1:].strip())
    label = None
    rest = raw
    if not raw[0].isspace():
        label, rest = (raw.split(None, 1) + [""])[:2]
    rest = rest.strip()
    if not rest:
        return ("stmt", label, None, "", "")
    mnem, rest = (rest.split(None, 1) + [""])[:2]
    if mnem.upper() in NO_OPERANDS:
        return ("stmt", label, mnem.upper(), "", rest.strip())
    # operand field ends at the first blank outside quotes
    ops, q, i = "", False, 0
    while i < len(rest):
        ch = rest[i]
        if ch == "'":
            q = not q
        if ch.isspace() and not q:
            break
        ops += ch
        i += 1
    comment = rest[i:].strip()
    return ("stmt", label, mnem.upper(), ops, comment)


DC_RE = re.compile(r"(\d*)([FHDCXBPAV])(?:L(\d+))?(?:'(.*)'|\((.*)\))?", re.I | re.S)


def dc_items(ops):
    """Split a DC/DS operand into (dup, type, explicit-length-or-None, list-of-nominal-values-or-None)."""
    items = []
    for op in split_ops(ops):
        m = DC_RE.fullmatch(op)
        if not m:
            raise AsmError("bad DC/DS operand " + op)
        t = m.group(2).upper()
        nom = m.group(4) if m.group(4) is not None else m.group(5)
        if nom is None:
            vals = None
        elif t in "AV":
            vals = split_ops(nom)
        elif t == "C":
            vals = [nom]
        else:
            vals = [v.strip() for v in nom.split(",")]
        items.append((int(m.group(1)) if m.group(1) else 1, t, int(m.group(3)) if m.group(3) else None, vals))
    return items


def value_len(t, explicit, v):
    if explicit is not None:
        return explicit
    if t in TLEN:
        return TLEN[t]
    if v is None:
        return 1
    if t == "C":
        return len(v)
    if t == "X":
        return (len(v) + 1) // 2
    if t == "B":
        return (len(v) + 7) // 8
    if t == "P":
        return len(re.sub(r"\D", "", v)) // 2 + 1
    return 1


def item_size(t, explicit, vals):
    if vals is None:
        return value_len(t, explicit, None)
    return sum(value_len(t, explicit, v) for v in vals)


def packed(v, length):
    """Packed decimal of the integer v in `length` bytes (digits cut on the left) -> (bytes, overflow)."""
    digits = str(abs(v))
    n = 2 * length - 1
    over = len(digits) > n and int(digits[:-n] or "0") != 0
    digits = digits.rjust(n, "0")[-n:]
    nib = [int(d) for d in digits] + [0xD if v < 0 else 0xC]
    return bytes((nib[2 * k] << 4) | nib[2 * k + 1] for k in range(length)), over


def packed_text(s, length):
    """DC P'..' nominal value (keeps the minus sign of -0)."""
    s = s.strip()
    neg = s.startswith("-")
    digits = re.sub(r"\D", "", s) or "0"
    n = 2 * length - 1
    digits = digits.rjust(n, "0")[-n:]
    nib = [int(d) for d in digits] + [0xD if neg else 0xC]
    return bytes((nib[2 * k] << 4) | nib[2 * k + 1] for k in range(length))


LIT_RE = re.compile(r"=(\d*[FHDCXBPAV](?:L\d+)?(?:'[^']*'|\([^)]*\)))", re.I)


# ---------------------------------------------------------------- assembler
class Assembler:
    def __init__(self, src, presym=None):
        self.src = src
        self.presym = dict(presym or {})

    def size(self, mn, ops):
        if mn in RR or mn in EXTR or mn == "EOJ":
            return 2
        if mn in RX or mn in EXT or mn in RS or mn in SI:
            return 4
        if mn in SS1 or mn in SS2:
            return 6
        raise AsmError("unknown mnemonic " + str(mn))

    def sub_lits(self, ops, register):
        """Replace every literal by its pool symbol (registering new literals in pass 1)."""
        def rep(m):
            text = "=" + m.group(1)
            if text not in self.lits:
                if not register:
                    raise AsmError("unknown literal " + text)
                self.lits[text] = "LIT@%d" % len(self.lits)
            return self.lits[text]
        return LIT_RE.sub(rep, ops)

    def run(self):
        raws = [r for r in self.src.strip("\n").splitlines() if parse_line(r) is not None]
        lines = [parse_line(r) for r in raws]
        sym = {k: (v, True) for k, v in self.presym.items()}
        slen = {}
        self.lits = {}
        lc, start, layout, entry, name = 0, 0, [], None, None

        def define(label, at, length):
            if label:
                sym[label] = (at, True)
                slen[label] = length

        def place_dc(items, at, labelled=None):
            """Align every item that has no explicit length; returns (address of the first item, end)."""
            first = None
            for dup, t, ln_, vals in items:
                if ln_ is None:
                    al = ALIGN.get(t, 1)
                    at = (at + al - 1) // al * al
                if first is None:
                    first = at
                at += dup * item_size(t, ln_, vals)
            return first, at

        # ---- pass 1
        for ln, raw in zip(lines, raws):
            kind, label, mn, ops, comment = ln
            if kind == "comment":
                layout.append(("comment", None, raw))
                continue
            if mn == "START":
                lc = start = expr(ops, sym, 0).v if ops else 0
                name = label
                define(label, lc, 1)
                layout.append(("dir", lc, raw))
                continue
            if mn == "EQU":
                v = expr(ops, sym, lc)
                sym[label] = (v.v, v.rel)
                slen[label] = 1
                layout.append(("equ", v.v, raw))
                continue
            if mn in ("USING", "DROP"):
                define(label, lc, 1)
                layout.append(("dir", lc, raw))
                continue
            if mn == "END":
                # literal pool after the last statement, each literal on its own natural boundary
                for text, sname in self.lits.items():
                    items = dc_items(text[1:])
                    at, end = place_dc(items, lc)
                    sym[sname] = (at, True)
                    slen[sname] = value_len(items[0][1], items[0][2], items[0][3][0] if items[0][3] else None)
                    layout.append(("lit", at, text, end - at))
                    lc = end
                layout.append(("dir", lc, raw))
                continue
            if mn in ("DC", "DS"):
                items = dc_items(ops)
                first, end = place_dc(items, lc)
                t0, l0, v0 = items[0][1], items[0][2], items[0][3]
                define(label, first, value_len(t0, l0, v0[0] if v0 else None))
                layout.append((mn, first, raw, end - first))
                lc = end
                continue
            self.sub_lits(ops, True)
            n = self.size(mn, ops)
            define(label, lc, n)
            layout.append(("ins", lc, raw, n))
            lc += n
        self.sym, self.slen, self.end, self.name = sym, slen, lc, name
        # ---- pass 2
        using = []
        rows, image = [], {}
        self.relocs, self.externs = [], []
        stmts = iter(lines)
        for item in layout:
            kind = item[0]
            if kind == "lit":
                text, loc = item[2], item[1]
                data = self.dc_data(dc_items(text[1:]), loc, sym)
                for k, b in enumerate(data):
                    image[loc + k] = b
                rows.append(dict(kind="dc", loc=loc, label=text, mn="", ops="", comment="", raw=text, size=item[3],
                                 obj=data))
                continue
            ln = next(stmts)
            raw = item[2]
            if kind == "comment":
                rows.append(dict(kind="comment", raw=raw))
                continue
            _, label, mn, ops, comment = ln
            if kind == "dir":
                lc = item[1]
                if mn == "USING":
                    o = split_ops(ops)
                    base = expr(o[0], sym, lc).v
                    regs = [expr(r, sym, lc).v for r in o[1:]]
                    using = [u for u in using if u[1] not in regs] + [(base + 4096 * k, r) for k, r in enumerate(regs)]
                if mn == "DROP":
                    regs = [expr(r, sym, lc).v for r in split_ops(ops)]
                    using = [u for u in using if u[1] not in regs]
                if mn == "END" and ops:
                    entry = expr(ops, sym, lc).v
                rows.append(dict(kind="dir", loc=lc, label=label, mn=mn, ops=ops, comment=comment, raw=raw))
                continue
            if kind == "equ":
                rows.append(dict(kind="equ", loc=item[1], label=label, mn=mn, ops=ops, comment=comment, raw=raw))
                continue
            loc = item[1]
            if kind in ("DC", "DS"):
                data = b""
                if kind == "DC":
                    data = self.dc_data(dc_items(ops), loc, sym)
                    for k, b in enumerate(data):
                        image[loc + k] = b
                rows.append(dict(kind=kind.lower(), loc=loc, label=label, mn=mn, ops=ops, comment=comment, raw=raw,
                                 size=item[3], obj=data))
                continue
            obj, fields, eff = self.encode(mn, self.sub_lits(ops, False), sym, loc, using)
            for k, b in enumerate(obj):
                image[loc + k] = b
            rows.append(dict(kind="ins", loc=loc, label=label, mn=mn, ops=ops, comment=comment, raw=raw, obj=obj,
                             fields=fields, eff=eff))
        self.rows, self.image, self.entry, self.start = rows, image, entry, start
        return self

    def dc_data(self, items, loc, sym):
        """Bytes of a DC (alignment gaps are zero); records A(..) relocations and V(..) external references."""
        data = b""
        at = loc
        for dup, t, ln_, vals in items:
            if ln_ is None:
                al = ALIGN.get(t, 1)
                pad = (-(at)) % al
                if data or pad:
                    data += bytes(pad)
                    at += pad
            for _ in range(dup):
                for v in vals:
                    n = value_len(t, ln_, v)
                    if t in "FHD":
                        b = (expr(v, sym, at).v & ((1 << (8 * n)) - 1)).to_bytes(n, "big")
                    elif t == "A":
                        e = expr(v, sym, at)
                        if e.rel:
                            self.relocs.append((at, n))
                        b = (e.v & ((1 << (8 * n)) - 1)).to_bytes(n, "big")
                    elif t == "V":
                        self.externs.append((at, v.strip(), n))
                        b = bytes(n)
                    elif t == "C":
                        b = ebcdic(v).ljust(n, b"\x40")[:n]
                    elif t == "X":
                        b = (int(v, 16) & ((1 << (8 * n)) - 1)).to_bytes(n, "big")
                    elif t == "B":
                        b = (int(v, 2) & ((1 << (8 * n)) - 1)).to_bytes(n, "big")
                    else:
                        b = packed_text(v, n)
                    data += b
                    at += n
        return data

    # -------------------------------------------------- operand helpers
    def base_disp(self, v, using):
        best = None
        for base, reg in using:
            d = v - base
            if 0 <= d <= 4095:
                if best is None or d < best[1] or (d == best[1] and reg > best[0]):
                    best = (reg, d)
        if best is None:
            raise AsmError("no base register covers %Xh" % v)
        return best

    def storage(self, op, sym, lc, using, allow_index=True):
        """RX/RS/SI/SS storage operand -> (X, B, D, effective-address-expression-value)."""
        head, inner = split_paren(op)
        v = expr(head, sym, lc) if head else Val(0, False)
        if v.rel:
            b, d = self.base_disp(v.v, using)
            x = expr(inner[0], sym, lc).v if inner and inner[0] else 0
            return x, b, d, v.v
        d = v.v
        if not 0 <= d <= 4095:
            raise AsmError("displacement out of range")
        if inner is None:
            return 0, 0, d, None
        if len(inner) == 1:
            return (expr(inner[0], sym, lc).v, 0, d, None) if allow_index else (0, expr(inner[0], sym, lc).v, d, None)
        x = expr(inner[0], sym, lc).v if inner[0] else 0
        b = expr(inner[1], sym, lc).v if inner[1] else 0
        return x, b, d, None

    def implicit_len(self, head):
        m = re.match(r"[A-Za-z@$#][\w@$#]*", head.strip())
        if not m or m.group(0) not in self.slen:
            raise AsmError("no length for " + head)
        return self.slen[m.group(0)]

    def ss_operand(self, op, sym, lc, using, with_len):
        """SS operand: S, S(L), D(L,B) (with_len) or S, D(B) (without) -> (L, B, D, value)."""
        head, inner = split_paren(op)
        if not with_len:
            _, b, d, sv = self.storage(op, sym, lc, using, allow_index=False)
            return None, b, d, sv
        if inner is None:
            _, b, d, sv = self.storage(head, sym, lc, using, allow_index=False)
            return self.implicit_len(head), b, d, sv
        L = expr(inner[0], sym, lc).v if inner[0] else self.implicit_len(head)
        txt = head if len(inner) == 1 else "%s(,%s)" % (head, inner[1])
        _, b, d, sv = self.storage(txt, sym, lc, using, allow_index=False)
        return L, b, d, sv

    def encode(self, mn, ops, sym, lc, using):
        o = split_ops(ops) if ops else []
        E = lambda s: expr(s, sym, lc).v
        if mn == "EOJ":
            return bytes([0x0A, 0x0E]), [("SVC", "0A"), ("I", "0E")], None
        if mn in RR or mn in EXTR:
            if mn in EXTR:
                op, r1, r2 = 0x07, EXTR[mn], E(o[0])
            else:
                op, r1, r2 = RR[mn], E(o[0]), E(o[1])
            return bytes([op, (r1 << 4) | r2]), [("op", "%02X" % op), ("M1" if op == 7 else "r1", "%X" % r1), ("r2", "%X" % r2)], None
        if mn in RX or mn in EXT:
            if mn in EXT:
                op, r1, st = 0x47, EXT[mn], o[0]
            else:
                op, r1, st = RX[mn], E(o[0]), o[1]
            x, b, d, sv = self.storage(st, sym, lc, using)
            obj = bytes([op, (r1 << 4) | x, (b << 4) | (d >> 8), d & 0xFF])
            return obj, [("op", "%02X" % op), ("M1" if op == 0x47 else "r1", "%X" % r1), ("X2", "%X" % x), ("B2", "%X" % b),
                         ("D2", "%03X" % d)], sv
        if mn in RS:
            op = RS[mn]
            if mn in SHIFTS:
                r1, r3, st = E(o[0]), 0, o[1]
            else:
                r1, r3, st = E(o[0]), E(o[1]), o[2]
            x, b, d, sv = self.storage(st, sym, lc, using, allow_index=False)
            obj = bytes([op, (r1 << 4) | r3, (b << 4) | (d >> 8), d & 0xFF])
            return obj, [("op", "%02X" % op), ("r1", "%X" % r1), ("M3" if mn in MASKED else "r3", "%X" % r3),
                         ("B2", "%X" % b), ("D2", "%03X" % d)], sv
        if mn in SI:
            op = SI[mn]
            x, b, d, sv = self.storage(o[0], sym, lc, using, allow_index=False)
            i2 = E(o[1]) & 0xFF
            obj = bytes([op, i2, (b << 4) | (d >> 8), d & 0xFF])
            return obj, [("op", "%02X" % op), ("M2" if mn == "TM" else "I2", "%02X" % i2), ("B1", "%X" % b),
                         ("D1", "%03X" % d)], sv
        if mn in SS1:
            op = SS1[mn]
            L, b1, d1, sv = self.ss_operand(o[0], sym, lc, using, True)
            _, b2, d2, _ = self.ss_operand(o[1], sym, lc, using, False)
            if not 0 <= L <= 256:
                raise AsmError("SS length out of range")
            lc_ = max(L - 1, 0)
            obj = bytes([op, lc_, (b1 << 4) | (d1 >> 8), d1 & 0xFF, (b2 << 4) | (d2 >> 8), d2 & 0xFF])
            return obj, [("op", "%02X" % op), ("L-1", "%02X" % lc_), ("B1", "%X" % b1), ("D1", "%03X" % d1),
                         ("B2", "%X" % b2), ("D2", "%03X" % d2)], sv
        if mn in SS2:
            op = SS2[mn]
            L1, b1, d1, sv = self.ss_operand(o[0], sym, lc, using, True)
            L2, b2, d2, _ = self.ss_operand(o[1], sym, lc, using, True)
            if not (0 <= L1 <= 16 and 0 <= L2 <= 16):
                raise AsmError("SS2 length out of range")
            l1, l2 = max(L1 - 1, 0), max(L2 - 1, 0)
            obj = bytes([op, (l1 << 4) | l2, (b1 << 4) | (d1 >> 8), d1 & 0xFF, (b2 << 4) | (d2 >> 8), d2 & 0xFF])
            return obj, [("op", "%02X" % op), ("L1-1", "%X" % l1), ("L2-1", "%X" % l2), ("B1", "%X" % b1),
                         ("D1", "%03X" % d1), ("B2", "%X" % b2), ("D2", "%03X" % d2)], sv
        raise AsmError(mn)


class Linked:
    """Several assembled programs loaded one after another (the first at its own START address)."""

    def __init__(self, parts):
        self.units = parts
        names = {}
        at = parts[0].start
        for p in parts:
            p.load = at - p.start                      # relocation offset of this program
            if p.name:
                names[p.name] = p.start + p.load
            at = (p.end + p.load + 7) // 8 * 8
        image = {}
        for p in parts:
            for a, b in p.image.items():
                image[a + p.load] = b
        for p in parts:
            for a, n in p.relocs:
                a += p.load
                v = int.from_bytes(bytes(image.get(a + k, 0) for k in range(n)), "big") + p.load
                for k, b in enumerate((v & ((1 << (8 * n)) - 1)).to_bytes(n, "big")):
                    image[a + k] = b
            for a, nm, n in p.externs:
                if nm not in names:
                    raise AsmError("unresolved external symbol " + nm)
                for k, b in enumerate(names[nm].to_bytes(n, "big")):
                    image[a + p.load + k] = b
        first = parts[0]
        self.image, self.names = image, names
        self.rows = [r for p in parts for r in p.rows]
        self.sym, self.slen, self.start, self.end = first.sym, first.slen, first.start, at
        self.entry = None if first.entry is None else first.entry + first.load


def split_units(src):
    units, cur = [], []
    for raw in src.strip("\n").splitlines():
        cur.append(raw)
        p = parse_line(raw)
        if p and p[0] == "stmt" and p[2] == "END":
            units.append("\n".join(cur))
            cur = []
    if any((parse_line(r) or ("",))[0] == "stmt" for r in cur):
        units.append("\n".join(cur))
    return units


def assemble(src, presym=None):
    return Linked([Assembler(u, presym).run() for u in split_units(src)])


# ---------------------------------------------------------------- simulator
M32 = 0xFFFFFFFF
M64 = (1 << 64) - 1


def s32(v):
    v &= M32
    return v - (1 << 32) if v >> 31 else v


def s64(v):
    v &= M64
    return v - (1 << 64) if v >> 63 else v


def cc_signed(v):
    return 0 if v == 0 else 1 if v < 0 else 2


def cc_cmp(a, b):
    return 0 if a == b else 1 if a < b else 2


def ilen(op):
    return 2 if op < 0x40 else 4 if op < 0xC0 else 6


class CPU:
    def __init__(self, image=None, regs=None, mem=None, poo=False):
        self.poo = poo
        self.mem = dict(image or {})
        for a, v in (mem or {}).items():
            self.wr(a, v)
        self.R = [0] * 16
        for k, v in (regs or {}).items():
            self.R[k] = v & M32
        self.cc = 0
        self.pc = 0
        self.steps = 0

    # memory (big endian, aligned words)
    def rd(self, a, n=4):
        if a % n:
            raise Halt("specification exception: address %Xh not aligned" % a)
        return int.from_bytes(bytes(self.mem.get(a + k, 0) for k in range(n)), "big")

    def wr(self, a, v, n=4):
        if a % n:
            raise Halt("specification exception: address %Xh not aligned" % a)
        for k, b in enumerate((v & ((1 << (8 * n)) - 1)).to_bytes(n, "big")):
            self.mem[a + k] = b

    def byte(self, a):
        return self.mem.get(a & 0xFFFFFF, 0)

    def put(self, a, v):
        self.mem[a & 0xFFFFFF] = v & 0xFF

    def ea(self, x, b, d):
        return (d + (self.R[b] if b else 0) + (self.R[x] if x else 0)) & 0xFFFFFF

    def set_arith(self, full):
        if not -(1 << 31) <= full < (1 << 31):
            self.cc = 3
        else:
            self.cc = cc_signed(full)
        return full & M32

    # packed decimal
    def dec_read(self, a, n):
        nib = []
        for k in range(n):
            b = self.byte(a + k)
            nib += [b >> 4, b & 15]
        sign, digits = nib[-1], nib[:-1]
        if sign < 10 or any(d > 9 for d in digits):
            raise Halt("data exception: bad packed decimal at %06Xh" % a)
        v = int("".join(map(str, digits)))
        return -v if sign in (0xB, 0xD) else v

    def dec_write(self, a, n, v):
        data, over = packed(v, n)
        for k, b in enumerate(data):
            self.put(a + k, b)
        return over

    def step(self):
        pc = self.pc
        if pc % 2:
            raise Halt("specification exception: odd instruction address %Xh" % pc)
        n = ilen(self.byte(pc))
        self.execute(bytes(self.byte(pc + k) for k in range(n)), pc + n)

    def execute(self, ins, nxt, under_ex=False):
        op, b1 = ins[0], ins[1]
        r1, r2 = b1 >> 4, b1 & 15
        R = self.R
        if op == 0x0A:                                   # EOJ (SVC 14): PC stays on it
            raise Halt("EOJ")
        self.pc = nxt
        if op < 0x40:                                    # RR
            a, b = s32(R[r1]), s32(R[r2])
            if op == 0x18:
                R[r1] = R[r2]
            elif op == 0x13:
                R[r1] = self.set_arith(-b)
            elif op == 0x11:
                R[r1] = self.set_arith(-abs(b))
            elif op == 0x10:
                R[r1] = self.set_arith(abs(b))
            elif op == 0x1A:
                R[r1] = self.set_arith(a + b)
            elif op == 0x1B:
                R[r1] = self.set_arith(a - b)
            elif op in (0x1E, 0x1F):
                self.logical(r1, R[r2], op == 0x1E)
            elif op in (0x14, 0x16, 0x17):
                v = {0x14: R[r1] & R[r2], 0x16: R[r1] | R[r2], 0x17: R[r1] ^ R[r2]}[op]
                R[r1] = v
                self.cc = self.cc_bits(v)
            elif op == 0x19:
                self.cc = cc_cmp(a, b)
            elif op == 0x15:
                self.cc = cc_cmp(R[r1], R[r2])
            elif op == 0x1C:
                self.mul(r1, R[r2])
            elif op == 0x1D:
                self.div(r1, R[r2])
            elif op == 0x06:                             # branch address taken before the count (r1 = r2 case)
                target = R[r2] & 0xFFFFFF
                R[r1] = (R[r1] - 1) & M32
                if R[r1] != 0 and r2 != 0:
                    self.pc = target
            elif op == 0x07:
                if (r1 >> (3 - self.cc)) & 1 and r2 != 0:
                    self.pc = R[r2] & 0xFFFFFF
            elif op == 0x05:
                target = R[r2] & 0xFFFFFF
                R[r1] = self.link(nxt, 1)
                if r2 != 0:
                    self.pc = target
            else:
                raise Halt("operation exception: %02X" % op)
            return
        x, b, d = r2, ins[2] >> 4, ((ins[2] & 15) << 8) | ins[3]
        if 0x40 <= op < 0x80:                            # RX
            ea = self.ea(x, b, d)
            if op == 0x41:
                R[r1] = ea
            elif op == 0x46:
                R[r1] = (R[r1] - 1) & M32
                if R[r1] != 0:
                    self.pc = ea
            elif op == 0x47:
                if (r1 >> (3 - self.cc)) & 1:
                    self.pc = ea
            elif op == 0x45:                             # BAL
                R[r1] = self.link(nxt, 2)
                self.pc = ea
            elif op == 0x43:                             # IC
                R[r1] = (R[r1] & 0xFFFFFF00) | self.byte(ea)
            elif op == 0x42:                             # STC
                self.put(ea, R[r1])
            elif op == 0x44:                             # EX
                if under_ex:
                    raise Halt("execute exception: EX of EX")
                if ea % 2:
                    raise Halt("specification exception: odd EX target %Xh" % ea)
                t = bytearray(self.byte(ea + k) for k in range(ilen(self.byte(ea))))
                if r1:
                    t[1] |= R[r1] & 0xFF
                self.execute(bytes(t), nxt, True)
            elif op == 0x4F:                             # CVB
                self.rd(ea, 8)
                v = self.dec_read(ea, 8)
                if not -(1 << 31) <= v < (1 << 31):
                    raise Halt("fixed-point divide exception: CVB result too large")
                R[r1] = v & M32
            elif op == 0x4E:                             # CVD
                self.rd(ea, 8)
                self.dec_write(ea, 8, s32(R[r1]))
            elif op == 0x50:
                self.wr(ea, R[r1])
            elif op == 0x40:                             # STH: low half-word of r1
                self.wr(ea, R[r1] & 0xFFFF, 2)
            elif op in (0x48, 0x4A, 0x4B, 0x4C, 0x49):   # half-word operand, sign-extended
                h = self.rd(ea, 2)
                h = h - 0x10000 if h & 0x8000 else h
                a = s32(R[r1])
                if op == 0x48:
                    R[r1] = h & M32
                elif op == 0x4A:
                    R[r1] = self.set_arith(a + h)
                elif op == 0x4B:
                    R[r1] = self.set_arith(a - h)
                elif op == 0x4C:
                    if self.poo:                         # real 360: 32-bit r1 x 16-bit, low 32 bits, CC kept
                        R[r1] = (a * h) & M32
                    else:
                        lo = R[r1] & 0xFFFF
                        p = (lo - 0x10000 if lo & 0x8000 else lo) * h
                        R[r1] = p & M32
                        self.cc = cc_signed(p)
                else:
                    self.cc = cc_cmp(a, h)
            else:
                m = self.rd(ea)
                a = s32(R[r1])
                if op == 0x58:
                    R[r1] = m
                elif op == 0x5A:
                    R[r1] = self.set_arith(a + s32(m))
                elif op == 0x5B:
                    R[r1] = self.set_arith(a - s32(m))
                elif op in (0x5E, 0x5F):
                    self.logical(r1, m, op == 0x5E)
                elif op == 0x59:
                    self.cc = cc_cmp(a, s32(m))
                elif op == 0x55:
                    self.cc = cc_cmp(R[r1], m)
                elif op in (0x54, 0x56, 0x57):
                    v = {0x54: R[r1] & m, 0x56: R[r1] | m, 0x57: R[r1] ^ m}[op]
                    R[r1] = v
                    self.cc = self.cc_bits(v)
                elif op == 0x5C:
                    self.mul(r1, m)
                elif op == 0x5D:
                    self.div(r1, m)
                else:
                    raise Halt("operation exception: %02X" % op)
            return
        if op in (0x98, 0x90):                           # LM / STM (r1 .. r3, wrapping from 15 to 0)
            a = self.ea(0, b, d)
            r = r1
            while True:
                if op == 0x98:
                    R[r] = self.rd(a)
                else:
                    self.wr(a, R[r])
                if r == r2:
                    break
                r, a = (r + 1) % 16, a + 4
            return
        if 0x88 <= op <= 0x8F:                           # shifts
            n = self.ea(0, b, d) & 63
            if op in (0x89, 0x88):                       # SLL / SRL
                R[r1] = ((R[r1] << n) if op == 0x89 else (R[r1] >> n)) & M32
            elif op in (0x8B, 0x8A):                     # SLA / SRA
                v = s32(R[r1])
                if op == 0x8A:
                    R[r1] = (v >> n) & M32
                    self.cc = cc_signed(v >> n)
                else:
                    full = v << n
                    res = (R[r1] & 0x80000000) | (full & 0x7FFFFFFF)
                    R[r1] = res
                    self.cc = 3 if not -(1 << 31) <= full < (1 << 31) else cc_signed(s32(res))
            else:                                        # register-pair shifts
                if r1 % 2:
                    raise Halt("specification exception: odd register in double shift")
                u = (R[r1] << 32) | R[r1 + 1]
                if op == 0x8D:
                    u = (u << n) & M64
                elif op == 0x8C:
                    u >>= n
                elif op == 0x8E:
                    u = (s64(u) >> n) & M64
                    self.cc = cc_signed(s64(u))
                else:                                    # SLDA
                    full = s64(u) << n
                    u = (u & (1 << 63)) | (full & ((1 << 63) - 1))
                    self.cc = 3 if not -(1 << 63) <= full < (1 << 63) else cc_signed(s64(u))
                R[r1], R[r1 + 1] = u >> 32, u & M32
            return
        if op in (0x87, 0x86):                           # BXLE / BXH
            inc, cmp = s32(R[r2]), s32(R[r2 | 1])
            target = self.ea(0, b, d)                    # address and comparand are taken before r1 changes
            v = s32(R[r1] + inc)
            R[r1] = v & M32
            if (v <= cmp) if op == 0x87 else (v > cmp):
                self.pc = target
            return
        if op in (0xBF, 0xBE, 0xBD):                     # ICM / STCM / CLM: mask m3..m0 selects bytes 0..3 of r1
            a = self.ea(0, b, d)
            sel = [i for i in range(4) if r2 & (8 >> i)]
            if op == 0xBF:
                ins_b = []
                for i in sel:
                    v = self.byte(a)
                    a += 1
                    ins_b.append(v)
                    sh = 8 * (3 - i)
                    R[r1] = (R[r1] & ~(0xFF << sh) & M32) | (v << sh)
                self.cc = 0 if not any(ins_b) else 1 if ins_b[0] & 0x80 else 2
            elif op == 0xBE:
                for i in sel:
                    self.put(a, R[r1] >> (8 * (3 - i)))
                    a += 1
            else:
                x1 = [(R[r1] >> (8 * (3 - i))) & 0xFF for i in sel]
                x2 = [self.byte(a + k) for k in range(len(sel))]
                self.cc = cc_cmp(x1, x2)
            return
        if op in (0x91, 0x92, 0x94, 0x95, 0x96, 0x97):   # SI
            a = self.ea(0, b, d)
            v = self.byte(a)
            if op == 0x95:                               # CLI
                self.cc = cc_cmp(v, b1)
            elif op == 0x91:                             # TM
                s = v & b1
                self.cc = 0 if s == 0 else 3 if s == b1 else 1
            else:
                nv = {0x92: b1, 0x96: v | b1, 0x94: v & b1, 0x97: v ^ b1}[op]
                self.put(a, nv)
                if op != 0x92:
                    self.cc = 0 if nv == 0 else 1
            return
        if len(ins) < 6:
            raise Halt("operation exception: %02X" % op)
        b4, b5 = ins[4], ins[5]
        a1 = self.ea(0, b, d)
        a2 = self.ea(0, b4 >> 4, ((b4 & 15) << 8) | b5)
        if 0xD2 <= op <= 0xDC:                           # SS1: left to right, one byte at a time
            L = b1 + 1
            if op == 0xD5:                               # CLC
                self.cc = 0
                for k in range(L):
                    u, w = self.byte(a1 + k), self.byte(a2 + k)
                    if u != w:
                        self.cc = 1 if u < w else 2
                        break
            elif op == 0xDC:                             # TR
                for k in range(L):
                    self.put(a1 + k, self.byte(a2 + self.byte(a1 + k)))
            else:
                nz = False
                for k in range(L):
                    s, t = self.byte(a2 + k), self.byte(a1 + k)
                    v = {0xD2: s, 0xD6: t | s, 0xD4: t & s, 0xD7: t ^ s}[op]
                    self.put(a1 + k, v)
                    nz |= v != 0
                if op != 0xD2:
                    self.cc = 1 if nz else 0
            return
        if 0xF2 <= op <= 0xFD:                           # SS2: decimal, right to left
            L1, L2 = (b1 >> 4) + 1, (b1 & 15) + 1
            if op == 0xF2:                               # PACK
                i, j = a2 + L2 - 1, a1 + L1 - 1
                v = self.byte(i)
                i -= 1
                self.put(j, (v << 4) | (v >> 4))
                j -= 1
                while j >= a1:
                    lo = self.byte(i) & 15 if i >= a2 else 0
                    i -= 1
                    hi = self.byte(i) & 15 if i >= a2 else 0
                    i -= 1
                    self.put(j, (hi << 4) | lo)
                    j -= 1
            elif op == 0xF3:                             # UNPK
                i, j = a2 + L2 - 1, a1 + L1 - 1
                v = self.byte(i)
                i -= 1
                self.put(j, (v << 4) | (v >> 4))
                j -= 1
                while j >= a1:
                    v = self.byte(i) if i >= a2 else 0
                    i -= 1
                    self.put(j, 0xF0 | (v & 15))
                    j -= 1
                    if j >= a1:
                        self.put(j, 0xF0 | (v >> 4))
                        j -= 1
            elif op == 0xF9:                             # CP
                self.cc = cc_cmp(self.dec_read(a1, L1), self.dec_read(a2, L2))
            elif op in (0xF8, 0xFA, 0xFB):               # ZAP / AP / SP
                y = self.dec_read(a2, L2)
                v = y if op == 0xF8 else self.dec_read(a1, L1) + (y if op == 0xFA else -y)
                over = self.dec_write(a1, L1, v)
                self.cc = 3 if over else cc_signed(v)
            elif op == 0xFC:                             # MP
                if L2 > 8 or L2 >= L1:
                    raise Halt("specification exception: MP lengths")
                u, w = self.dec_read(a1, L1), self.dec_read(a2, L2)
                neg = self.dec_neg(a1, L1) != self.dec_neg(a2, L2)
                if self.poo and any(self.byte(a1 + k) for k in range(L2)):
                    raise Halt("data exception: MP multiplicand needs %d leading zero bytes" % L2)
                p = u * w
                if self.dec_write(a1, L1, p):
                    raise Halt("data exception: MP product too long")
                if self.poo:                             # sign by the rules of algebra, even for a zero product
                    self.put(a1 + L1 - 1, (self.byte(a1 + L1 - 1) & 0xF0) | (0xD if neg else 0xC))
                else:
                    self.cc = cc_signed(p)
            elif op == 0xFD:                             # DP
                if L2 > 8 or L2 >= L1:
                    raise Halt("specification exception: DP lengths")
                u, w = self.dec_read(a1, L1), self.dec_read(a2, L2)
                if w == 0:
                    raise Halt("decimal divide exception: divide by zero")
                q = abs(u) // abs(w) * (-1 if (u < 0) != (w < 0) else 1)
                r = u - q * w
                qb, over = packed(q, L1 - L2)
                if over:
                    raise Halt("decimal divide exception: quotient too long")
                rb, _ = packed(r, L2)
                if u < 0:                                # the remainder keeps the sign of the dividend
                    rb = rb[:-1] + bytes([(rb[-1] & 0xF0) | 0xD])
                if self.poo:                             # zero quotient / remainder keep their algebraic sign
                    qneg = self.dec_neg(a1, L1) != self.dec_neg(a2, L2)
                    qb = qb[:-1] + bytes([(qb[-1] & 0xF0) | (0xD if qneg else 0xC)])
                    rb = rb[:-1] + bytes([(rb[-1] & 0xF0) | (0xD if self.dec_neg(a1, L1) else 0xC)])
                for k, v in enumerate(qb + rb):
                    self.put(a1 + k, v)
                if not self.poo:
                    self.cc = cc_signed(q)
            else:
                raise Halt("operation exception: %02X" % op)
            return
        raise Halt("operation exception: %02X" % op)

    def cc_bits(self, v):
        if self.poo:
            return 0 if v & M32 == 0 else 1
        return cc_signed(s32(v))

    def link(self, nxt, ilc):
        if self.poo:                                     # BC-mode PSW: ILC, CC, program mask (0), address
            return ((ilc << 30) | (self.cc << 28) | nxt) & M32
        return nxt

    def dec_neg(self, a, n):
        return (self.byte(a + n - 1) & 15) in (0xB, 0xD)

    def logical(self, r1, v, add):
        a = self.R[r1]
        if add:
            full = a + v
            carry = full >> 32
        else:
            full = a - v
            carry = 1 if a < v else 0
        res = full & M32
        self.R[r1] = res
        if self.poo:                                     # real 360: bit 1 = carry (no borrow), bit 0 = non-zero
            c = (1 - carry) if not add else carry
            self.cc = (2 if c else 0) + (1 if res else 0)
        else:
            self.cc = 3 if carry else (0 if res == 0 else 2)

    def mul(self, r1, v):
        if r1 % 2:
            raise Halt("specification exception: odd register in multiply")
        p = s32(self.R[r1 + 1]) * s32(v)
        self.R[r1] = (p >> 32) & M32
        self.R[r1 + 1] = p & M32
        if not self.poo:
            self.cc = cc_signed(p)

    def div(self, r1, v):
        if r1 % 2:
            raise Halt("specification exception: odd register in divide")
        dividend = (self.R[r1] << 32) | self.R[r1 + 1]
        if dividend >> 63:
            dividend -= 1 << 64
        dv = s32(v)
        if dv == 0:
            raise Halt("fixed-point divide exception")
        q = abs(dividend) // abs(dv)
        if (dividend < 0) != (dv < 0):
            q = -q
        r = dividend - q * dv
        if not -(1 << 31) <= q < (1 << 31):
            raise Halt("fixed-point divide exception (quotient too large)")
        self.R[r1 + 1] = q & M32
        self.R[r1] = r & M32
        if not self.poo:
            self.cc = cc_signed(q)

    def run(self, pc, maxsteps=200000):
        self.pc = pc
        for _ in range(maxsteps):
            try:
                self.step()
            except Halt as h:
                if str(h) == "EOJ":
                    return self
                raise
            self.steps += 1
        raise Halt("no EOJ")


CCSTR = {0: "00", 1: "01", 2: "10", 3: "11"}
