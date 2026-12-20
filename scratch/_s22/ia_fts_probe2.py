import json, urllib.parse, requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/1.0"}
q = 'Madison County Kentucky order book guardian'
eq = urllib.parse.quote(q)

cands = [
    ("A", "https://api.archive.org/services/search/beta/page_production/scrape.json?user_query=" + eq + "&hits_per_page=5&page=1&aggregations=false"),
    ("B", "https://archive.org/services/search/beta/scrape.json?user_query=" + eq + "&hits_per_page=5&page=1"),
    ("C", "https://api.archive.org/services/search/v1/scrape?q=" + eq + "&count=100"),
    ("D", "https://archive.org/search.php?query=" + eq + "&sin=TXT&output=json"),
    ("E", "https://ia-petabox.archive.org/services/search/beta/page_production/scrape.json?user_query=" + eq),
    ("F", "https://archive.org/services/search/beta/page_production/scrape.json"),
]
for name, url in cands:
    try:
        r = requests.get(url, headers=UA, timeout=45)
        print("=" * 70); print(name, r.status_code, r.headers.get("content-type")); print(url)
        print(r.text[:800])
    except Exception as e:
        print("=" * 70); print(name, "ERROR", repr(e)[:200])

# per-item search-inside, which is the reliable route
def inside(item, term):
    m = requests.get("https://archive.org/metadata/" + item, headers=UA, timeout=45).json()
    server = m.get("server"); d1 = m.get("dir")
    url = ("https://" + server + "/BookReader/BookReaderSearch.php?url=ia600000.us.archive.org")
    # modern endpoint:
    u2 = ("https://" + server + "/BookReader/BookReaderJSIA.php?id=" + item + "&itemPath=" + urllib.parse.quote(d1) + "&server=" + server + "&format=jsonp&requestUri=/details/" + item)
    u3 = ("https://api.archivelab.org")
    u4 = ("https://" + server + "/fulltext/inside.php?item_id=" + item + "&doc=" + item + "&path=" + urllib.parse.quote(d1) + "&q=" + urllib.parse.quote(term))
    r = requests.get(u4, headers=UA, timeout=60)
    print("=" * 70); print("INSIDE", item, term, r.status_code)
    print(r.text[:1500])

inside("glimpsesofhistor00dorr", "Hunter")
