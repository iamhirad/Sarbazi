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
