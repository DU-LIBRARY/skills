"""Assemble per-page translation files into the finished book.

Reads work/pNNN.md (sections: ### Urdu / ### English / ### Notes) and writes:
  out/ahwal-o-athar-20-21-en.md      English translation
  out/ahwal-o-athar-20-21-en.html    styled HTML (input for the PDF)
  out/ahwal-o-athar-20-21-en.pdf     English book PDF (WeasyPrint, styled by book.css)
  out/ahwal-o-athar-20-21-ur.md/.pdf Urdu transcription, for checking the reading
  out/open-notes.md                  unresolved notes left on any page

Usage: python3 build.py [--no-pdf] [--en-only]   (needs WeasyPrint; see book.css)
"""
from __future__ import annotations

import collections
import html
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK, OUT = ROOT / "work", ROOT / "out"
SLUG = "ahwal-o-athar-20-21"

ARABIC_SCRIPT = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
URDU_PERSIAN_LETTERS = re.compile(r"[پچژگکیےہٹڈڑھۃۂ]")
SECTION = re.compile(r"^### (Urdu|English|Notes)\s*$", re.M)

TITLE = "Ahwal o Athar, Kandhla — Issue 20–21 (October 2008 – March 2009)"
SUBTITLE = ("Special issue: Shah Muhammad Ismail Shahid and <em>Taqwiyat al-Iman</em> — "
            "the agitation raised against them, in the mirror of history and fact")
EDITOR = "Compiled by Nur al-Hasan Rashid Kandhlawi · Hazrat Mufti Ilahi Bakhsh Academy, Kandhla"


def sections(text: str) -> dict[str, str]:
    parts = SECTION.split(text)
    out = {}
    for i in range(1, len(parts) - 1, 2):
        out[parts[i]] = parts[i + 1].strip()
    return out


def load_pages() -> list[tuple[int, dict[str, str]]]:
    pages = []
    missing = []
    for n in range(1, 221):
        f = WORK / f"p{n:03d}.md"
        if not f.exists():
            missing.append(n)
            continue
        pages.append((n, sections(f.read_text(encoding="utf-8"))))
    if missing:
        print(f"WARNING: missing pages: {missing}", file=sys.stderr)
    return pages


FN_DEF = re.compile(r"^\[\^([^\]]+)\]:[ \t]*(.*(?:\n(?:    |\t).*)*)", re.M)
FN_REF = re.compile(r"\[\^([^\]]+)\]")


def fn_label(key: str) -> str:
    """Author's notes keep their printed number; translator's notes are labelled Tr."""
    if re.search(r"(?i)(^|[-_])tr\d*$|tr\d+$", key):
        n = re.search(r"(\d+)$", key)
        return f"Tr.{n.group(1)}" if n else "Tr."
    m = re.search(r"(\d+)$", key)
    return m.group(1) if m else key


def md_inline(s: str) -> str:
    """Minimal inline markdown for attribute-free contexts (title page, contents)."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    return s


def page_notes(text: str) -> str:
    """Turn a page's footnotes into real page-bottom footnotes.

    Each note becomes an inline <span class="fn"> placed at its first marker on the
    same printed page (WeasyPrint floats it to the foot of the book page). This issue
    often prints a footnote a page or two away from its marker; such a note has no
    marker on its page, so it is anchored at the end of that page's text with no call
    shown, and the translation's (Tr.) remarks say where it belongs. Further markers
    for the same note, and markers whose note is printed elsewhere, are plain
    superscripts. Translator's notes are labelled Tr.1, Tr.2 ... on each page.
    """
    labels, bodies, order, tr = {}, {}, [], 0
    for m in FN_DEF.finditer(text):
        key, body = m.group(1), re.sub(r"\n(?:    |\t)", " ", m.group(2)).strip()
        if body.startswith("(Tr.)") or fn_label(key).startswith("Tr") or not re.search(r"\d+$", key):
            tr += 1
            labels[key] = f"Tr.{tr}"
            body = re.sub(r"^\(Tr\.\)\s*", "", body)
        else:
            labels[key] = fn_label(key)
        bodies[key] = body
        order.append(key)
    text = FN_DEF.sub("", text).rstrip()
    sup = lambda k: f'<sup class="ref">{labels.get(k, fn_label(k))}</sup>'
    note_ref = lambda m: sup(m.group(1))

    def span(key: str, call: bool) -> str:
        body = FN_REF.sub(note_ref, bodies[key])
        cls = "fn" if call else "fn nocall"
        tr_cls = " trn" if labels[key].startswith("Tr") else ""
        return f'<span class="{cls}{tr_cls}" data-label="{labels[key]}">{body}</span>'

    placed = set()

    def ref(m: re.Match) -> str:
        k = m.group(1)
        if k in bodies and k not in placed:
            placed.add(k)
            return span(k, True)
        return sup(k)
    text = FN_REF.sub(ref, text)
    rest = "".join(span(k, False) for k in order if k not in placed)
    if rest:
        last = text.rsplit("\n\n", 1)[-1].lstrip()
        joinable = last and not last.startswith(("|", "#", ">", "[p.", "[PDF p.", "<"))
        text += rest if joinable else "\n\n" + rest
    return text


PAGEMARK = re.compile(r"^\[(PDF )?p\. ([0-9a-zA-Z]+)\]$")


def inline_pagemarks(md: str) -> str:
    """Fold [p. N] marker lines into the text as small inline markers.

    A sentence that runs over the page break is rejoined into one paragraph with the
    marker at the break; otherwise the marker opens the next paragraph.
    """
    blocks = md.split("\n\n")
    out: list[str] = []
    pending = None
    for b in blocks:
        st = b.strip()
        if not st:
            continue
        m = PAGEMARK.match(st)
        lead = re.match(r"^\[(PDF )?p\. ([0-9a-zA-Z]+)\]\s+(\S.*)$", st, re.S)
        if lead and not m:
            pending = (lead.group(1) or "") + "p. " + lead.group(2)
            st = b = lead.group(3)
        if m:
            pending = (m.group(1) or "") + "p. " + m.group(2)
            continue
        if pending and st.startswith("#"):
            out.append(b)  # the marker opens the paragraph after the heading
            continue
        if pending:
            mark = f'<span class="pm">{pending}</span>'
            prose = not st.startswith(("|", "#", ">", "<", ":::", "- ", "* ")) and not re.match(r"\d+\. ", st)
            prev = out[-1].rstrip() if out else ""
            prev_prose = prev and (prev.lstrip().startswith("<span") or not prev.lstrip().startswith(("|", "#", ">", "<", ":::")))
            if prose and prev_prose and re.match(r"^[a-z(“‘\"']?[a-z]", st) and not re.search(r"[.?!:;”\"]\)?(</span>)*$", prev):
                out[-1] = prev + f" {mark} " + st
            elif prose:
                out.append(mark + " " + st)
            else:
                out.append(f'<p class="pm-line">{mark}</p>')
                out.append(b)
            pending = None
        else:
            out.append(b)
    return "\n\n".join(out)


def check_footnotes(md: str) -> list[str]:
    problems = []
    refs = re.findall(r"\[\^([^\]]+)\](?!:)", md)
    defs = re.findall(r"^\[\^([^\]]+)\]:", md, re.M)
    dup = [k for k, c in collections.Counter(defs).items() if c > 1]
    if dup:
        problems.append(f"duplicate footnote definitions: {dup}")
    undefined = sorted(set(refs) - set(defs))
    if undefined:
        problems.append(f"footnote references without text: {undefined}")
    unused = sorted(set(defs) - set(refs))
    if unused:
        problems.append(f"footnote texts never referenced: {unused}")
    return problems


def mark_rtl(fragment: str) -> str:
    """Give block elements that are mostly Arabic-script text dir=rtl and a font class."""
    def fix(m: re.Match) -> str:
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        text = re.sub(r'<span class="fn[^"]*"[^>]*>.*?</span>', "", inner, flags=re.S)
        text = re.sub(r"<[^>]+>", "", html.unescape(text))
        letters = [c for c in text if c.isalpha()]
        if not letters:
            return m.group(0)
        share = sum(bool(ARABIC_SCRIPT.match(c)) for c in letters) / len(letters)
        if share < 0.6:
            return m.group(0)
        cls = "nastaliq" if URDU_PERSIAN_LETTERS.search(text) else "naskh"
        return f'<{tag}{attrs} dir="rtl" class="{cls}">{inner}</{tag}>'
    return re.sub(r"<(p|li|td|th|h[1-6])((?:\s[^>]*)?)>(.*?)</\1>", fix, fragment, flags=re.S)


URDU_CSS = """
@page { size: A4; }
body { font-family: 'Noto Nastaliq Urdu', 'Noto Naskh Arabic', serif; font-size: 13pt; line-height: 2.3; }
h1 { font-size: 20pt; } p { margin: 0 0 8pt; }
table { border-collapse: collapse; width: 100%; } td, th { border: 1px solid #b8b8b8; padding: 3pt 6pt; }
.naskh { font-family: 'Amiri', 'Noto Naskh Arabic', serif; }
"""

BOOK_CSS = (ROOT / "book.css").read_text(encoding="utf-8") if (ROOT / "book.css").exists() else ""


def pandoc_html(md: str) -> str:
    return subprocess.run(["pandoc", "-f", "markdown-yaml_metadata_block-fancy_lists", "-t", "html5"],
                          input=md, check=True, capture_output=True, text=True).stdout


def short_title(t: str, n: int = 58) -> str:
    t = re.sub(r"\s*\((Allah have mercy on him|may Allah[^)]*)\)", "", t)
    t = re.sub(r"\s*\[[^\]]*\]", "", t).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def chapters(frag: str) -> tuple[str, list[tuple[str, str]]]:
    """Merge runs of consecutive <h2> into one title, give each an id, data-short and class."""
    frag = re.sub(r"</h2>\s*<h2[^>]*>", "<br>", frag)
    toc: list[tuple[str, str]] = []

    def fix(m: re.Match) -> str:
        inner = m.group(2)
        plain = re.sub(r"<[^>]+>", " ", inner.replace("<br>", " · "))
        plain = re.sub(r"\s+", " ", html.unescape(plain)).replace(" · and · ", ", and ").strip()
        cid = f"ch{len(toc) + 1}"
        toc.append((cid, inner.replace("<br>and<br>", ", and ").replace("<br>", " — ")))
        return (f'<h2 id="{cid}" data-short="{html.escape(short_title(plain))}" '
                f'data-title="{html.escape(plain)}">{inner}</h2>')
    frag = re.sub(r"<h2([^>]*)>(.*?)</h2>", fix, frag, flags=re.S)
    return frag, toc


def title_page(cover: str) -> str:
    band = re.search(r"\[Vertical band[^\]]*\]\s*(.+)", cover)
    special = md_inline(re.sub(r"^Special issue:\s*", "", band.group(1).strip())) if band else ""
    return f"""
<section class="titlepage">
  <p class="tp-kicker">A Religious, Scholarly, Research, Historical and Biographical Journal · Quarterly</p>
  <p class="tp-urdu" dir="rtl" lang="ur">احوال و آثار</p>
  <h1 class="tp-title">Ahwal o Athar</h1>
  <p class="tp-issue">Issue 20–21 · October 2008 – March 2009</p>
  <div class="tp-rule"></div>
  <p class="tp-special-label">Special Issue</p>
  <p class="tp-special">{special}</p>
  <div class="tp-rule"></div>
  <p class="tp-by">Compiled by</p>
  <p class="tp-name">Nur al-Hasan Rashid Kandhlawi</p>
  <div class="tp-foot">
    <p>Hazrat Mufti Ilahi Bakhsh Academy<br>Mulwiyan, Kandhla, District Muzaffarnagar (U.P.), India</p>
    <p class="tp-tr">Translated from the Urdu</p>
  </div>
</section>"""


def contents_page(toc: list[tuple[str, str]]) -> str:
    rows = "\n".join(f'<li><a href="#{cid}">{t}</a></li>' for cid, t in toc)
    return f'<section class="contents"><h2 class="nobook">Contents</h2><ul class="toc">' \
           f'<li><a href="#translators-note">Translator’s Note</a></li>\n{rows}</ul></section>'


def build_book(pages: list[tuple[int, dict[str, str]]], html_path: Path) -> None:
    cover = pages[0][1].get("English", "")
    body_pages = [page_notes(s.get("English", f"[PDF p. {n}: English missing]")) for n, s in pages[1:]]
    body_md = inline_pagemarks("\n\n".join(body_pages))
    preface = (ROOT / "PREFACE.md").read_text(encoding="utf-8")
    preface = preface.replace("## Translator's note", "## Translator’s Note {#translators-note .nobook-run}", 1)

    pre_html = pandoc_html(preface)
    body_html = mark_rtl(pandoc_html(body_md))
    # Editorial lines wholly in brackets ([image: …], [blank page], [Boxed text …]).
    body_html = re.sub(r'<p>(\[(?![p.\s]|PDF p)[^\]<]*\][^<]{0,4})</p>', r'<p class="editorial">\1</p>', body_html)
    body_html, toc = chapters(body_html)
    # WeasyPrint keeps source line breaks inside floated footnotes; put each on one line.
    body_html = re.sub(r"[ \t]*\n[ \t]*", " ", body_html)
    # Any [p. N] marker still inside running text.
    body_html = re.sub(r"\[(PDF )?p\.[\s\u00a0]([0-9a-zA-Z]+)\]", r'<span class="pm">\1p. \2</span>', body_html)
    body_html = re.sub(r"<colgroup>.*?</colgroup>", "", body_html, flags=re.S)
    body_html = re.sub(r"<table(?: style=\"[^\"]*\")?>((?:(?!</table>).)*?dir=\"rtl\")", r'<table class="rtl-table">\1', body_html, flags=re.S)
    body_html = re.sub(r'<h3([^>]*)>(\(\d+\))</h3>', r'<h3\1 class="num">\2</h3>', body_html)
    body_html = re.sub(r"<table>(\s*<thead>\s*<tr[^>]*>\s*<th[^>]*>No\.)", r'<table class="toc-table">\1', body_html)
    pre_html = re.sub(r'<h2 id="translators-note"[^>]*>', '<h2 id="translators-note" data-short="Translator’s Note">', pre_html)

    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(TITLE)}</title>'
           f'<style>{BOOK_CSS}</style></head><body>'
           f'{title_page(cover)}{contents_page(toc)}<section class="front">{pre_html}</section>'
           f'<section class="main">{body_html}</section></body></html>')
    html_path.write_text(doc, encoding="utf-8")


def weasy_pdf(html_path: Path, pdf_path: Path) -> None:
    py = os.environ.get("WEASY_PYTHON", "/home/user/kutub-tools/.venv/bin/python" if Path("/home/user/kutub-tools/.venv/bin/python").exists() else sys.executable)
    subprocess.run([py, "-c", "import sys,weasyprint;weasyprint.HTML(sys.argv[1]).write_pdf(sys.argv[2])",
                    str(html_path), str(pdf_path)], check=True)


def chromium_pdf(html_path: Path, pdf_path: Path) -> None:
    js = (
        "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
        "const p=await b.newPage();await p.goto('file://'+process.argv[1],{waitUntil:'networkidle'});"
        "await p.pdf({path:process.argv[2],format:'A4',printBackground:true,displayHeaderFooter:true,"
        "headerTemplate:'<span></span>',footerTemplate:'<div style=\"font-size:8pt;width:100%;text-align:center\">"
        "<span class=pageNumber></span></div>',margin:{top:'22mm',bottom:'24mm',left:'22mm',right:'22mm'}});"
        "await b.close();})();"
    )
    subprocess.run(["node", "-e", js, str(html_path), str(pdf_path)], check=True)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    pages = load_pages()

    en = "\n\n".join(s.get("English", f"[PDF p. {n}: English missing]") for n, s in pages)
    ur = "\n\n".join(f"**[PDF p. {n}]**\n\n" + s.get("Urdu", "[missing]") for n, s in pages)
    notes = "\n\n".join(f"## PDF p. {n}\n\n{s['Notes']}" for n, s in pages
                        if s.get("Notes") and s["Notes"].strip().lower().rstrip(".") not in {"none", "-", ""})

    ur_md = OUT / f"{SLUG}-ur.md"
    (OUT / f"{SLUG}-en.md").write_text(f"# {TITLE}\n\n{en}\n", encoding="utf-8")
    ur_md.write_text(f"# احوال و آثار، شمارہ ۲۰–۲۱ — اردو متن (پڑھائی کی جانچ کے لیے)\n\n{ur}\n", encoding="utf-8")
    (OUT / "open-notes.md").write_text(f"# Open notes left on pages\n\n{notes or 'None.'}\n", encoding="utf-8")
    print(f"pages: {len(pages)}  English words: {len(re.findall(r'[A-Za-z]+', en))}")

    build_book(pages, OUT / f"{SLUG}-en.html")
    ur_html = mark_rtl(pandoc_html(ur_md.read_text(encoding="utf-8")))
    (OUT / f"{SLUG}-ur.html").write_text(
        f'<!doctype html><html lang="ur" dir="rtl"><head><meta charset="utf-8"><title>Urdu transcription</title>'
        f"<style>{URDU_CSS}</style></head><body>{ur_html}</body></html>", encoding="utf-8")

    if "--no-pdf" not in sys.argv:
        weasy_pdf(OUT / f"{SLUG}-en.html", OUT / f"{SLUG}-en.pdf")
        if "--en-only" not in sys.argv:
            chromium_pdf(OUT / f"{SLUG}-ur.html", OUT / f"{SLUG}-ur.pdf")
    print("done:", *sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
