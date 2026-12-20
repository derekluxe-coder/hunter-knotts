import re, io, json, os
P = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
lines = io.open(P, encoding="utf-8-sig").read().splitlines()

print("=== all NAME lines whose value has != 2 slashes ===")
for i, l in enumerate(lines, 1):
    m = re.match(r"^(\d+) NAME (.*)$", l)
    if m and m.group(2).count("/") != 2:
        print("  line %d lvl %s: %r" % (i, m.group(1), m.group(2)))

print("=== NAME lines containing [ or ] or other NAME_TEXT-excluded chars ===")
for i, l in enumerate(lines, 1):
    m = re.match(r"^1 NAME (.*)$", l)
    if not m:
        continue
    v = m.group(1)
    bad = set(re.findall(r"[\[\](),0-9]", v))
    if bad:
        print("  line %d: %r  excluded-chars=%s" % (i, v, sorted(bad)))

print("=== GIVN / SURN substructures anywhere in file? ===")
print("  GIVN:", sum(1 for l in lines if re.match(r"^\d+ GIVN ", l)))
print("  SURN:", sum(1 for l in lines if re.match(r"^\d+ SURN ", l)))

print("=== @P0194@ full record ===")
start = next(i for i, l in enumerate(lines) if l.startswith("0 @P0194@ "))
j = start + 1
while j < len(lines) and not lines[j].startswith("0 "):
    j += 1
for k in range(start, j):
    print("  %d: %s" % (k + 1, lines[k]))

print("=== FAM containing P0194 ===")
fs = max(i for i, l in enumerate(lines[:1159]) if re.match(r"^0 @F\d+@ FAM", l))
j = fs + 1
while j < len(lines) and not lines[j].startswith("0 "):
    j += 1
for k in range(fs, j):
    print("  %d: %s" % (k + 1, lines[k]))
