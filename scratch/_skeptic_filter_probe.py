import json, sys
sys.setrecursionlimit(100000)

def extract(fn):
    s = open(fn, encoding="utf-8", errors="replace").read()
    i = s.find("var P = [")
    if i < 0:
        i = s.find("var P=[")
    a = s.index("[", i)
    d = 0
    instr = False
    esc = False
    b = None
    for k in range(a, len(s)):
        c = s[k]
        if esc:
            esc = False
            continue
        if c == "\\":
            esc = True
            continue
        if c == '"':
            instr = not instr
            continue
        if instr:
            continue
        if c == "[":
            d += 1
        elif c == "]":
            d -= 1
            if d == 0:
                b = k + 1
                break
    return json.loads(s[a:b])

for fn in ["deploy/main/index.html", "deploy/share/index.html",
           "snap/main/index.html", "snap/share/index.html"]:
    P = extract(fn)
    byA = {}
    for p in P:
        byA[p["ahn"]] = p          # same as JS: last wins
    pos = set()

    def layout(x):
        if x not in byA:
            return None
        layout(x * 2)
        layout(x * 2 + 1)
        pos.add(x)

    layout(1)
    ahns = [p["ahn"] for p in P]
    drawn = [p for p in P if p["ahn"] in pos]
    missing = sorted(set(ahns) - pos)
    tiers = {}
    for p in P:
        tiers[p["t"]] = tiers.get(p["t"], 0) + 1
    print(fn)
    print("   cards=%d unique_ahn=%d drawn=%d tiers=%s" % (len(P), len(set(ahns)), len(drawn), tiers))
    print("   NOT drawn (no pos): %s" % missing)
    print("   max ahn=%d  col=%d" % (max(ahns), max(ahns).bit_length() - 1))
