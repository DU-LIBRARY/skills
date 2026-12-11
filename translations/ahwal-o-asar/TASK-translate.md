# Translation task (one batch of pages)

You are translating part of an Urdu book into English. Read these first:
- /home/user/skills/translations/ahwal-o-asar/STYLE.md  (style guide + locked glossary: follow it exactly)
- /home/user/skills/.claude/skills/kutub-translation/SKILL.md (general rules for translating kutub)

The PDF has no usable text layer: you must READ THE PAGE IMAGES. For each PDF page N
(3-digit, e.g. 046) there are three images in /home/user/skills/translations/ahwal-o-asar/pages/:
- pNNN.png    whole page, low resolution (use for layout only)
- pNNN-a.png  top 55% of the page, high resolution
- pNNN-b.png  bottom 55% of the page, high resolution (overlaps -a by 10%: do not duplicate the overlap lines)
Always read -a and -b to transcribe. Footnotes are in -b, in small type: read them carefully.

For EACH page in your batch, write /home/user/skills/translations/ahwal-o-asar/work/pNNN.md with exactly:

    <!-- pdf: NNN | printed: <page number in header, Western digits, or none> -->
    ### Urdu
    <faithful transcription of the whole page in Urdu script: headings, body, Persian/Arabic
    quotations, footnotes (prefix footnotes with their number in brackets, e.g. (1)).
    Skip only the running header (journal name / issue no.). Keep line/paragraph breaks
    at paragraph level, not per printed line.>
    ### English
    <the English translation per STYLE.md, beginning with [p. N]>
    ### Notes
    <uncertain readings: quote the Urdu word(s), say what you chose and why; or "none">

Rules:
- Transcribe what is printed, letter for letter. Do not normalise spellings or
  "correct" the author. If a word is illegible write [illegible] in both sections.
- A sentence that continues from the previous page or onto the next page: translate
  the part on this page; let it read naturally across the page break (look at the
  neighbouring page image if you need context, but do not translate it).
- Do not skip any text: tables of contents, footnotes, captions, verse, all of it.
- Persian/Arabic quotations: transcribe in original script in both sections as per STYLE.md.
- Quran/hadith: identify the reference if you can and add it per STYLE.md. Don't guess
  references you are not sure of; put them in Notes instead.

When your batch is done, write /home/user/skills/translations/ahwal-o-asar/work/batch-<first>-<last>-notes.md with:
1. glossary additions (new names/terms you had to decide, Urdu → English),
2. anything structural the next reader must know (e.g. an article starts on p. X, a
   table spans pages, a footnote continues),
3. a list of pages with uncertain readings.

Your final reply: just a 3–6 line summary (pages done, number of uncertain readings,
anything that went wrong). Do not paste the translations into your reply.
