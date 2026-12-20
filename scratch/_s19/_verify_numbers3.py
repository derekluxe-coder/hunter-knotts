import json, os, re, collections
ROOT = r"C:\users\derek\hunter-knotts"
TK = os.path.join(ROOT, "scratch", "tk_results")
wl = json.load(open(os.path.join(ROOT, "record/work_ledger.json")))["items"]
tk = [i for i in wl if i["type"] == "transkribus_read" and i["status"] == "prepped"]
keys = [i["key"] for i in tk]
pc = json.load(open(os.path.join(ROOT, "scratch/_s19/parentage_counts.json")))

# why the char gap? compare a few per-key
print("key | artifact_chars | disk_txt_chars | disk_bytes | xml_chars")
gap_tot_disk = 0
for k in keys[:6]:
    fp = os.path.join(TK, k + ".txt")
    d = len(open(fp, encoding="utf-8", errors="replace").read()) if os.path.exists(fp) else None
    b = os.path.getsize(fp) if os.path.exists(fp) else None
    xp = os.path.join(TK, k + ".page.xml")
    x = len(open(xp, encoding="utf-8", errors="replace").read()) if os.path.exists(xp) else None
    print(f"  {k} | {pc[k]['chars']} | {d} | {b} | {x}")

# does artifact chars == sum over ALL variant files sharing the page?
print()
tot_disk = sum(len(open(os.path.join(TK, k + ".txt"), encoding="utf-8",
               errors="replace").read()) for k in keys
               if os.path.exists(os.path.join(TK, k + ".txt")))
print("sum disk .txt chars:", tot_disk)
print("sum artifact chars :", sum(v["chars"] for v in pc.values()))

# lines check
tot_lines = sum(v["lines"] for v in pc.values())
print("sum artifact lines :", tot_lines)
print("disk+lines (if CRLF double-counted):", tot_disk + tot_lines)

# 4-of-351: keys whose leading number matches a registered media number
srcs = json.load(open(os.path.join(ROOT, "record/sources.json")))
imgs = [s.get("image") or "" for s in srcs if isinstance(s, dict)]
mednum = {}
for im in imgs:
    m = re.match(r"media/(\d+)_", im)
    if m:
        mednum[m.group(1)] = im
matched = []
for k in keys:
    m = re.match(r"(\d+)_", k)
    if m and m.group(1) in mednum:
        matched.append((k, mednum[m.group(1)]))
print("\nkeys whose leading media number IS a registered source:", len(matched))
for k, im in sorted(matched):
    print("   ", k, "->", im)
