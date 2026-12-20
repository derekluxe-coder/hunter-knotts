import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def gb(q):
    u = "https://www.googleapis.com/books/v1/volumes"
    try:
        r = S.get(u, params={"q": q, "maxResults": 20}, timeout=120)
        j = r.json()
        print("=" * 72)
        print("GOOGLE BOOKS q=%s  HTTP %s total=%s" % (q, r.status_code, j.get("totalItems")))
        for it in j.get("items", [])[:20]:
            v = it.get("volumeInfo", {})
            a = it.get("accessInfo", {})
            print("  - %-70s" % (v.get("title", "")[:70]))
            print("      %s | %s | viewability=%s | pdf=%s" %
                  (", ".join(v.get("authors", []) or [])[:50], v.get("publishedDate"),
                   a.get("viewability"), (a.get("pdf") or {}).get("isAvailable")))
            print("      ", v.get("previewLink", "")[:150])
    except Exception as e:
        print("GB ERROR", q, repr(e)[:200])

gb('"Jessamine County" wills abstracts Kentucky')
gb('"Jessamine County" Kentucky "guardian" settlements abstracts')
gb('intitle:Jessamine Kentucky estates index')

def get(tag, url, maxlen=1200):
    try:
        r = S.get(url, timeout=150)
        print("=" * 72)
        print(tag, "HTTP", r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("url:", url)
        open(os.path.join(OUT, "kdla_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(r.text)
        t = r.text
        s = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
        s = re.sub(r"(?s)<[^>]+>", " ", s)
        print(" ".join(s.split())[:maxlen])
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:200])

get("kdla_home", "https://kdla.ky.gov/")
get("kdla_search", "https://kdla.ky.gov/Researchers/Pages/default.aspx")
