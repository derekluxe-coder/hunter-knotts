import json, io, os

def load(p):
    return json.load(io.open(p, encoding="utf-8"))

def ctx(fn, terms, width=900):
    p = os.path.join("record", fn)
    s = json.dumps(load(p), ensure_ascii=False)
    seen = set()
    for t in terms:
        i = 0
        while True:
            i = s.find(t, i)
            if i < 0:
                break
            a = max(0, i - width // 2)
            b = min(len(s), i + width // 2)
            key = a // 400
            if key not in seen:
                seen.add(key)
                print("-" * 70)
                print("[%s @%d for %r]" % (fn, i, t))
                print(s[a:b])
            i += 1

ctx("events.json", ["Jones Cemetery", "Hutson"])
print("=" * 72)
ctx("sources.json", ["Hutson", "HUTSON", "Jones Cemetery"])
print("=" * 72)
ctx("readings.json", ["Hutson"])
