"""Every number written by hand in the exam documents (exam360/): the mixed quiz, the end-of-chapter questions and the
real-machine notes.  Each one is recomputed here on the assembler and the model.

Run:  python3 exam360_checks.py
"""
from ibm360 import CCSTR, CPU, Halt, assemble, s32
from ibm360_tests import enc, one

CHECKS = []


def steps(src, regs=None, poo=False, watch=()):
    """Run a small program one instruction at a time; per step: (statement, registers, CC, {name: bytes})."""
    a = assemble(src)
    cpu = CPU(a.image, dict(regs or {}), poo=poo)
    ins = {r["loc"]: r for r in a.rows if r["kind"] == "ins"}
    cpu.pc = a.entry if a.entry is not None else a.start
    out = []
    for _ in range(500):
        r = ins.get(cpu.pc)
        if r is None or r["mn"] == "EOJ":
            break
        cpu.step()
        snap = {n: bytes(cpu.mem.get(a.sym[n][0] + k, 0) for k in range(ln)).hex(" ").upper() for n, ln in watch}
        out.append((f'{r["mn"]} {r["ops"]}', {k: cpu.R[k] for k in range(16)}, CCSTR[cpu.cc], snap))
    return a, cpu, out


def ok(name, cond, detail=""):
    assert cond, (name, detail)
    CHECKS.append(name)


def head(name, body, data):
    return f"{name:<8} START 0\n         BALR  12,0\n         USING *,12\n{body}\n         EOJ\n{data}\n         END   {name}"


def quiz():
    # 1. location counter, alignment, displacements (session 6)
    a = assemble(head("Q1", "         L     2,X\n         A     2,Y\n         ST    2,Z\n         BR    14",
                      "C1       DC    C'AB'\nX        DC    F'10'\nH1       DC    H'-3'\nY        DC    F'20'\nZ        DS    F\nD1       DS    D")
                 .replace("         EOJ\n", ""))
    sym = {k: v[0] for k, v in a.sym.items()}
    ok("quiz1 symbols", (sym["C1"], sym["X"], sym["H1"], sym["Y"], sym["Z"], sym["D1"]) == (0x10, 0x14, 0x18, 0x1C, 0x20, 0x28), sym)
    codes = [r["obj"].hex().upper() for r in a.rows if r["kind"] == "ins"]
    ok("quiz1 codes", codes == ["05C0", "5820C012", "5A20C01A", "5020C01E", "07FE"], codes)

    # 2. CC after arithmetic and shifts (sessions 7, 8, 11)
    src = head("Q2", "         LA    3,10\n         S     3,=F'25'\n         LPR   4,3\n         SLA   4,28\n         SRA   4,30\n         AR    3,4", "")
    for poo in (False, True):
        a, c, out = steps(src, poo=poo)
        got = [(st, R[3] & 0xFFFFFFFF, R[4] & 0xFFFFFFFF, cc) for st, R, cc, _ in out[1:]]
        ok("quiz2 trace", got == [("LA 3,10", 10, 0, "00"), ("S 3,=F'25'", 0xFFFFFFF1, 0, "01"),
                                  ("LPR 4,3", 0xFFFFFFF1, 15, "10"), ("SLA 4,28", 0xFFFFFFF1, 0x70000000, "11"),
                                  ("SRA 4,30", 0xFFFFFFF1, 1, "10"), ("AR 3,4", 0xFFFFFFF2, 1, "01")], got)

    # 3. halfwords: LH sign extension, MH, STH, CH (session 10); MH keeps the CC on the real machine
    src = head("Q3", "         LH    5,H\n         MH    5,=H'300'\n         STH   5,OUT\n         CH    5,=H'-3000'",
               "H        DC    H'-10'\nOUT      DS    H")
    a, c, out = steps(src, watch=[("OUT", 2)])
    ok("quiz3 course", [(s32(R[5]), cc) for _, R, cc, _ in out[1:]] == [(-10, "00"), (-3000, "01"), (-3000, "01"), (-3000, "00")])
    ok("quiz3 OUT", out[-1][3]["OUT"] == "F4 48")
    a, c, out = steps(src, poo=True)
    ok("quiz3 real MH", out[2][2] == out[1][2])

    # 4. BXLE loop count (session 11)
    a, c, out = steps(head("Q4", "         SR    6,6\n         LA    2,0\n         LA    4,3\n         LA    5,20\nLOOP     LA    6,1(6)\n"
                                 "         BXLE  2,4,LOOP", ""))
    ok("quiz4", (c.R[6], c.R[2]) == (7, 21))

    # 5. MVC overlap and CLC (session 12)
    a, c, out = steps(head("Q5", "         MVC   A+2(5),A\n         CLC   A(3),B", "A        DC    C'XYZ1234'\nB        DC    X'E8E9E8'"),
                      watch=[("A", 7)])
    ok("quiz5", out[1][3]["A"] == "E7 E8 E7 E8 E7 E8 E7" and out[2][2] == "01")

    # 6. PACK, AP, UNPK, OI (session 13)
    a, c, out = steps(head("Q6", "         PACK  P(3),Z(5)\n         AP    P(3),=P'-99999'\n         UNPK  Z(5),P(3)\n         OI    Z+4,X'F0'",
                           "Z        DC    X'F1F2F3F4C5'\nP        DS    PL3"), watch=[("Z", 5), ("P", 3)])
    got = [(sn["Z"], sn["P"], cc) for _, _, cc, sn in out[1:]]
    ok("quiz6", got == [("F1 F2 F3 F4 C5", "12 34 5C", "00"), ("F1 F2 F3 F4 C5", "87 65 4D", "01"),
                        ("F8 F7 F6 F5 D4", "87 65 4D", "01"), ("F8 F7 F6 F5 F4", "87 65 4D", "01")], got)

    # 7. DP: quotient in L1-L2 bytes, remainder in L2 bytes with the dividend's sign (session 13)
    for poo in (False, True):
        a, c, out = steps(head("Q7", "         DP    W(5),=P'30'", "W        DC    PL5'-1000'"), poo=poo, watch=[("W", 5)])
        ok("quiz7", out[1][3]["W"] == "00 03 3D 01 0D" and out[1][2] == ("00" if poo else "01"))

    # 8. EX with CLC and MVC (session 14)
    a, c, out = steps(head("Q8", "         LA    4,5\n         EX    4,T\n         BE    SAME\n         LA    7,1\nSAME     EX    4,M",
                           "T        CLC   A(0),B\nM        MVC   C(0),A\nA        DC    C'SHARIF*'\nB        DC    C'SHARIF!'\nC        DC    8C'.'"),
                      watch=[("C", 8)])
    ok("quiz8", out[2][2] == "00" and c.R[7] == 0 and out[-1][3]["C"] == "E2 C8 C1 D9 C9 C6 4B 4B")

    # 9. ICM / STCM / CLM (session 14)
    a, c, out = steps(head("Q9", "         ICM   5,15,=X'12345678'\n         SR    6,6\n         STCM  5,9,X\n         ICM   6,6,X\n"
                                 "         CLM   5,12,X", "X        DC    X'AAAAAAAA'"), watch=[("X", 4)])
    got = [(R[6], cc, sn["X"]) for _, R, cc, sn in out[1:]]
    ok("quiz9", got[0][1] == "10" and got[2][2] == "12 78 AA AA" and got[3][:2] == (0x00127800, "10") and got[4][1] == "01", got)
    try:                                       # the same with L: an X literal is not aligned
        steps(head("Q9b", "         L     5,=X'12345678'", "X        DC    C'A'"))
        ok("quiz9 L literal", False)
    except Halt as h:
        ok("quiz9 L literal", "specification" in str(h))

    # 10. TR then TM (session 14)
    a, c, out = steps(head("Q10", "         TR    S(4),TAB\n         TM    S,X'C0'", "S        DC    X'03000102'\nTAB      DC    C'ABCD'"),
                      watch=[("S", 4)])
    ok("quiz10", out[1][3]["S"] == "C4 C1 C2 C3" and out[2][2] == "11")

    # 11. two base registers (session 15)
    src = ("Q11      START 0\n         BALR  12,0\n         USING *,12,11\n         LA    11,4095(12)\n         LA    11,1(11)\n"
           "         L     3,FAR\n         ST    3,NEAR\n         EOJ\nNEAR     DS    F\n         DS    5352C\nFAR      DC    F'77'\n         END   Q11")
    a, c, out = steps(src)
    codes = {r["mn"]: r["obj"].hex().upper() for r in a.rows if r["kind"] == "ins"}
    ok("quiz11", a.sym["FAR"][0] == 0x1500 and codes["L"] == "5830B4FE" and codes["ST"] == "5030C012"
       and c.rd(a.sym["NEAR"][0]) == 77 and c.R[11] == 0x1002)


def chapter_questions():
    # session 12: CLC with a literal
    ok("12 CLC code", enc("         CLC   NAME(8),LIT", {"NAME": 0x10030, "LIT": 0x10200}) == "D507C030C200")
    # session 13: PACK into a short field, DP
    code, c, _ = one("         PACK  OUT(3),IN(5)", syms={"OUT": 0x10100, "IN": 0x10200}, raw={0x10200: "F9F8F7F6C5"})
    ok("13 PACK OUT(3)", bytes(c.mem.get(0x10100 + k) for k in range(3)).hex().upper() == "98765C")
    # session 13: MP / DP whose operands share the rightmost byte; a second operand with an invalid sign
    for ins, want in (("MP    A(4),A+2(2)", "00 15 12 9C"), ("DP    A(4),A+2(2)", "00 1C 00 0C")):
        a, c, out = steps(head("OV", "         " + ins, "A        DC    PL4'123'"), watch=[("A", 4)])
        ok("13 overlap " + ins.split()[0], out[-1][3]["A"] == want, out[-1][3])
    try:
        steps(head("OV", "         MP    A(4),A+1(2)", "A        DC    PL4'123'"))
        ok("13 MP A+1(2)", False)
    except Halt as h:
        ok("13 MP A+1(2)", "data exception" in str(h))
    # session 14 questions
    _, c, _ = one("         TM    X,X'81'", syms={"X": 0x10100}, raw={0x10100: "80"})
    ok("14 TM 81", CCSTR[c.cc] == "01" and enc("         TM    X,X'81'", {"X": 0x10100}) == "9181C100")
    _, c, _ = one("         ICM   5,6,W", regs={5: 0x11111111}, syms={"W": 0x10100}, raw={0x10100: "80001234"})
    ok("14 ICM 5,6", c.R[5] == 0x11800011 and CCSTR[c.cc] == "01")
    _, c, _ = one("         STCM  5,10,W", regs={5: 0x11223344}, syms={"W": 0x10100}, raw={0x10100: "AAAAAAAA"})
    ok("14 STCM 5,10", bytes(c.mem[0x10100 + k] for k in range(4)).hex().upper() == "1133AAAA")
    lower = bytes(range(256))
    tab = bytearray(lower)
    for lo, hi in ((0xC1, 0xC9), (0xD1, 0xD9), (0xE2, 0xE9)):
        for v in range(lo, hi + 1):
            tab[v] = v - 0x40
    _, c, _ = one("         TR    A(4),LOWER", syms={"A": 0x10100, "LOWER": 0x10200}, raw={0x10100: "C1C2E9F1", 0x10200: bytes(tab)})
    ok("14 TR lower", bytes(c.mem[0x10100 + k] for k in range(4)).hex().upper() == "8182A9F1")
    ok("14 EX code", enc("         EX    4,ADD", {"ADD": 0x1003A}) == "4440C03A")
    # session 15 questions
    ok("15 BAL code", enc("         BAL   14,SUB", {"SUB": 0x101F4}) == "45E0C1F4")
    ok("15 BALR BR", enc("         BALR  14,15") == "05EF" and enc("         BR    14") == "07FE")
    ok("15 skew", enc("         L     2,X", {"X": 0x10010}) == "5820C010")
    a = assemble("P        START 0\n         USING *,12\n         BALR  12,0\n         L     2,X\n         BR    14\n"
                 "         DS    0F\n         DC    XL6'0'\nX        DC    F'5'\nY        DC    F'9'\n         END   P")
    c = CPU(a.image, {})
    c.pc = 0
    c.step()
    try:                                       # EA = X + 2 = 12h: not even a word boundary
        c.step()
        ok("15 skew run", False)
    except Halt as h:
        ok("15 skew run", a.sym["X"][0] == 0x10 and c.R[12] == 2 and "12h" in str(h))
    # STM 14,12,12(13) offsets
    _, c, _ = one("         STM   14,12,12(13)", regs={13: 0x5000, 0: 0xA0, 1: 0xA1, 12: 0xAC})
    ok("15 STM offsets", c.rd(0x5014) == 0xA0 and c.rd(0x5018) == 0xA1 and c.rd(0x5044) == 0xAC)


def real_machine_notes():
    # BALR/BAL put ILC/CC/program mask in bits 0-7 on the real machine
    _, c, _ = one("         BALR  3,2", regs={2: 0x10200}, poo=True)
    ok("15 BALR ILC", c.R[3] == 0x40008002)
    _, c, _ = one("         BAL   3,SORT", syms={"SORT": 0x10064}, poo=True)
    ok("15 BAL ILC", c.R[3] == 0x80008004)
    # ICM condition code; CLM with mask 0
    _, c, _ = one("         ICM   2,0,ARR", syms={"ARR": 0x10064}, raw={0x10064: "92345678"})
    ok("14 ICM mask 0", CCSTR[c.cc] == "00")
    # EX with r1 = 0 does not OR
    _, c, _ = one("         EX    0,TGT", regs={0: 5}, syms={"TGT": 0x10300},
                  raw={0x10300: "D200C100C200", 0x10200: "C1C2C3", 0x10100: "000000"})
    ok("14 EX r0", bytes(c.mem[0x10100 + k] for k in range(3)).hex().upper() == "C10000")


def edge_cases():
    """Appendix B (exceptions and edge cases) of the handbook."""
    def last(body, data, watch=(), regs=None, poo=False):
        a, c, out = steps(head("E", body, data), regs=regs, poo=poo, watch=watch)
        return out[-1]

    def halts(body, data="", regs=None):
        try:
            steps(head("E", body, data), regs=regs)
        except Halt as h:
            return str(h)
        return ""

    _, R, cc, sn = last("         AP    A(2),=P'990'", "A        DC    PL2'50'", [("A", 2)])
    ok("B decimal overflow", (cc, sn["A"]) == ("11", "04 0C"))
    _, R, cc, sn = last("         ZAP   A(2),=P'-0'", "A        DC    PL2'7'", [("A", 2)])
    ok("B ZAP -0", sn["A"] == "00 0C" and cc == "00")
    _, R, cc, sn = last("         MP    A(3),=P'-5'", "A        DC    PL3'0'", [("A", 3)], poo=True)
    ok("B MP -0 real", sn["A"] == "00 00 0D")
    _, R, cc, sn = last("         AP    A(3),A(3)", "A        DC    PL3'12345'", [("A", 3)])
    ok("B AP overlap", sn["A"] == "24 69 0C")
    _, R, cc, sn = last("         UNPK  ARR(3),ARR(2)", "ARR      DC    X'123C000000'", [("ARR", 5)])
    ok("B UNPK safe", sn["ARR"] == "F1 F2 C3 00 00")
    _, R, cc, sn = last("         UNPK  ARR(3),ARR+1(3)", "ARR      DC    X'0012345C'", [("ARR", 4)])
    ok("B UNPK bad", sn["ARR"] == "FC F5 C5 5C")
    _, R, cc, sn = last("         SLA   3,1", "", regs={3: 0x40000001})
    ok("B SLA", (R[3], cc) == (2, "11"))
    _, R, cc, sn = last("         LPR   3,4", "", regs={4: 0x80000000})
    ok("B LPR max", (R[3], cc) == (0x80000000, "11"))
    _, R, cc, sn = last("         LA    3,4095(3)", "", regs={3: 0xFFFFFF})
    ok("B LA wrap", R[3] == 0xFFE)
    _, R, cc, sn = last("         SRA   3,1", "", regs={3: 0xFFFFFFF1})
    ok("B SRA rounds down", s32(R[3]) == -8)
    ok("B CVB too large", "fixed-point divide" in halts("         CVB   3,D", "D        DC    PL8'3000000000'"))
    ok("B DR by zero", "fixed-point divide" in halts("         DR    2,4", regs={3: 5}))
    ok("B MR odd", "specification" in halts("         MR    3,4", regs={3: 5, 4: 2}))


def procedures():
    """Appendix C (solving procedures): the worked examples."""
    for tmpl, want in (("BE403000", "11 33 AA AA"), ("BE453000", "11 22 33 44")):
        _, c, _ = one("         EX    1,TGT", regs={1: 0x0A, 4: 0x11223344, 3: 0x10300}, syms={"TGT": 0x10200},
                      raw={0x10200: tmpl, 0x10300: "AAAAAAAA"})
        ok("C EX " + tmpl, bytes(c.mem[0x10300 + k] for k in range(4)).hex(" ").upper() == want
           and bytes(c.mem[0x10200 + k] for k in range(4)).hex().upper() == tmpl)
    ok("C LA patch", (enc("         LA    3,5(2)"), enc("         LA    3,10(2)")) == ("41320005", "4132000A"))
    src = head("MX", "         LA    2,0\n         LA    4,2\n         LA    5,8\n         LH    6,ARR\nLOOP     CH    6,ARR(2)\n"
                     "         BNL   NEXT\n         LH    6,ARR(2)\nNEXT     BXLE  2,4,LOOP\n         STH   6,MAX",
               "ARR      DC    H'3,-7,12,5,9'\nMAX      DS    H")
    a, c, out = steps(src, watch=[("MAX", 2)])
    codes = [r["obj"].hex().upper() for r in a.rows if r["kind"] == "ins"]
    ok("C array max", out[-1][3]["MAX"] == "00 0C" and codes[4:9] == ["4860C026", "4962C026", "47B0C01C", "4862C026", "8724C010"], codes)


def run_exam360_checks(verbose=True):
    procedures()
    quiz()
    chapter_questions()
    real_machine_notes()
    edge_cases()
    if verbose:
        print(f"{len(CHECKS)} checks passed")
    return CHECKS


if __name__ == "__main__":
    run_exam360_checks()
