import re, os, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"
os.makedirs(OUT, exist_ok=True)

ID = "xt74xg9f598g"
urls = [
    ("catalog", "https://exploreuk.uky.edu/catalog/%s" % ID),
    ("text", "https://exploreuk.uky.edu/catalog/%s/text" % ID),
    ("mets", "https://exploreuk.uky.edu/dips/%s/data/mets.xml" % ID),
]
for name, u in urls:
    try:
        r = S.get(u, timeout=180)
        p = os.path.join(OUT, "%s_%s.txt" % (ID, name))
        open(p, "w", encoding="utf-8", errors="replace").write(r.text)
        print("=" * 70)
        print(name, r.status_code, r.headers.get("content-type"), "len", len(r.text), "->", p)
        print("final", r.url)
        print(r.text[:600].replace("\n", " ")[:600])
    except Exception as e:
        print("=" * 70); print(name, "ERROR", repr(e)[:250])
