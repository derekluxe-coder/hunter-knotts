import json, re, html, collections
srcs = json.load(open('record/sources.json', encoding='utf-8'))
print("sources.json entries:", len(srcs))

def build_py_way(s_):
    return re.sub(r"[\r\n\t]+", " ", (s_.get("caption") or s_["id"])).strip()

trunc = lost = 0
worst = None
caplens = []
for s_ in srcs:
    t = build_py_way(s_)
    caplens.append((len(t), s_['id']))
    if len(t) > 200:
        kept = t[:200].rsplit(" ", 1)[0]
        trunc += 1
        lost += len(t) - len(kept)
        if worst is None or (len(t)-len(kept)) > worst[0]:
            worst = (len(t)-len(kept), len(t), len(kept), s_['id'])
print("BUILD.PY-EXACT  truncated:", trunc, " chars dropped:", lost)
print("worst (dropped, total, kept, id):", worst)

# the finding's own script (adds html.unescape, slices [:299])
trunc2 = lost2 = 0
for s_ in srcs[:299]:
    t = re.sub(r"[\r\n\t]+"," ", html.unescape(s_.get('caption') or s_['id'])).strip()
    if len(t) > 200:
        trunc2 += 1; lost2 += len(t) - len(t[:200].rsplit(' ',1)[0])
print("FINDING-SCRIPT  truncated:", trunc2, " chars dropped:", lost2)

caplens.sort(reverse=True)
print("\ntop 5 caption lengths:", caplens[:5])
print("captions >200:", sum(1 for n,_ in caplens if n>200), "of", len(caplens))
