import re, os, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
p = "scratch/_s22/jess/ia_jess_wills_djvu.txt"
raw = open(p, encoding="utf-8", errors="replace").read()
pages = raw.split("\x0c")
print("djvu pages:", len(pages))
for i, pg in enumerate(pages):
    if re.search(r"HUNTER", pg, re.I):
        # find the printed page number token if present
        head = " ".join(pg.split())[:120]
        hits = [ln.strip() for ln in pg.splitlines() if re.search(r"HUNTER", ln, re.I)]
        print("=" * 70)
        print("djvu index %d  (0-based)  -> BookReader leaf n%d" % (i, i))
        print("  head:", head)
        for h in hits[:8]:
            print("   *", h[:150])
