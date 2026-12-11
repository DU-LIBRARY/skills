#!/usr/bin/env bash
# Rebuild work/txt/*.txt from the source PDF.
#
# For a BORN-DIGITAL pdf (Word, InDesign) there is a real text layer and no OCR
# is needed. But poppler reverses RTL lines *including* multi-character
# ToUnicode ligature expansions, so ligature glyphs come out backwards
# (في -> يف, ولم -> ومل, الرحمن -> الرمحن, الإلبيري -> اإللبريي).
#
# The PDF's own tables are correct; the reversal is poppler's. So pre-reverse
# those entries in a copy of the PDF and poppler's reversal cancels out.
# Reversing 4-hex-digit groups preserves byte length, so no /Length or xref
# repair is needed.
set -euo pipefail
cd "$(dirname "$0")/.."

mutool clean -d work/source.pdf work/_clean.pdf

python3 - <<'PY'
import re
data = bytearray(open('work/_clean.pdf','rb').read())
text = data.decode('latin-1')
rev = lambda h: ''.join(reversed([h[i:i+4] for i in range(0, len(h), 4)]))
n = 0

def patch(h, pos):
    global n
    data[pos:pos+len(h)] = rev(h).encode('latin-1'); n += 1

# bfchar: <src> <dst> pairs -- unambiguous, one code each
for m in re.finditer(r'beginbfchar(.*?)endbfchar', text, re.S):
    for e in re.finditer(r'<[0-9a-fA-F]+>\s*<([0-9a-fA-F]+)>', m.group(1)):
        if len(e.group(1)) > 4: patch(e.group(1), m.start(1) + e.start(1))

# bfrange ARRAY form [<d1> <d2> ...] -- also one code each, safe
for m in re.finditer(r'beginbfrange(.*?)endbfrange', text, re.S):
    for arr in re.finditer(r'\[(.*?)\]', m.group(1), re.S):
        for e in re.finditer(r'<([0-9a-fA-F]+)>', arr.group(1)):
            if len(e.group(1)) > 4:
                patch(e.group(1), m.start(1) + arr.start(1) + e.start(1))

# NEVER patch bfrange triple form <lo> <hi> <multi-char dst>: there the range
# increment applies to the LAST code unit, so reversing moves the incrementing
# unit and corrupts the whole range (الأندلس -> امآندلس). Fixed in text below.
open('work/source-fixed.pdf','wb').write(bytes(data))
print(f"  patched {n} ToUnicode ligature entries")
PY

N=$(pdfinfo work/source.pdf | awk '/^Pages/{print $2}')
mkdir -p work/txt
for i in $(seq 1 "$N"); do
  pdftotext -f "$i" -l "$i" -nopgbrk work/source-fixed.pdf "work/txt/p-$(printf %03d "$i").txt"
done

# Residue from the skipped triple-form ranges: the لأ / لآ ligatures still come
# out reversed. Safe to fix in text -- ا is never followed by أ or آ inside an
# Arabic word, so these two sequences can only be the reversed ligature.
sed -i 's/األ/الأ/g; s/اآل/الآ/g' work/txt/*.txt
rm -f work/_clean.pdf
echo "  extracted $N pages"
