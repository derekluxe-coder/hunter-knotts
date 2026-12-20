import os, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"
os.makedirs(OUT, exist_ok=True)

IDENT = "jessaminecountyk17991826slsn"
md = S.get("https://archive.org/metadata/%s" % IDENT, timeout=120).json()
json.dump(md, open(os.path.join(OUT, "ia_%s_meta.json" % IDENT), "w"), indent=1)
m = md.get("metadata", {})
for k in ("identifier", "title", "creator", "date", "publisher", "language", "mediatype", "collection"):
    print("%-12s %s" % (k, m.get(k)))
print("server:", md.get("server"), "dir:", md.get("dir"))
print("-" * 70)
for f in md.get("files", []):
    print("%-58s %-16s %s" % (f.get("name"), f.get("format"), f.get("size")))
