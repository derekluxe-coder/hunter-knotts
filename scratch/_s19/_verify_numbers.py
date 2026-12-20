import json, statistics, os, re, glob
ROOT = r"C:\users\derek\hunter-knotts"
p = json.load(open(os.path.join(ROOT, "scratch/_s19/parentage_counts.json")))
tot = sum(v["chars"] for v in p.values())
print("n entries:", len(p))
print("TOTAL CHARS:", tot)
ch = sorted(v["chars"] for v in p.values())
print("chars min/median/max:", ch[0], statistics.median(ch), ch[-1])
print("files under 200 chars:", sum(1 for c in ch if c < 200))
par = [k for k, v in p.items() if v["par"] % 1000 != 0 or v["par"] != 0]
par = [k for k, v in p.items() if v["par"] != 0]
hh = [k for k, v in p.items() if v["hh"] != 0]
print("par nonzero:", len(par), " hh nonzero:", len(hh),
      " union:", len(set(par) | set(hh)))
print("par ge 2:", sum(1 for v in p.values() if v["par"] >= 2))
print("hh ge 2:", sum(1 for v in p.values() if v["hh"] >= 2))
print("par ge 2 or hh ge 2:",
      sum(1 for v in p.values() if v["par"] >= 2 or v["hh"] >= 2))
mll = [v["chars"] / v["lines"] for v in p.values() if v["lines"]]
print("median mean-line-length: %.4f" % statistics.median(mll))
print("n with lines==0:", sum(1 for v in p.values() if not v["lines"]))

# independent: measure straight off disk from the ledger
wl = json.load(open(os.path.join(ROOT, "record/work_ledger.json")))["items"]
tk = [i for i in wl if i["type"] == "transkribus_read" and i["status"] == "prepped"]
print("\n--- independent from ledger artifacts ---")
print("prepped transkribus_read:", len(tk))
tot2 = 0
nxml = 0
missing = []
chars2 = []
for i in tk:
    arts = i.get("artifacts") or []
    txts = [a for a in arts if a.endswith(".txt")]
    got = False
    for a in txts:
        fp = os.path.join(ROOT, a.replace("/", os.sep))
        if os.path.exists(fp):
            n = len(open(fp, encoding="utf-8", errors="replace").read())
            tot2 += n
            chars2.append(n)
            got = True
            break
    if not got:
        missing.append(i["key"])
    stem = i["key"]
    if os.path.exists(os.path.join(ROOT, "scratch", "tk_results", stem + ".page.xml")):
        nxml += 1
print("total chars (off disk):", tot2)
print("items whose .txt artifact is MISSING on disk:", len(missing), missing[:6])
print("items with <stem>.page.xml present:", nxml, "of", len(tk))
