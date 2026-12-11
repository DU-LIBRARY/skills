"""Assemble per-page translation files into the finished book.

Reads work/pNNN.md (sections: ### Urdu / ### English / ### Notes) and writes:
  out/ahwal-o-athar-20-21-en.md      English translation
  out/ahwal-o-athar-20-21-en.html    styled HTML (input for the PDF)
  out/ahwal-o-athar-20-21-en.pdf     English PDF (Chromium)
  out/ahwal-o-athar-20-21-ur.md/.pdf Urdu transcription, for checking the reading
  out/open-notes.md                  unresolved notes left on any page

Usage: python3 build.py [--no-pdf]
"""
from __future__ import annotations

import collections
import html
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


def page_notes(text: str) -> str:
    """Footnotes are shown at the bottom of the page where they are printed.

    This issue often prints a footnote a page or two away from its marker, so markers
    and notes are not linked; both carry the printed number, and the translation's
    (Tr.) remarks say where a displaced note belongs. Translator's notes (text starting
    "(Tr.)" or a Tr-style key) are labelled Tr.1, Tr.2 ... on each page.
    """
    labels, defs, tr = {}, [], 0
    for m in FN_DEF.finditer(text):
        key, body = m.group(1), re.sub(r"\n(?:    |\t)", " ", m.group(2)).strip()
        if body.startswith("(Tr.)") or fn_label(key).startswith("Tr") or not re.search(r"\d+$", key):
            tr += 1
            labels[key] = f"Tr.{tr}"
            body = re.sub(r"^\(Tr\.\)\s*", "", body)
        else:
            labels[key] = fn_label(key)
        defs.append((labels[key], body))
    ref = lambda m: f"^({labels.get(m.group(1), fn_label(m.group(1)))})^"
    defs = [f"({lab}) " + FN_REF.sub(ref, body) for lab, body in defs]
    text = FN_DEF.sub("", text)
    text = FN_REF.sub(ref, text).rstrip()
    if defs:
        text += "\n\n::: {.footnotes}\n" + "\n\n".join(defs) + "\n:::\n"
    return text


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
        text = re.sub(r"<[^>]+>", "", html.unescape(inner))
        letters = [c for c in text if c.isalpha()]
        if not letters:
            return m.group(0)
        share = sum(bool(ARABIC_SCRIPT.match(c)) for c in letters) / len(letters)
        if share < 0.6:
            return m.group(0)
        cls = "nastaliq" if URDU_PERSIAN_LETTERS.search(text) else "naskh"
        return f'<{tag}{attrs} dir="rtl" class="{cls}">{inner}</{tag}>'
    return re.sub(r"<(p|li|td|th|h[1-6])((?:\s[^>]*)?)>(.*?)</\1>", fix, fragment, flags=re.S)


CSS = """
@page { size: A4; }
body { font-family: 'Noto Serif', 'DejaVu Serif', serif; font-size: 11.5pt; line-height: 1.62; color: #1a1a1a;
       text-align: justify; hyphens: auto; }
h1 { font-size: 21pt; line-height: 1.3; margin: 0 0 10pt; }
h2 { font-size: 16pt; line-height: 1.3; margin: 26pt 0 8pt; color: #12324f; page-break-after: avoid; }
h3 { font-size: 13pt; margin: 18pt 0 6pt; color: #12324f; page-break-after: avoid; }
p { margin: 0 0 8pt; }
.titlepage { text-align: center; margin-top: 55mm; page-break-after: always; }
.titlepage h1 { font-size: 24pt; color: #12324f; }
.titlepage p { font-size: 12.5pt; text-align: center; margin-bottom: 12pt; }
.nastaliq { font-family: 'Noto Nastaliq Urdu', 'Noto Naskh Arabic', serif; line-height: 2.4; font-size: 13pt;
            text-align: right; }
.naskh { font-family: 'Amiri', 'Noto Naskh Arabic', serif; line-height: 2.0; font-size: 14pt; text-align: right; }
blockquote { margin: 10pt 22pt; color: #2a2a2a; }
table { border-collapse: collapse; width: 100%; font-size: 10.5pt; margin: 8pt 0 12pt; text-align: left; }
td, th { border: 1px solid #b8b8b8; padding: 3pt 6pt; vertical-align: top; }
.footnotes { font-size: 9.5pt; line-height: 1.45; color: #333; border-top: 1px solid #c8c8c8;
             margin: 10pt 0 14pt; padding-top: 6pt; text-align: left; }
.footnotes p { margin: 0 0 4pt; }
.pagemark { display: block; color: #8a8a8a; font-size: 8.5pt; font-family: 'Noto Sans', sans-serif;
            margin: 14pt 0 4pt; letter-spacing: 0.04em; }
sup { font-size: 7.5pt; line-height: 0; }
"""


def build_html(md_path: Path, html_path: Path, title: str, front: str = "", rtl_doc: bool = False) -> None:
    frag = subprocess.run(["pandoc", "-f", "markdown-yaml_metadata_block-fancy_lists", "-t", "html5", str(md_path)],
                          check=True, capture_output=True, text=True).stdout
    frag = mark_rtl(frag)
    frag = re.sub(r"\[(PDF )?p\. ([0-9a-zA-Z]+)\]", r'<span class="pagemark">[\1p. \2]</span>', frag)
    dir_attr = ' dir="rtl"' if rtl_doc else ""
    html_path.write_text(
        f'<!doctype html><html lang="{"ur" if rtl_doc else "en"}"{dir_attr}><head><meta charset="utf-8">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>{front}{frag}</body></html>",
        encoding="utf-8")


def to_pdf(html_path: Path, pdf_path: Path) -> None:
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

    en = "\n\n".join(page_notes(s.get("English", f"[PDF p. {n}: English missing]")) for n, s in pages)
    ur = "\n\n".join(f"**[PDF p. {n}]**\n\n" + s.get("Urdu", "[missing]") for n, s in pages)
    notes = "\n\n".join(f"## PDF p. {n}\n\n{s['Notes']}" for n, s in pages
                        if s.get("Notes") and s["Notes"].strip().lower().rstrip(".") not in {"none", "-", ""})

    en_md, ur_md = OUT / f"{SLUG}-en.md", OUT / f"{SLUG}-ur.md"
    en_md.write_text(f"# {TITLE}\n\n{en}\n", encoding="utf-8")
    ur_md.write_text(f"# احوال و آثار، شمارہ ۲۰–۲۱ — اردو متن (پڑھائی کی جانچ کے لیے)\n\n{ur}\n", encoding="utf-8")
    (OUT / "open-notes.md").write_text(f"# Open notes left on pages\n\n{notes or 'None.'}\n", encoding="utf-8")


    words = len(re.findall(r"[A-Za-z]+", en))
    print(f"pages: {len(pages)}  English words: {words}")

    front = f'<div class="titlepage"><h1>{html.escape(TITLE)}</h1><p>{SUBTITLE}</p><p>{EDITOR}</p>' \
            '<p style="margin-top:30mm;font-size:10pt">English translation. Page markers [p. N] give the ' \
            'printed page numbers of the Urdu original.</p></div>'
    body_md = OUT / f".{SLUG}-en-body.md"
    preface = (ROOT / "PREFACE.md").read_text(encoding="utf-8") if (ROOT / "PREFACE.md").exists() else ""
    body_md.write_text(preface + '\n\n<div style="page-break-after: always"></div>\n\n' + en, encoding="utf-8")
    build_html(body_md, OUT / f"{SLUG}-en.html", TITLE, front)
    build_html(ur_md, OUT / f"{SLUG}-ur.html", "Urdu transcription", rtl_doc=True)
    body_md.unlink()


    if "--no-pdf" not in sys.argv:
        to_pdf(OUT / f"{SLUG}-en.html", OUT / f"{SLUG}-en.pdf")
        to_pdf(OUT / f"{SLUG}-ur.html", OUT / f"{SLUG}-ur.pdf")
    print("done:", *sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
