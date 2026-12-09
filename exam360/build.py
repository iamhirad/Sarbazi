#!/usr/bin/env python3
"""Build the two IBM 360 exam documents (sessions 6-15):

    handbook/*.html -> IBM360_Exam_Review_Handbook.html -> ../IBM360_Exam_Review_Handbook.pdf
    cheat/*.html    -> IBM360_Exam_Cheat_Sheet.html     -> ../IBM360_Exam_Cheat_Sheet.pdf

Usage:  python3 build.py [handbook|cheat] ...      (no argument: both)

Every page number in a TOC, index or {{pg:id}} reference comes from the PDF itself (two passes, named destinations).
Machine code, listings and traces come from the verified assembler/simulator in ../patterns/verify.
"""
import html
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(REPO / "patterns" / "verify"))

_spec = importlib.util.spec_from_file_location("jozveh_build", REPO / "jozveh" / "build.py")
jb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jb)            # booklet helpers: <asm> tables, {{asm360:..}}, {{fig:..}}, wrap_ltr

import gen  # noqa: E402
import programs360  # noqa: E402
import exam360_progs  # noqa: E402

programs360.P360.update(exam360_progs.EP)   # {{asm360:x..}} works for the exam-only programs too

fa = gen.fa

DOCS = {
    "handbook": dict(src=ROOT / "handbook", css="handbook.css", name="IBM360_Exam_Review_Handbook",
                     title="زبان و ساختار کامپیوتر — مرور جامع اسمبلی IBM360 | جلسات ۶ تا ۱۵", chapter="فصل"),
    "cheat": dict(src=ROOT / "cheat", css="cheat.css", name="IBM360_Exam_Cheat_Sheet",
                  title="IBM360 Exam Cheat Sheet | مرجع سریع و کامل جلسات ۶–۱۵", chapter="بخش"),
}

HEAD = re.compile(r'<h1 class="chapter"((?: data-[a-z]+="[^"]*")*)>(.*?)</h1>|<h2( id="[^"]*")?>(.*?)</h2>|<h3( id="[^"]*")?>(.*?)</h3>', re.S)


def attr(s, name):
    mt = re.search(rf'data-{name}="([^"]*)"', s or "")
    return mt.group(1) if mt else None


def strip_tags(s):
    return re.sub("<[^>]+>", "", s)


def number_headings(body, chapter_word, idp):
    """Number h1.chapter / h2 / h3 in document order and return (body, toc).
    h1.chapter attributes: data-label (shown label, e.g. "جلسهٔ ۶"), data-prefix (section prefix, e.g. "۶"),
    data-id (anchor id).  Without data-label the chapter gets "<chapter_word> n"."""
    toc = []
    st = {"ch": 0, "sec": 0, "sub": 0, "prefix": "", "hid": ""}

    def number(mt):
        if mt.group(2) is not None:
            attrs, title = mt.group(1), mt.group(2)
            st["ch"] += 1
            st["sec"] = st["sub"] = 0
            label = attr(attrs, "label") or f"{chapter_word} {fa(st['ch'])}"
            st["prefix"] = attr(attrs, "prefix") or fa(st["ch"])
            hid = attr(attrs, "id") or f"{idp}ch{st['ch']}"
            st["hid"] = hid
            toc.append((1, hid, f"{label}: {strip_tags(title)}"))
            return f'<h1 class="chapter" id="{hid}"><span class="num">{label}</span>{title}</h1>'
        if mt.group(4) is not None:
            st["sec"] += 1
            st["sub"] = 0
            own = re.search(r'id="([^"]*)"', mt.group(3) or "")
            hid = own.group(1) if own else f"{st['hid']}-s{st['sec']}"
            num = f"{st['prefix']}-{fa(st['sec'])}"
            toc.append((2, hid, f"{num}  {strip_tags(mt.group(4))}"))
            return f'<h2 id="{hid}"><span class="sn">{num}</span>{mt.group(4)}</h2>'
        st["sub"] += 1
        own = re.search(r'id="([^"]*)"', mt.group(5) or "")
        hid = own.group(1) if own else f"{st['hid']}-s{st['sec']}-{st['sub']}"
        num = f"{st['prefix']}-{fa(st['sec'])}-{fa(st['sub'])}"
        toc.append((3, hid, f"{num}  {strip_tags(mt.group(6))}"))
        return f'<h3 id="{hid}"><span class="sn">{num}</span>{mt.group(6)}</h3>'

    return HEAD.sub(number, body), toc


SLIDES = {6: 20, 7: 20, 8: 54, 9: 12, 10: 22, 11: 37, 12: 39, 13: 50, 14: 21, 15: 20}   # printed slides per session
_FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
_COV = re.compile(r'<h1 class="chapter" id="([^"]*)"|<h2 id="[^"]*"><span class="sn">([^<]+)</span>'
                  r'|<span class="src">\[ج([۰-۹]+) اس([۰-۹]+)(?:-([۰-۹]+))?'
                  r'|اسلاید(?:‌?های)? ([۰-۹]+)(?: (?:تا|و) ([۰-۹]+))?|اس([۰-۹]+)(?:-([۰-۹]+))?')


def coverage_html(body):
    """Slide coverage map: for every session, which handbook section first covers each printed slide.  Slides are found
    from the citation spans and from the slide numbers written in tables and text of the chapter of that session."""
    first, ses, sec = {}, None, None
    n = lambda v: int(v.translate(_FA))
    for mt in _COV.finditer(body):
        if mt.group(1) is not None:
            hid = mt.group(1)
            ses = int(hid[1:]) if re.fullmatch(r"s\d+", hid) else None
            sec = None
            continue
        if mt.group(2) is not None:
            sec = mt.group(2)
            continue
        if sec is None:
            continue
        if mt.group(3) is not None:
            s, a, b = n(mt.group(3)), n(mt.group(4)), n(mt.group(5) or mt.group(4))
        elif ses is None:
            continue
        elif mt.group(6) is not None:
            s, a, b = ses, n(mt.group(6)), n(mt.group(7) or mt.group(6))
        else:
            s, a, b = ses, n(mt.group(8)), n(mt.group(9) or mt.group(8))
        if s in SLIDES:
            for k in range(a, min(b, SLIDES[s]) + 1):
                # the chapter of the same session wins over a citation from another chapter
                if (s, k) not in first or (s == ses and first[(s, k)][1] != s):
                    first[(s, k)] = (sec, ses)
    rows = []
    total = covered = 0
    for s, cnt in SLIDES.items():
        groups, cur = [], None
        for k in range(2, cnt):                       # slide 1 = title, the last one = "End of Slides"
            v = first.get((s, k), (None,))[0]
            if cur and cur[2] == v and cur[1] == k - 1:
                cur[1] = k
            else:
                cur = [k, k, v]
                groups.append(cur)
        missing = [g for g in groups if g[2] is None]
        total += cnt - 2
        covered += sum(g[1] - g[0] + 1 for g in groups if g[2])
        cells = "، ".join(f'<span class="cv">{fa(a) if a == b else fa(a) + "–" + fa(b)} ⇐ {v}</span>' for a, b, v in groups if v)
        miss = "، ".join(fa(a) if a == b else f"{fa(a)}–{fa(b)}" for a, b, _ in missing) or "—"
        rows.append(f'<tr><td class="mo">{fa(s)}</td><td class="mo">{fa(cnt)}</td><td class="fa cvl">{cells}</td><td class="fa">{miss}</td></tr>')
    head = "<tr><th>جلسه</th><th>اسلایدها</th><th>اسلاید ⇐ بخش جزوه (نخستین جای پوشش)</th><th>بدون پوشش</th></tr>"
    note = (f'<p class="tcap">اسلاید ۱ (عنوان) و اسلاید آخر («End of Slides») هر جلسه شمرده نشده‌اند. '
            f'پوشش: {fa(covered)} از {fa(total)} اسلاید.</p>')
    return f'<table class="lt full covmap"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>{note}', covered, total


_DISC = re.compile(r'<h1 class="chapter" id="([^"]*)"|<h2 id="[^"]*"><span class="sn">([^<]+)</span>'
                   r'|<div class="box disc"><span class="t">(.*?)</span>\s*<div class="dp"><span class="k">اسلاید</span><span>(.*?)</span>\s*'
                   r'<span class="k">درست</span><span>(.*?)</span>\s*<span class="k">در امتحان</span><span>(.*?)</span></div></div>', re.S)
_SRC = re.compile(r'<span class="src">[^<]*</span>')
_LVL = re.compile(r'\s*<span class="lvl (\w+)">[^<]*</span>')


def errata_html(body):
    """Collect every three-part discrepancy box of the session chapters into one table (the boxes get anchors), so the
    summary table can never disagree with the chapters."""
    rows, st = [], {"ses": None, "sec": ""}

    def visit(mt):
        if mt.group(1) is not None:
            st["ses"] = mt.group(1) if re.fullmatch(r"s\d+", mt.group(1)) else None
            return mt.group(0)
        if mt.group(2) is not None:
            st["sec"] = mt.group(2)
            return mt.group(0)
        if st["ses"] is None:
            return mt.group(0)
        k = len(rows) + 1
        title, slide, right, exam = mt.group(3, 4, 5, 6)
        cites = " ".join(_SRC.findall(slide))
        slide = _SRC.sub("", slide).strip()
        lv = _LVL.search(right)
        level = f'<span class="lvl {lv.group(1)}">{lv.group(0).split(">", 1)[1].split("<")[0]}</span>' if lv else ""
        right = _LVL.sub("", right).strip()
        rows.append(f'<tr><td class="c1">{cites}<br><span class="n">{fa(k)}</span></td><td>{slide}</td><td class="c3">{title}</td>'
                    f'<td>{right}<div class="ex"><b>در امتحان:</b> {exam}</div></td>'
                    f'<td class="c5">{level}<br>بخش <span class="m">{st["sec"]}</span><br>ص {{{{pg:disc{k}}}}}</td></tr>')
        return mt.group(0).replace('<div class="box disc">', f'<div class="box disc" id="disc{k}">', 1)

    body = _DISC.sub(visit, body)
    head = ("<tr><th>جلسه/اسلاید</th><th>عبارت اصلی</th><th>مسئله</th><th>نتیجهٔ صحیح / شرط</th>"
            "<th>منبع / سطح اطمینان</th></tr>")
    table = f'<table class="errata"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'
    return body, table, len(rows)


_QA = {}


def qa_numbers():
    """Counts for the QA appendix, computed by running the checks (once per build)."""
    if not _QA:
        import exam360_checks
        _QA["checks"] = len(set(exam360_checks.run_exam360_checks(False)))
        _QA["progs"] = len(programs360.run_programs360(False))
        _QA["eprogs"] = len(exam360_progs.run_exam_programs(False) or {})
    return _QA


def toc_html(toc, pages, levels=(1, 2)):
    items = []
    for lvl, hid, title in toc:
        if lvl not in levels:
            continue
        pg = fa(pages.get(hid, "")) if pages else "۰۰"
        items.append(f'<li class="l{lvl}"><a href="#{hid}">{html.escape(title)}</a>'
                     f'<span class="dots"></span><a class="pg" href="#{hid}">{pg}</a></li>')
    return '<ul class="tocl">' + "".join(items) + "</ul>"


# ------------------------------------------------------------------ bidi: isolate Latin/number runs inside Persian text
_PH = {"<sup>": "", "</sup>": "", "<sub>": "", "</sub>": ""}
_MID = "[^؀-ۿ‌-‏⇐⇒«»—]"
_RUN = re.compile("[A-Za-z0-9\\[(−\\-+='@*]" + _MID + "*[A-Za-z0-9\\])'∞%]|[A-Za-z0-9]")


def _iso(run):
    """One run -> an LTR isolate; a run with an unmatched parenthesis is split there and each side handled again."""
    if run.isdigit():
        return html.escape(run, quote=False)
    if run.count("") != run.count("") or run.count("") != run.count(""):
        return html.escape(run, quote=False)
    stack, k = [], None
    for i, ch in enumerate(run):
        if ch == "(":
            stack.append(i)
        elif ch == ")":
            if stack:
                stack.pop()
            else:
                k = i
                break
    if k is None and stack:
        k = stack[0]
    if k is None:
        return '<span class="lr">' + html.escape(run, quote=False) + "</span>"
    return _wrap_plain(run[:k]) + run[k] + _wrap_plain(run[k + 1:])


def _wrap_plain(t):
    out, pos = [], 0
    for mt in _RUN.finditer(t):
        out.append(html.escape(t[pos:mt.start()], quote=False) + _iso(mt.group()))
        pos = mt.end()
    out.append(html.escape(t[pos:], quote=False))
    return "".join(out)


def _wrap_text(t):
    return _wrap_plain(html.unescape(t))


def bidi_isolate(body):
    """In right-to-left text, a run such as  R4 = −500  or  F7, 07  is reordered by the bidi algorithm (minus signs jump to the
    other side, lists come out backwards).  Every Latin/number run outside code becomes an LTR isolate, as in the booklet."""
    for k, v in _PH.items():
        body = body.replace(k, v)
    parts = re.split(r"(<[^>]+>)", body)
    skip = 0
    for i, p in enumerate(parts):
        if p.startswith("<"):
            tag = re.match(r"</?(\w+)", p)
            if tag and tag.group(1).lower() in ("style", "script", "pre"):
                skip += -1 if p.startswith("</") else 1
            continue
        if p and not skip:
            parts[i] = _wrap_text(p)
    body = "".join(parts)
    for k, v in _PH.items():
        body = body.replace(v, k)
    return body


def build_html(doc, pages=None):
    d = DOCS[doc]
    parts = sorted(d["src"].glob("*.html"))
    body = "\n".join(p.read_text(encoding="utf-8") for p in parts)
    gen.ENC_LOG.clear()
    body = gen.expand(body, pages)
    body = re.sub(r"<asm([^>]*)>(.*?)</asm>", jb.asm_block, body, flags=re.S)
    body = re.sub(r"\{\{asm360:(\w+)\}\}", jb.asm360, body)
    body = re.sub(r"\{\{fig:(.*?)\}\}", jb.fig_sub, body, flags=re.S)
    # "A ⇐ B" in Persian text means A gives B.  When A and B are both Latin (F7 ⇐ 07) the bidi algorithm joins them into one
    # LTR run and the arrow ends up pointing at A; right-to-left marks around the arrow keep A on the right.
    body = body.replace("⇐", "‏⇐‏")
    body, toc = number_headings(body, d["chapter"], "")
    body = body.replace("<!--TOC-->", toc_html(toc, pages))
    body = body.replace("<!--TOC3-->", toc_html(toc, pages, (1, 2, 3)))
    if "<!--COVER-->" in body:
        cov, covered, total = coverage_html(body)
        body = body.replace("<!--COVER-->", cov)
        print(f"slide coverage: {covered}/{total}")
    if "<!--QA-->" in body:
        q = qa_numbers()
        bad = [e for e in gen.ENC_LOG if e[1].replace(" ", "").upper() != e[2]]
        body = (body.replace("<!--QA:enc-->", fa(len(gen.ENC_LOG))).replace("<!--QA:encbad-->", fa(len(bad)))
                .replace("<!--QA:checks-->", fa(q["checks"])).replace("<!--QA:progs-->", fa(q["progs"] + q["eprogs"])))
        if bad:
            print("encoding mismatches:", bad)
    if "<!--ERRATA-->" in body:
        body, table, n = errata_html(body)
        body = body.replace("<!--ERRATA-->", table)
        print(f"discrepancy table: {n} rows")
    # {{pg:id}} -> page number of an anchor (a link, so the PDF keeps a named destination for it)
    body = re.sub(r"\{\{pg:([\w-]+)\}\}",
                  lambda mt: f'<a class="pgref" href="#{mt.group(1)}">{fa(pages.get(mt.group(1), "")) if pages else "۰۰"}</a>',
                  body)
    body = bidi_isolate(body)
    out = ROOT / f'{d["name"]}.html'
    page = ('<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">'
            f'<title>{html.escape(d["title"])}</title>'
            f'<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="{d["css"]}"></head>'
            f"<body>{body}</body></html>")
    out.write_text(page, encoding="utf-8")
    ids = sorted(set(re.findall(r'href="#([^"]+)"', body)))
    missing = [i for i in ids if f'id="{i}"' not in body]
    if missing:
        print("WARNING: links without a target:", missing[:20])
    return out, ids


def render(html_path, pdf_path):
    subprocess.run(["node", str(REPO / "jozveh" / "render.js"), str(html_path), str(pdf_path)], check=True)


def build(doc):
    d = DOCS[doc]
    out, ids = build_html(doc)
    tmp = ROOT / f"_pass1_{doc}.pdf"
    render(out, tmp)
    pages = jb.page_numbers(tmp, ids)
    out, ids2 = build_html(doc, pages)
    render(out, tmp)                     # second layout: page numbers may shift the text by a line
    pages2 = jb.page_numbers(tmp, ids2)
    if pages2 != pages:
        out, _ = build_html(doc, pages2)
    pdf = REPO / f'{d["name"]}.pdf'
    render(out, pdf)
    tmp.unlink(missing_ok=True)
    nomiss = [i for i in ids2 if i not in pages2]
    if nomiss:
        print("WARNING: no page for", nomiss[:20])
    from pypdf import PdfReader
    print("built", pdf.name, len(PdfReader(str(pdf)).pages), "pages")


if __name__ == "__main__":
    for doc in sys.argv[1:] or list(DOCS):
        build(doc)
