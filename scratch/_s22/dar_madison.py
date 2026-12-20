import re

t = open("scratch/_s22/kentuckyrecordse0001arde_djvu.txt", encoding="utf-8").read()

heads = []
for m in re.finditer(r"(?m)^[ \t]*([A-Z][A-Z' \.\-,&]{4,70})[ \t]*$", t):
    s = m.group(1).strip()
    if "COUNTY" in s or "COUNTIES" in s or "MARRIAGE" in s or "BIBLE" in s or "RECORDS" in s:
        heads.append((m.start(), s))

def county_at(pos):
    cur = "(front matter)"
    for off, s in heads:
        if off <= pos:
            cur = s
        else:
            break
    return cur

# ---- 1. print the whole MADISON COUNTY MARRIAGES section
start = t.index("MADISON COUNTY MARRIAGES")
nxt = [o for o, s in heads if o > start]
end = nxt[0] if nxt else start + 8000
print("#" * 78)
print("### MADISON COUNTY MARRIAGES SECTION  (chars %d-%d, %d chars)" % (start, end, end - start))
print("#" * 78)
print(t[start:end])

# ---- 2. Rentfro* everywhere, with section
print()
print("#" * 78)
print("### ALL RENTFRO/RENFRO VARIANTS IN VOLUME")
print("#" * 78)
for m in re.finditer(r"(?i)\b(rent?fro\w*|renfro\w*|rentfroe)\b", t):
    a = max(0, m.start() - 200); b = min(len(t), m.end() + 200)
    print("-" * 70)
    print("@%d SECTION: %s" % (m.start(), county_at(m.start())))
    print("   ", " ".join(t[a:b].split()))

# ---- 3. Hunter inside Madison section only
print()
print("#" * 78)
print("### HUNTER WITHIN MADISON COUNTY MARRIAGES SECTION")
print("#" * 78)
seg = t[start:end]
found = False
for m in re.finditer(r"(?i)hunter", seg):
    found = True
    a = max(0, m.start() - 200); b = min(len(seg), m.end() + 200)
    print("-" * 70); print(" ".join(seg[a:b].split()))
if not found:
    print("(no occurrence of 'Hunter' in the Madison County Marriages section)")
