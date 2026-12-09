"""Programs used only by the exam documents (exam360/): small variants of lecture programs, each run and checked here.

Run:  python3 exam360_progs.py
"""
from ibm360 import CPU, Halt, assemble, s32
import programs360
from programs360 import SAVE, RET

EP = {}


def prog(pid, title, src):
    EP[pid] = (title, src)


prog("x6start", "ساختار برنامه با START 256 و پر شدن خانه‌های هم‌ترازی", """
SAMPLE   START 256
         BALR  12,0           R12 = 102h (آدرس دستور بعدی)
         USING *,12           پایه = 102h
         L     2,X
         A     2,Y
         S     2,Z
         ST    2,W            W = 100 + (−5) − 100 = −5
         EOJ
FLAG     DC    C'A'
X        DC    F'100'         هم‌ترازی: سه بایت پرکننده پیش از X
Y        DC    F'-5'
Z        DC    X'00000064'
W        DS    F
H        DC    H'7'
DW       DS    D              هم‌ترازی هشت‌بایتی
         END   SAMPLE""")

prog("x14subsex", "زیرمجموعه‌های ABCD با EX به جای تغییر خود دستور", """
SUBEX    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,15           ماسک از 15 تا 1
         LA    3,SUBS
         ICM   4,15,STR       R4 = 'ABCD'
LOOP     EX    2,LAB          بایت دوم هدف: 40h OR R2
         LA    3,4(3)
         BCT   2,LOOP
         LM    14,12,12(13)
         BR    14
LAB      STCM  4,0,0(3)       هدف EX با ماسک 0
STR      DC    C'ABCD'
SUBS     DC    16CL4' '
         END   SUBEX""")

prog("x14accum", "جمع عددهای دهدهی با طول‌های متغیر (EX) با پاک‌کردن R4", """
ACCUM    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,L            اشاره‌گر طول‌ها
         LA    3,A            اشاره‌گر عددها
         ZAP   JAM(8),=P'0'
         XR    4,4            سه بایت بالای R4 = 0
LOOP     CLI   0(2),0         طول 0 = پایان
         BE    FIN
         IC    4,0(2)         Li
         BCTR  4,0            Li − 1
         EX    4,ADD          L2 − 1 = Li − 1
         LA    2,1(2)
         LA    3,1(3,4)       A += Li
         B     LOOP
FIN      CVB   2,JAM
         ST    2,SUM
         LM    14,12,12(13)
         BR    14
ADD      AP    JAM(8),0(1,3)  هدف EX: فیلد L2 − 1 = 0
JAM      DS    D
L        DC    X'020103',X'0'
A        DC    PL2'+23',PL1'-3',PL3'234'
SUM      DS    F
         END   ACCUM""")

prog("x15save", "زنجیرهٔ ناحیه‌های ذخیره: MAIN ⇐ SUB1 ⇐ SUB2", """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEM+4     پیوند عقب
         LA    13,SAVEM
         LA    1,ARG
         L     15,=A(SUB1)
         BALR  14,15
         L     13,SAVEM+4
         LM    14,12,12(13)
         BR    14
SAVEM    DS    18F
ARG      DC    F'7'
SUB1     STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVE1+4
         LA    13,SAVE1
         L     2,0(1)
         AR    2,2
         ST    2,0(1)         ARG = 14
         L     15,=A(SUB2)
         BALR  14,15
         L     13,SAVE1+4
         LM    14,12,12(13)
         BR    14
SAVE1    DS    18F
SUB2     STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     2,0(1)
         LA    2,1(2)
         ST    2,0(1)         ARG = 15 (SUB2 برگ است: ناحیهٔ ذخیره نمی‌سازد)
         LM    14,12,12(13)
         BR    14
         END   MAIN""")


prog("x11multr", "MULTPLY کامل برای ماشین واقعی: نقلی ALR با BC 3 (CC = 2 یا 3)",
     programs360.P360["l11multc"][1].replace("BC    1,CARRY        CC = 11: نقلی (همان DFF)",
                                             "BC    3,CARRY        CC = 2 یا 3: نقلی (ماشین واقعی)"))


def run(pid, patch=None, poo=False, maxsteps=200000, cpu_cls=CPU):
    title, src = EP[pid]
    a = assemble(src)
    cpu = cpu_cls(a.image, poo=poo)
    if "STM   14,12,12(13)" in src:
        cpu.R[13], cpu.R[14] = SAVE, RET
        cpu.mem[RET], cpu.mem[RET + 1] = 0x0A, 0x0E
    if patch:
        patch(a, cpu)
    try:
        cpu.run(a.entry if a.entry is not None else a.start, maxsteps)
    except Halt as h:
        if "EOJ" not in str(h):
            raise
    return a, cpu


def word(a, cpu, name, k=0):
    return s32(cpu.rd(a.sym[name][0] + 4 * k))


RESULTS = {}


def run_exam_programs(verbose=True):
    R = RESULTS
    a, c = run("x6start")
    assert a.start == 0x100 and a.sym["X"][0] == 0x118 and word(a, c, "W") == -5
    assert c.R[12] == 0x102 and a.sym["DW"][0] % 8 == 0
    R["x6start"] = "BALR در 100h ⇒ R12 = 102h؛ X در 118h؛ W = −5"

    a, c = run("x14subsex")
    subs = [programs360.chars(a, c, "SUBS", 4, 4 * k) for k in range(16)]
    want = ["".join(ch for i, ch in enumerate("ABCD") if m & (8 >> i)).ljust(4) for m in range(15, 0, -1)] + ["    "]
    assert subs == want, subs
    assert c.mem[a.sym["LAB"][0] + 1] == 0x40          # the target itself is never changed
    R["x14subsex"] = "همان ۱۵ زیرمجموعه؛ دستور LAB در حافظه دست‌نخورده (40h)"

    for poo in (False, True):
        a, c = run("x14accum", poo=poo)
        assert word(a, c, "SUM") == 254
    a, c = run("x14accum", patch=lambda a, c: c.R.__setitem__(4, 0x12345600))
    assert word(a, c, "SUM") == 254                    # XR 4,4 clears whatever the caller left in R4
    R["x14accum"] = "L = 2,1,3 ⇒ 23 − 3 + 234 = 254"

    import random
    rnd = random.Random(360)
    pairs = [(-3, 5), (9, 11), (-1431655765, 3), (-2**31, -2**31), (-2**31, 2**31 - 1), (2**31 - 1, 2**31 - 1), (-1, -1), (0, -7)]
    pairs += [(rnd.randint(-2**31, 2**31 - 1), rnd.randint(-2**31, 2**31 - 1)) for _ in range(200)]
    bad_course_on_real = 0
    for x, y in pairs:
        def put(a, c, x=x, y=y):
            c.wr(a.sym["A"][0], x & 0xFFFFFFFF)
            c.wr(a.sym["B"][0], y & 0xFFFFFFFF)
        want = (x * y) & ((1 << 64) - 1)
        a, c = run("x11multr", put, poo=True)
        assert (c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)) == want, (x, y)
        title, src = programs360.P360["l11multc"]
        EP["_tmp"] = (title, src)
        a, c = run("_tmp", put, poo=True)
        if (c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)) != want:
            bad_course_on_real += 1
        del EP["_tmp"]
    assert bad_course_on_real > 0
    R["x11multr"] = ("%d جفت با علامت روی ماشین واقعی = MR؛ نسخهٔ BC 1 روی ماشین واقعی در %d جفت غلط است (A = AAAAAAABh، B = 3)"
                     % (len(pairs), bad_course_on_real))

    a, c = run("x15save")
    assert word(a, c, "ARG") == 15 and c.pc == RET and c.R[13] == SAVE
    R["x15save"] = "ARG = 7 ⇒ 14 ⇒ 15؛ R13 = ناحیهٔ OS پس از بازگشت"
    if verbose:
        for k, v in R.items():
            print(f"{k:10} {v}")
    return R


if __name__ == "__main__":
    print("exam programs verified:", len(run_exam_programs()))
