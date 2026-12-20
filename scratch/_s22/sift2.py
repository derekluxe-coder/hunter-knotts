import json, os, re, sys
P = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(P, "titles2.json"), encoding="utf-8"))

# key -> regex of given names / places we care about
WANT = {
    "REV|Hunter":      r"\b(John|Thomas|Kentucky)\b",
    "1812|Hunter":     r"\b(John|Thomas)\b.*Hunter|Hunter.*\b(Kentucky|Ky)\b",
    "REV|Reynolds":    r"\bThomas Reynolds\b|Reynolds.*\b(Kentucky|Ky)\b",
    "1812|Reynolds":   r"\bThomas Reynolds\b|Reynolds.*\b(Kentucky|Ky)\b",
    "REV|Garner":      r"\bEnoch\b|Garner",
    "1812|Garner":     r"\bEnoch\b|Garner.*\b(Ohio|Indiana|Carolina)\b",
    "REV|Montgomery":  r"\bArchibald\b",
    "1812|Montgomery": r"\bArchibald\b|Montgomery.*\bIndiana\b",
    "REV|Jones":       r"\bMatthew Jones\b|\bMathew Jones\b",
    "1812|Jones":      r"\bMatthew Jones\b|\bMathew Jones\b|Jones.*\bIndiana\b",
    "REV|Bybee":       r"Bybee",
    "1812|Bouse":      r"Bouse",
}

for key, pat in WANT.items():
    v = d.get(key)
    if not v:
        continue
    rx = re.compile(pat, re.I)
    hits = [r for r in v["rows"] if rx.search((r["title"] or "") + " " + (r["scope"] or ""))]
    print("#" * 86)
    print("%s  total=%s unique_retrieved=%s  matching=%d" % (key, v["total"], v["unique"], len(hits)))
    for r in hits:
        print("-" * 82)
        print("  NAID %-11s obj=%-5s %s" % (r["naId"], r["objects"], r["title"]))
        print("  %s" % r["url"])
        if r["scope"]:
            print("  SCOPE: %s" % r["scope"])
