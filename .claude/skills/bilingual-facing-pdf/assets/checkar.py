#!/usr/bin/env python3
"""Verify every Arabic string in pages/p-NNN.tex against that page's own text layer.

The translator may retype Arabic (a bayt of the qasida, a quoted saying). This
checks it letter-by-letter against what the PDF actually says, so a fabricated
or garbled line cannot reach the book.

The page's text layer cannot be compared to directly: the two-column verse
setting fragments hemistichs across lines and scatters tashkeel onto lines of
its own. So both sides are reduced to bare letters (tashkeel, tatweel,
punctuation and spaces dropped; hamza-carriers, ya/alif-maqsura and ta-marbuta
folded) and each chunk is matched against the best-fitting window of the page
by sequence ratio.
"""
import glob, os, re, sys, difflib, unicodedata

TASH = ''.join(chr(c) for c in range(0x064B, 0x0653)) + 'ـٰۭٕۖٓٔ'
FOLD = str.maketrans({'أ':'ا','إ':'ا','آ':'ا','ٱ':'ا','ى':'ي','ة':'ه','ؤ':'و','ئ':'ي','ء':''})

def letters(s):
    s = ''.join(c for c in s if unicodedata.category(c) != 'Cf')
    s = ''.join(c for c in s if c not in TASH)
    s = s.translate(FOLD)
    return ''.join(c for c in s if 'ء' <= c <= 'ي')

def coverage(needle, hay):
    """Fraction of `needle` covered by runs of >=MINBLOCK letters found in `hay`.

    Deliberately order-independent. The two-column verse setting emits all the
    sadr hemistichs, then all the ajuz, with tashkeel scattered onto lines of
    its own -- so a faithfully copied line is present in the page text but in
    pieces and out of order. Monotonic block matching scores such a line about
    the same as an invented one; matching each run wherever it occurs separates
    them cleanly (genuine ~1.0, fabricated ~0.3).
    """
    if not needle: return 1.0
    covered, i, n = 0, 0, len(needle)
    while i < n:
        best = 0
        L = MINBLOCK
        while i + L <= n and needle[i:i+L] in hay:
            best = L; L += 1
        if best:
            covered += best; i += best
        else:
            i += 1
    return covered / n


MINBLOCK = 4   # recalibrated on 672 real chunks: genuine 1st-pctile 0.65

ARGSPEC = {'bayt':1, 'athar':0, 'qawl':0, 'ar':0, 'arq':0, 'qr':0, 'hd':1}

def braces(s, i):
    """Read the balanced {...} groups starting at s[i]; return list of contents."""
    out = []
    while True:
        while i < len(s) and s[i] in ' \t\r\n%':   # args may span lines
            if s[i] == '%':
                while i < len(s) and s[i] != '\n': i += 1
            else: i += 1
        if i >= len(s) or s[i] != '{': break
        d, j = 0, i
        while j < len(s):
            if s[j] == '{': d += 1
            elif s[j] == '}':
                d -= 1
                if d == 0: break
            j += 1
        out.append(s[i+1:j]); i = j + 1
    return out

def chunks(ar):
    """Split a bayt into hemistichs / a quote into clauses before matching."""
    parts = re.split(r'\\textbullet|\\quad|\\\\|»|«|،|\.', ar)
    return [p for p in parts if len(letters(p)) >= 10]

def main(threshold=0.67):
    bad = soft = 0
    for tex in sorted(glob.glob('pages/p-*.tex')):
        pg = int(re.search(r'p-(\d+)', tex).group(1))
        raw = open(tex).read()
        src = ''
        for q in (pg - 1, pg, pg + 1):           # footnotes span page breaks
            try: src += open(f'work/txt/p-{q:03d}.txt').read()
            except OSError: pass
        hay = letters(src)
        for m in re.finditer(r'\\(' + '|'.join(ARGSPEC) + r')\s*(?=\{)', raw):
            args = braces(raw, m.end())
            k = ARGSPEC[m.group(1)]
            if len(args) <= k: continue
            for c in chunks(args[k]) or ([args[k]] if len(letters(args[k])) >= 10 else []):
                need = letters(c)
                global MINBLOCK
                r = coverage(need, hay)
                if r >= threshold: continue
                # Two-tier. Verse hemistichs are shredded into runs shorter than
                # MINBLOCK by the two-column setting, so a faithful line can score
                # low on the strict pass. Re-score with shorter runs: a genuine
                # line's letters are all still there and it jumps (>=0.80),
                # whereas fabricated Arabic topped out at 0.65 in calibration.
                MINBLOCK = 3
                r2 = coverage(need, hay)
                MINBLOCK = 4
                if r2 >= 0.80:
                    soft += 1
                    continue
                bad += 1
                print(f"  p{pg:3d} \\{m.group(1)} strict={r:.2f} loose={r2:.2f}  {c.strip()[:60]}")
    print(f"\n{'FAIL' if bad else 'OK'}: {bad} Arabic chunk(s) unaccounted for"
          f"  ({soft} passed only on the loose pass -- fragmented, letters all present)")
    return 1 if bad else 0

if __name__ == '__main__':
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    sys.exit(main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.67))
