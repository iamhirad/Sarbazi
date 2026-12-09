"""Every example of lectures 6-15 (IBM 360): machine code, result and condition code, checked on the model."""
from ibm360 import CCSTR, CPU, Halt, assemble, ebcdic, s32

BASES = {12: 0x10000, 11: 0x20000, 10: 0x30000, 9: 0x40000}


def one(line, regs=None, mem=None, syms=None, cc=None, bases=None, at=0x8000, raw=None, poo=False):
    """Assemble a single statement at `at` (default 8000h, with USING for the base registers) and execute it once.
    raw = {address: bytes or hex string} is put in memory byte by byte (after the program and its literals)."""
    bases = {**BASES, **(bases or {})}
    presym = {f"B{r}": v for r, v in bases.items()}
    presym.update(syms or {})
    src = "T        START %d\n" % at + "".join(f"         USING B{r},{r}\n" for r in bases) + line + "\n         END"
    a = assemble(src, presym)
    row = [r for r in a.rows if r["kind"] == "ins"][0]
    R = {r: v for r, v in bases.items()}
    R.update(regs or {})
    cpu = CPU(a.image, R, mem, poo=poo)
    put_raw(cpu, raw)
    if cc is not None:
        cpu.cc = cc
    cpu.pc = row["loc"]
    cpu.step()
    return row["obj"].hex().upper(), cpu, row


def put_raw(cpu, raw):
    for adr, data in (raw or {}).items():
        if isinstance(data, str):
            data = bytes.fromhex(data.replace(" ", ""))
        for k, b in enumerate(data):
            cpu.mem[adr + k] = b


def enc(line, syms=None, bases=None, at=0x8000):
    """Machine code of one statement (assembled like one(), not executed)."""
    bases = {**BASES, **(bases or {})}
    presym = {f"B{r}": v for r, v in bases.items()}
    presym.update(syms or {})
    src = "T        START %d\n" % at + "".join(f"         USING B{r},{r}\n" for r in bases) + line + "\n         END"
    return [r for r in assemble(src, presym).rows if r["kind"] == "ins"][0]["obj"].hex().upper()


def dump(cpu, adr, n):
    return bytes(cpu.mem.get(adr + k, 0) for k in range(n)).hex().upper()


def seq(lines, regs=None, raw=None, bases=None, syms=None, at=0x8000, poo=False):
    """Assemble several statements at `at`, then run them in order (an EOJ is appended)."""
    bases = {**BASES, **(bases or {})}
    presym = {f"B{r}": v for r, v in bases.items()}
    presym.update(syms or {})
    src = ("T        START %d\n" % at + "".join(f"         USING B{r},{r}\n" for r in bases) + "\n".join(lines)
           + "\n         EOJ\n         END")
    a = assemble(src, presym)
    R = {r: v for r, v in bases.items()}
    R.update(regs or {})
    cpu = CPU(a.image, R, poo=poo)
    put_raw(cpu, raw)
    cpu.run(at)
    return a, cpu


CHECKS = []


def check(name, line, code, expect=None, **kw):
    got, cpu, row = one(line, **kw)
    assert got == code, (name, line, got, code)
    if expect:
        for k, v in expect.items():
            if k == "CC":
                assert CCSTR[cpu.cc] == v, (name, line, CCSTR[cpu.cc], v)
            elif k == "PC":
                assert cpu.pc == v, (name, line, hex(cpu.pc), hex(v))
            elif isinstance(k, int):
                assert s32(cpu.R[k]) == s32(v), (name, line, k, s32(cpu.R[k]), v)
            elif k.startswith("M"):
                assert cpu.rd(int(k[1:], 16)) == v & 0xFFFFFFFF, (name, line, k)
            elif k.startswith("B"):
                assert cpu.mem.get(int(k[1:], 16)) == v, (name, line, k)
            elif k.startswith("H"):
                assert cpu.rd(int(k[1:], 16), 2) == v & 0xFFFF, (name, line, k, hex(cpu.rd(int(k[1:], 16), 2)))
            elif k.startswith("X"):                    # several bytes, as a hex string
                n = len(v.replace(" ", "")) // 2
                assert dump(cpu, int(k[1:], 16), n) == v.replace(" ", ""), (name, line, k, dump(cpu, int(k[1:], 16), n))
    CHECKS.append(name)
    return cpu


def run_ibm360_tests(verbose=True):
    W = lambda a, v: {a: v & 0xFFFFFFFF}
    # ---------------- lecture 6: one example per format
    check("6 SR", "         SR    12,5", "1BC5", {12: 30 - 8}, regs={12: 30, 5: 8})
    check("6 NR", "         NR    6,10", "146A", {6: 0b1100 & 0b1010}, regs={6: 0b1100, 10: 0b1010})
    from ibm360 import assemble as _a  # encoding-only checks for misaligned slide addresses
    for line, code, syms in [("         S     10,NUM", "5BA0C01A", {"NUM": 0x1001A}),
                             ("         L     15,N10", "58F0B11B", {"N10": 0x2011B}),
                             ("         SLL   5,3", "89500003", {}),
                             ("         LM    2,5,A", "9825C01B", {"A": 0x1001B}),
                             ("         MVI   T1,X'5F'", "925FC0BA", {"T1": 0x100BA}),
                             ("         OI    100(3),C'*'", "965C3064", {}),
                             ("         MVC   DST(100),SRC", "D263C00AC110", {"DST": 0x1000A, "SRC": 0x10110}),
                             ("         OC    AREA(10),10(4)", "D609911B400A", {"AREA": 0x4011B}),
                             ("         AP    NUM1(6),NUM2(5)", "FA54C10ACF10", {"NUM1": 0x1010A, "NUM2": 0x10F10})]:
        presym = {f"B{r}": v for r, v in BASES.items()}
        presym.update(syms)
        src = "T        START X'8000'\n" + "".join(f"         USING B{r},{r}\n" for r in BASES) + line + "\n         END"
        got = [r for r in _a(src, presym).rows if r["kind"] == "ins"][0]["obj"].hex().upper()
        assert got == code, (line, got, code)
        CHECKS.append("6 " + line.split()[0])
    # semantics of SLL / LM / MVI / OI / MVC / OC
    check("6 SLL run", "         SLL   5,3", "89500003", {5: 40}, regs={5: 5})
    check("6 LM run", "         LM    2,5,A", "9825C010", {2: 1, 3: 2, 4: 3, 5: 4}, syms={"A": 0x10010},
                mem={0x10010: 1, 0x10014: 2, 0x10018: 3, 0x1001C: 4})
    check("6 MVI run", "         MVI   T1,X'5F'", "925FC0BA", {"B100BA": 0x5F}, syms={"T1": 0x100BA})
    check("6 OI run", "         OI    100(3),C'*'", "965C3064", {"B30064": 0x5C}, regs={3: 0x30000})
    check("6 MVC run", "         MVC   DST(4),SRC", "D203C00AC110", {"B1000A": 0xAB, "B1000D": 0x12}, syms={"DST": 0x1000A, "SRC": 0x10110},
          mem={0x10110: 0xAB000012})

    # ---------------- lecture 7: RR instructions
    check("7 LR", "         LR    3,5", "1835", {3: 77}, regs={5: 77})
    check("7 LR2", "         LR    B'101',X'D'", "185D", {5: -9}, regs={13: -9})
    check("7 LCR1", "         LCR   2,2", "1322", {2: 33, "CC": "10"}, regs={2: -33})
    check("7 LCR2", "REG5     EQU   5\n         LCR   REG5,1", "1351", {5: 0, "CC": "00"}, regs={1: 0})
    check("7 LNR1", "         LNR   2,4", "1124", {2: -123, "CC": "01"}, regs={4: -123})
    check("7 LNR2", "         LNR   5,5", "1155", {5: -13, "CC": "01"}, regs={5: 13})
    check("7 LPR1", "         LPR   B'010',7", "1027", {2: 123, "CC": "10"}, regs={7: -123})
    check("7 LPR2", "         LPR   5,B'101'", "1055", {5: 13, "CC": "10"}, regs={5: 13})
    check("7 AR1", "         AR    2,7", "1A27", {2: -118, "CC": "01"}, regs={2: -123, 7: 5})
    check("7 AR2", "         AR    5,6", "1A56", {5: 7, "CC": "10"}, regs={5: -13, 6: 20})
    check("7 SR1", "         SR    8,8", "1B88", {8: 0, "CC": "00"}, regs={8: -50000})
    check("7 SR2", "         SR    5,6", "1B56", {5: 9, "CC": "10"}, regs={5: -13, 6: -22})
    check("7 MR1", "         MR    8,4", "1C84", {8: -1, 9: -35, "CC": "01"}, regs={8: -5, 9: 5, 4: -7})
    check("7 MR2", "         MR    4,5", "1C45", {4: 0, 5: 4, "CC": "10"}, regs={4: -10, 5: -2})
    check("7 DR1", "         DR    8,4", "1D84", {9: 100, 8: 3, "CC": "10"}, regs={8: 0, 9: 503, 4: 5})
    check("7 DR2", "         DR    4,6", "1D46", {5: -3, 4: -2, "CC": "01"}, regs={4: -1, 5: -11, 6: 3})
    check("7 ALR1", "         ALR   2,7", "1E27", {2: 3, "CC": "11"}, regs={2: 0xFFFFFFFE, 7: 5})
    check("7 ALR2", "         ALR   5,6", "1E56", {5: 33, "CC": "10"}, regs={5: 13, 6: 20})
    check("7 SLR1", "         SLR   8,8", "1F88", {8: 0, "CC": "00"}, regs={8: 0xFFF78955})
    check("7 SLR2", "         SLR   5,6", "1F56", {5: 0xFFFFFFF4, "CC": "11"}, regs={5: 20, 6: 32})
    check("7 NR1", "         NR    4,9", "1449", {4: 0, "CC": "00"}, regs={4: 0xFFFFFFFE, 9: 1})
    check("7 NR2", "         NR    5,6", "1456", {5: 4, "CC": "10"}, regs={5: 20, 6: 36})
    check("7 OR1", "         OR    4,6", "1646", {4: -1, "CC": "01"}, regs={4: 0xFFFFFFFE, 6: 1})
    check("7 OR2", "         OR    5,6", "1656", {5: 52, "CC": "10"}, regs={5: 20, 6: 36})
    check("7 XR1", "         XR    4,6", "1746", {4: -11, "CC": "01"}, regs={4: 0xFFFFFFFE, 6: 11})
    check("7 XR2", "         XR    5,6", "1756", {5: 9, "CC": "10"}, regs={5: -1, 6: -10})
    check("7 CR1", "         CR    8,8", "1988", {"CC": "00"}, regs={8: -50780})
    check("7 CR2", "         CR    5,6", "1956", {"CC": "10"}, regs={5: -13, 6: -22})
    check("7 CLR1", "         CLR   8,8", "1588", {"CC": "00"}, regs={8: 0xFFF78901})
    check("7 CLR2", "         CLR   5,6", "1556", {"CC": "10"}, regs={5: -1, 6: 31})
    check("7 BCTR1", "         BCTR  8,7", "0687", {8: 1, "PC": 0x1FFFF0}, regs={8: 2, 7: 0x011FFFF0})
    check("7 BCTR2", "         BCTR  5,0", "0650", {5: 22, "PC": 0x8002}, regs={5: 23, 0: -22})

    # ---------------- lecture 8: RX instructions
    check("8 L1", "         L     2,ARR(4)", "5824C123", {2: 555}, syms={"ARR": 0x10123}, regs={4: 1}, mem=W(0x10124, 555))
    check("8 L2", "         L     2,ARR", "5820C123", {2: 556}, syms={"ARR": 0x10124}, bases={12: 0x10001},
          mem=W(0x10124, 556))
    check("8 L3", "         L     2,20(4,3)", "58243014", {2: 7}, regs={3: 0x50000, 4: 0}, mem=W(0x50014, 7))
    check("8 L4", "         L     2,0(5)", "58250000", {2: 9}, regs={5: 0x50000}, mem=W(0x50000, 9))
    check("8 L5", "         L     2,10(,5)", "5820500A", {2: 4}, regs={5: 0x50002}, mem=W(0x5000C, 4))
    check("8 ST1", "         ST    2,ARR(4)", "5024C100", {"M10104": 66}, syms={"ARR": 0x10100}, regs={2: 66, 4: 4})
    check("8 ST2", "         ST    2,ARR", "5020C100", {"M10100": 67}, syms={"ARR": 0x10100}, regs={2: 67})
    check("8 ST3", "         ST    2,20(4,3)", "50243014", {"M50014": 5}, regs={2: 5, 3: 0x50000, 4: 0})
    check("8 ST4", "         ST    6,0(5)", "50650000", {"M50000": 6}, regs={6: 6, 5: 0x50000})
    check("8 ST5", "         ST    3,10(,5)", "5030500A", {"M5000C": 3}, regs={3: 3, 5: 0x50002})
    check("8 A1", "         A     7,ABS(6)", "5A76B234", {7: 77, "CC": "10"}, syms={"ABS": 0x20234}, regs={6: 0, 7: 200},
          mem=W(0x20234, -123))
    check("8 A2", "         A     4,5(6,7)", "5A467005", {4: -67, "CC": "01"}, regs={6: 0x30000, 7: 3, 4: -400},
          mem=W(0x30008, 333))
    check("8 A3", "         A     6,0(10)", "5A6A0000", {6: 0, "CC": "00"}, regs={10: 0x30010, 6: -25}, mem=W(0x30010, 25))
    check("8 S1", "         S     3,AAA(6)", "5B36A0C8", {3: 0x80000000, "CC": "11"}, syms={"AAA": 0x300C8},
          regs={6: 0, 3: 0x7FFFFFFF}, mem=W(0x300C8, -1))
    check("8 S2", "         S     2,33(7)", "5B270021", {2: -30, "CC": "01"}, regs={7: 0x30003, 2: -10}, mem=W(0x30024, 20))
    check("8 S3", "         S     0,0(1)", "5B010000", {0: 5, "CC": "10"}, regs={1: 0x30100, 0: 5}, mem=W(0x30100, 0))
    check("8 M1", "         M     2,Hamid(6)", "5C26C27F", {2: -1, 3: 0x80000001, "CC": "01"}, syms={"Hamid": 0x1027F},
          regs={6: 1, 3: 0x7FFFFFFF, 2: 0}, mem=W(0x10280, -1))
    check("8 M2", "         M     2,33(7)", "5C270021", {2: -1, 3: -200, "CC": "01"}, regs={7: 0x30003, 3: -10, 2: 0x45F2},
          mem=W(0x30024, 20))
    check("8 M3", "         M     0,0(10)", "5C0A0000", {0: 0, 1: 42, "CC": "10"}, regs={10: 0x30010, 0: 5, 1: 2},
          mem=W(0x30010, 21))
    check("8 D1", "         D     2,Hokm(2)", "5D22C00F", {3: -10, 2: 3, "CC": "01"}, syms={"Hokm": 0x10010},
          bases={12: 0x10001}, regs={2: 0, 3: 173}, mem=W(0x10010, -17))
    check("8 D2", "         D     2,33(7)", "5D270021", {3: -2, 2: 0, "CC": "01"}, regs={7: 0x30003, 3: -20, 2: -1},
          mem=W(0x30024, 10))
    check("8 D3", "         D     0,0(10)", "5D0A0000", {1: 0, 0: 2, "CC": "00"}, regs={10: 0x30010, 0: 0, 1: 2},
          mem=W(0x30010, 21))
    check("8 AL1", "         AL    8,SOS+2(7)", "5E87C202", {8: 323, "CC": "10"}, syms={"SOS": 0x10200}, regs={7: 2, 8: 200},
          mem=W(0x10204, 123))
    check("8 AL2", "         AL    4,X'555'(6,7)", "5E467555", {4: 1733, "CC": "10"}, regs={6: 0x30000, 7: 3, 4: 1400},
          mem=W(0x30558, 333))
    check("8 AL3", "         AL    2,0(1)", "5E210000", {2: 0, "CC": "11"}, regs={1: 0x30100, 2: -25}, mem=W(0x30100, 25))
    check("8 SL1", "         SL    8,SIX-16(7)", "5F87C1F0", {8: 77, "CC": "10"}, syms={"SIX": 0x10200}, regs={7: 0, 8: 200},
          mem=W(0x101F0, 123))
    check("8 SL2", "         SL    4,B'111'(6,7)", "5F467007", {4: 1067, "CC": "10"}, regs={6: 0x30000, 7: 1, 4: 1400},
          mem=W(0x30008, 333))
    check("8 SL3", "         SL    2,0(1)", "5F210000", {2: 0, "CC": "00"}, regs={1: 0x30100, 2: 35}, mem=W(0x30100, 35))
    check("8 C1", "         C     2,HEY(11)", "592BC070", {"CC": "01"}, syms={"HEY": 0x10070}, regs={11: 0x10, 2: -120},
          mem=W(0x10080, -100))
    check("8 C2", "         C     4,B'11'(B'10',X'A')", "5942A003", {"CC": "10"}, regs={2: 1, 10: 0x30000, 4: 140},
          mem=W(0x30004, 33))
    check("8 C3", "         C     2,0(1)", "59210000", {"CC": "00"}, regs={1: 0x30100, 2: 35}, mem=W(0x30100, 35))
    check("8 CL1", "         CL    2,HEY(11)", "552BC070", {"CC": "10"}, syms={"HEY": 0x10070}, regs={11: 0x10, 2: -120},
          mem=W(0x10080, 100))
    check("8 CL2", "         CL    4,B'11'(B'10',X'A')", "5542A003", {"CC": "01"}, regs={2: 1, 10: 0x30000, 4: 1},
          mem=W(0x30004, 3))
    check("8 CL3", "         CL    2,0(1)", "55210000", {"CC": "00"}, regs={1: 0x30100, 2: -5}, mem=W(0x30100, -5))
    for op, code, r0, cc0, r3, cc3, r2, cc2 in [("N", "54", 0x74, "10", 1, "10", -5, "01"),
                                                ("O", "56", -1, "01", -13, "01", -5, "01"),
                                                ("X", "57", 0xFFFFFF8B, "01", -14, "01", 0, "00")]:
        check("8 %s1" % op, "         %-5s 0,ME(11)" % op, code + "0BC070", {0: r0, "CC": cc0}, syms={"ME": 0x10070},
              regs={11: 0x10, 0: -4}, mem=W(0x10080, 0x77))
        check("8 %s2" % op, "         %-5s 3,4(5,6)" % op, code + "356004", {3: r3, "CC": cc3}, regs={5: 0x30000, 6: 0, 3: 1},
              mem=W(0x30004, -13))
        check("8 %s3" % op, "         %-5s 2,0(1)" % op, code + "210000", {2: r2, "CC": cc2}, regs={1: 0x30100, 2: -5},
              mem=W(0x30100, -5))
    check("8 LA1", "         LA    3,4(5,6)", "41356004", {3: 0x001AF234}, regs={5: 0x1AF000, 6: 0x230})
    check("8 LA2", "         LA    1,1(1)", "41110001", {1: 78}, regs={1: 77})
    check("8 BCT1", "         BCT   3,LOOP", "4630C1FF", {3: 1, "PC": 0x101FF}, syms={"LOOP": 0x101FF}, regs={3: 2})
    check("8 BCT2", "         BCT   1,2(3,4)", "46134002", {1: 0, "PC": 0x8004}, regs={1: 1})
    check("8 BC1", "         BC    3,LOOP", "4730C1FF", {"PC": 0x101FF}, syms={"LOOP": 0x101FF}, cc=3)
    check("8 BC2", "         BC    B'1011',2(3,4)", "47B34002", {"PC": 0x50000 + 8 + 2}, regs={3: 0x50000, 4: 8}, cc=2)
    check("8 BC3", "         BNE   LOP1", "4770C100", {"PC": 0x8004}, syms={"LOP1": 0x10100}, cc=0)
    check("8 BC4", "         BNO   12(3,4)", "47E3400C", {"PC": 0x50000 + 8 + 12}, regs={3: 0x50000, 4: 8}, cc=2)
    check("8 BCR1", "         BCR   8,7", "0787", {"PC": 0x60000}, regs={7: 0x60000}, cc=0)
    check("8 BCR2", "         BOR   5", "0715", {"PC": 0x8002}, regs={5: 0x60000}, cc=1)

    # ---------------- lecture 10: half-word RX instructions (operand sign-extended, address even)
    def H(a, v):
        """A half-word v at address a, given as the aligned word that contains it."""
        return {a & ~3: (v & 0xFFFF) << 16} if a % 4 == 0 else {a & ~3: v & 0xFFFF}
    check("10 LH1", "         LH    2,ARRAY(4)", "4824C123", {2: -5}, syms={"ARRAY": 0x10124}, bases={12: 0x10001},
          regs={4: 2}, mem=H(0x10126, -5))
    check("10 LH2", "         LH    2,ARRAY", "4820C123", {2: 32767}, syms={"ARRAY": 0x10124}, bases={12: 0x10001},
          mem=H(0x10124, 0x7FFF))
    check("10 LH3", "         LH    2,20(4,3)", "48243014", {2: -32768}, regs={3: 0x50000, 4: 2}, mem=H(0x50016, 0x8000))
    check("10 LH4", "         LH    2,0(5)", "48250000", {2: 0xFFFFFF85}, regs={5: 0x50000}, mem=H(0x50000, 0xFF85))
    check("10 LH5", "         LH    2,10(,5)", "4820500A", {2: 0x85}, regs={5: 0x50002}, mem=H(0x5000C, 0x0085))
    check("10 STH1", "         STH   2,ARR(4)", "4024C100", {"H10102": 0x5678, "H10100": 0}, syms={"ARR": 0x10100},
          regs={2: 0x12345678, 4: 2})
    check("10 STH2", "         STH   2,ARR", "4020C100", {"H10100": 0xFFFE}, syms={"ARR": 0x10100}, regs={2: -2})
    check("10 STH3", "         STH   2,20(4,3)", "40243014", {"H50014": 4464}, regs={2: 70000, 3: 0x50000, 4: 0})
    check("10 STH4", "         STH   6,0(5)", "40650000", {"H50000": 6}, regs={6: 6, 5: 0x50000})
    check("10 STH5", "         STH   3,10(,5)", "4030500A", {"H5000C": 3}, regs={3: 3, 5: 0x50002})
    check("10 AH1", "         AH    7,ABS(6)", "4A76B234", {7: 77, "CC": "10"}, syms={"ABS": 0x20234}, regs={6: 0, 7: 200},
          mem=H(0x20234, -123))
    check("10 AH2", "         AH    4,5(6,7)", "4A467005", {4: -67, "CC": "01"}, regs={6: 0x30000, 7: 3, 4: -400},
          mem=H(0x30008, 333))
    check("10 AH3", "         AH    6,0(10)", "4A6A0000", {6: 0, "CC": "00"}, regs={10: 0x30010, 6: -25}, mem=H(0x30010, 25))
    check("10 SH1", "         SH    3,AAA(6)", "4B36A0C8", {3: 0x80000000, "CC": "11"}, syms={"AAA": 0x300C8},
          regs={6: 0, 3: 0x7FFFFFFF}, mem=H(0x300C8, -1))
    check("10 SH2", "         SH    2,33(7)", "4B270021", {2: -30, "CC": "01"}, regs={7: 0x30003, 2: -10}, mem=H(0x30024, 20))
    check("10 SH3", "         SH    0,0(1)", "4B010000", {0: 5, "CC": "10"}, regs={1: 0x30100, 0: 5}, mem=H(0x30100, 0))
    check("10 MH1", "         MH    2,HAM(2)", "4C22C27F", {2: 0xFFFFFFFE, "CC": "01"}, syms={"HAM": 0x10280},
          bases={12: 0x10001}, regs={2: 2}, mem=H(0x10282, -1))
    check("10 MH2", "         MH    3,33(7)", "4C370021", {3: -200, "CC": "01"}, regs={7: 0x30003, 3: -10}, mem=H(0x30024, 20))
    check("10 MH3", "         MH    0,0(10)", "4C0A0000", {0: 105, "CC": "10"}, regs={10: 0x30010, 0: 5}, mem=H(0x30010, 21))
    check("10 CH1", "         CH    2,HEY(11)", "492BC007", {"CC": "01"}, syms={"HEY": 0x10007}, regs={11: 1, 2: -120},
          mem=H(0x10008, -100))
    check("10 CH2", "         CH    4,B'11'(B'10',X'A')", "4942A003", {"CC": "10"}, regs={2: 1, 10: 0x30000, 4: 140},
          mem=H(0x30004, 33))
    check("10 CH3", "         CH    2,0(1)", "49210000", {"CC": "00"}, regs={1: 0x30100, 2: 35}, mem=H(0x30100, 35))
    # traps: CH compares 32 bits with a sign-extended half-word; odd half-word address
    check("10 CH trap", "         CH    2,0(1)", "49210000", {"CC": "10"}, regs={1: 0x30100, 2: 0xFFFF}, mem=H(0x30100, -1))
    try:
        one("         LH    2,1(5)", regs={5: 0x50000})
        raise AssertionError("odd half-word address accepted")
    except Halt as h:
        assert "specification" in str(h)
    CHECKS.append("10 LH odd")
    lectures_11_15()
    if verbose:
        print("IBM360 slide examples verified:", len(CHECKS))
    return CHECKS


def expect_halt(text, f):
    try:
        f()
    except Halt as h:
        assert text in str(h), (text, str(h))
        return str(h)
    raise AssertionError("no exception: " + text)


def lectures_11_15():
    W = lambda a, *vals: {a + 4 * k: v & 0xFFFFFFFF for k, v in enumerate(vals)}
    # ---------------- lecture 11: LM / STM (wrap from R15 to R0), shifts, BXLE / BXH
    check("11 LM1", "         LM    2,6,ARRAY", "9826C124", {2: 1, 3: 2, 4: 3, 5: 4, 6: 5}, syms={"ARRAY": 0x10124},
          mem=W(0x10124, 1, 2, 3, 4, 5))
    check("11 LM2", "         LM    13,3,6(5)", "98D35006", {13: 13, 14: 14, 15: 15, 0: 100, 1: 101, 2: 102, 3: 103},
          regs={5: 0x50002}, mem=W(0x50008, 13, 14, 15, 100, 101, 102, 103))
    check("11 STM1", "         STM   2,6,ARRAY", "9026C124", {"M10124": 22, "M10134": 66}, syms={"ARRAY": 0x10124},
          regs={2: 22, 3: 33, 4: 44, 5: 55, 6: 66})
    check("11 STM2", "         STM   13,3,6(5)", "90D35006", {"M50008": 13, "M50014": 0, "M50020": 3},
          regs={5: 0x50002, 13: 13, 14: 14, 15: 15, 0: 0, 1: 1, 2: 2, 3: 3})
    sh = [("SLL   2,7", "89200007", {2: 0x12345678}, {2: 0x1A2B3C00}),
          ("SLL   5,2", "89500002", {5: 500}, {5: 2000}),
          ("SRL   2,5", "88200005", {2: 0x12345678}, {2: 0x0091A2B3}),
          ("SRL   2,2", "88200002", {2: 2000}, {2: 500}),
          ("SLA   2,7", "8B200007", {2: 0x12345678}, {2: 0x1A2B3C00, "CC": "11"}),
          ("SLA   5,2", "8B500002", {5: -500}, {5: -2000, "CC": "01"}),
          ("SRA   2,7", "8A200007", {2: 0xF2345678}, {2: 0xFFE468AC, "CC": "01"}),
          ("SRA   5,2", "8A500002", {5: -1000}, {5: -250, "CC": "01"}),
          ("SLDL  2,7", "8D200007", {2: 0x12345678, 3: -1}, {2: 0x1A2B3C7F, 3: 0xFFFFFF80}),
          ("SLDL  4,32", "8D400020", {4: 7, 5: 500}, {4: 500, 5: 0}),
          ("SRDL  2,4", "8C200004", {2: 0x12345678, 3: -1}, {2: 0x01234567, 3: 0x8FFFFFFF}),
          ("SRDL  4,32", "8C400020", {4: 500, 5: 9}, {4: 0, 5: 500}),
          ("SLDA  2,7", "8F200007", {2: 0xC2345678, 3: -1}, {2: 0x9A2B3C7F, 3: 0xFFFFFF80, "CC": "11"}),
          ("SLDA  4,32", "8F400020", {4: -1000, 5: -500}, {4: -500, 5: 0, "CC": "11"}),
          ("SRDA  2,6", "8E200006", {2: 0xC2345678, 3: -1}, {2: 0xFF08D159, 3: 0xE3FFFFFF, "CC": "01"}),
          ("SRDA  4,32", "8E400020", {4: -1000, 5: -500}, {4: -1, 5: -1000, "CC": "01"})]
    for line, code, regs, exp in sh:
        check("11 " + line.split()[0], "         " + line, code, exp, regs=regs)
    # amount = D2+(B2): SLL 3,0(4) shifts by (R4); only the low 6 bits count (the slide says 5 for single shifts)
    check("11 SLL reg", "         SLL   3,0(4)", "89304000", {3: 40}, regs={3: 5, 4: 3})
    check("11 SLL 33", "         SLL   3,33", "89300021", {3: 0}, regs={3: -1})
    check("11 SLDL odd", "         SRL   3,64", "88300040", {3: 7}, regs={3: 7})
    expect_halt("odd register", lambda: one("         SLDL  3,1"))
    CHECKS.append("11 SLDL odd r1")
    check("11 BXLE1", "         BXLE  2,6,LOOP", "8726C124", {2: 8, "PC": 0x10124}, syms={"LOOP": 0x10124},
          regs={2: 4, 6: 4, 7: 20})
    check("11 BXLE2", "         BXLE  13,3,6(5)", "87D35006", {13: -8, "PC": 0x50006}, regs={13: -12, 3: 4, 5: 0x50000})
    check("11 BXH1", "         BXH   2,6,LOOP", "8626C124", {2: 8, "PC": 0x10124}, syms={"LOOP": 0x10124},
          regs={2: 4, 6: 4, 7: 4})
    check("11 BXH2", "         BXH   13,3,6(5)", "86D35006", {13: 8, "PC": 0x50006}, regs={13: 12, 3: -4, 5: 0x50000})
    check("11 BXLE out", "         BXLE  2,6,LOOP", "8726C124", {2: 24, "PC": 0x8004}, syms={"LOOP": 0x10124},
          regs={2: 20, 6: 4, 7: 20})
    check("11 BXH out", "         BXH   13,3,6(5)", "86D35006", {13: -4, "PC": 0x8004}, regs={13: 0, 3: -4, 5: 0x50000})

    # ---------------- lecture 12: byte data, MVC / CLC / NC / OC / XC, MVI / CLI / NI / OI / XI, IC / STC
    data = assemble("""D        START X'FF'
VAR1     DS    3C
VAR2     DC    C'1234'
VAR3     DC    2X'4C0B1'
VAR4     DC    2C'HAM',5X'F3',C'***'
VAR5     DS    8X
         END""")
    assert [data.sym[k][0] for k in ("VAR1", "VAR2", "VAR3", "VAR4", "VAR5")] == [0xFF, 0x102, 0x106, 0x10C, 0x11A]
    img = bytes(data.image.get(a, 0) for a in range(0x102, 0x11A)).hex().upper()
    assert img == "F1F2F3F4" "04C0B104C0B1" "C8C1D4C8C1D4" "F3F3F3F3F3" "5C5C5C", img
    CHECKS.append("12 DC C/X table")
    syms = {k: data.sym[k][0] for k in ("VAR1", "VAR2", "VAR3", "VAR4", "VAR5")}
    steps = [("MVC   VAR1(4),VAR3", "FF", "04C0B104F2"),            # VAR1 + first byte of VAR2
             ("MVC   VAR1+2(3),VAR3-3", "FF", "04C0F2F3F4"),        # source VAR2+1.. (already changed byte 102)
             ("MVC   VAR5(7),=C'ABCDEFG'", "11A", "C1C2C3C4C5C6C7"),
             ("MVC   VAR3(3),=F'-1'", "106", "FFFFFF04"),
             ("MVC   VAR1(1),=H'0'", "FF", "00C0"),
             ("MVC   VAR1+1(40),VAR1", "FF", "00" * 41)]               # overlap: the 00 is copied 40 times
    done = []
    for line, adr, want in steps:
        done.append("         " + line)
        a, c = seq(done, raw={a_: bytes([b]) for a_, b in data.image.items()}, bases={12: 0, 8: 0x8000}, syms=syms)
        got = dump(c, int(adr, 16), len(want) // 2)
        assert got == want, (line, got, want)
        CHECKS.append("12 " + line)
    for line, code, syms_ in [("MVC   10(9,9),1(7)", "D208900A7001", {}),
                              ("MVC   VAR1+1(100),5(5)", "D263C00B5005", {"VAR1": 0x1000A}),
                              ("MVC   VAR1-4(10),VAR2", "D209C006C069", {"VAR1": 0x1000A, "VAR2": 0x10069}),
                              ("CLC   10(10,10),11(11)", "D509A00AB00B", {}),
                              ("CLC   VAR1(20),2(3)", "D513C00A3002", {"VAR1": 0x1000A}),
                              ("CLC   VAR1(2),VAR2", "D501C00AC065", {"VAR1": 0x1000A, "VAR2": 0x10065}),
                              ("NC    5(5,5),5(5)", "D40450055005", {}),
                              ("NC    VAR1(20),2(3)", "D413C00A3002", {"VAR1": 0x1000A}),
                              ("NC    VAR1(2),VAR2", "D401C00AC065", {"VAR1": 0x1000A, "VAR2": 0x10065}),
                              ("OC    4(4,4),5(5)", "D60340045005", {}),
                              ("OC    VAR1(2),20(3)", "D601C00A3014", {"VAR1": 0x1000A}),
                              ("OC    VAR1-1(2),VAR2", "D601C009C065", {"VAR1": 0x1000A, "VAR2": 0x10065}),
                              ("XC    4(4,4),5(5)", "D70340045005", {}),
                              ("XC    VAR1(2),20(3)", "D701C00A3014", {"VAR1": 0x1000A}),
                              ("XC    VAR1-3(3),VAR2+2", "D702C007C067", {"VAR1": 0x1000A, "VAR2": 0x10065}),
                              ("MVI   VAR1,C'A'", "92C1C0C8", {"VAR1": 0x100C8}),
                              ("MVI   11(11),11", "920BB00B", {}),
                              ("MVI   A+5,B'10101'", "9215C0CD", {"A": 0x100C8}),
                              ("CLI   VAR1,C'A'", "95C1C0C8", {"VAR1": 0x100C8}),
                              ("CLI   0(11),11", "950BB000", {}),
                              ("CLI   A,B'10000101'", "9585C0C8", {"A": 0x100C8}),
                              ("NI    VAR1,11", "940BC0C8", {"VAR1": 0x100C8}),
                              ("NI    0(11),100", "9464B000", {}),
                              ("NI    A,B'111'", "9407C0CF", {"A": 0x100CF}),
                              ("OI    VAR1,255", "96FFC0C8", {"VAR1": 0x100C8}),
                              ("OI    0(11),100", "9664B000", {}),
                              ("OI    A,B'111'", "9607C0CF", {"A": 0x100CF}),
                              ("XI    VAR1,255", "97FFC0C8", {"VAR1": 0x100C8}),
                              ("XI    0(11),100", "9764B000", {}),
                              ("XI    A,B'111'", "9707C0CF", {"A": 0x100CF}),
                              ("IC    9,10(11,12)", "439BC00A", {}),
                              ("IC    2,ARRAY(B'111')", "4327C0CF", {"ARRAY": 0x100CF}),
                              ("IC    4,0(3)", "43430000", {}),
                              ("STC   9,10(11,12)", "429BC00A", {}),
                              ("STC   2,ARRAY(B'111')", "4227C0CF", {"ARRAY": 0x100CF}),
                              ("STC   3,3(3)", "42330003", {})]:
        got = enc("         " + line, syms=syms_)
        assert got == code, (line, got, code)
        CHECKS.append("12 " + line)
    # semantics
    check("12 MVC run", "         MVC   10(9,9),1(7)", "D208900A7001", {"X4000A": "C1C2C3C4C5C6C7C8C9"},
          regs={7: 0x60000}, raw={0x60001: ebcdic("ABCDEFGHI")})
    check("12 CLC eq", "         CLC   VAR1(2),VAR2", "D501C00AC065", {"CC": "00"}, syms={"VAR1": 0x1000A, "VAR2": 0x10065},
          raw={0x1000A: "C1C2", 0x10065: "C1C2"})
    check("12 CLC low", "         CLC   VAR1(2),VAR2", "D501C00AC065", {"CC": "01"}, syms={"VAR1": 0x1000A, "VAR2": 0x10065},
          raw={0x1000A: "C1C2", 0x10065: "C1C3"})
    check("12 CLC high", "         CLC   VAR1(2),VAR2", "D501C00AC065", {"CC": "10"}, syms={"VAR1": 0x1000A, "VAR2": 0x10065},
          raw={0x1000A: "F0C1", 0x10065: "C1FF"})           # unsigned: F0 > C1, decided by the first byte
    check("12 NC zero", "         NC    5(5,5),5(5)", "D40450055005", {"CC": "00"}, regs={5: 0x60000}, raw={0x60005: "0000000000"})
    check("12 OC run", "         OC    4(4,4),5(5)", "D60340045005", {"X60004": "F1F3F7FF", "CC": "01"},
          regs={4: 0x60000, 5: 0x70000}, raw={0x60004: "F0F2F4FF", 0x70005: "01030700"})
    check("12 XC self", "         XC    4(4,4),4(4)", "D70340044004", {"X60004": "00000000", "CC": "00"},
          regs={4: 0x60000}, raw={0x60004: "12345678"})
    check("12 MVI run", "         MVI   VAR1,C'A'", "92C1C0C8", {"B100C8": 0xC1}, syms={"VAR1": 0x100C8})
    check("12 CLI run", "         CLI   0(11),11", "950BB000", {"CC": "10"}, raw={0x20000: "F0"})
    check("12 NI run", "         NI    0(11),100", "9464B000", {"B20000": 0x64 & 0xF0, "CC": "01"}, raw={0x20000: "F0"})
    check("12 OI run", "         OI    A,B'111'", "9607C0CF", {"B100CF": 0x87}, syms={"A": 0x100CF}, raw={0x100CF: "80"})
    check("12 XI run", "         XI    VAR1,255", "97FFC0C8", {"B100C8": 0x0F, "CC": "01"}, syms={"VAR1": 0x100C8},
          raw={0x100C8: "F0"})
    check("12 IC run", "         IC    9,10(11,12)", "439BC00A", {9: 0x123456C1}, regs={9: 0x12345678, 11: 5},
          raw={0x1000F: "C1"})
    check("12 STC run", "         STC   3,3(3)", "42330003", {"B6007B": 0x78}, regs={3: 0x60078}, raw={0x6007B: "FF"})

    # ---------------- lecture 13: zoned / packed definitions, PACK, UNPK, AP, SP, CP, ZAP, MP, DP, CVB, CVD
    zd = assemble("""Z        START X'FD'
NUM1     DS    5X
NUM2     DC    X'F1F2F3D4'
NUM3     DC    2X'F3F9C1'
NUM4     DC    C'12345'
         END""")
    assert [zd.sym[k][0] for k in ("NUM1", "NUM2", "NUM3", "NUM4")] == [0xFD, 0x102, 0x106, 0x10C]
    zimg = {a: bytes([b]) for a, b in zd.image.items()}
    zsym = {k: zd.sym[k][0] for k in ("NUM1", "NUM2", "NUM3", "NUM4")}
    psteps = [("PACK  NUM1(5),NUM2(4)", "FD", "000001234D"),
              ("PACK  NUM4(3),NUM4+3(2)", "10C", "00045FF4F5"),
              ("PACK  NUM3(3),NUM3+3(3)", "106", "00391CF3F9C1"),
              ("PACK  NUM1(2),NUM2(4)", "FD", "234D01234D"),     # cut on the left
              ("PACK  NUM2+5(7),NUM1+2(4)", "102", "F1F2F3D4" "00" "00000000013D1F")]
    done = []
    for line, adr, want in psteps:
        done.append("         " + line)
        a, c = seq(done, raw=zimg, bases={12: 0, 8: 0x8000}, syms=zsym)
        assert dump(c, int(adr, 16), len(want) // 2) == want, (line, dump(c, int(adr, 16), len(want) // 2), want)
        CHECKS.append("13 " + line)
    pd = assemble("""P        START X'FE'
PN1      DC    P'-123',P'732'
NUM      DC    PL4'0'
HAM      DC    3P'-1',PL3'100'
P4       DC    XL3'345D'
         DS    PL2,XL4
NUM2     DC    3P'+777'
         END""")
    assert [pd.sym[k][0] for k in ("PN1", "NUM", "HAM", "P4", "NUM2")] == [0xFE, 0x102, 0x106, 0x10C, 0x115]
    assert dump(CPU(pd.image), 0xFE, 0x11B - 0xFE) == ("123D732C" "0000000C" "1D1D1D00100C" "00345D" + "00" * 6
                                                       + "777C777C777C")
    CHECKS.append("13 DC P table")
    pimg = {a: bytes([b]) for a, b in pd.image.items()}
    psym = {k: pd.sym[k][0] for k in ("PN1", "NUM", "HAM", "P4", "NUM2")}
    usteps = [("UNPK  PN1-2(6),NUM(4)", "FC", "F0F0F0F0F0C0"),
              ("UNPK  NUM2-5(5),P4+1(2)", "110", "F0F0F3F4D5"),
              ("UNPK  HAM(2),HAM+3(3)", "106", "F0C01D00100C"),
              ("UNPK  HAM(7),HAM+2(5)", "106", "FFF0FFF0F0FC00"),     # overlapping fields, right to left
              ("UNPK  NUM2(6),NUM2(3)", "115", "F0F7F7F7FC77")]       # the slide shows F0 FF F7 F7 F7 7C
    done = []
    for line, adr, want in usteps:
        done.append("         " + line)
        a, c = seq(done, raw=pimg, bases={12: 0, 8: 0x8000}, syms=psym)
        assert dump(c, int(adr, 16), len(want) // 2) == want, (line, dump(c, int(adr, 16), len(want) // 2), want)
        CHECKS.append("13 " + line)
    asteps = [("AP    PN1(2),PN1+2(2)", "FA11C0EEC0F0", "FE", "609C", "10"),
              ("AP    NUM(4),NUM2+4(2)", "FA31C0F2C109", "102", "0000777C", "10"),
              ("AP    HAM(1),P4(3)", "FA02C0F6C0FC", "106", "6D", "11")]   # -1 + -345 = -346: one digit fits
    done = []
    for line, code, adr, want, cc in asteps:
        done.append("         " + line)
        a, c = seq(done, raw=pimg, bases={12: 16, 8: 0x8000}, syms=psym)
        row = [r for r in a.rows if r["kind"] == "ins"][len(done) - 1]
        assert row["obj"].hex().upper() == code, (line, row["obj"].hex())
        assert dump(c, int(adr, 16), len(want) // 2) == want and CCSTR[c.cc] == cc, (line, dump(c, int(adr, 16), 4), c.cc)
        CHECKS.append("13 " + line)
    la = assemble("""L        START X'FE'
F1       DC    FL4'-1',FL3'0',FL2'20'
NUM      DC    2HL3'-2'
MAM      DS    0F
         DC    FL4'2'
NUM2     DC    CL3'1234'
N        DS    0H
         DC    HL3'-4'
         DC    0D
         DC    FL1'260'
         END""")
    assert [la.sym[k][0] for k in ("F1", "NUM", "MAM", "NUM2", "N")] == [0xFE, 0x107, 0x110, 0x114, 0x118]
    assert [la.slen[k] for k in ("F1", "NUM", "MAM", "NUM2", "N")] == [4, 3, 4, 3, 2]
    assert dump(CPU(la.image), 0xFE, 0x121 - 0xFE) == ("FFFFFFFF" "000000" "0014" "FFFFFEFFFFFE" "000000" "00000002"
                                                       "F1F2F3" "00" "FFFFFC" + "00" * 5 + "04")
    CHECKS.append("13 length attribute table")
    encs = [("PACK  10(10,10),11(11,11)", "F29AA00AB00B"), ("PACK  VAR1(8),2(3,5)", "F272C0645002"),
           ("PACK  VAR1(2),VAR2(4)", "F213C064C065"), ("UNPK  1(2,3),4(5,6)", "F31430016004"),
           ("UNPK  VAR1(8),5(5,5)", "F374C0645005"), ("UNPK  VAR1(2),VAR2(4)", "F313C064C065"),
           ("AP    2(2,2),3(3,3)", "FA1220023003"), ("AP    VAR1(8),0(5,5)", "FA74C0645000"),
           ("SP    0(2,2),0(3,3)", "FB1220003000"), ("SP    VAR1(8),0(14,5)", "FB7DC0645000"),
           ("CP    1(1,1),4(4,4)", "F90310014004"), ("CP    V1(8),0(1,5)", "F970C0145000")]
    for line, code in encs:
        got = enc("         " + line, syms={"VAR1": 0x10064, "VAR2": 0x10065, "V1": 0x10014})
        assert got == code, (line, got, code)
        CHECKS.append("13 " + line)
    for line, code in [("SP    VAR1-2(2),VAR2+2(5)", "FB14C062C00C"), ("CP    V1-5(2),VAR2(11)", "F91AC00FC00A")]:
        got = enc("         " + line, syms={"VAR1": 0x10064, "VAR2": 0x1000A, "V1": 0x10014})
        assert got == code, (line, got, code)
        CHECKS.append("13 " + line)
    check("13 PACK run", "         PACK  VAR1(2),VAR2(4)", "F213C064C065", {"X10064": "234D"},
          syms={"VAR1": 0x10064, "VAR2": 0x10065}, raw={0x10065: "F1F2F3D4"})
    check("13 AP run", "         AP    2(2,2),3(3,3)", "FA1220023003", {"X60002": "999C", "CC": "10"},
          regs={2: 0x60000, 3: 0x70000}, raw={0x60002: "123C", 0x70003: "00876C"})
    check("13 SP run", "         SP    0(2,2),0(3,3)", "FB1220003000", {"X60000": "753D", "CC": "01"},
          regs={2: 0x60000, 3: 0x70000}, raw={0x60000: "123C", 0x70000: "00876C"})
    check("13 SP zero", "         SP    0(2,2),0(3,3)", "FB1220003000", {"X60000": "000C", "CC": "00"},
          regs={2: 0x60000, 3: 0x70000}, raw={0x60000: "012D", 0x70000: "00012D"})
    check("13 CP", "         CP    1(1,1),4(4,4)", "F90310014004", {"CC": "10"},
          regs={1: 0x60000, 4: 0x70000}, raw={0x60001: "5C", 0x70004: "0000012D"})
    check("13 ZAP1", "         ZAP   1(1,1),0(2,4)", "F80110014000", {"B60001": 0x2C, "CC": "11"},
          regs={1: 0x60000, 4: 0x70000}, raw={0x70000: "012C"})
    check("13 ZAP2", "         ZAP   V1(2),=P'-1'", "F810C014C0C8", {"X10014": "001D", "CC": "01"},
          syms={"V1": 0x10014}, at=0x100C2)                        # the literal falls at (R12)+200
    check("13 MP1", "         MP    1(3,1),0(2,4)", "FC2110014000", {"X60001": "00120D", "CC": "01"},
          regs={1: 0x60000, 4: 0x70000}, raw={0x60001: "00010D", 0x70000: "012C"})
    check("13 MP2", "         MP    V1+2(2),=P'-8'", "FC10C016C01E", {"X10014": "0000096C", "CC": "10"},
          syms={"V1": 0x10014}, at=0x10018, raw={0x10014: "0000012D"})
    check("13 DP1", "         DP    0(3,1),0(2,4)", "FD2110004000", {"X60000": "6D000C", "CC": "01"},
          regs={1: 0x60000, 4: 0x70000}, raw={0x60000: "00120C", 0x70000: "020D"})
    check("13 DP2", "         DP    V1(4),=P'5'", "FD30C00AC014", {"X1000A": "00200C4C", "CC": "10"},
          syms={"V1": 0x1000A}, at=0x1000E, raw={0x1000A: "0001004C"})
    check("13 DP rem sign", "         DP    0(3,1),0(2,4)", "FD2110004000", {"X60000": "4C007D"},
          regs={1: 0x60000, 4: 0x70000}, raw={0x60000: "00255D", 0x70000: "062D"})     # -255 / -62 = 4, rem -7
    check("13 CVB1", "         CVB   3,NUMDEC", "4F30C020", {3: 0xC8}, syms={"NUMDEC": 0x10020},
          raw={0x10020: "000000000000200C"})
    check("13 CVB2", "         CVB   2,3(4,5)", "4F245003", {2: 0xFFFFFF9C}, regs={4: 5, 5: 0x50000},
          raw={0x50008: "000000000000100D"})
    check("13 CVD1", "         CVD   3,NUMDEC", "4E30C00C", {"X10010": "000000000000112D"}, syms={"NUMDEC": 0x10010},
          bases={12: 0x10004}, regs={3: 0xFFFFFF90})               # FFFFFF90h = -112 (the slide prints 070D)
    check("13 CVD2", "         CVD   7,0(10,11)", "4E7AB000", {"X50000": "000000000000257C"},
          regs={10: 0x30000, 11: 0x20000, 7: 0x101})
    check("13 CVD max", "         CVD   7,0(10,11)", "4E7AB000", {"X50000": "000002147483648D"},
          regs={10: 0x30000, 11: 0x20000, 7: 0x80000000})
    expect_halt("not aligned", lambda: one("         CVD   3,0(4)", regs={4: 0x50004}))
    expect_halt("data exception", lambda: one("         AP    0(2,2),0(2,3)", regs={2: 0x60000, 3: 0x70000},
                                              raw={0x60000: "123C", 0x70000: "F1F2"}))
    CHECKS.extend(["13 CVD alignment", "13 AP zoned operand"])

    # ---------------- lecture 14: TR, TM, ICM, STCM, CLM, EX
    trmem = {0xFF: "F7F1F9F1F2F3F404C0B104C0B1C8C1D4C8C1D4F3F3F3F3F35C5C5CF0F1F2F3F4F5F6F7F8F9"}
    check("14 TR1", "         TR    VAR3(1),VAR5+5", "DC00C100C119", {"B106": 0xF9}, syms={"VAR3": 0x106, "VAR5": 0x11A},
          bases={12: 6}, raw=trmem)
    check("14 TR2", "         TR    A(5),=C'0123456789'", "DC04C02DC0C8", {"X1002D": "F9F1F7F3F0"},
          syms={"A": 0x1002D}, at=0x100C2, raw={0x1002D: "0901070300"})
    check("14 TR3", "         TR    1(3,2),202(12)", "DC022001C0CA", {"X1002D": "09F3F9F500"},
          regs={2: 0x1002D}, raw={0x1002D: "0901070300", 0x100C8: ebcdic("0123456789")})
    check("14 TM1", "         TM    ARR,135", "9187C064", {"CC": "01"}, syms={"ARR": 0x10064}, raw={0x10064: "64"})
    check("14 TM2", "         TM    ARR,B'11'", "9103C064", {"CC": "00"}, syms={"ARR": 0x10064}, raw={0x10064: "64"})
    check("14 TM3", "         TM    ARR,36", "9124C064", {"CC": "11"}, syms={"ARR": 0x10064}, raw={0x10064: "64"})
    check("14 ICM", "         ICM   2,5,ARR", "BF25C064", {2: 0xFF12FF34, "CC": "10"}, syms={"ARR": 0x10064},
          regs={2: -1}, raw={0x10064: "12345678"})
    check("14 ICM neg", "         ICM   2,8,ARR", "BF28C064", {2: 0x92FFFFFF, "CC": "01"}, syms={"ARR": 0x10064},
          regs={2: -1}, raw={0x10064: "92"})
    check("14 STCM", "         STCM  3,3,ARR", "BE33C064", {"X10064": "00005678"}, syms={"ARR": 0x10064},
          regs={3: 0}, raw={0x10064: "12345678"})
    check("14 CLM", "         CLM   3,9,ARR", "BD39C064", {"CC": "00"}, syms={"ARR": 0x10064},
          regs={3: 0x12009834}, raw={0x10064: "12345678"})
    check("14 CLM low", "         CLM   3,12,ARR", "BD3CC064", {"CC": "01"}, syms={"ARR": 0x10064},
          regs={3: 0x12009834}, raw={0x10064: "12345678"})
    # EX: OR the low byte of r1 into byte 1 of the target (here the length of an MVC), the target stays unchanged
    a, c = seq(["         EX    4,MOVE", "         B     DONE", "MOVE     MVC   0(0,5),0(6)", "DONE     DS    0H"],
               regs={4: 2, 5: 0x60000, 6: 0x70000}, raw={0x70000: ebcdic("ABCDEF")}, bases={8: 0x8000})
    assert dump(c, 0x60000, 4) == "C1C2C300" and a.image[a.sym["MOVE"][0] + 1] == 0
    assert enc("         EX    4,ADD", syms={"ADD": 0x10100}) == "4440C100"
    expect_halt("execute exception", lambda: seq(["         EX    0,SELF", "SELF     EX    0,SELF"], bases={8: 0x8000}))
    CHECKS.extend(["14 EX MVC length 3", "14 EX encoding", "14 EX of EX"])

    # ---------------- lecture 15: BALR, BAL, USING
    check("15 BALR1", "         BALR  3,2", "0532", {3: 0x8002, "PC": 0x60000}, regs={2: 0x60000})
    check("15 BALR2", "         BALR  12,0", "05C0", {12: 0x8002, "PC": 0x8002})
    check("15 BAL1", "         BAL   3,SORT", "4530C064", {3: 0x8004, "PC": 0x10064}, syms={"SORT": 0x10064})
    check("15 BAL2", "         BAL   2,0(3,4)", "45234000", {2: 0x8004, "PC": 0x60010}, regs={3: 0x10, 4: 0x60000})
    check("15 BAL3", "         BAL   3,0(2)", "45320000", {3: 0x8004, "PC": 0x60000}, regs={2: 0x60000})


def stock():
    src = """STOCK    START 256
BEGIN    BALR  11,0
         USING *,11
         L     3,OLDOH
         A     3,RECPT
         S     3,ISSUE
         ST    3,NEWOH
         EOJ
OLDOH    DC    F'9'
RECPT    DC    F'4'
ISSUE    DC    F'6'
NEWOH    DS    F
         END   BEGIN"""
    a = assemble(src)
    cpu = CPU(a.image).run(a.entry)
    return a, cpu


if __name__ == "__main__":
    run_ibm360_tests()
    a, cpu = stock()
    for r in a.rows:
        if r["kind"] in ("ins", "dc", "ds"):
            print("%06X %-12s %s" % (r["loc"], r.get("obj", b"").hex().upper(), r["raw"]))
    print("NEWOH =", cpu.rd(a.sym["NEWOH"][0]), "R11 =", hex(cpu.R[11]))
