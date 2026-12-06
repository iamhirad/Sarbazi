"""Solved IBM 360 programs used in the notes (chapters 6-10), the catalog and the patterns sheet, with tests."""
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
    if verbose:
        print("IBM360 programs verified:", ", ".join(R))
    return R


if __name__ == "__main__":
    run_programs360()
    for pid in ("sumarr", "gnome"):
        a, c = run(pid)
        for r in a.rows:
            if r["kind"] in ("ins", "dc", "ds"):
                print("%06X %-14s %s" % (r["loc"], r.get("obj", b"").hex().upper(), r["raw"]))
