import re
from collections import Counter

p = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
raw = open(p, 'rb').read()
print("CRLF:", raw.count(b'\r\n'), "LF:", raw.count(b'\n'))
txt = raw.decode('utf-8')
lines = txt.split('\r\n') if raw.count(b'\r\n') else txt.split('\n')
print("split lines:", len(lines))

cur = None
namelines = []
maxlen = 0
maxline = None
for i, l in enumerate(lines, 1):
    if l.startswith('0 '):
        parts = l.split()
        cur = parts[-1] if len(parts) > 2 else parts[1]
    if l.startswith('1 NAME '):
        v = l[7:]
        namelines.append((i, cur, v))
        if len(v) > maxlen:
            maxlen = len(v)
            maxline = (i, v)

print("total '1 NAME' lines:", len(namelines))
print("by record type:", Counter(c for _, c, _ in namelines))

bad = [(i, c, v) for i, c, v in namelines if re.search(r'[,()\[\]0-9]', v)]
print("lines matching [,()[]0-9]:", len(bad))
print("bad by record type:", Counter(c for _, c, _ in bad))
print("max NAME value length:", maxlen, maxline)

cat = Counter()
for i, c, v in bad:
    if ',' in v:
        cat['comma'] += 1
    if '(' in v or ')' in v:
        cat['paren'] += 1
    if re.search(r'[0-9]', v):
        cat['digit'] += 1
    if '[' in v or ']' in v:
        cat['bracket'] += 1
    if '?' in v:
        cat['qmark'] += 1
print("categories (overlapping):", dict(cat))

print("\n-- comma-only lines (explicit spec exclusion) --")
for i, c, v in namelines:
    if ',' in v:
        print(i, c, repr(v))
print("\n-- digit lines (explicit spec exclusion) --")
for i, c, v in namelines:
    if re.search(r'[0-9]', v):
        print(i, c, repr(v))

# slash structure check: how many slashes per NAME
print("\n-- NAME values with != 2 slashes --")
for i, c, v in namelines:
    if v.count('/') != 2:
        print(i, c, repr(v), "slashes=", v.count('/'))

# non-ascii inventory in NAME values
nonascii = Counter()
for i, c, v in namelines:
    for ch in v:
        if ord(ch) > 127:
            nonascii[ch] += 1
print("\nnon-ascii chars in NAME values:", dict(nonascii))

# punctuation inventory across ALL name values
punct = Counter()
for i, c, v in namelines:
    for ch in v:
        if not ch.isalpha() and ch != ' ' and ord(ch) < 128:
            punct[ch] += 1
print("ascii punctuation/digits across all NAME values:", dict(punct))

# how many NAME lines contain a period (also a 'special character' under a strict read)
per = [(i, v) for i, c, v in namelines if '.' in v]
print("NAME values containing '.':", len(per))
apo = [(i, v) for i, c, v in namelines if "'" in v or '\u2019' in v]
print("NAME values containing an apostrophe:", len(apo), apo[:5])
