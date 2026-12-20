import json, re, sys, collections

GED = "record/hunter-knotts.ged"
raw = open(GED, encoding="utf-8").read()
lines = raw.split("\n")

# ---- parse INDI blocks straight out of the bytes ----
blocks = collections.OrderedDict()
cur = None
for i, ln in enumerate(lines, 1):
    m = re.match(r"^0 @(P\d+)@ INDI$", ln)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if re.match(r"^0 ", ln):
        cur = None; continue
    if cur:
        blocks[cur].append((i, ln))

print("INDI records parsed from bytes:", len(blocks))

living = [k for k, v in blocks.items() if any(l == "1 NAME Living /Living/" for _, l in v)]
print("INDI with 'Living /Living/' name:", len(living), living)

nonliving = [k for k in blocks if k not in living]
print("non-living INDI:", len(nonliving))

def has_date_tag(pid):
    return any(re.match(r"^1 (BIRT|DEAT|BURI)$", l) for _, l in blocks[pid])

dateless = [k for k in nonliving if not has_date_tag(k)]
print("non-living INDI with NO BIRT/DEAT/BURI tag at all:", len(dateless))

# also count via 2 DATE presence under those tags (stricter: tag present but no DATE)
tag_no_date = []
for k in nonliving:
    v = blocks[k]
    for idx, (ln_no, l) in enumerate(v):
        if re.match(r"^1 (BIRT|DEAT|BURI)$", l):
            nxt = v[idx + 1][1] if idx + 1 < len(v) else ""
            if not nxt.startswith("2 DATE"):
                tag_no_date.append((k, l, ln_no))
print("event tags emitted with no 2 DATE child:", len(tag_no_date), tag_no_date[:5])

# ---- join to persons_joined.json ----
pj = json.load(open("record/persons_joined.json", encoding="utf-8"))
by = {p["id"]: p for p in pj}
print("persons_joined count:", len(pj))
print("persons_joined living=true count:", sum(1 for p in pj if p.get("living")))

YEAR = re.compile(r"\b(1[5-9]\d\d|20[0-2]\d)\b")
with_ls_year = []
with_lp = []
for k in dateless:
    p = by.get(k, {})
    ls = p.get("life_string") or ""
    lp = p.get("life_parsed")
    if YEAR.search(ls):
        with_ls_year.append((k, p.get("name"), ls))
    if isinstance(lp, dict) and (lp.get("birth_year") or lp.get("death_year")):
        with_lp.append((k, p.get("name"), lp))

print("dateless WITH a year in life_string:", len(with_ls_year))
print("dateless WITH structured life_parsed year:", len(with_lp))
for r in with_ls_year[:8]:
    print("   ", r[0], r[1], '"%s"' % r[2])
print("--- life_parsed sample ---")
for r in with_lp[:8]:
    print("   ", r[0], r[1], r[2])

# ---- does the person record actually hold birth/death/burial facts? ----
print("--- do dateless persons have p['birth'/'death'/'burial'] in persons_joined? ---")
hold = [k for k in dateless if any(by.get(k, {}).get(x) for x in ("birth", "death", "burial"))]
print("dateless persons that DO have a birth/death/burial fact object:", len(hold), hold[:10])

# ---- the three named persons ----
print("--- named persons ---")
for pid in ("P0006", "P0012", "P0020"):
    p = by.get(pid, {})
    print(pid, "|", p.get("name"), "| life_string=", repr(p.get("life_string")),
          "| life_parsed=", p.get("life_parsed"),
          "| birth=", p.get("birth"), "| death=", p.get("death"), "| burial=", p.get("burial"))
    print("   GED lines:", [(n, l) for n, l in blocks.get(pid, [])])

# ---- day precision claim: how many dateless have DAY-precision in life_string? ----
DAYRE = re.compile(r"\b\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}", re.I)
day = [(k, by[k].get("life_string")) for k in dateless if DAYRE.search(by.get(k, {}).get("life_string") or "")]
print("dateless with DAY-precision date text in life_string:", len(day))
for r in day[:10]:
    print("   ", r)

# ---- where does life_string come from? is it record-grade? ----
print("--- provenance fields present on a dateless person ---")
if dateless:
    ex = by[dateless[0]]
    print(dateless[0], sorted(ex.keys()))
