import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import run

QUERIES = [
    ("bybee_cornelius", '"Cornelius Bybee"'),
    ("bybee_neilly", '"Neilly Bybee"'),
    ("bybee_pension_fluvanna", 'Bybee Fluvanna'),
    ("jones_matthew_pension", '"Matthew Jones" pension'),
    ("reynolds_thomas_jessamine", '"Thomas Reynolds" Jessamine'),
    ("garner_enoch", '"Enoch Garner"'),
    ("montgomery_archibald", '"Archibald Montgomery" 1812'),
    ("bouse_adam", '"Adam Bouse"'),
    ("hunter_madison_ky", 'Hunter "Madison County" Kentucky pension'),
]

res = []
for label, q in QUERIES:
    r = run(label, q)
    res.append(r)
    print("=== %s :: %s" % (label, q))
    print("   total=%s err=%s" % (r["total"], r["error"]))
    for row in r["rows"][:6]:
        print("   - [%s] %s | lvl=%s obj=%s" % (row["naId"], (row["title"] or "")[:110], row["level"], row["objects"]))
    sys.stdout.flush()

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run1.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("\nSAVED run1.json")
