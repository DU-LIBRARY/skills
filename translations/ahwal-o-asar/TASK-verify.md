# Verification task (second, independent check of one batch)

Another translator has already transcribed and translated these pages. Your job is to
check their work against the page images, fix every error, and log what you changed.
Be sceptical: assume there are mistakes until you have checked each line.

Read first:
- /home/user/skills/translations/ahwal-o-asar/STYLE.md (locked glossary: enforce it)
- /home/user/skills/translations/ahwal-o-asar/TASK-translate.md (file format and image layout)
- The batch notes file(s) in /home/user/skills/translations/ahwal-o-asar/work/batch-*-notes.md for your pages.

For EACH page NNN in your batch, open pages/pNNN-a.png and pages/pNNN-b.png and
work/pNNN.md, then check in this order:

1. READING (the Urdu transcription) line by line against the image:
   missing lines or paragraphs, skipped footnotes, wrong words, misread letters
   (dots: ب ت ث ن ی; ح ج خ چ; د ڈ ذ; ر ڑ ز ژ; س ش; ص ض; ط ظ; ع غ; ف ق; ک گ; ه ھ ہ ۃ),
   wrong numerals (Urdu ۴/۶/۷ and dates), Persian/Arabic quotations copied wrongly.
   Correct the ### Urdu section.
2. MEANING: compare English to the corrected Urdu sentence by sentence: omissions,
   additions, wrong meaning, wrong subject/object, negation flips, wrong tense,
   misattributed quotes, wrong dates/numbers/names, Persian or Arabic quotations
   mistranslated, footnotes missing or mismatched.
3. ENGLISH QUALITY: natural, clear scholarly English; no Urdu-shaped syntax, no
   unclear run-ons, no awkward literalisms. Improve wording where needed while staying faithful.
4. STYLE.md compliance: locked names/terms/honorifics/date format, [p. N] marker, footnote keys.
5. QURAN / HADITH: for each ayah or hadith quoted, confirm the reference and the
   wording. Try to load source tools with ToolSearch (query "quran hadith lookup");
   if tools such as lookup_quran_ayah / search_hadith are available, use them.
   If not, check from your own knowledge and say so in the log.

Edit work/pNNN.md in place. Remove items from "### Notes" that you resolved; leave
genuinely unresolved ones with your assessment.

Write /home/user/skills/translations/ahwal-o-asar/work/verify-<first>-<last>.md:
- one line per change: `pNNN | reading/meaning/english/style/quote | before → after | why`
  (for English-quality rewrites, summarise rather than quoting whole paragraphs),
- quotations checked and how (tool or own knowledge),
- remaining doubts.

Final reply: 3–6 lines: pages checked, number of fixes by type, the most serious
error found, remaining doubts. Do not paste translations.

## Footnote policy (applies to every page)

This issue often prints footnotes one or two pages away from their markers. The
finished book shows each footnote at the bottom of the page where it is PRINTED,
labelled with its printed number, e.g. "(1)". So:
- Leave every footnote's text on the page where it is printed.
- On the page with the marker, the marker stays where it is in the text, and if the
  footnote is printed elsewhere, put right after it: `[(Tr.): footnote (n) is printed on p. X]`.
- On the page where a displaced footnote is printed, start its text with
  `[(Tr.): belongs to marker (n) on p. Y]`.
- Footnote markup can stay as `[^key]` references and `[^key]: text` definitions;
  the build turns them into page-bottom notes and does not need them to match.
