"""Independent re-verification of spec-structure finding #6 (ged_name surname split).
READ-ONLY. Writes nothing outside this dir (writes nothing at all).
"""
import json, io, re, sys, os

ROOT = r"C:\users\derek\hunter-knotts"
GED = os.path.join(ROOT, "record", "hunter-knotts.ged")

raw = open(GED, "rb").read()
text = raw.decode("utf-8")
lines = text.split("\n")
# 1-indexed physical lines as a reader/sed would count them
phys = [l.rstrip("\r") for l in lines]

# Parse INDI records: track current xref and its 1 NAME lines
cur = None
name_rows = []  # (lineno, xref, namevalue)
for i, l in enumerate(phys, start=1):
    m = re.match(r"^0 @([^@]+)@ INDI\s*$", l)
    if m:
        cur = m.group(1); continue
    if re.match(r"^0 ", l):
        cur = None; continue
    m = re.match(r"^1 NAME (.*)$", l)
    if m and cur:
        name_rows.append((i, cur, m.group(1)))

print("GED md5 check: lines=%d bytes=%d" % (len(phys), len(raw)))
print("INDI NAME rows: %d" % len(name_rows))

# extract surname between slashes, exactly as GEDCOM 5.5.1 says an importer must
def surname_of(v):
    m = re.search(r"/(.*?)/", v)
    return m.group(1) if m else None

def givn_of(v):
    # text before the first slash, trimmed
    idx = v.find("/")
    return v[:idx].strip() if idx >= 0 else v.strip()

# load persons json (source of truth) to map xref -> name
idmap = json.load(open(os.path.join(ROOT, "record", "idmap.json"), encoding="utf-8"))
pj = json.load(open(os.path.join(ROOT, "record", "persons_joined.json"), encoding="utf-8"))
if isinstance(pj, dict):
    for k in ("persons", "people", "records"):
        if k in pj: pj = pj[k]; break
byid = {}
for p in pj:
    pid = p.get("id") or p.get("pid") or p.get("person_id")
    byid[pid] = p

# reproduce build.py ged_name exactly
def ged_name(n):
    t = (n or "").split()
    return f"{' '.join(t[:-1])} /{t[-1]}/" if len(t) > 1 else f"/{n}/"

print("\n=== ALL 167 name rows: xref, ged text, extracted surname, json name ===")
mismatch_emit = []
for ln, x, v in name_rows:
    p = byid.get(x)
    jn = (p or {}).get("name")
    if jn is not None:
        if ged_name(jn) != v:
            mismatch_emit.append((ln, x, v, jn))
print("rows where ged_name(json name) != emitted NAME value: %d" % len(mismatch_emit))
for r in mismatch_emit[:20]:
    print("   ", r)

# The finding's specific claims, checked one at a time
claims = [
 ("Joannes Br", "Humprechtshausen"),
]
print("\n=== surnames that are not plausible surnames ===")
suspicious = []
for ln, x, v in name_rows:
    s = surname_of(v)
    if s is None:
        suspicious.append((ln, x, v, s, "NO SLASHES"))
        continue
    bad = None
    if re.search(r"\d", s): bad = "contains digit"
    elif re.search(r"[()\[\]?]", s): bad = "contains bracket/paren/question"
    elif s != s.strip(): bad = "leading/trailing space"
    elif s.lower() in ("shepherd","wife","of","the","sit","identified","surname","sterbebuch","son","daughter","widow","junior","senior"):
        bad = "common noun/occupation"
    elif s == "Humprechtshausen": bad = "place name"
    if bad:
        suspicious.append((ln, x, v, s, bad))

print("suspicious surnames (%d):" % len(suspicious))
for ln, x, v, s, why in suspicious:
    jn = (byid.get(x) or {}).get("name")
    print("  line %d %s: ged=%r surname=%r  [%s]  json_name=%r" % (ln, x, v, s, why, jn))

print("\n=== every json name with a comma, and the surname the emitter chose ===")
com = []
for ln, x, v in name_rows:
    jn = (byid.get(x) or {}).get("name")
    if jn and "," in jn:
        com.append((ln, x, jn, surname_of(v), givn_of(v)))
print("count=%d" % len(com))
for ln, x, jn, s, g in com:
    print("  line %d %s: json=%r -> surname=%r  given=%r" % (ln, x, jn, s, g))

print("\n=== names containing 'nee'/'née' ===")
n = 0
for ln, x, v in name_rows:
    jn = (byid.get(x) or {}).get("name") or ""
    if "n\u00e9e" in jn.lower() or re.search(r"\bnee\b", jn.lower()):
        n += 1
        print("  line %d %s: json=%r -> ged=%r given=%r surname=%r" % (ln, x, jn, v, givn_of(v), surname_of(v)))
print("nee count=%d" % n)

print("\n=== GIVN/SURN/NICK/NAME TYPE subtags present anywhere? ===")
for tag in ("GIVN","SURN","NICK","NPFX","NSFX","SPFX","TYPE","_MARNM"):
    c = sum(1 for l in phys if re.match(r"^\d %s( |$)" % tag, l))
    print("  %s: %d" % (tag, c))

print("\n=== how many of 167 have a >2-token name (i.e. multi-word) ===")
multi = 0
for ln,x,v in name_rows:
    jn = (byid.get(x) or {}).get("name") or ""
    if len(jn.split()) > 2: multi += 1
print("json names with >2 whitespace tokens: %d" % multi)
