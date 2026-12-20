import os, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"
u = "https://archive.org/download/jessaminecountyk17991826slsn/jessaminecountyk17991826slsn_page_numbers.json"
p = os.path.join(OUT, "ia_page_numbers.json")
if not os.path.exists(p):
    r = S.get(u, timeout=120)
    open(p, "wb").write(r.content)
    print("fetched", r.status_code, len(r.content))
d = json.load(open(p, encoding="utf-8", errors="replace"))
pages = d.get("pages", d)
print("type", type(pages), "n", len(pages))
for e in pages:
    if isinstance(e, dict):
        num = e.get("pageNumber")
        idx = e.get("leafNum", e.get("index"))
        if num in ("7", "14", "54", 7, 14, 54):
            print("printed page %-4s -> leafNum %s   %s" % (num, idx, {k: v for k, v in e.items() if k not in ("ocr_value",)}))
