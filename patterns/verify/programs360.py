"""Solved IBM 360 programs used in the notes (chapters 6-15), the catalog and the patterns sheet, with tests."""
import random

from ibm360 import CPU, Halt, assemble, s32

P360 = {}


def prog(pid, title, src):
    P360[pid] = (title, src.strip("\n"))


prog("stock", "برنامهٔ نمونهٔ اسلاید (موجودی انبار)", """
STOCK    START 256
BEGIN    BALR  11,0           R11 = نشانی دستور بعد
         USING *,11           به اسمبلر: R11 = همین نقطه
         L     3,OLDOH        R3 = موجودی قبلی
         A     3,RECPT        + دریافتی
         S     3,ISSUE        − صادره
         ST    3,NEWOH        موجودی جدید
         EOJ                  پایان کار و بازگشت به OS
OLDOH    DC    F'9'
RECPT    DC    F'4'
ISSUE    DC    F'6'
NEWOH    DS    F
         END   BEGIN""")

prog("vardef", "تعریف متغیرها با DS و DC (مثال اسلاید)", """
VARS     START X'FE'
VAR1     DS    3F             ۳ کلمه، هم‌تراز
VAR2     DC    F'1'
VAR3     DC    F'1',F'-2',2F'100'
         END""")

prog("vardef2", "هم‌ترازی خودکار با انواع H، F، D، C و X", """
V2       START X'1001'
A        DC    C'AB'          ۲ بایت، بدون هم‌ترازی
B        DC    H'5'           نیم‌کلمه: نشانی زوج
C        DS    F              کلمه: مضرب ۴
D        DC    2F'7'          دو کلمه
E        DC    X'FF'          ۱ بایت
F        DC    H'-1'          نیم‌کلمه
G        DS    D              کلمهٔ مضاعف: مضرب ۸
         END""")

prog("sumarr", "جمع عناصر یک آرایهٔ ۱۰ کلمه‌ای", """
SUMARR   START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3            sum = 0
         SR    4,4            اندیس = 0
         LA    5,10           شمارنده = 10
LOOP     A     3,ARR(4)       sum += ARR[i]
         LA    4,4(4)         اندیس += 4
         BCT   5,LOOP         ۱۰ بار
         ST    3,SUM
         EOJ
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
SUM      DS    F
         END   BEGIN""")

prog("maxarr", "بیشینهٔ آرایه با C و BNL", """
MAXARR   START 0
BEGIN    BALR  12,0
         USING *,12
         L     3,ARR          max = ARR[0]
         LA    4,4            اندیس ARR[1]
         LA    5,9            ۹ عنصر باقی
LOOP     C     3,ARR(4)       مقایسهٔ max با ARR[i]
         BNL   NEXT           max ≥ ARR[i]: بماند
         L     3,ARR(4)       بیشینهٔ جدید
NEXT     LA    4,4(4)
         BCT   5,LOOP
         ST    3,MAX
         EOJ
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
MAX      DS    F
         END   BEGIN""")

prog("cntneg", "شمارش عناصر منفی (افزایش با LA)", """
CNTNEG   START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3            count = 0
         SR    7,7            R7 = 0 برای مقایسه
         SR    4,4            اندیس = 0
         LA    5,10
LOOP     C     7,ARR(4)       مقایسهٔ 0 با ARR[i]
         BNH   NEXT           0 ≤ ARR[i]: منفی نیست
         LA    3,1(3)         count += 1
NEXT     LA    4,4(4)
         BCT   5,LOOP
         ST    3,COUNT
         EOJ
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
COUNT    DS    F
         END   BEGIN""")

prog("avg", "میانگین و باقی‌مانده (M برای گسترش علامت، سپس D)", """
AVG      START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3
         SR    4,4
         L     5,N            شمارنده = N
LOOP     A     3,ARR(4)       R3 = مجموع
         LA    4,4(4)
         BCT   5,LOOP
         M     2,ONE          R2:R3 = sum × 1 (گسترش علامت)
         D     2,N            R3 = خارج‌قسمت، R2 = باقی‌مانده
         ST    3,MEAN
         ST    2,REM
         EOJ
ONE      DC    F'1'
N        DC    F'10'
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
MEAN     DS    F
REM      DS    F
         END   BEGIN""")

prog("fib", "۲۰ جملهٔ اول فیبوناچی در آرایه", """
FIB      START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3            a = F0 = 0
         LA    4,1            b = F1 = 1
         SR    6,6            اندیس = 0
         LA    7,20           ۲۰ جمله
LOOP     ST    3,F(6)         F[i] = a
         LR    5,3
         AR    5,4            t = a + b
         LR    3,4            a = b
         LR    4,5            b = t
         LA    6,4(6)         اندیس += 4
         BCT   7,LOOP
         EOJ
F        DS    20F
         END   BEGIN""")

prog("sumn", "جمع ۱ تا N با BCT روی خود N", """
SUMN     START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3            sum = 0
         L     5,N            R5 = N
LOOP     AR    3,5            sum += R5
         BCT   5,LOOP         R5 = N, N−1, …, 1
         ST    3,SUM
         EOJ
N        DC    F'100'
SUM      DS    F
         END   BEGIN""")

prog("evens", "شمارش اعداد زوج با N (AND) و ماسک ۱", """
EVENS    START 0
BEGIN    BALR  12,0
         USING *,12
         SR    3,3            count = 0
         SR    4,4
         LA    5,10
LOOP     L     6,ARR(4)
         N     6,ONE          فقط بیت ۰ بماند
         BNZ   NEXT           بیت ۰ = 1: فرد
         LA    3,1(3)         زوج: count += 1
NEXT     LA    4,4(4)
         BCT   5,LOOP
         ST    3,COUNT
         EOJ
ONE      DC    F'1'
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
COUNT    DS    F
         END   BEGIN""")

prog("swap", "جابه‌جایی دو ثبات با XR و دو کلمهٔ حافظه", """
SWAP     START 0
BEGIN    BALR  12,0
         USING *,12
         L     3,X
         L     4,Y
         XR    3,4            R3 = x ⊕ y
         XR    4,3            R4 = x
         XR    3,4            R3 = y
         ST    3,X            حافظه جابه‌جا شد
         ST    4,Y
         EOJ
X        DC    F'1234'
Y        DC    F'-77'
         END   BEGIN""")

prog("gnome", "مرتب‌سازی Gnome روی ۱۰ کلمه", """
SORT     START 0
BEGIN    BALR  12,0
         USING *,12
         SR    4,4            i = 0 (فاصله بر حسب بایت)
         SR    8,8            R8 = 0
         LA    9,36           فاصلهٔ آخرین عنصر
         LA    10,4           R10 = 4
LOOP     L     5,A(4)         A[i]
         L     6,A+4(4)       A[i+1]
         CR    5,6
         BNH   NEXT           A[i] ≤ A[i+1]: مرتب است
         ST    6,A(4)         جابه‌جایی
         ST    5,A+4(4)
         CR    4,8            آیا i = 0 ؟
         BE    LOOP           بله: بماند
         SR    4,10           i = i − 1
         B     LOOP
NEXT     LA    4,4(4)         i = i + 1
         CR    4,9
         BL    LOOP           تا i = آخر
         EOJ
A        DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
         END   BEGIN""")

prog("add64", "جمع دو عدد ۶۴ بیتی با AL و نقلی", """
ADD64    START 0
BEGIN    BALR  12,0
         USING *,12
         L     2,AHI          نیمهٔ بالای A
         L     3,ALO          نیمهٔ پایین A
         AL    3,BLO          جمع پایین‌ها (بدون علامت)
         BNO   NOCARRY        CC ≠ 11: نقلی نداشت
         A     2,ONE          نقلی: +1 به بالا
NOCARRY  A     2,BHI          جمع بالاها
         ST    2,SHI
         ST    3,SLO
         EOJ
ONE      DC    F'1'
AHI      DC    X'00000001'
ALO      DC    X'FFFFFFFF'
BHI      DC    X'00000002'
BLO      DC    X'00000005'
SHI      DS    F
SLO      DS    F
         END   BEGIN""")

prog("divneg", "تقسیم یک عدد منفی: آماده‌کردن جفت ثبات", """
DIVNEG   START 0
BEGIN    BALR  12,0
         USING *,12
         L     3,X            R3 = x (منفی)
         LA    4,1            R4 = 1
         MR    2,4            R2:R3 = x × 1 (گسترش علامت)
         D     2,Y            R3 = x / y ، R2 = باقی‌مانده
         ST    3,Q
         ST    2,R
         EOJ
X        DC    F'-47'
Y        DC    F'5'
Q        DS    F
R        DS    F
         END   BEGIN""")

prog("pow2", "محاسبهٔ ۲ به توان n با دوبرابر کردن (AR r,r)", """
POW2     START 0
BEGIN    BALR  12,0
         USING *,12
         LA    3,1            p = 1
         L     5,EXP          شمارنده = n
LOOP     AR    3,3            p = 2p
         BCT   5,LOOP
         ST    3,P
         EOJ
EXP      DC    F'10'
P        DS    F
         END   BEGIN""")

prog("ifmax", "ترجمهٔ if-else: بزرگ‌تر دو عدد", """
IFMAX    START 0
BEGIN    BALR  12,0
         USING *,12
         L     3,A            R3 = a
         C     3,B            مقایسهٔ a با b
         BNH   ELSE           شرط برعکس: a ≤ b ⇒ برو به else
         ST    3,MAX          then: max = a
         B     ENDIF          از روی else بپر
ELSE     L     3,B            else: max = b
         ST    3,MAX
ENDIF    EOJ
A        DC    F'-8'
B        DC    F'13'
MAX      DS    F
         END   BEGIN""")

prog("search", "جست‌وجوی خطی: اندیس اولین KEY یا −1", """
SEARCH   START 0
BEGIN    BALR  12,0
         USING *,12
         L     3,KEY          R3 = کلید
         SR    4,4            فاصله = 0 بایت
         SR    6,6            i = 0
         LA    5,10           ۱۰ عنصر
LOOP     C     3,ARR(4)       KEY = ARR[i] ؟
         BE    FOUND
         LA    4,4(4)         عنصر بعد
         LA    6,1(6)         i += 1
         BCT   5,LOOP
         L     6,MINUS1       پیدا نشد: −1
FOUND    ST    6,POS
         EOJ
MINUS1   DC    F'-1'
KEY      DC    F'1'
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
POS      DS    F
         END   BEGIN""")

prog("reverse", "وارونه کردن آرایه در جا با دو اندیس", """
REVERSE  START 0
BEGIN    BALR  12,0
         USING *,12
         SR    4,4            i = 0 (ابتدا)
         LA    5,36           j = 9 × 4 (انتها)
LOOP     CR    4,5            تا وقتی i < j
         BNL   DONE
         L     6,ARR(4)       t1 = ARR[i]
         L     7,ARR(5)       t2 = ARR[j]
         ST    7,ARR(4)       ARR[i] = t2
         ST    6,ARR(5)       ARR[j] = t1
         LA    4,4(4)         i += 1
         S     5,FOUR         j −= 1
         B     LOOP
DONE     EOJ
FOUR     DC    F'4'
ARR      DC    F'5',F'-2',F'7',F'10',F'0'
         DC    F'3',F'-8',F'1',F'4',F'6'
         END   BEGIN""")

prog("popcnt", "شمارش بیت‌های ۱ با ترفند x AND (x−1)", """
POPCNT   START 0
BEGIN    BALR  12,0
         USING *,12
         L     4,X            R4 = x
         SR    3,3            count = 0
         OR    4,4            فقط برای تنظیم CC
         BZ    DONE           x = 0: تمام
LOOP     LA    3,1(3)         count += 1
         LR    5,4
         BCTR  5,0            R5 = x − 1
         NR    4,5            x = x AND (x−1): پاک شدن پایین‌ترین ۱
         BNZ   LOOP
DONE     ST    3,COUNT
         EOJ
X        DC    F'46833'       = 0000B6F1h
COUNT    DS    F
         END   BEGIN""")

prog("callsub", "زیربرنامه با BALR 14,15 و بازگشت با BR 14", """
CALLSUB  START 0
BEGIN    BALR  12,0
         USING *,12
         LA    15,SQR         R15 = نشانی زیربرنامه
         L     1,X
         BALR  14,15          R14 = نشانی بازگشت؛ پرش به SQR
         ST    1,X2           X2 = x²
         L     1,Y
         BALR  14,15          فراخوانی دوباره
         ST    1,Y2
         EOJ
SQR      MR    0,1            R0:R1 = R1 × R1
         BR    14             بازگشت به نشانی داخل R14
X        DC    F'12'
Y        DC    F'-7'
X2       DS    F
Y2       DS    F
         END   BEGIN""")

prog("fact", "فاکتوریل با MR روی جفت R2:R3 و BCT", """
FACT     START 0
BEGIN    BALR  12,0
         USING *,12
         LA    3,1            R3 = حاصل‌ضرب = 1
         L     5,N            شمارنده = n
LOOP     MR    2,5            R2:R3 = R3 × R5
         BCT   5,LOOP         R5 = n, n−1, …, 1
         ST    3,F            F = n!
         EOJ
N        DC    F'6'
F        DS    F
         END   BEGIN""")

# ====================================================================== lecture 9: arrays and sorting
# The slides leave two 6-byte boxes: "define R12 as base register and set it to 6" and "return to OS".
# The standard OS/360 linkage fills them exactly: STM 14,12,12(13) + BALR 12,0 (R12 = 6) and LM 14,12,12(13) + BR 14.
prog("l9sum", "مثال ۱ اسلاید: جمع ۱۰۰ عنصر آرایه با اندیس و BCT", """
ADD      START 0
         STM   14,12,12(13)   ذخیرهٔ ثبات‌های سیستم‌عامل
         BALR  12,0           R12 = 6
         USING *,12
         LA    2,100          شمارنده = 100
         XR    3,3            اندیس = 0
         XR    4,4            جمع = 0
LOP      A     4,ARR(3)       جمع += ARR[i]
         LA    3,4(3)         اندیس += 4
         BCT   2,LOP          ۱۰۰ بار
         ST    4,SUM
         LM    14,12,12(13)   بازیابی ثبات‌ها
         BR    14             بازگشت به سیستم‌عامل
ARR      DS    100F
SUM      DC    F'0'
         END   ADD""")

prog("l9sum2", "مثال ۱+ اسلاید: جمع از آخر به اول با یک ثبات کمتر", """
ADD      START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,400          R2 = 400 (فاصلهٔ بعد از آخرین عنصر)
         XR    4,4            جمع = 0
LOP      A     4,ARR-4(2)     جمع += ARR[R2/4 − 1]
         S     2,N4           R2 −= 4 و CC
         BNZ   LOP            تا R2 = 0
         ST    4,SUM
         LM    14,12,12(13)
         BR    14
ARR      DS    100F
SUM      DS    F
N4       DC    F'4'
         END   ADD""")

prog("l9sel", "مثال ۲ اسلاید: مرتب‌سازی انتخابی (تعویضی) با دو اندیس", """
SORT1    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,99           شمارندهٔ بیرونی = 99
         XR    6,6            اندیس بیرونی i = 0
LOP2     LA    7,4(6)         اندیس درونی j = i + 1
         LR    3,2            شمارندهٔ درونی = تعداد jها
LOP1     L     4,ARR(6)       R4 = ARR[i]
         L     5,ARR(7)       R5 = ARR[j]
         CR    4,5
         BL    OUT            ARR[i] < ARR[j]: کاری نکن
         ST    4,ARR(7)       جابه‌جایی ARR[i] و ARR[j]
         ST    5,ARR(6)
OUT      LA    7,4(7)         j++
         BCT   3,LOP1
         LA    6,4(6)         i++
         BCT   2,LOP2
         LM    14,12,12(13)
         BR    14
ARR      DS    100F
         END   SORT1""")

prog("l9sel2", "مثال ۲+ اسلاید: مرتب‌سازی انتخابی با اشاره‌گر", """
SORT1    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,ARR+396      R2 = نشانی آخرین عنصر
         LA    6,ARR          اشاره‌گر بیرونی p
LOP2     LA    7,4(6)         اشاره‌گر درونی q = p + 4
LOP1     L     4,0(6)         R4 = *p
         C     4,0(7)         مقایسه با *q در حافظه
         BL    OUT
         L     5,0(7)         جابه‌جایی *p و *q
         ST    4,0(7)
         ST    5,0(6)
OUT      LA    7,4(7)         q += 4
         CR    7,2
         BNP   LOP1           تا q ≤ آخر
         LA    6,4(6)         p += 4
         CR    6,2
         BL    LOP2           تا p < آخر
         LM    14,12,12(13)
         BR    14
ARR      DS    100F
         END   SORT1""")

prog("l9bub", "مثال ۳ اسلاید: مرتب‌سازی حبابی با اندیس", """
SORT2    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,99           تعداد گذرها = 99
LOP2     XR    6,6            اندیس = 0 در شروع هر گذر
         LR    3,2            تعداد مقایسه‌های این گذر
LOP1     L     4,ARR(6)       ARR[k]
         L     5,ARR+4(6)     ARR[k+1]
         CR    4,5
         BL    OUT            مرتب‌اند
         ST    4,ARR+4(6)     جابه‌جایی دو همسایه
         ST    5,ARR(6)
OUT      LA    6,4(6)         k++
         BCT   3,LOP1
         BCT   2,LOP2
         LM    14,12,12(13)
         BR    14
ARR      DS    100F
         END   SORT2""")

BUB2_SLIDE = """
SORT2    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    6,ARR+396      R6 = انتهای ناحیهٔ نامرتب
LOP2     LA    3,ARR          p = ابتدای آرایه
LOP1     L     4,0(3)         *p
         L     5,4(3)         *(p+4)
         CR    4,5
         BL    OUT
         ST    4,4(3)         جابه‌جایی دو همسایه
         ST    5,0(3)
OUT      LA    3,4(3)         p += 4
         CR    3,6
         BNE   LOP1           تا p = انتها
         S     6,FOUR         انتها یک خانه عقب
         CR    3,6
         BNE   LOP2
         LM    14,12,12(13)
         BR    14
FOUR     DC    F'4'
ARR      DS    100F
         END   SORT2"""
prog("l9bub2slide", "مثال ۳+ اسلاید (همان‌طور که در اسلاید آمده؛ شرط پایان غلط)", BUB2_SLIDE)
prog("l9bub2", "مثال ۳+ اسلاید، اصلاح‌شده: مرتب‌سازی حبابی با اشاره‌گر", BUB2_SLIDE.replace(
    "         S     6,FOUR         انتها یک خانه عقب\n",
    "         S     6,FOUR         انتها یک خانه عقب\n         LA    3,ARR          اصلاح: R3 = ابتدای آرایه\n"))

prog("l9gnome", "مثال ۴ اسلاید: مرتب‌سازی Gnome با اندیس و نگهبان", """
SORT3    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,396          اندیس آخرین عنصر
         XR    2,2            اندیس k = 0
LOP      L     4,ARR(2)       ARR[k]
         C     4,ARR+4(2)     مقایسه با ARR[k+1]
         BC    B'1101',OUT    = BNH: مرتب‌اند
         L     5,ARR+4(2)     جابه‌جایی
         ST    4,ARR+4(2)
         ST    5,ARR(2)
         S     2,FOUR         یک قدم عقب
         B     LOP
OUT      LA    2,4(2)         یک قدم جلو
         CR    2,3
         BNE   LOP
         LM    14,12,12(13)
         BR    14
         DC    X'80000000'    نگهبان: کوچک‌ترین عدد، درست قبل از ARR
ARR      DS    100F
FOUR     DC    F'4'
         END   SORT3""")

prog("l9gnome2", "مثال ۴+ اسلاید: مرتب‌سازی Gnome با اشاره‌گر و S 2,EIGHT", """
SORT3    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,ARR          اشاره‌گر p = &ARR[0]
         LA    3,ARR+396      نشانی آخرین عنصر
LOP      L     4,0(2)         *p
         L     5,4(2)         *(p+4)
         CR    4,5
         BNH   OUT            مرتب‌اند: جلو برو
         ST    4,4(2)         جابه‌جایی
         ST    5,0(2)
         S     2,EIGHT        ۸ عقب؛ با LA زیر روی‌هم ۴ عقب
OUT      LA    2,4(2)         p += 4
         CR    2,3
         BNE   LOP
         LM    14,12,12(13)
         BR    14
         DC    X'80000000'    نگهبان
ARR      DS    100F
EIGHT    DC    F'8'
         END   SORT3""")

prog("l9min", "تمرین ۹: مرتب‌سازی انتخابی واقعی (یک جابه‌جایی در هر گذر)", """
SELMIN   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,99           تعداد گذرها
         XR    6,6            i (بایتی)
LOP2     LR    8,6            m = i: اندیس کمینه
         L     9,ARR(6)       R9 = کمینهٔ جاری
         LA    7,4(6)         j = i + 1
         LR    3,2
LOP1     C     9,ARR(7)
         BNH   NEXT           کمینه ≤ ARR[j]
         L     9,ARR(7)       کمینهٔ جدید
         LR    8,7            m = j
NEXT     LA    7,4(7)
         BCT   3,LOP1
         L     4,ARR(6)       جابه‌جایی ARR[i] و ARR[m]
         ST    9,ARR(6)
         ST    4,ARR(8)
         LA    6,4(6)
         BCT   2,LOP2
         LM    14,12,12(13)
         BR    14
ARR      DS    100F
         END   SELMIN""")

prog("l9bubflag", "تمرین ۹: حبابی با پرچم توقف زودهنگام", """
BUBFLG   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,99           حداکثر ۹۹ گذر
LOP2     XR    6,6            اندیس = 0
         XR    8,8            پرچم = 0: هنوز جابه‌جایی نشده
         LR    3,2
LOP1     L     4,ARR(6)
         L     5,ARR+4(6)
         CR    4,5
         BNH   OUT            ≤ : مرتب‌اند (برابرها جابه‌جا نمی‌شوند)
         ST    4,ARR+4(6)
         ST    5,ARR(6)
         LA    8,1            پرچم = 1
OUT      LA    6,4(6)
         BCT   3,LOP1
         OR    8,8            فقط برای تنظیم CC
         BZ    DONE           گذر بدون جابه‌جایی: آرایه مرتب است
         BCT   2,LOP2
DONE     LM    14,12,12(13)
         BR    14
ARR      DS    100F
         END   BUBFLG""")

prog("l9ins", "تمرین ۹: مرتب‌سازی درجی", """
INSERT   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    6,4            i = 1 (بایتی)
         LA    2,99           ۹۹ عنصر برای درج
LOP2     L     4,ARR(6)       key = ARR[i]
         LR    7,6            j = i
LOP1     L     5,ARR-4(7)     ARR[j−1]
         CR    5,4
         BNH   PUT            ARR[j−1] ≤ key: جای key همین‌جاست
         ST    5,ARR(7)       ARR[j] = ARR[j−1]
         S     7,FOUR         j−−
         BNZ   LOP1           تا j = 0
PUT      ST    4,ARR(7)       ARR[j] = key
         LA    6,4(6)
         BCT   2,LOP2
         LM    14,12,12(13)
         BR    14
FOUR     DC    F'4'
ARR      DS    100F
         END   INSERT""")

# ====================================================================== lecture 10: half-words
prog("l10sorth", "مثال اسلاید: مرتب‌سازی انتخابی ۱۰۰ نیم‌کلمه", """
SORTH    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,99           شمارندهٔ بیرونی
         XR    6,6            اندیس بیرونی (بایتی)
LOP2     LA    7,2(6)         اندیس درونی = بیرونی + 2
         LR    3,2
LOP1     LH    4,ARR(6)       R4 = ARR[i] با گسترش علامت
         CH    4,ARR(7)       مقایسه با ARR[j]
         BL    OUT
         LH    5,ARR(7)       جابه‌جایی دو نیم‌کلمه
         STH   4,ARR(7)
         STH   5,ARR(6)
OUT      LA    7,2(7)         j++ (گام ۲ بایت)
         BCT   3,LOP1
         LA    6,2(6)         i++
         BCT   2,LOP2
         LM    14,12,12(13)
         BR    14
ARR      DS    100H
         END   SORTH""")

prog("l10sumh", "تمرین ۱۰: جمع ۱۰۰ نیم‌کلمه در یک کلمه (AH)", """
SUMH     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,100          شمارنده
         XR    3,3            اندیس بایتی
         XR    4,4            جمع ۳۲ بیتی
LOP      AH    4,ARR(3)       جمع += ARR[i] (گسترش علامت)
         LA    3,2(3)         گام ۲
         BCT   2,LOP
         ST    4,SUM
         LM    14,12,12(13)
         BR    14
ARR      DS    100H
SUM      DS    F
         END   SUMH""")

prog("l10maxh", "تمرین ۱۰: بیشینهٔ آرایهٔ نیم‌کلمه‌ای (LH، CH، STH)", """
MAXH     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LH    4,ARR          max = ARR[0]
         LA    3,2            اندیس ARR[1]
         LA    2,99
LOP      CH    4,ARR(3)
         BNL   NEXT           max ≥ ARR[i]
         LH    4,ARR(3)       بیشینهٔ جدید
NEXT     LA    3,2(3)
         BCT   2,LOP
         STH   4,MAX
         LM    14,12,12(13)
         BR    14
ARR      DS    100H
MAX      DS    H
         END   MAXH""")

prog("l10sat", "تمرین ۱۰: تبدیل کلمه به نیم‌کلمه با اشباع", """
SAT      START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,10           ۱۰ عنصر
         XR    6,6            اندیس کلمه‌ای (گام ۴)
         XR    7,7            اندیس نیم‌کلمه‌ای (گام ۲)
LOP      L     4,W(6)         R4 = W[i]
         CH    4,HMAX
         BNH   NOTBIG
         LH    4,HMAX         بزرگ‌تر از 32767 ⇐ 32767
NOTBIG   CH    4,HMIN
         BNL   STORE
         LH    4,HMIN         کوچک‌تر از −32768 ⇐ −32768
STORE    STH   4,H(7)
         LA    6,4(6)
         LA    7,2(7)
         BCT   2,LOP
         LM    14,12,12(13)
         BR    14
HMAX     DC    H'32767'
HMIN     DC    H'-32768'
W        DC    F'5',F'-7',F'40000',F'-40000',F'32767'
         DC    F'-32768',F'32768',F'100000',F'0',F'-1'
H        DS    10H
         END   SAT""")

prog("l10dot", "تمرین ۱۰: ضرب داخلی دو بردار نیم‌کلمه‌ای (LH، MH)", """
DOT      START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,8            ۸ مؤلفه
         XR    3,3            اندیس بایتی
         XR    6,6            جمع
LOP      LH    5,U(3)         R5 = U[i]
         MH    5,V(3)         R5 = U[i] × V[i] (r1 فرد هم مجاز)
         AR    6,5            جمع += حاصل‌ضرب
         LA    3,2(3)
         BCT   2,LOP
         ST    6,DOTP
         LM    14,12,12(13)
         BR    14
U        DC    H'3',H'-2',H'100',H'7',H'0',H'-300',H'25',H'1000'
V        DC    H'4',H'5',H'-6',H'200',H'9',H'-300',H'-4',H'1000'
DOTP     DS    F
         END   DOT""")

prog("l10bubh", "تمرین ۱۰: حبابی نیم‌کلمه‌ای با اشاره‌گر و BCTR", """
BUBH     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    6,ARR+198      انتهای ناحیهٔ نامرتب (آخرین نیم‌کلمه)
LOP2     LA    3,ARR          p = ابتدای آرایه
LOP1     LH    4,0(3)
         LH    5,2(3)
         CR    4,5
         BNH   OUT
         STH   4,2(3)
         STH   5,0(3)
OUT      LA    3,2(3)         p += 2
         CR    3,6
         BNE   LOP1
         BCTR  6,0            انتها −= 2 با دو BCTR
         BCTR  6,0
         LA    3,ARR
         CR    3,6
         BNE   LOP2           تا انتها = ابتدا
         LM    14,12,12(13)
         BR    14
ARR      DS    100H
         END   BUBH""")

# ====================================================================== lecture 11: RS instructions, shifts, BXLE/BXH
prog("l11minle", "نمونه‌کد اسلاید: کمینهٔ ۱۰ عنصر آخر با BXLE و r3 فرد", """
MINLE    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,=F'-14'      اندیس از −14 (DATA+34−14 = DATA[10])
         LA    5,2            r3 = 5 فرد: گام و حد هر دو 2
         LH    6,DATA+38      min = DATA[19]
CMP      CH    6,DATA+34(3)   مقایسه با DATA[(34+R3)/2]
         BC    4,LESS         min کوچک‌تر است: بماند
         LH    6,DATA+34(3)   کمینهٔ جدید
LESS     BXLE  3,5,CMP        R3 += 2؛ تا R3 ≤ 2
         STH   6,MIN
         LM    14,12,12(13)
         BR    14
DATA     DS    20H
MIN      DS    H
         END   MINLE""")

prog("l11minle2", "نمونه‌کد اسلاید: همان کمینه با BXLE و r3 زوج", """
MINLE2   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,22           اندیس DATA[11]
         LA    4,2            گام (r3 = 4)
         LA    5,38           حد (r3+1 = 5): اندیس DATA[19]
         LH    6,DATA+20      min = DATA[10]
CMP      CH    6,DATA(3)
         BC    4,LESS
         LH    6,DATA(3)
LESS     BXLE  3,4,CMP        R3 += 2؛ تا R3 ≤ 38
         STH   6,MIN
         LM    14,12,12(13)
         BR    14
DATA     DS    20H
MIN      DS    H
         END   MINLE2""")

prog("l11minh", "نمونه‌کد اسلاید: همان کمینه با BXH و r3 فرد (از آخر به اول)", """
MINH     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,16           DATA+22+16 = DATA[19]
         L     5,=F'-2'       r3 = 5 فرد: گام و حد هر دو −2
         LH    6,DATA+20      min = DATA[10]
CMP      CH    6,DATA+22(3)
         BC    4,LESS
         LH    6,DATA+22(3)
LESS     BXH   3,5,CMP        R3 −= 2؛ تا R3 > −2
         STH   6,MIN
         LM    14,12,12(13)
         BR    14
DATA     DS    20H
MIN      DS    H
         END   MINH""")

prog("l11minh2", "نمونه‌کد اسلاید: همان کمینه با BXH و r3 زوج", """
MINH2    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,38           اندیس DATA[19]
         L     4,=F'-2'       گام (r3 = 4)
         LA    5,20           حد (r3+1 = 5)
         LH    6,DATA+20      min = DATA[10]
CMP      CH    6,DATA(3)
         BC    4,LESS
         LH    6,DATA(3)
LESS     BXH   3,4,CMP        R3 −= 2؛ تا R3 > 20
         STH   6,MIN
         LM    14,12,12(13)
         BR    14
DATA     DS    20H
MIN      DS    H
         END   MINH2""")

prog("l11mult", "مثال اسلاید: ضرب با جمع و شیفت (MULTPLY)", """
MULTPLY  START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,B            مضروب‌فیه (B)
         L     4,A            مضروب (A)
         XR    2,2            X = 0
         LA    5,32           شمارنده = n
LOOP     LA    6,1
         NR    6,3            R6 = b0
         BZ    SHIFT          b0 = 0: فقط شیفت
         AR    2,4            X = X + A
SHIFT    SRDL  2,1            X:B یک بیت به راست
         BCT   5,LOOP
         STM   2,3,PROD       حاصل‌ضرب X:B
         LM    14,12,12(13)
         BR    14
A        DC    F'9'
B        DC    F'11'
PROD     DS    2F
         END   MULTPLY""")

prog("l11multc", "تمرین ۱۱: MULTPLY کامل (نقلی DFF با ALR و تصحیح علامت مثل MR)", """
MULTC    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,B            B
         L     4,A            A
         LR    7,3            نسخهٔ B برای تصحیح علامت
         XR    2,2            X = 0
         LA    5,32
LOOP     LA    6,1
         NR    6,3            b0
         BZ    SHIFT
         ALR   2,4            X = X + A بدون علامت
         BC    1,CARRY        CC = 11: نقلی (همان DFF)
SHIFT    SRDL  2,1
         BCT   5,LOOP
         B     SIGN
CARRY    SRDL  2,1            شیفت و ورود نقلی به بیت 31 از X
         O     2,TOP
         BCT   5,LOOP
SIGN     C     4,=F'0'        A منفی بود؟
         BNL   POSA
         SR    2,7            X −= B
POSA     C     7,=F'0'        B منفی بود؟
         BNL   DONE
         SR    2,4            X −= A
DONE     STM   2,3,PROD
         LM    14,12,12(13)
         BR    14
A        DC    F'-3'
B        DC    F'5'
TOP      DC    X'80000000'
PROD     DS    2F
         END   MULTC""")

prog("l11x10", "تمرین ۱۱: ضرب در ۱۰ با SLA و تشخیص سرریز", """
X10      START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,X
         LR    4,3
         SLA   3,3            8x
         BO    OVF            سرریز در شیفت
         SLA   4,1            2x
         AR    3,4            8x + 2x
         BO    OVF            سرریز در جمع
         ST    3,Y
         MVI   FLAG,0
         B     DONE
OVF      MVI   FLAG,1
DONE     LM    14,12,12(13)
         BR    14
X        DC    F'-123456'
Y        DS    F
FLAG     DS    C
         END   X10""")

prog("l11field", "تمرین ۱۱: استخراج میدان بیتی با SLL، SRL و SRA", """
FIELD    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     2,W
         SLL   2,12           بیت‌های 12..19 به بالای ثبات
         LR    3,2
         SRL   2,24           میدان بدون علامت (0..255)
         SRA   3,24           میدان با علامت (−128..127)
         STM   2,3,UF
         LM    14,12,12(13)
         BR    14
UF       DS    F
SF       DS    F
W        DC    X'123A5678'    پس از دو کلمه: هم‌تراز
         END   FIELD""")

prog("l11div8", "تمرین ۱۱: تقسیم بر ۸ با SRA (گرد به پایین) و اصلاح آن مثل D", """
DIV8     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,X
         LR    4,3
         SRA   3,3            floor(x / 8)؛ CC طبق علامت
         ST    3,FLOOR        ST به CC دست نمی‌زند
         BNM   POS
         A     4,=F'7'        منفی: x + 7 تا گرد به سمت صفر شود
POS      SRA   4,3
         ST    4,TRUNC        مثل D (گرد به سمت صفر)
         LM    14,12,12(13)
         BR    14
X        DC    F'-20'
FLOOR    DS    F
TRUNC    DS    F
         END   DIV8""")

prog("l11rev", "تمرین ۱۱: وارونه کردن آرایهٔ نیم‌کلمه‌ای با BXLE", """
REVH     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         XR    3,3            i = 0 (بایتی)
         LA    4,2            گام
         LA    5,18           حد: i ≤ 18 (۱۰ جابه‌جایی برای ۲۰ عنصر)
         LA    7,38           j = 38
LOOP     LH    8,DATA(3)      جابه‌جایی DATA[i] و DATA[j]
         LH    9,DATA(7)
         STH   9,DATA(3)
         STH   8,DATA(7)
         SR    7,4            j −= 2
         BXLE  3,4,LOOP       i += 2؛ تا i ≤ 18
         LM    14,12,12(13)
         BR    14
DATA     DS    20H
         END   REVH""")

# ====================================================================== lecture 12: characters
prog("l12khoda", "مثال ۱ اسلاید: جایگزینی ALLAH با KHODA در متن ۱۰۰۰ نویسه‌ای", """
MYPROG   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,TEXT         اشاره‌گر
         LA    10,995(2)      حد حلقه
LOOP     CLC   0(5,2),=C'ALLAH'
         BNE   OUT
         MVC   0(5,2),=C'KHODA'
         LA    2,4(2)         پرش از روی کلمه (+۱ پایین)
OUT      LA    2,1(2)
         CR    2,10
         BL    LOOP           تا R2 < TEXT+995
         LM    14,12,12(13)
         BR    14
TEXT     DS    1000C
         END   MYPROG""")

prog("l12khoda2", "مثال ۱ اسلاید، اصلاح‌شده: آخرین جای ممکن (خانهٔ 995) هم بررسی می‌شود", P360["l12khoda"][1].replace(
    "         LA    10,995(2)      حد حلقه", "         LA    10,996(2)      حد: TEXT+995 هم بررسی شود"))

prog("l12strcat", "مثال ۲ اسلاید: الحاق دو رشتهٔ پایان‌یافته با 00", """
STRING   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,STR1
         LA    3,STR3
LOP1     CLI   0(2),0         پایان STR1؟
         BE    OUT1
         MVC   0(1,3),0(2)    یک نویسه
         LA    2,1(2)
         LA    3,1(3)
         B     LOP1
OUT1     LA    2,STR2
LOP2     CLI   0(2),0         پایان STR2؟
         BE    OUT2
         MVC   0(1,3),0(2)
         LA    2,1(2)
         LA    3,1(3)
         B     LOP2
OUT2     MVI   0(3),0         پایان STR3
         LM    14,12,12(13)
         BR    14
STR1     DC    C'xqisdsdqsidid',X'0'
STR2     DC    C'ahsaouaas',X'0'
STR3     DS    201C
         END   STRING""")

prog("l12sortb", "مثال ۳ اسلاید: مرتب‌سازی Gnome روی ۱۰۰ بایت با علامت", """
SORTB    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,99
         XR    2,2            اندیس
LOP      IC    4,ARR(2)       ARR[i]
         IC    5,ARR+1(2)     ARR[i+1]
         SLL   4,24           گسترش علامت بایت
         SRA   4,24
         SLL   5,24
         SRA   5,24
         CR    4,5
         BC    B'1100',OUT    == BNH
         STC   4,ARR+1(2)     جابه‌جایی
         STC   5,ARR(2)
         BCTR  2,0            یک خانه عقب
         B     LOP
OUT      LA    2,1(2)
         CR    2,3
         BNE   LOP
         LM    14,12,12(13)
         BR    14
         DC    X'80'          نگهبان: −128
ARR      DS    100C
         END   SORTB""")

prog("l12upper", "تمرین ۱۲: تبدیل حروف کوچک به بزرگ با CLI و OI", """
UPPER    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,STR
LOOP     CLI   0(2),0         پایان رشته؟
         BE    DONE
         CLI   0(2),C'a'
         BL    NEXT
         CLI   0(2),C'z'
         BH    NEXT
         OI    0(2),X'40'     a = 81h ⇒ A = C1h
NEXT     LA    2,1(2)
         B     LOOP
DONE     LM    14,12,12(13)
         BR    14
STR      DC    C'Sharif Univ. 1402: ibm/360!',X'0'
         END   UPPER""")

prog("l12words", "تمرین ۱۲: شمارش کلمه‌های یک رشته", """
WORDS    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,STR
         XR    3,3            تعداد کلمه‌ها
LOOP     CLI   0(2),0
         BE    DONE
         CLI   0(2),C' '
         BE    NEXT           فاصله
         CLI   PREV,C' '      نویسهٔ قبلی فاصله بود؟
         BNE   NEXT
         LA    3,1(3)         شروع کلمهٔ تازه
NEXT     MVC   PREV,0(2)      PREV = نویسهٔ فعلی
         LA    2,1(2)
         B     LOOP
DONE     ST    3,COUNT
         LM    14,12,12(13)
         BR    14
PREV     DC    C' '
STR      DC    C'  IBM  System/360   assembly ',X'0'
COUNT    DS    F
         END   WORDS""")

prog("l12rev", "تمرین ۱۲: وارونه کردن رشته در جا با IC و STC", """
REVS     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,STR          ابتدا
         LR    3,2
FIND     CLI   0(3),0         پیدا کردن 00 پایانی
         BE    LAST
         LA    3,1(3)
         B     FIND
LAST     BCTR  3,0            آخرین نویسه
SWAP     CR    2,3
         BNL   DONE           تا ابتدا < انتها
         IC    4,0(2)
         IC    5,0(3)
         STC   5,0(2)
         STC   4,0(3)
         LA    2,1(2)
         BCTR  3,0
         B     SWAP
DONE     LM    14,12,12(13)
         BR    14
STR      DC    C'ASSEMBLER',X'0'
         END   REVS""")

# ====================================================================== lecture 13: decimal numbers
prog("l13conv", "مثال ۱ اسلاید: کانولوشن بردار دهدهی فشرده A و بردار نیم‌کلمه‌ای B", """
PROG     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         XR    2,2            اندیس روی B
         LA    3,A            اشاره‌گر روی A
         LA    4,100          شمارنده
LOOP     LH    5,B(2)         B[i]
         CVD   5,TEMP         به دهدهی فشرده
         MP    TEMP(8),0(3,3) TEMP = B[i] × A[i]
         AP    CONV(7),TEMP(8)
         LA    2,2(2)
         LA    3,3(3)
         BCT   4,LOOP
         LM    14,12,12(13)
         BR    14
TEMP     DS    D
CONV     DC    PL7'0'
A        DC    PL3'56',PL3'-2',98PL3'0'
B        DS    100H
         END   PROG""")

SUMCHAR = """
SUMCHAR  START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,LINE         اشاره‌گر
LOOP     CLI   0(2),C' '      رد کردن فاصله‌ها
         BNE   NUL1
         LA    2,1(2)
         B     LOOP
NUL1     CLI   0(2),0         پایان خط؟
         BE    ENDP
         ZAP   SIGN,=P'1'     علامت پیش‌فرض +
         CLI   0(2),C'-'
         BNE   POS
         ZAP   SIGN(1),=P'-1'
         LA    2,1(2)
         B     DIGIT1
POS      CLI   0(2),C'+'
         BNE   DIGIT1
         LA    2,1(2)
DIGIT1   LR    3,2            ابتدای رقم‌ها
MORE     CLI   0(2),C' '
         BE    DIGITL
         CLI   0(2),0
         BE    DIGITL
         LA    2,1(2)
         B     MORE
DIGITL   LR    4,2
         SR    4,3            تعداد رقم‌ها n
         LA    4,47(4)        (4−1)×16 + (n−1)
         STC   4,PAK+1        طول‌های PACK را عوض می‌کند
PAK      PACK  TEMP(4),0(1,3)
         MP    TEMP(4),SIGN(1)
         AP    SUM(6),TEMP(4)
         B     LOOP
ENDP     XR    2,2
         UNPK  RESULT+1(11),SUM(6)
         CP    SUM(6),=P'-1'
         BH    PLUS
         MVI   RESULT,C'-'
         LA    2,1
PLUS     OI    RESULT+11,X'F0'
         LA    2,RESULT(2)
LAST     CLI   0(2),X'F0'     == C'0'
         BNE   FINISH
         MVC   0(12,2),1(2)   حذف صفر پیشرو
         B     LAST
FINISH   CLI   0(2),0
         BNE   FIN
         MVI   0(2),C'0'
FIN      LM    14,12,12(13)
         BR    14
TEMP     DS    PL4
SUM      DC    PL6'0'
LINE     DC    C'-123 22 +401 -11 220',X'0'
SIGN     DS    C
RESULT   DS    12C,X'0'
         END   SUMCHAR"""
prog("l13sumchar", "مثال ۲ اسلاید: جمع عددهای درون یک رشته (همان‌طور که در اسلاید آمده)", SUMCHAR)
prog("l13sumchar2", "مثال ۲ اسلاید، اصلاح‌شده: UNPK در ۱۲ بایت و RESULT با DC", SUMCHAR.replace(
    "         UNPK  RESULT+1(11),SUM(6)", "         UNPK  RESULT(12),SUM(6) بایت 0 هم صفر شود").replace(
    "RESULT   DS    12C,X'0'", "RESULT   DC    CL12' ',X'0'").replace("SUMCHAR", "SUMCHR2"))

prog("l13fact", "تمرین ۱۳: فاکتوریل ۲۰ با حساب دهدهی (MP، AP، CP)", """
FACTP    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ZAP   F,=P'1'        F = 1
         ZAP   K,=P'1'        K = 1
LOOP     CP    K,N            K > N ؟
         BH    DONE
         MP    F,K            F = F × K
         AP    K,=P'1'        K = K + 1
         B     LOOP
DONE     LM    14,12,12(13)
         BR    14
N        DC    PL2'20'
K        DS    PL2
F        DS    PL12           ۲۳ رقم
         END   FACTP""")

prog("l13itoa", "تمرین ۱۳: چاپ یک کلمهٔ دودویی با علامت (CVD، UNPK، OI)", """
ITOA     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     3,X
         CVD   3,DW           ۱۵ رقم + علامت
         UNPK  OUT(12),DW+2(6) ۱۱ رقم آخر + یک صفر اضافه
         OI    OUT+11,X'F0'   ناحیهٔ علامت ⇒ F
         LA    2,OUT
         LA    5,11
BLANK    CLI   0(2),C'0'      صفرهای پیشرو ⇒ فاصله
         BNE   SIGN
         MVI   0(2),C' '
         LA    2,1(2)
         BCT   5,BLANK
SIGN     CP    DW,=P'0'
         BNL   DONE
         BCTR  2,0            منفی: '-' درست پیش از اولین رقم
         MVI   0(2),C'-'
DONE     LM    14,12,12(13)
         BR    14
X        DC    F'-2147483648'
DW       DS    D
OUT      DS    CL12
         END   ITOA""")

prog("l13avg", "تمرین ۱۳: میانگین عددهای دهدهی با AP و DP", """
AVGP     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ZAP   SUM,=P'0'
         LA    3,VALS
         LA    4,6            تعداد
LOOP     AP    SUM,0(4,3)     SUM += VALS[i]
         LA    3,4(3)
         BCT   4,LOOP
         ZAP   Q,SUM          کپی ۸ بایتی
         DP    Q,=P'6'        خارج‌قسمت ۷ بایت + باقی‌مانده ۱ بایت
         LM    14,12,12(13)
         BR    14
VALS     DC    PL4'1250',PL4'-40',PL4'318',PL4'7',PL4'99999',PL4'-1003'
SUM      DS    PL6
Q        DS    PL8
         END   AVGP""")

# ====================================================================== lecture 14: TR, TM, ICM, STCM, CLM, EX
prog("l14subs", "مثال ۱ اسلاید: همهٔ زیرمجموعه‌های ABCD با STCM و تغییر ماسک", """
SUBSTR   START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,15           ماسک از 15 تا 1
         LA    3,SUBS
         ICM   4,15,STR       R4 = 'ABCD'
LOOP     LA    5,64(2)        40h + ماسک = r1|M3
         STC   5,LAB+1        بایت دوم STCM عوض می‌شود
LAB      STCM  4,0,0(3)
         LA    3,4(3)
         BCT   2,LOOP
         LM    14,12,12(13)
         BR    14
STR      DC    C'ABCD'
SUBS     DC    16CL4' '
         END   SUBSTR""")

prog("l14accum", "مثال ۲ اسلاید: جمع عددهای دهدهی با طول‌های متفاوت به کمک EX", """
ACCUM    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    2,L            اشاره‌گر طول‌ها
         LA    3,A            اشاره‌گر عددها
         ZAP   JAM(8),=P'0'
LOOP     CLI   0(2),0         طول 0 = پایان
         BE    FIN
         IC    4,0(2)         Li
         BCTR  4,0            Li − 1 = کد طول
         EX    4,ADD          AP با L2 = Li
         LA    2,1(2)
         LA    3,1(3,4)       A += Li
         B     LOOP
FIN      CVB   2,JAM
         ST    2,SUM
         LM    14,12,12(13)
         BR    14
ADD      AP    JAM(8),0(0,3)  هدف EX (اجرا نمی‌شود)
JAM      DS    D
L        DC    X'0201030402',X'0'
A        DC    PL2'+23',PL1'-3',PL3'234',PL4'-1000',PL2'99'
SUM      DS    F
         END   ACCUM""")

prog("l14hex", "تمرین ۱۴: نمایش شانزده‌شانزدهی یک کلمه با UNPK و TR", """
HEX      START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         UNPK  OUT(9),W(5)    هر نیم‌بایت در یک بایت Fx
         NC    OUT(8),=8X'0F' Fx ⇒ 0x
         TR    OUT(8),HEXTAB  0x ⇒ نویسهٔ x
         MVI   OUT+8,0        پایان رشته
         LM    14,12,12(13)
         BR    14
W        DC    X'1A2B3CFD'
         DC    X'00'          بایت اضافهٔ UNPK
OUT      DS    CL9
HEXTAB   DC    C'0123456789ABCDEF'
         END   HEX""")

prog("l14exmvc", "تمرین ۱۴: کپی رشته با طول متغیر به کمک EX و MVC", """
COPYN    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         L     4,N            طول (1..256)
         BCTR  4,0            کد طول = N − 1
         EX    4,MOVE
         LM    14,12,12(13)
         BR    14
MOVE     MVC   DST(0),SRC     هدف EX
N        DC    F'11'
SRC      DC    C'HELLO WORLD!!'
DST      DC    13C'*'
         END   COPYN""")

prog("l14tm", "تمرین ۱۴: شمارش بایت‌های منفی و زوج با TM", """
TMCNT    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         XR    6,6            منفی‌ها
         XR    7,7            زوج‌ها
         LA    2,ARR
         LA    3,10
LOOP     TM    0(2),X'80'     بیت علامت
         BZ    NOTNEG
         LA    6,1(6)
NOTNEG   TM    0(2),X'01'     کم‌ارزش‌ترین بیت
         BO    ODD
         LA    7,1(7)
ODD      LA    2,1(2)
         BCT   3,LOOP
         STM   6,7,NEG
         LM    14,12,12(13)
         BR    14
ARR      DC    X'05F0807F0002FF1081C3'
NEG      DS    F
EVEN     DS    F
         END   TMCNT""")

# ====================================================================== lecture 15: base registers, subroutines
prog("l15fact", "مثال ۱ اسلاید: فاکتوریل با زیربرنامهٔ محلی (یک فایل)", """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEAREA+4  نشانی ناحیهٔ ذخیرهٔ فراخواننده
         LA    13,SAVEAREA    ناحیهٔ ذخیرهٔ ما برای FACT
         L     0,N            آرگومان ورودی در R0
         LA    15,FACT        نشانی زیربرنامه در R15
         BALR  14,15          فراخوانی (یا BAL 14,FACT)
         ST    1,FACT_N       خروجی در R1
         L     13,SAVEAREA+4
         LM    14,12,12(13)
         BR    14
SAVEAREA DS    18F
N        DC    F'5'
FACT_N   DS    F
FACT     STM   14,12,12(13)   در ناحیهٔ ذخیرهٔ MAIN
         LA    3,1            حاصل = 1
         LR    4,0            k = n
LOOP     CH    4,=H'0'
         BNH   OUT
         MR    2,4            R2:R3 = R3 × k
         BCTR  4,0
         B     LOOP
OUT      LM    14,2,12(13)    R14..R2 (با چرخش از 15 به 0)
         LR    1,3            خروجی
         LM    3,12,32(13)    R3..R12
         BR    14
         END   MAIN""")

FACTX = """
FACT     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LA    3,1
         LR    4,0
LOOP     CH    4,=H'0'
         BNH   OUT
         MR    2,4
         BCTR  4,0
         B     LOOP
OUT      LM    14,2,12(13)
         LR    1,3
         LM    3,12,32(13)
         BR    14
         END   FACT"""

prog("l15factx", "مثال ۲ اسلاید: فاکتوریل با زیربرنامهٔ بیرونی (دو فایل جدا)", """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEAREA+4
         LA    13,SAVEAREA
         L     0,N
         L     15,FACTADDR    نشانی FACT را پیونددهنده می‌گذارد
         BALR  14,15
         ST    1,FACT_N
         L     13,SAVEAREA+4
         LM    14,12,12(13)
         BR    14
SAVEAREA DS    18F
N        DC    F'5'
FACT_N   DS    F
FACTADDR DC    V(FACT)
         END   MAIN""" + FACTX)

ADDER = """
ADDER    START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEA+4
         LA    13,SAVEA
         L     2,0(1)         @N
         LH    2,0(2)         N
         L     3,4(1)         @ARRAY
         L     5,8(1)         @SUM
         XR    4,4
LOOP     LH    0,0(3)         ARRAY[i]
         L     15,=V(FACT)
         BALR  14,15          R1 = ARRAY[i]!
         AR    4,1
         LA    3,2(3)
         BCT   2,LOOP
         ST    4,0(5)         ذخیره در SUM
         L     13,SAVEA+4
         LM    14,12,12(13)
         BR    14
SAVEA    DS    18F
         END   ADDER"""

ADDMAIN = """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEA+4
         LA    13,SAVEA
         LA    1,ARGS         R1 = نشانی فهرست نشانی آرگومان‌ها
         L     15,=V(ADDER)
         BALR  14,15
         L     13,SAVEA+4
         LM    14,12,12(13)
         BR    14
SAVEA    DS    18F
N        DC    H'5'
ARRAY    DC    H'3,2,7,4,5'
SUM      DS    F
ARGS     DC    A(N,ARRAY,SUM)
         END   MAIN"""

prog("l15adder", "مثال ۳ اسلاید، اصلاح‌شده: Σ ARRAY[i]! با سه برنامهٔ جدا", ADDMAIN + ADDER + FACTX)
prog("l15adderslide", "مثال ۳ همان‌طور که در اسلاید آمده", ADDMAIN.replace("A(N,ARRAY,SUM)", "V(N,ARRAY,SUM)")
     + ADDER.replace("         L     15,=V(FACT)\n         BALR  14,15          R1 = ARRAY[i]!",
                     "         BAL   14,=V(FACT)    (اسلاید)") + FACTX)

prog("l15base3", "اسلاید: سه ثبات پایه R12، R11 و R9 برای برنامهٔ بزرگ‌تر از ۴KB", """
BIG      START 0
         BALR  12,0
         USING *,12,11,9
         LA    11,4095(12)    R11 = R12 + 4095
         LA    11,1(11)       R11 = R12 + 4096
         LA    9,4095(11)
         LA    9,1(9)         R9 = R12 + 8192
         L     2,FAR1         در قطعهٔ دوم: پایهٔ R11
         A     2,FAR2         در قطعهٔ سوم: پایهٔ R9
         ST    2,NEAR         در قطعهٔ اول: پایهٔ R12
         EOJ
NEAR     DS    F
         DS    4100C
FAR1     DC    F'1000'
         DS    4100C
FAR2     DC    F'360'
         END   BIG""")

prog("l15base3b", "اسلاید: همان سه پایه با ثابت‌های A(...) و LM", """
BIG2     START 0
         BALR  9,0
         USING HERE,9,10,11
HERE     LM    10,11,SEGS     R10 = HERE+4096، R11 = HERE+8192
         L     2,FAR1
         A     2,FAR2
         ST    2,NEAR
         EOJ
SEGS     DC    A(HERE+4096,HERE+8192)
NEAR     DS    F
         DS    4100C
FAR1     DC    F'1000'
         DS    4100C
FAR2     DC    F'360'
         END   BIG2""")

prog("l15rec", "تمرین ۱۵: فاکتوریل بازگشتی با پشته‌ای از ناحیه‌های ذخیره", """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,STACK+4     اولین ناحیه = STACK
         LA    13,STACK
         L     0,N
         BAL   14,FACT
         ST    1,RES
         L     13,STACK+4
         LM    14,12,12(13)
         BR    14
* FACT(n): R0 = n، R1 = n!؛ هر سطح ناحیهٔ ۷۲ بایتی بعدی پشته را برمی‌دارد
FACT     STM   14,12,12(13)   ذخیره در ناحیهٔ فراخواننده
         CH    0,=H'0'
         BH    REC
         LA    1,1            0! = 1
         B     RET
REC      LR    4,0            n را نگه دار
         LA    2,72(13)       ناحیهٔ بعدی
         ST    13,4(2)        پیوند به عقب
         LR    13,2
         BCTR  0,0            n − 1
         BAL   14,FACT        R1 = (n−1)!
         L     13,4(13)       برگشت به ناحیهٔ خودمان
         LR    3,1
         MR    2,4            R3 = (n−1)! × n
         LR    1,3
RET      LM    14,0,12(13)    R14، R15، R0
         LM    2,12,28(13)    R2..R12 (R1 = خروجی)
         BR    14
N        DC    F'10'
RES      DS    F
STACK    DS    13CL72         ۱۳ ناحیه: N ≤ 12 ⇐ N + 1 سطح
         END   MAIN""")

prog("l15args", "تمرین ۱۵: زیربرنامهٔ بیرونی با فهرست آرگومان (بیشینه و جای آن)", """
MAIN     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         ST    13,SAVEA+4
         LA    13,SAVEA
         LA    1,PLIST
         L     15,=V(MAXI)
         BALR  14,15
         L     13,SAVEA+4
         LM    14,12,12(13)
         BR    14
SAVEA    DS    18F
PLIST    DC    A(ARR,N,MAX,POS)
ARR      DC    F'5,-2,7,10,0,3,-8,10,4,6'
N        DC    F'10'
MAX      DS    F
POS      DS    F
         END   MAIN
MAXI     START 0
         STM   14,12,12(13)
         BALR  12,0
         USING *,12
         LM    2,5,0(1)       R2..R5 = @ARR، @N، @MAX، @POS
         L     6,0(3)         n
         L     7,0(2)         max = ARR[0]
         XR    8,8            pos = 0
         XR    9,9            i = 0
LOOP     C     7,0(2)
         BNL   NEXT
         L     7,0(2)
         LR    8,9
NEXT     LA    2,4(2)
         LA    9,1(9)
         BCT   6,LOOP
         ST    7,0(4)
         ST    8,0(5)
         LM    14,12,12(13)
         BR    14
         END   MAXI""")


ARR = [5, -2, 7, 10, 0, 3, -8, 1, 4, 6]


SAVE, RET = 0xF000, 0xFF00      # OS save area (R13) and return address (R14) holding an EOJ (SVC 14)


def run(pid, patch=None, src=None, maxsteps=200000):
    title, src0 = P360[pid]
    a = assemble(src or src0)
    cpu = CPU(a.image)
    if "STM   14,12,12(13)" in (src or src0):     # OS linkage of lectures 9-10: called by the OS with BALR 14,15
        cpu.R[13], cpu.R[14] = SAVE, RET
        cpu.mem[RET], cpu.mem[RET + 1] = 0x0A, 0x0E
    if patch:
        patch(a, cpu)
    if a.entry is not None:
        cpu.run(a.entry, maxsteps)
    return a, cpu


def put_words(a, cpu, name, vals):
    for k, v in enumerate(vals):
        cpu.wr(a.sym[name][0] + 4 * k, v)


def put_halves(a, cpu, name, vals):
    for k, v in enumerate(vals):
        cpu.wr(a.sym[name][0] + 2 * k, v, 2)


def half(a, cpu, name, k=0):
    v = cpu.rd(a.sym[name][0] + 2 * k, 2)
    return v - 0x10000 if v & 0x8000 else v


def word(a, cpu, name, k=0):
    return s32(cpu.rd(a.sym[name][0] + 4 * k))


RESULTS360 = {}


def run_programs360(verbose=True):
    R = RESULTS360
    a, c = run("stock")
    assert word(a, c, "NEWOH") == 7
    R["stock"] = "NEWOH = 9 + 4 − 6 = 7"
    a, c = run("vardef")
    assert [a.sym[k][0] for k in ("VAR1", "VAR2", "VAR3")] == [0x100, 0x10C, 0x110]
    assert [s32(c.rd(0x10C + 4 * k)) for k in range(5)] == [1, 1, -2, 100, 100]
    R["vardef"] = "VAR1 = 100h، VAR2 = 10Ch، VAR3 = 110h؛ حافظه مثل شکل اسلاید"
    a, c = run("vardef2")
    assert [a.sym[k][0] for k in "ABCDEFG"] == [0x1001, 0x1004, 0x1008, 0x100C, 0x1014, 0x1016, 0x1018]
    R["vardef2"] = "A = 1001h، B = 1004h، C = 1008h، D = 100Ch، E = 1014h، F = 1016h، G = 1018h"
    a, c = run("sumarr")
    assert word(a, c, "SUM") == sum(ARR)
    R["sumarr"] = "SUM = %d" % sum(ARR)
    a, c = run("maxarr")
    assert word(a, c, "MAX") == max(ARR)
    R["maxarr"] = "MAX = %d" % max(ARR)
    a, c = run("cntneg")
    assert word(a, c, "COUNT") == sum(1 for v in ARR if v < 0)
    R["cntneg"] = "COUNT = %d" % sum(1 for v in ARR if v < 0)
    a, c = run("avg")
    assert (word(a, c, "MEAN"), word(a, c, "REM")) == (2, 6)
    R["avg"] = "MEAN = 26 / 10 = 2، REM = 6"
    a, c = run("fib")
    f = [0, 1]
    while len(f) < 20:
        f.append(f[-1] + f[-2])
    assert [word(a, c, "F", k) for k in range(20)] == f
    R["fib"] = "F = 0, 1, 1, 2, …, 4181"
    a, c = run("sumn")
    assert word(a, c, "SUM") == 5050
    R["sumn"] = "SUM = 5050"
    a, c = run("evens")
    assert word(a, c, "COUNT") == sum(1 for v in ARR if v % 2 == 0)
    R["evens"] = "COUNT = %d (−2، 10، 0، −8، 4، 6)" % sum(1 for v in ARR if v % 2 == 0)
    a, c = run("swap")
    assert (word(a, c, "X"), word(a, c, "Y")) == (-77, 1234)
    R["swap"] = "X = −77، Y = 1234"
    a, c = run("gnome")
    assert [word(a, c, "A", k) for k in range(10)] == sorted(ARR)
    rnd = random.Random(360)
    for _ in range(20):
        vals = [rnd.randint(-9, 9) for _ in range(10)]

        def patch(a, cpu, vals=vals):
            for k, v in enumerate(vals):
                cpu.wr(a.sym["A"][0] + 4 * k, v)
        a, c = run("gnome", patch)
        assert [word(a, c, "A", k) for k in range(10)] == sorted(vals)
    R["gnome"] = "آرایه صعودی شد (و ۲۰ آرایهٔ تصادفی با عددهای تکراری)"
    a, c = run("add64")
    assert (c.rd(a.sym["SHI"][0]), c.rd(a.sym["SLO"][0])) == (4, 4)
    R["add64"] = "(1:FFFFFFFF) + (2:00000005) = 4:00000004"
    a, c = run("divneg")
    assert (word(a, c, "Q"), word(a, c, "R")) == (-9, -2)
    R["divneg"] = "−47 / 5 ⇒ Q = −9، R = −2"
    a, c = run("pow2")
    assert word(a, c, "P") == 1024
    R["pow2"] = "P = 1024"
    a, c = run("ifmax")
    assert word(a, c, "MAX") == 13
    for x, y in ((20, 13), (13, 13), (-5, -9)):
        def patch(a, cpu, x=x, y=y):
            cpu.wr(a.sym["A"][0], x)
            cpu.wr(a.sym["B"][0], y)
        a, c = run("ifmax", patch)
        assert word(a, c, "MAX") == max(x, y)
    R["ifmax"] = "MAX = max(−8, 13) = 13"
    a, c = run("search")
    assert word(a, c, "POS") == ARR.index(1)
    for key in (5, 6, -8, 99):
        def patch(a, cpu, key=key):
            cpu.wr(a.sym["KEY"][0], key)
        a, c = run("search", patch)
        assert word(a, c, "POS") == (ARR.index(key) if key in ARR else -1)
    R["search"] = "KEY = 1 ⇒ POS = 7 (و KEY = 99 ⇒ POS = −1)"
    a, c = run("reverse")
    assert [word(a, c, "ARR", k) for k in range(10)] == ARR[::-1]
    R["reverse"] = "ARR = 6, 4, 1, −8, 3, 0, 10, 7, −2, 5"
    a, c = run("popcnt")
    assert word(a, c, "COUNT") == bin(0xB6F1).count("1")
    for x in (0, 1, -1, 0x80000000, 0x12345678):
        def patch(a, cpu, x=x):
            cpu.wr(a.sym["X"][0], x)
        a, c = run("popcnt", patch)
        assert word(a, c, "COUNT") == bin(x & 0xFFFFFFFF).count("1")
    R["popcnt"] = "B6F1h ⇒ COUNT = %d" % bin(0xB6F1).count("1")
    a, c = run("callsub")
    assert (word(a, c, "X2"), word(a, c, "Y2")) == (144, 49)
    R["callsub"] = "X2 = 144، Y2 = 49"
    a, c = run("fact")
    assert word(a, c, "F") == 720
    R["fact"] = "6! = 720"

    # ---------------- lectures 9-10: every sort on 100-element arrays (random, sorted, reversed, equal, duplicates,
    # extreme values); the OS linkage must give back R2..R12 unchanged (here all 0) and return through R14
    rnd = random.Random(9)
    base = [rnd.randint(-1000, 1000) for _ in range(100)]
    words = [base, sorted(base), sorted(base, reverse=True), [7] * 100, [rnd.randint(-3, 3) for _ in range(100)],
             [rnd.choice([-2 ** 31, 2 ** 31 - 1, 0, -1, 1]) for _ in range(100)]]
    for pid in ("l9sum", "l9sum2"):
        for vals in words[:3] + [[1000000] * 100]:
            a, c = run(pid, lambda a, c, v=vals: put_words(a, c, "ARR", v))
            assert word(a, c, "SUM") == sum(vals), pid
            assert c.R[12] == 0 and c.pc == RET, pid
    a, c = run("l9sum", lambda a, c: put_words(a, c, "ARR", list(range(1, 101))))
    assert word(a, c, "SUM") == 5050 and c.steps == 308
    R["l9sum"] = "ARR = 1..100 ⇒ SUM = 5050 (۳۰۸ دستور اجرا شد)"
    a, c = run("l9sum2", lambda a, c: put_words(a, c, "ARR", list(range(1, 101))))
    assert word(a, c, "SUM") == 5050 and c.steps == 307
    R["l9sum2"] = "ARR = 1..100 ⇒ SUM = 5050 (۳۰۷ دستور)"
    sorts = ("l9sel", "l9sel2", "l9bub", "l9bub2", "l9gnome", "l9gnome2", "l9min", "l9bubflag", "l9ins")
    for pid in sorts:
        for vals in words:
            a, c = run(pid, lambda a, c, v=vals: put_words(a, c, "ARR", v), maxsteps=400000)
            assert [word(a, c, "ARR", k) for k in range(100)] == sorted(vals), pid
            assert c.R[12] == 0 and c.R[13] == SAVE and c.pc == RET, pid
        R[pid] = "۱۰۰ عنصر: تصادفی، مرتب، وارونه، برابر، تکراری و حدی (−2³¹ و 2³¹−1) ⇒ صعودی"
    # the descending variant of example 2: only BL -> BH
    src = P360["l9sel"][1].replace("BL    OUT ", "BH    OUT ")
    a, c = run("l9sel", lambda a, c: put_words(a, c, "ARR", base), src=src)
    assert [word(a, c, "ARR", k) for k in range(100)] == sorted(base, reverse=True)
    # example 3+ exactly as on the slide never returns: after the last pass R6 = ARR but CR 3,6 compares the old end
    try:
        run("l9bub2slide", lambda a, c: put_words(a, c, "ARR", base), maxsteps=1000000)
        raise AssertionError("slide 3+ returned")
    except Halt as h:
        assert str(h) == "no EOJ"
    R["l9bub2slide"] = "برنمی‌گردد: پس از مرتب شدن، R3 از انتهای آرایه رد می‌شود و حافظهٔ بعد از آن را جابه‌جا می‌کند"
    halves = [rnd.randint(-32768, 32767) for _ in range(100)]
    hsets = [halves, sorted(halves), sorted(halves, reverse=True), [-1] * 100, [rnd.choice([-32768, 32767, 0]) for _ in range(100)]]
    for pid in ("l10sorth", "l10bubh"):
        for vals in hsets:
            a, c = run(pid, lambda a, c, v=vals: put_halves(a, c, "ARR", v), maxsteps=400000)
            assert [half(a, c, "ARR", k) for k in range(100)] == sorted(vals), pid
        R[pid] = "۱۰۰ نیم‌کلمه (تصادفی، مرتب، وارونه، برابر و حدی −32768/32767) ⇒ صعودی"
    for vals in hsets + [[32767] * 100, [-32768] * 100]:
        a, c = run("l10sumh", lambda a, c, v=vals: put_halves(a, c, "ARR", v))
        assert word(a, c, "SUM") == sum(vals)
        a, c = run("l10maxh", lambda a, c, v=vals: put_halves(a, c, "ARR", v))
        assert half(a, c, "MAX") == max(vals)
    R["l10sumh"] = "100 × 32767 ⇒ SUM = 3276700 (بزرگ‌تر از یک نیم‌کلمه، درست در کلمه)"
    R["l10maxh"] = "بیشینه درست است (با عددهای منفی و −32768)"
    a, c = run("l10sat")
    sat = [half(a, c, "H", k) for k in range(10)]
    assert sat == [5, -7, 32767, -32768, 32767, -32768, 32767, 32767, 0, -1]
    R["l10sat"] = "H = 5, −7, 32767, −32768, 32767, −32768, 32767, 32767, 0, −1"
    a, c = run("l10dot")
    assert word(a, c, "DOTP") == 1090702
    R["l10dot"] = "U·V = 12 − 10 − 600 + 1400 + 0 + 90000 − 100 + 1000000 = 1090702"
    lectures_11_15(R, rnd)
    if verbose:
        print("IBM360 programs verified:", ", ".join(R))
    return R


def chars(a, cpu, name, n, k=0):
    return bytes(cpu.mem.get(a.sym[name][0] + k + i, 0) for i in range(n)).decode("cp037")


def cstr(a, cpu, name):
    adr, out = a.sym[name][0], b""
    while cpu.mem.get(adr, 0):
        out += bytes([cpu.mem[adr]])
        adr += 1
    return out.decode("cp037")


def put_chars(a, cpu, name, text):
    for k, b in enumerate(text.encode("cp037")):
        cpu.mem[a.sym[name][0] + k] = b


def put_bytes(a, cpu, name, data):
    for k, b in enumerate(data):
        cpu.mem[a.sym[name][0] + k] = b & 0xFF


def packed_val(a, cpu, name, n, k=0):
    return cpu.dec_read(a.sym[name][0] + k, n)


def lectures_11_15(R, rnd):
    # ---------------- lecture 11
    for vals in ([rnd.randint(-32768, 32767) for _ in range(20)], list(range(20)), list(range(20, 0, -1)),
                 [5] * 20, [rnd.choice([-32768, 32767]) for _ in range(20)]):
        for pid in ("l11minle", "l11minle2", "l11minh", "l11minh2"):
            a, c = run(pid, lambda a, c, v=vals: put_halves(a, c, "DATA", v))
            assert half(a, c, "MIN") == min(vals[10:]), pid
            assert c.pc == RET
    a, c = run("l11minle", lambda a, c: put_halves(a, c, "DATA", list(range(20, 0, -1))))
    R["l11minle"] = R["l11minle2"] = R["l11minh"] = R["l11minh2"] = (
        "کمینهٔ DATA[10..19] درست است (تصادفی، صعودی، نزولی، برابر و حدی)؛ هر نسخه ۹ دور حلقه")
    for x, y in ((9, 11), (12, 6), (0, 12345), (2 ** 31 - 1, 2 ** 31 - 1), (65535, 65537), (7, 2 ** 32 - 1)):
        a, c = run("l11mult", lambda a, c, x=x, y=y: put_words(a, c, "A", [x, y]))
        assert (c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)) == x * y, (x, y)
    bad = []
    for x, y in ((-3, 5), (-100, 1000)):             # the carry of AR is lost (no DFF)
        a, c = run("l11mult", lambda a, c, x=x, y=y: put_words(a, c, "A", [x, y]))
        got = c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)
        bad.append(got)
        assert got != (x & 0xFFFFFFFF) * (y & 0xFFFFFFFF) and got != (x * y) & ((1 << 64) - 1)
    R["l11mult"] = "A = 9، B = 11 ⇒ 99؛ برای A ≥ 0 درست؛ A = −3، B = 5 ⇒ %016X (غلط؛ MR می‌دهد FFFFFFFFFFFFFFF1)" % bad[0]
    for _ in range(200):
        x, y = rnd.randint(-2 ** 31, 2 ** 31 - 1), rnd.randint(-2 ** 31, 2 ** 31 - 1)
        a, c = run("l11multc", lambda a, c, x=x, y=y: put_words(a, c, "A", [x, y]))
        got = c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)
        assert got == (x * y) & ((1 << 64) - 1), (x, y)
    for x, y in ((-3, 5), (-2 ** 31, -2 ** 31), (-1, -1), (2 ** 31 - 1, -2 ** 31), (0, -7)):
        a, c = run("l11multc", lambda a, c, x=x, y=y: put_words(a, c, "A", [x, y]))
        assert (c.rd(a.sym["PROD"][0]) << 32 | c.rd(a.sym["PROD"][0] + 4)) == (x * y) & ((1 << 64) - 1)
    R["l11multc"] = "۲۰۰ جفت تصادفی با علامت و حالت‌های حدی: همان نتیجهٔ MR (مثلاً −3 × 5 = FFFFFFFFFFFFFFF1)"
    for x in (-123456, 0, 7, 214748364, 214748365, -214748364, -214748365, 2 ** 28):
        a, c = run("l11x10", lambda a, c, x=x: put_words(a, c, "X", [x]))
        ok = -2 ** 31 <= 10 * x < 2 ** 31
        assert c.mem[a.sym["FLAG"][0]] == (0 if ok else 1), x
        if ok:
            assert word(a, c, "Y") == 10 * x
    R["l11x10"] = "−123456 ⇒ −1234560؛ 214748364 ⇒ 2147483640؛ 214748365 و 2²⁸ ⇒ FLAG = 1 (سرریز)"
    a, c = run("l11field")
    assert (word(a, c, "UF"), word(a, c, "SF")) == (165, -91)
    R["l11field"] = "W = 123A5678h ⇒ بیت‌های 12..19 = A5h: بی‌علامت 165، باعلامت −91"
    for x in (-20, 20, -1, -8, -9, 7, 0, -2 ** 31):
        a, c = run("l11div8", lambda a, c, x=x: put_words(a, c, "X", [x]))
        assert word(a, c, "FLOOR") == x // 8 and word(a, c, "TRUNC") == int(x / 8), x
    R["l11div8"] = "x = −20 ⇒ SRA: −3 (کف)، با اصلاح: −2 (مثل D)"
    for vals in ([rnd.randint(-32768, 32767) for _ in range(20)], list(range(20))):
        a, c = run("l11rev", lambda a, c, v=vals: put_halves(a, c, "DATA", v))
        assert [half(a, c, "DATA", k) for k in range(20)] == vals[::-1]
    R["l11rev"] = "۲۰ نیم‌کلمه وارونه شد (۱۰ جابه‌جایی)"

    # ---------------- lecture 12
    def text_with(words):
        t = bytearray(b"\x40" * 1000)
        for pos, w in words:
            t[pos:pos + len(w)] = w.encode("cp037")
        return t
    cases = [[(0, "ALLAH")], [(10, "ALLAHALLAH"), (500, "xALLAHx")], [(994, "ALLAH")], [(995, "ALLAH")],
             [(3, "ALLALLAH")], [(0, "ALLAH" * 200)]]
    def khoda(t, limit):
        t, i = bytearray(t), 0
        while True:
            if t[i:i + 5] == "ALLAH".encode("cp037"):
                t[i:i + 5] = "KHODA".encode("cp037")
                i += 4
            i += 1
            if i >= limit:
                return bytes(t)
    for words in cases:
        t = text_with(words)
        for pid, limit in (("l12khoda", 995), ("l12khoda2", 996)):
            a, c = run(pid, lambda a, c, t=t: put_bytes(a, c, "TEXT", t))
            got = bytes(c.mem.get(a.sym["TEXT"][0] + k, 0) for k in range(1000))
            assert got == khoda(t, limit), (pid, words)
            if limit == 996:
                assert "ALLAH".encode("cp037") not in got
    a, c = run("l12khoda", lambda a, c: put_bytes(a, c, "TEXT", text_with([(995, "ALLAH")])))
    assert chars(a, c, "TEXT", 5, 995) == "ALLAH"
    R["l12khoda"] = "همهٔ موردها جز کلمه‌ای که از خانهٔ 995 شروع شود (آخرین جای ممکن) عوض می‌شود"
    R["l12khoda2"] = "با 996(2) همهٔ موردها، از جمله خانهٔ 995، عوض می‌شوند"
    a, c = run("l12strcat")
    assert cstr(a, c, "STR3") == "xqisdsdqsidid" + "ahsaouaas"
    R["l12strcat"] = "STR3 = 'xqisdsdqsididahsaouaas' + 00"
    for vals in ([rnd.randint(-128, 127) for _ in range(100)], list(range(100)), list(range(99, -1, -1)),
                 [-128, 127] * 50, [0] * 100):
        a, c = run("l12sortb", lambda a, c, v=vals: put_bytes(a, c, "ARR", v), maxsteps=400000)
        got = [b - 256 if b > 127 else b for b in (c.mem.get(a.sym["ARR"][0] + k, 0) for k in range(100))]
        assert got == sorted(vals)
    R["l12sortb"] = "۱۰۰ بایت با علامت (تصادفی، مرتب، وارونه، −128 و 127) ⇒ صعودی"
    a, c = run("l12upper")
    assert cstr(a, c, "STR") == "SHARIF UNIV. 1402: IBM/360!"
    R["l12upper"] = "'Sharif Univ. 1402: ibm/360!' ⇒ 'SHARIF UNIV. 1402: IBM/360!'"
    for t in ("  IBM  System/360   assembly ", "one", "", "   ", "a b c d", "x  "):
        a, c = run("l12words", lambda a, c, t=t: put_chars(a, c, "STR", t + "\0"))
        assert word(a, c, "COUNT") == len(t.split()), t
    R["l12words"] = "'  IBM  System/360   assembly ' ⇒ COUNT = 3"
    for t in ("ASSEMBLER", "AB", "A", "", "ABCDEFGHIJ"):
        a, c = run("l12rev", lambda a, c, t=t: put_chars(a, c, "STR", t + "\0"))
        assert cstr(a, c, "STR") == t[::-1]
    R["l12rev"] = "'ASSEMBLER' ⇒ 'RELBMESSA'"

    # ---------------- lecture 13
    def putp(a, c, name, vals, n):
        from ibm360 import packed
        for k, v in enumerate(vals):
            for i, b in enumerate(packed(v, n)[0]):
                c.mem[a.sym[name][0] + n * k + i] = b
    for _ in range(3):
        av = [rnd.randint(-99999, 99999) for _ in range(100)]
        bv = [rnd.randint(-32768, 32767) for _ in range(100)]
        a, c = run("l13conv", lambda a, c, av=av, bv=bv: (putp(a, c, "A", av, 3), put_halves(a, c, "B", bv)))
        assert packed_val(a, c, "CONV", 7) == sum(x * y for x, y in zip(av, bv))
    a, c = run("l13conv", lambda a, c: put_halves(a, c, "B", [3, 4] + [0] * 98))
    assert packed_val(a, c, "CONV", 7) == 56 * 3 - 2 * 4
    R["l13conv"] = "A = 56, −2, 0…؛ B = 3, 4, 0… ⇒ CONV = 160 (و ۳ بردار تصادفی ۱۰۰ عنصری)"

    def sumchar(pid, line):
        a, c = run(pid, lambda a, c: put_chars(a, c, "LINE", line + "\0"))
        return cstr(a, c, "RESULT")
    tests = [("-123 22 +401 -11 220", 509), ("-5", -5), ("-123 -22", -145), ("7", 7), ("0", 0), ("  12   -12 ", 0),
             ("99999 99999 -1", 199997)]
    for line, v in tests:
        assert sumchar("l13sumchar2", line) == str(v), (line, sumchar("l13sumchar2", line))
        slide = sumchar("l13sumchar", line)
        if v < 0:
            assert slide == str(v)
        else:
            assert slide == str(v).rjust(12, "0"), (line, slide)
    R["l13sumchar"] = "'-123 22 +401 -11 220' ⇒ RESULT = '000000000509' (غلط)؛ برای جمع منفی درست است ('-5')"
    R["l13sumchar2"] = "'-123 22 +401 -11 220' ⇒ '509'؛ '-123 -22' ⇒ '-145'؛ '  12   -12 ' ⇒ '0'"
    a, c = run("l13fact")
    assert packed_val(a, c, "F", 12) == 2432902008176640000
    R["l13fact"] = "20! = 2432902008176640000 (۱۹ رقم؛ بزرگ‌تر از هر کلمهٔ ۳۲ بیتی)"
    for x in (-2 ** 31, 2 ** 31 - 1, 0, 7, -7, 1000000, -45):
        a, c = run("l13itoa", lambda a, c, x=x: put_words(a, c, "X", [x]))
        assert chars(a, c, "OUT", 12) == str(x).rjust(12), (x, chars(a, c, "OUT", 12))
    R["l13itoa"] = "X = −2147483648 ⇒ OUT = ' -2147483648'؛ X = 0 ⇒ '           0'"
    a, c = run("l13avg")
    vals = [1250, -40, 318, 7, 99999, -1003]
    assert packed_val(a, c, "SUM", 6) == sum(vals) == 100531
    assert (packed_val(a, c, "Q", 7), packed_val(a, c, "Q", 1, 7)) == (16755, 1)
    R["l13avg"] = "SUM = 100531 ⇒ DP بر 6: خارج‌قسمت 16755، باقی‌مانده 1"

    # ---------------- lecture 14
    a, c = run("l14subs")
    subs = [chars(a, c, "SUBS", 4, 4 * k) for k in range(16)]
    want = ["".join(ch for i, ch in enumerate("ABCD") if m & (8 >> i)).ljust(4) for m in range(15, 0, -1)] + ["    "]
    assert subs == want, subs
    assert c.mem[a.sym["LAB"][0] + 1] == 0x41          # the last mask written into STCM
    R["l14subs"] = "SUBS = ABCD, ABC, ABD, AB, ACD, AC, AD, A, BCD, BC, BD, B, CD, C, D و یک خانهٔ خالی (∅)"
    a, c = run("l14accum")
    assert word(a, c, "SUM") == 23 - 3 + 234 - 1000 + 99
    assert c.mem[a.sym["ADD"][0] + 1] == 0x70          # EX does not change the instruction in memory
    R["l14accum"] = "L = 2,1,3,4,2 ⇒ 23 − 3 + 234 − 1000 + 99 = −647"
    for w in (0x1A2B3CFD, 0, 0xFFFFFFFF, 0x01234567):
        a, c = run("l14hex", lambda a, c, w=w: put_bytes(a, c, "W", w.to_bytes(4, "big")))
        assert cstr(a, c, "OUT") == "%08X" % w
    R["l14hex"] = "W = 1A2B3CFDh ⇒ '1A2B3CFD'"
    for n in (11, 1, 13):
        a, c = run("l14exmvc", lambda a, c, n=n: put_words(a, c, "N", [n]))
        assert chars(a, c, "DST", 13) == ("HELLO WORLD!!"[:n] + "*" * 13)[:13]
    R["l14exmvc"] = "N = 11 ⇒ DST = 'HELLO WORLD**'"
    a, c = run("l14tm")
    assert (word(a, c, "NEG"), word(a, c, "EVEN")) == (5, 5)
    R["l14tm"] = "05 F0 80 7F 00 02 FF 10 81 C3 ⇒ ۵ منفی، ۵ زوج"

    # ---------------- lecture 15
    for pid in ("l15fact", "l15factx"):
        a, c = run(pid)
        assert word(a, c, "FACT_N") == 120 and c.pc == RET and c.R[13] == SAVE and c.R[12] == 0
        assert c.rd(a.sym["SAVEAREA"][0] + 4) == SAVE
        R[pid] = "N = 5 ⇒ FACT_N = 120؛ R13 و R12 سالم برگشتند"
    a, c = run("l15factx")
    fact = a.units[1]
    assert c.rd(a.sym["FACTADDR"][0]) == fact.load and fact.load % 8 == 0
    R["l15factx"] += "؛ FACT در %06Xh بار شد و V(FACT) = %08X" % (fact.load, c.rd(a.sym["FACTADDR"][0]))
    a, c = run("l15adder")
    assert word(a, c, "SUM") == 6 + 2 + 5040 + 24 + 120 and c.pc == RET
    R["l15adder"] = "ARRAY = 3, 2, 7, 4, 5 ⇒ SUM = 6 + 2 + 5040 + 24 + 120 = 5192"
    try:
        run("l15adderslide")
        raise AssertionError("slide ADDER linked")
    except Exception as e:
        assert "unresolved external symbol N" in str(e)
    src = P360["l15adderslide"][1].replace("V(N,ARRAY,SUM)", "A(N,ARRAY,SUM)")
    try:
        run("l15adderslide", src=src)
        raise AssertionError("BAL into the literal pool returned")
    except Halt as h:
        assert "operation exception" in str(h)
    R["l15adderslide"] = "پیوند نمی‌شود (N، ARRAY و SUM نام بیرونی نیستند)؛ با A(...) هم BAL 14,=V(FACT) به خود ثابت می‌پرد"
    for pid in ("l15base3", "l15base3b"):
        a, c = run(pid)
        assert word(a, c, "NEAR") == 1360
        rows = {r["label"] or r["mn"] + r["ops"]: r for r in a.rows if r["kind"] == "ins"}
        assert [r["fields"][3][1] for r in a.rows if r["kind"] == "ins" and r["mn"] in ("L", "A", "ST")] == (
            ["B", "9", "C"] if pid == "l15base3" else ["A", "B", "9"])
    R["l15base3"] = "L 2,FAR1 با پایهٔ R11، A 2,FAR2 با R9 و ST 2,NEAR با R12 ⇒ NEAR = 1360"
    R["l15base3b"] = "R10 و R11 از ثابت‌های A(...) بار شدند ⇒ NEAR = 1360"
    for n, f in ((10, 3628800), (0, 1), (1, 1), (12, 479001600)):
        a, c = run("l15rec", lambda a, c, n=n: put_words(a, c, "N", [n]))
        assert word(a, c, "RES") == f and c.R[13] == SAVE and c.pc == RET, n
    a, c = run("l15rec")
    st = a.sym["STACK"][0]
    assert [c.rd(st + 72 * k + 4) for k in range(1, 11)] == [st + 72 * (k - 1) for k in range(1, 11)]
    R["l15rec"] = "10! = 3628800 با ۱۱ سطح فراخوانی؛ هر ناحیه به ناحیهٔ قبلی اشاره می‌کند"
    a, c = run("l15args")
    assert (word(a, c, "MAX"), word(a, c, "POS")) == (10, 3)
    R["l15args"] = "ARR = 5, −2, 7, 10, 0, 3, −8, 10, 4, 6 ⇒ MAX = 10، POS = 3"


if __name__ == "__main__":
    run_programs360()
    for pid in ("sumarr", "gnome"):
        a, c = run(pid)
        for r in a.rows:
            if r["kind"] in ("ins", "dc", "ds"):
                print("%06X %-14s %s" % (r["loc"], r.get("obj", b"").hex().upper(), r["raw"]))
