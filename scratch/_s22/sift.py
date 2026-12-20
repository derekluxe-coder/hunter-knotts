import json, os, re, sys
P = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(P, "run2.json"), encoding="utf-8"))

WANT = {
    "montgomery_arch": r"Montgomery",
    "garner_enoch": r"Garner",
    "jones_matthew_rev": r"Jones",
    "jones_matthew_1812": r"Jones",
    "reynolds_thomas_rev": r"Reynolds",
    "reynolds_thomas_1812": r"Reynolds",
    "bybee_rev": r"Bybee",
    "crumpler_rev": r"Crumpler",
    "bouse_bowse": r"Bo?wse",
}

for r in d:
    lab = r["label"]
    if lab not in WANT:
        continue
    pat = re.compile(WANT[lab], re.I)
    print("#" * 82)
    print("%s  q=%s  series=%s  TOTAL=%s" % (lab, r["query"], r["series_naid"], r["total"]))
    n = 0
    for row in r["rows"]:
        t = row["title"] or ""
        if not pat.search(t):
            continue
        n += 1
        print("-" * 78)
        print("  NAID %s  obj=%s" % (row["naId"], row["objects"]))
        print("  TITLE: %s" % t)
        print("  URL:   %s" % row["url"])
        if row["scope"]:
            print("  SCOPE: %s" % row["scope"])
    print("  (surname-matching rows shown: %d of %d returned)" % (n, len(r["rows"])))
