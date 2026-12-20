import os, re, json, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def get(tag, url, maxlen=1800, raw=False):
    try:
        r = S.get(url, timeout=150)
        print("=" * 72)
        print(tag, "HTTP", r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("url:", url)
        open(os.path.join(OUT, "p2_%s.txt" % tag), "w", encoding="utf-8", errors="replace").write(r.text)
        t = r.text
        if raw or "json" in (r.headers.get("content-type") or ""):
            print(t[:maxlen])
        else:
            s = re.sub(r"(?is)<(script|style).*?</\1>", " ", t)
            s = re.sub(r"(?s)<[^>]+>", " ", s)
            print(" ".join(s.split())[:maxlen])
        return r
    except Exception as e:
        print("=" * 72); print(tag, "ERROR", repr(e)[:220]); return None

base = "https://kdl.kyvl.org/digital/bl/dmwebservices/index.php?q="
get("kdl_jess_all", base + "dmQuery/jess/0/title!subjec!type!descri/nosort/200/0/1/0/0/0/json", 3000)

# ExploreUK solr index (separate host - may skip the bot wall)
get("solr_jess_wpa", "https://solrindex.uky.edu/catalog/xt74xg9f598g")
get("solr_search", "https://solrindex.uky.edu/catalog?q=Jessamine+estates&search_field=all_fields")
