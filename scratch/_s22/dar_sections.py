import re

p = "scratch/_s22/kentuckyrecordse0001arde_djvu.txt"
t = open(p, encoding="utf-8").read()

# find section headers: lines in caps containing COUNTY
heads = []
for m in re.finditer(r"(?m)^[ \t]*([A-Z][A-Z' \.\-,&]{4,70})[ \t]*$", t):
    s = m.group(1).strip()
    if "COUNTY" in s or "COUNTIES" in s or s.endswith("WILLS") or "MARRIAGE" in s or "RECORDS" in s or "BIBLE" in s or "TOMBSTONE" in s or "CEMETERY" in s:
        heads.append((m.start(), s))
print("---- SECTION HEADERS ----")
prev = None
for off, s in heads:
    print("%8d  %s" % (off, s))

def county_at(pos):
    cur = "(before first header)"
    for off, s in heads:
        if off <= pos:
            cur = s
        else:
            break
    return cur

print()
print("---- HUNTER / RENTFRO* OCCURRENCES WITH SECTION ----")
pat = re.compile(r"(?i)\b(hunter|rent?fro\w*|renfro\w*)\b")
seen = set()
for m in pat.finditer(t):
    a = max(0, m.start() - 320); b = min(len(t), m.end() + 320)
    frag = " ".join(t[a:b].split())
    key = (county_at(m.start()), frag[:80])
    if key in seen:
        continue
    seen.add(key)
    print("-" * 70)
    print("@%d  SECTION: %s" % (m.start(), county_at(m.start())))
    print("   ", frag)
