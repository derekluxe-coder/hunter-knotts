import json, urllib.parse, requests, urllib3
urllib3.disable_warnings()

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36",
      "Accept": "application/json, text/plain, */*"}
S = requests.Session(); S.headers.update(UA); S.verify = False

# CONTENTdm dmwebservices + the newer /digital/api routes
tests = [
    ("collections", "https://kdl.kyvl.org/digital/api/collections"),
    ("dmws-collections", "https://kdl.kyvl.org/digital/bl/dmwebservices/index.php?q=dmGetCollectionList/json"),
    ("search-all", "https://kdl.kyvl.org/digital/api/search/searchterm/" + urllib.parse.quote("Madison County order book") + "/maxRecords/50"),
    ("search-hunter", "https://kdl.kyvl.org/digital/api/search/searchterm/" + urllib.parse.quote("Madison County court order") + "/maxRecords/50"),
]
for name, url in tests:
    try:
        r = S.get(url, timeout=90)
        print("=" * 74)
        print(name, r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print(url)
        print(r.text[:1500])
    except Exception as e:
        print("=" * 74); print(name, "ERROR", repr(e)[:220])
