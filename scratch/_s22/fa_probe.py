import re, requests, urllib3, json
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
B = "https://ekuprimarysources.libraryhost.com"

paths = [
    "/repositories/2/resources/4/collection_organization",
    "/repositories/2/resources/4/inventory",
    "/repositories/2/resources/4/search?q=guardian",
    "/repositories/2/resources/4",
    "/search?utf8=%E2%9C%93&op%5B%5D=&q%5B%5D=guardianship&limit=archival_object&filter_fields%5B%5D=resource&filter_values%5B%5D=%2Frepositories%2F2%2Fresources%2F4",
]
for p in paths:
    try:
        r = S.get(B + p, timeout=120)
        t = re.sub(r"(?is)<(script|style).*?</\1>", " ", r.text)
        t = re.sub(r"(?s)<[^>]+>", " ", t)
        t = " ".join(t.split())
        print("=" * 76)
        print(p, r.status_code, "len", len(r.text))
        print(t[:3000])
    except Exception as e:
        print("=" * 76); print(p, "ERROR", repr(e)[:200])
