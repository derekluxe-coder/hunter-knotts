import json, urllib.parse, requests, urllib3, re
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False

tests = [
    ("coll152", "https://digitalcollections.eku.edu/collections/show/152"),
    ("coll152-items", "https://digitalcollections.eku.edu/items/browse?collection=152"),
    ("omeka-api-coll", "https://digitalcollections.eku.edu/api/collections/152"),
    ("omeka-api-items", "https://digitalcollections.eku.edu/api/items?collection=152&per_page=50"),
    ("search-hunter", "https://digitalcollections.eku.edu/items/browse?search=&advanced%5B0%5D%5Belement_id%5D=&query=Hunter&query_type=keyword&record_types%5B%5D=Item&submit_search=Search"),
    ("usgw-toc", "http://usgwarchives.net/ky/madison/toc.html"),
]
for name, url in tests:
    try:
        r = S.get(url, timeout=90, allow_redirects=True)
        print("=" * 76)
        print(name, r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("final:", r.url)
        txt = r.text
        if "json" in (r.headers.get("content-type") or ""):
            print(txt[:2000])
        else:
            # strip tags for readability
            t = re.sub(r"(?is)<(script|style).*?</\1>", " ", txt)
            t = re.sub(r"(?s)<[^>]+>", " ", t)
            t = " ".join(t.split())
            print(t[:2500])
    except Exception as e:
        print("=" * 76); print(name, "ERROR", repr(e)[:220])
