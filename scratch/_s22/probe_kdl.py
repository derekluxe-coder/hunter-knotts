import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def j(tag, url, maxlen=2500):
    try:
        r = S.get(url, timeout=120)
        print("=" * 72)
        print(tag, "HTTP", r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("url:", url)
        open(os.path.join(OUT, "kdl_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(r.text)
        print(r.text[:maxlen])
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:200])

# ContentDM legacy dmwebservices API
base = "https://kdl.kyvl.org/digital/bl/dmwebservices/index.php?q="
j("collections", base + "dmGetCollectionList/json")
j("search_jessamine", base + "dmQuery/all/CISOSEARCHALL^Jessamine^all^and/title!subjec/nosort/50/0/1/0/0/0/json")
j("search_estates", base + "dmQuery/all/CISOSEARCHALL^Jessamine estates^all^and/title/nosort/50/0/1/0/0/0/json")
