import json, io

def load(p):
    return json.load(io.open(p, encoding="utf-8"))

persons = load("record/persons.json")
if isinstance(persons, dict):
    plist = persons.get("persons", persons)
else:
    plist = persons

def iterp(o):
    if isinstance(o, list):
        for x in o:
            yield x
    elif isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, dict):
                v = dict(v)
                v.setdefault("_key", k)
                yield v

hits = []
for p in iterp(plist):
    s = json.dumps(p, ensure_ascii=False)
    if "Enos" in s or "ENOS" in s:
        hits.append(p)
print("PERSONS matching ENOS:", len(hits))
for p in hits:
    print("-" * 70)
    print(json.dumps(p, ensure_ascii=False, indent=1)[:3000])

ev = load("record/events.json")
evl = ev.get("events", ev) if isinstance(ev, dict) else ev
cnt = 0
print("=" * 70)
print("EVENTS matching ENOS / Hutson:")
for e in iterp(evl):
    s = json.dumps(e, ensure_ascii=False)
    if "Enos" in s or "ENOS" in s:
        cnt += 1
        print("-" * 60)
        print(json.dumps(e, ensure_ascii=False, indent=1)[:2500])
print("total events:", cnt)
