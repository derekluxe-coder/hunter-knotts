import json, re, html
srcs = json.load(open('record/sources.json', encoding='utf-8'))
for s in srcs:
    if s.get("caption"): s["caption"] = html.unescape(s["caption"])   # build.py:38-40

exp = []
trunc = lost = 0
worst = None
for s_ in srcs:
    t = re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()
    full = t
    if len(t) > 200:
        t = t[:200].rsplit(" ", 1)[0] + "…"
        trunc += 1
        d = len(full) - (len(t) - 1)
        lost += d
        if worst is None or d > worst[0]: worst = (d, len(full), len(t)-1, s_['id'])
    exp.append("1 TITL " + t)

print("sources:", len(srcs), " truncated:", trunc, " chars dropped:", lost)
print("worst (dropped, full_len, kept_len, id):", worst)

# compare to the real file
act = [l.rstrip("\n") for l in open('record/hunter-knotts.ged', encoding='utf-8') if l.startswith("1 TITL ")]
print("\nactual TITL lines in .ged:", len(act), " expected:", len(exp))
print("EXACT MATCH of every TITL line:", act == exp)
mism = [(i,a,e) for i,(a,e) in enumerate(zip(act,exp)) if a!=e]
print("mismatches:", len(mism))
for i,a,e in mism[:3]: print(" idx",i,"\n  act:",a[:120],"\n  exp:",e[:120])

print("\nactual lines ending in U+2026:", sum(1 for a in act if a.endswith("…")))
