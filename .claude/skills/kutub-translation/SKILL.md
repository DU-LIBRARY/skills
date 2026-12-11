---
name: kutub-translation
description: Translate Islamic kutub (classical and modern books on aqeedah, fiqh, hadith, tafsir, sirah, tasawwuf, adab) from Arabic or Urdu into English, or between Urdu and Arabic, with scholarly fidelity, a locked glossary, preserved footnotes and honorifics, and every Quran and hadith quotation checked against a source. Use when the user gives a kitab, a PDF of one, a page image, or a passage of Arabic or Urdu religious text and wants it translated, or asks to continue a book translation started earlier. NOT for literary fiction or poetry for its own sake (use arabic-translator if installed), UI localisation, or writing new Arabic prose (use arabic-writing).
---

# Kutub translation (Arabic / Urdu → English)

Fidelity comes first. A kitab is translated so a reader can rely on it for what the
author actually said; readability is second. This is the opposite priority from
literary translation, so do not borrow literary rules like "compensate elsewhere" or
"no translator's notes".

## Step 1: decide the route

Ask only what you cannot see for yourself. Then pick one route:

| Input | Route |
|---|---|
| A passage pasted in chat, or a few pages | Translate in chat with the rules below |
| Whole **Arabic** book, PDF | Tarjumah pipeline (`tarjumah/`, see "Whole books") |
| Arabic PDF and the user wants the original **beside** the translation | `bilingual-facing-pdf` skill (needs a text layer) |
| **Urdu** book (any length) | Chapter by chapter in chat, keeping a glossary file (see "Urdu") |
| Scanned pages, no text layer (`pdffonts` shows `uni=no` or no fonts) | Render pages to images (`pdftoppm -r 200 -png`) and read them; for whole Arabic books Tarjumah's extract stage already does this |
| Output must be a Word file or PDF with Arabic/Urdu in it | Finish with the `arabic-rtl-docs` skill |

Urdu books typeset in **InPage** (most Pakistani/Indian Urdu PDFs; `pdfinfo` shows
Creator: InPage) have no usable text layer, and poppler (`pdftoppm`) draws their fonts
as empty boxes. Render pages with MuPDF instead (`pymupdf`: `page.get_pixmap(dpi=170,
clip=...)`), as two overlapping half-page crops so footnotes are legible, and read the
images.

For a whole Urdu book, the method that worked (see `translations/ahwal-o-asar/` in this
repo: `STYLE.md`, `TASK-translate.md`, `TASK-verify.md`, `build.py`): lock a style guide
and glossary first; translators in parallel write one file per page (Urdu transcription
+ English + notes); independent checkers re-read every page against the image and log
fixes; a final pass fixes the joins between batches; `build.py` typesets the English as a
book with WeasyPrint (`pip install weasyprint`; fonts: `apt-get install fonts-ebgaramond
fonts-noto-core fonts-noto-extra fonts-hosny-amiri`) using `book.css`: title page, contents
with page numbers, running heads, real page-bottom footnotes, inline original-page markers,
Naskh for Arabic and Nastaliq for Persian/Urdu quotations.

Never copy Arabic out of a PDF with plain `pdftotext` and trust it: joined letters
come out reversed (`في` → `يف`). Use Tarjumah's extractor, the
`bilingual-facing-pdf` extractor, or read the page image.

## Step 2: lock the glossary before translating

Before the first sentence, list the book's recurring terms, names and cited works and
fix one English rendering for each. Start from `references/glossary.md` and add the
book's own terms. For anything longer than a few pages, save it as
`translations/<book-slug>/glossary.md` next to the output so the next session keeps
the same choices. Show the user the glossary once and let them overrule entries.

## Step 3: translate with these rules

- **Transmit what the author wrote.** No softening, modernising, summarising or
  interpretive expansion. Theological statements, including Allah's names and
  attributes, are rendered as written: no ta'wil, tashbih or ta'til by the translator.
- **Keep the author's structure.** Headings, numbered masa'il, "qala / qultu"
  exchanges, and the matn / sharh distinction stay visible. Matn in bold or a
  distinct style when the book is a commentary.
- **Footnotes are text, not decoration.** Translate every one at the same standard
  and keep its number.
- **Honorifics at every occurrence**, rendered one way throughout (see glossary):
  ﷺ, عليه السلام, رضي الله عنه / عنها / عنهم, رحمه الله, and their Urdu
  abbreviations ؐ ؑ ؓ ؒ.
- **Translator's additions go in square brackets** `[...]`, and longer explanations
  in a footnote marked `(Tr.)`. Never blend your explanation into the author's
  sentence.
- **Keep doubtful readings visible.** If a word can be read two ways without
  tashkeel, choose from context and note the alternative in a `(Tr.)` footnote when
  it changes the ruling or meaning.
- **Transliteration**: one convention for the whole book, chosen in the glossary
  (simple: Ibn Taymiyyah, al-Bukhari; or full: Ibn Taymiyya, al-Bukhārī). Do not mix.

## Step 4: verify every Quran and hadith quotation

Quotations are where errors do most harm. For each one:

1. **Quran**: identify sura:ayah; confirm the Arabic matches; use one established
   English translation for the whole book (ask which, if the user has a preference)
   and cite it, e.g. `(al-Baqarah 2:255)`. Do not render ayat from memory.
2. **Hadith**: identify collection and number; confirm the wording; keep the
   author's attribution and any grading the author gives. Add a source grading only
   in a `(Tr.)` footnote, attributed to whoever graded it.
3. If a Quran/hadith connector is available (tools such as `lookup_quran_ayah`,
   `lookup_quran_translation`, `search_hadith`, `lookup_hadith_detail`), use it for
   these checks. If none is available, mark each unchecked quotation `[unverified]`
   in your working notes and tell the user which ones remain.

## Urdu

- Urdu kutub often quote Arabic (Quran, hadith, Arabic sayings) then give an Urdu
  rendering. Translate **from the Arabic**, not from the Urdu paraphrase, and verify
  it as in Step 4. Keep the Urdu author's own commentary separate.
- Urdu translators insert explanatory brackets `(...)` into the text. Keep them as
  the author's brackets; do not merge them into the sentence or drop them.
- Persian couplets are common: translate them, and keep the original line above the
  translation.
- Urdu religious register is formal and honorific-heavy (آپؐ نے فرمایا, حضرت).
  Render respect through the glossary's honorifics, not by inflating every sentence.
- For **Urdu → Arabic**, also follow the `arabic-writing` skill (MSA, no
  translationese) and use the classical Arabic original of any quotation rather than
  back-translating the Urdu.
- Scanned Urdu in Nastaliq: read the page images directly. Tesseract's Urdu model is
  weak on Nastaliq; do not rely on it.

## Whole books: Tarjumah

`tarjumah/` is a vendored copy of github.com/zain-zubair/tarjumah (MIT). It runs
five stages on an **Arabic** PDF: extract → voice and glossary → chunked translation
with continuity → whole-book coherence pass → typeset PDF. Its prompts are written for
Arabic sources; do not run it on Urdu books.

Operating notes are in `tarjumah/OPERATING.md`. In short, from the skill folder:

```bash
cd .claude/skills/kutub-translation/tarjumah
./setup.sh                    # venv, Python deps, Typst (safe to re-run)
bin/translate-kitab book.pdf book-en.pdf --slug <short-name>
bin/translate-kitab book.pdf book-en.pdf --slug <short-name> --resume-from translate
```

- It calls the local `claude` CLI, so it needs Claude Code signed in.
- Model defaults in `tarjumah/claude_runner.py` may be out of date. Override them
  with the `TARJUMAH_MODEL`, `TARJUMAH_LONG_MODEL` and `TARJUMAH_FAST_MODEL`
  environment variables, using current model IDs (the long one needs a 1M-context
  variant).
- Intermediates land in `outputs/translations/<slug>/`; the glossary it locks is in
  there. Copy the finished PDF and glossary into the repo's `translations/<slug>/`
  if the user wants them kept.
- After it finishes, still run Step 4 on the quotations: the pipeline renders them
  but does not check them against a source.

## Before delivering

- Glossary terms used consistently (search the output for alternates).
- Every footnote number in the source has a translated footnote.
- Every quotation verified, or listed for the user as unverified.
- For Arabic/Urdu inside the output, run the `rtl-text` checker; for .docx, the
  `arabic-rtl-docs` hardening script.
