import json, os
ROOT = r"C:\users\derek\hunter-knotts"
ps = json.load(open(os.path.join(ROOT, "record/persons.json")))
print("n persons:", len(ps))
print("sample keys:", list(ps[0].keys()))


def ahns_of(p):
    a = p.get("ahn")
    if isinstance(a, list):
        return [x for x in a]
    return [a] if a is not None else []


for t in (1320, 1321, 2640, 2641, 660, 661, 98, 99, 49):
    m = [p for p in ps if t in ahns_of(p)]
    print("ahn", t, ":", [(p.get("name"), p.get("tier")) for p in m] or "ABSENT")

# after slots 98/99 closed via E0332, did persons get added?
print("\ntiers present:", sorted({str(p.get('tier')) for p in ps}))
