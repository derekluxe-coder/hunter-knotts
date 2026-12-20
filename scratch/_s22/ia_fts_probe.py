import json, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/1.0"}
q = '"Madison County" "order book" Kentucky guardian'

cands = [
    ("fts-hits", "https://ia-fts.archive.org/api/v1/search/hits?q=" + urllib.parse.quote(q) + "&size=5"),
    ("scrape-beta", "https://archive.org/services/search/beta/page_production/scrape.json?user_query=" + urllib.parse.quote(q) + "&hits_per_page=5&page=1&aggregations=false&sin=TXT"),
    ("search-v1", "https://archive.org/services/search/v1/scrape?q=" + urllib.parse.quote(q) + "&count=5"),
    ("beta-sr", "https://archive.org/services/search/beta/page_production/scrape.json?user_query=" + urllib.parse.quote(q) + "&hits_per_page=5&page=1&sin=TXT&aggregations=false&client_url=https%3A%2F%2Farchive.org%2Fsearch"),
]

for name, url in cands:
    try:
        r = requests.get(url, headers=UA, timeout=60)
        print("=" * 70)
        print(name, r.status_code, r.headers.get("content-type"))
        print(url)
        t = r.text
        print(t[:1200])
    except Exception as e:
        print("=" * 70)
        print(name, "ERROR", repr(e))
