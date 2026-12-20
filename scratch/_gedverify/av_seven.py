import json, re
R = r"C:/users/derek/hunter-knotts/"
E = json.load(open(R+"record/events.json", encoding="utf-8"))
PJ = json.load(open(R+"record/persons_joined.json", encoding="utf-8"))
G = open(R+"record/hunter-knotts.ged", encoding="utf-8").read().splitlines()
fams = {}
cur = None
for l in G:
    m = re.match(r"^0 @(F\d+)@ FAM$", l)
    if m:
        cur = m.group(1); fams[cur] = {"HUSB": None, "WIFE": None}; continue
    if l.startswith("0 "):
        cur = None; continue
    if cur:
        m = re.match(r"^1 (HUSB|WIFE) @([^@]+)@$", l)
        if m: fams[cur][m.group(1)] = m.group(2)
infam = set(v for r in fams.values() for v in r.values() if v)
def norm(s): return set(re.findall(r"\w+", (s or "").lower()))
def findp(ahn, name):
    if ahn is not None:
        for p in PJ:
            if ahn in (p.get("ahn") or []): return p
    best = None; score = 0
    for p in PJ:
        sc = len(norm(name) & norm(p["name"]))
        if sc > score: score = sc; best = p
    return best if score >= 2 else None
for eid in ["E0041", "E0044", "E0052", "E0077", "E0099", "E0101", "E0130"]:
    e = [x for x in E if x.get("event_id") == eid][0]
    p = findp(e.get("person_ahn"), e.get("person_name"))
    sp = findp(e.get("spouse_ahn"), e.get("spouse_name"))
    print("%s %-11s %-36s x %-28s | subj=%-10s inFAM=%-5s | spouse=%s" % (
        eid, e["date"], e["person_name"][:36], str(e.get("spouse_name"))[:28],
        (p["id"] if p else "NOT-IN-DB"), (str(p["id"] in infam) if p else "-"),
        (sp["id"] if sp else "NOT-IN-DB")))
