import json, re, collections, io
G = open("record/hunter-knotts.ged", encoding="utf-8").read().split("\n")
persons = json.load(open("record/persons.json", encoding="utf-8"))
pj = json.load(open("record/persons_joined.json", encoding="utf-8"))
by_id = {p["id"]: p for p in pj}

# ---- 1. locate every SEX line, with its INDI owner and 1-based ged line no.
cur = None
sexline = {}      # id -> (lineno, value)
nameline = {}
order = []
for i, l in enumerate(G, 1):
    m = re.match(r"^0 @(\w+)@ INDI$", l)
    if m: cur = m.group(1); order.append(cur); continue
    if l.startswith("0 "): cur = None; continue
    if cur and l.startswith("1 SEX "): sexline[cur] = (i, l[6:])
    if cur and l.startswith("1 NAME "): nameline[cur] = (i, l[7:])

vals = collections.Counter(v for _, v in sexline.values())
print("INDI count in ged:", len(order))
print("SEX value tally:", dict(vals))
print("INDI with NO SEX line:", len(order) - len(sexline))
print()
print("--- every SEX U row ---")
for pid,(ln,v) in sexline.items():
    if v == "U":
        src = by_id.get(pid, {})
        print(f"{pid}  ged line {ln}  SEX {v}  nameline={nameline[pid][0]}:'{nameline[pid][1]}'"
              f"  json_name={src.get('name')!r}  ahn={src.get('ahn')}  living={src.get('living')}")
print()
# ---- 2. does 'living' in persons.json match exactly those four?
living = [p["id"] for p in pj if p.get("living")]
print("living=true in persons_joined.json:", living)
living_raw = [p["id"] for p in persons if p.get("living")]
print("living=true in persons.json      :", living_raw)
print("set(SEX U) == set(living)?", set(k for k,(l,v) in sexline.items() if v=="U") == set(living))
