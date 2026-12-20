import json, re, html
srcs = json.load(open('record/sources.json', encoding='utf-8'))
for s in srcs:
    if s.get("caption"): s["caption"] = html.unescape(s["caption"])
L = []
for s_ in srcs:
    t = re.sub(r"[\r\n\t]+"," ",(s_.get("caption") or s_["id"])).strip()
    L.append(len(t))
import bisect
L.sort()
n=len(L)
print("n =", n)
for b in (200, 248, 255-7, 500, 1000, 2000, 4000):
    print(f"  captions > {b:5d} chars: {sum(1 for x in L if x>b):4d}")
print("\ntruncated at 200 but would FIT in one spec-legal 5.5.1 line (<=248 val): ",
      sum(1 for x in L if 200 < x <= 248))
print("median caption len:", L[n//2], " mean:", sum(L)//n, " max:", L[-1])
# how many sources lose >1000 chars
lost=[x-200 for x in L if x>200]
print("sources losing >1000 chars:", sum(1 for x in lost if x>1000))
print("sources losing >4000 chars:", sum(1 for x in lost if x>4000))
