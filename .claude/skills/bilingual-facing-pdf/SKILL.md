---
name: bilingual-facing-pdf
description: Build a facing-page bilingual edition from a born-digital PDF — each output page is twice the source width, carrying the untouched original page on one half and a fresh translation of that same page on the other, one-to-one. Use when the user wants a side-by-side or facing-page edition, a translation printed "next to the original", or a bilingual reading edition of an Arabic (or other RTL) book that already has a text layer. Covers the poppler ligature-reversal bug that silently corrupts extracted RTL text, the silent page-overflow trap in fixed-height boxes, and how to verify retyped Arabic against the page's own text layer.
requires:
  bins: ["pdfinfo", "pdftotext", "pdftoppm", "mutool", "xelatex", "python3"]
---

# Facing-page bilingual edition from a born-digital PDF

Turns a PDF that already has a text layer into a two-up edition: the original page
dropped in unaltered on one half, the translation of that same page typeset on the
other. **One output page per source page, always** — that invariant is the whole
value, because it lets a reader anchor any line against the original.

Built on *شرح قصيدة أبي إسحاق الإلبيري* (108 pp. → 108 spreads, Arabic|Thai), but the
machinery is language-agnostic.

Pipeline: **check for a text layer** → **extract** → **translate page by page** → **verify** → **build**.

## First: is there a text layer?

    pdffonts source.pdf | head

`uni=yes` on the body fonts means yes — **do not OCR**. That is the difference
between a GPU afternoon and a two-second `pdftotext` loop, and the text is exact
rather than model-guessed. If `uni=no` on every font, this is the wrong skill;
use the `kutub-translation` skill (scanned route) instead.

## Start a project

    .claude/skills/bilingual-facing-pdf/init.sh ~/Projects/<name>-th <source.pdf> "<running head>"
    cd ~/Projects/<name>-th && ./work/extract.sh

`init.sh` reads the page size out of `pdfinfo` and writes `bookmeta.tex`, so the
output page is exactly twice the source width and the included page lands
pixel-exact on its half.

## THE RULE THAT MATTERS MOST

**poppler reverses RTL lines including multi-character ToUnicode ligature
expansions.** The PDF's tables are correct; `pdftotext` is what breaks them.
Ligature glyphs come out backwards and the damage is quiet — the text still
looks like Arabic:

| pdftotext gives | actually is |
|---|---|
| `يف` | `في` |
| `ومل` | `ولم` |
| `الرمحن` | `الرحمن` |
| `ترمجت` | `ترجمت` |
| `اإللبريي` | `الإلبيري` |
| `اآلن` | `الآن` |

`work/extract.sh` fixes this by **pre-reversing those ToUnicode entries in a copy
of the PDF**, so poppler's own reversal cancels out. Reversing 4-hex-digit groups
preserves byte length, so no `/Length` or xref repair is needed. On the source
book: 39 entries, all 108 pages clean.

**The trap inside the fix.** Do *not* patch `bfrange` triple form
`<lo> <hi> <dstBase>` when `dstBase` is multi-character. There the range
increment applies to the **last code unit**, so reversing moves the incrementing
unit and corrupts the entire range — `الأندلس` came out `امآندلس`, which is worse
than the bug being fixed. Only `bfchar` pairs and `bfrange` *array* elements are
safe. Residue from the skipped ranges is `لأ`/`لآ`, cleaned in text afterwards:
`ا` is never followed by `أ`/`آ` inside an Arabic word, so `األ→الأ` and
`اآل→الآ` are unambiguous.

Diagnose a suspected mapping problem by dumping the CMaps rather than guessing:

    mutool clean -d source.pdf /tmp/clean.pdf
    grep -o 'beginbfrange.\{0,400\}' /tmp/clean.pdf | head

**Residual artifact, leave it alone.** A mis-mapped diacritic can surface as a
stray letter (here `إ`: `يَرِد` → `ي إرد`, `حِصن` → `إحصن`). Several fonts' CMaps
collide on the code and the same letter occurs legitimately word-medially
(`بإذن`, `وإن`), so there is no safe rule. It is trivially legible in context,
and the original script in the output comes from the embedded page, not from
this text.

## Translating, page by page

    cat work/txt/p-042.txt work/txt/p-043.txt      # the page plus its lookahead

Then write `pages/p-042.tex` as a single `\bipage{42}{...}`, and add its
`\input` to `pages/all.tex`. Sentences run across page boundaries, so always
read one page ahead; translate what is *on* page 42 and let the sentence finish
on 43.

**Verse set in two columns cannot be read from the text layer.** The extractor
emits every ṣadr, then every ʿajuz, and floats the tashkeel onto lines of its
own — hemistichs come out fragmented and out of order, and no amount of
reassembly is reliable. Read the rendered page image for those pages instead:

    pdftoppm -r 150 -png work/source-fixed.pdf work/img/p     # once, up front

## Verify retyped source text — do not trust the translator

Anything retyped from the original (a line of verse, a quoted saying) gets
checked against the page's own letters:

    python3 work/checkar.py            # threshold 0.50, tune with an argument

It reduces both sides to bare letters (tashkeel, tatweel, punctuation and spaces
dropped; hamza-carriers, alif-maqṣūra and tāʾ marbūṭa folded) and asks what
fraction of the line is covered by runs of ≥5 letters occurring **anywhere** in
the page.

Four things about this, each of which cost a round:

- **A windowed similarity ratio does not work.** Comparing an 11-letter needle
  against a 25-letter window caps a *perfect* match at 0.61.
- **Order-independence is required, not optional.** Monotonic block matching
  scores a faithfully copied hemistich about the same as an invented one
  (0.50 vs 0.35) because the column order is scrambled. Matching each run
  wherever it occurs separates them cleanly.
- **Short blocks must not count.** Arabic has a small alphabet; a fabricated
  line collides with a 700-character page on dozens of one- and two-letter
  blocks, which is enough to pass invented text.
- **Calibrate on the real corpus, not on one page.** `MINBLOCK=5` looked right
  on the first verse page and then flagged nine genuine lines once the whole
  book was in, because other pages fragment worse. Re-calibrated over 672 real
  chunks (each page's own Arabic as positives, other pages' as negatives):
  `MINBLOCK=4`, threshold 0.67. The script is two-tier — anything failing the
  strict pass is re-scored with shorter runs, and a genuine line jumps to 0.80+
  while fabricated Arabic stays at 0.65 or below.

**The trap that hides all of this: the brace parser.** If it stops at the first
non-`{` it will not see arguments separated by a newline, so every macro whose
arguments span lines is *silently skipped* and the tool reports a clean book it
never checked. It must skip whitespace and comments between groups. Verify the
tool sees what you think it does before trusting a pass:

    # count macros found vs. macros whose target argument was actually reachable

Footnotes run across page breaks, so the haystack is page N together with N±1.

## Build

    ./build.sh          # xelatex x2, then reports glyphs / overflow / shrunk pages

## LaTeX gotchas — every one of these cost a debugging cycle

**A fixed-height `minipage` does not warn when its content overruns.** It spills
off the page and the build reports clean. On a 108-page run that is invisible
data loss — page 9 was silently dropping its last two paragraphs. `\autofit`
measures the body in a natural-height box first (where the `\vfill` in `\notes`
collapses, giving the true height), steps `\normalsize` → `\small` →
`\footnotesize` until it fits, and raises a real warning if even the smallest
overflows. Never set a body into a fixed-height box without measuring first.

**A full-height `[t]` minipage overflows to a second page.** Its reference point
is the first line's baseline, so its depth hangs below the text area and every
spread becomes two pages. Use `[b][\pageh][t]` — bottom reference, fixed height,
top-aligned content — and set `\topskip=0pt`.

**`geometry` rounds the MediaBox.** Asking for 963.84pt gives 960.24pt, and the
included page then lands 3.6pt off its half. Pin `\pdfpagewidth`/`\pdfpageheight`
and the margin lengths in `\AtBeginDocument`.

**`\textsf` kills polyglossia** when the Latin sans font has no Thai: *"The
current latin sans serif font does not contain..."*. Don't reach for `\textsf`
in a Thai run.

**tcolorbox adds its own before/after skip** on top of any `\vspace` you write
— roughly `\medskipamount` at each end. On a page carrying six or seven boxes
that is most of a column, and it was the whole reason three pages would not fit
at any size. Set `before skip`/`after skip` explicitly on every box.

**Box padding in absolute units never shrinks.** If `\autofit` steps the font
down but the boxes keep `top=5pt, left=7pt`, a box-heavy page barely gets
smaller. Use `em`/`ex` so the padding scales with the step — and have each step
tighten `\linespread` too, since point size alone moves a long page very little.

**Missing glyphs are silent in the output.** Two real ones here: `AmiriQuran`
has no U+066D (`٭`), the star some editions use between āyāt — Amiri does, but
`\qr` forces the Qurʾān font, so give each āya its own `﴿ ﴾` pair instead. And
ornate brackets `﴿ ﴾` must never wrap *translated* text: they are not in the
Latin/Thai body font, and reserving them for scripture is the point. Treat
`grep -c 'Missing character' build.log` as a build gate, not a warning.

**`bidi` must be the last package loaded**, so every other `\RequirePackage`
goes before `fontspec`/`polyglossia`. `book.sty` has the right order — don't
reorder it. **Thai must never be hyphenated**; XeTeX already breaks at ICU word
boundaries and Latin hyphenation on top splits words mid-syllable.

## Macros (`book.sty`)

| macro | use |
|---|---|
| `\bipage{N}{body}` | one spread: source page N + its translation |
| `\hd{tr}{orig}` | section heading, in the source's own colour |
| `\bayt{n}{orig}{tr}` | one numbered line of verse |
| `\qawl{orig}{tr}` | a lemma of the text being commented on |
| `\athar{orig}{tr}` | a quoted saying, original kept alongside |
| `\qr{orig}{tr}{ref}` | scripture quotation |
| `\notes{}` / `\note{n}{}` | the source page's footnotes, translated |
| `\ar{}` `\arq{}` `\saw` `\ra` `\rah` | inline helpers |

`\srcleft` / `\srcright` in `main.tex` choose which half carries the original.

## Resume point

    ls pages/p-*.tex | tail -1
    grep -c input pages/all.tex
