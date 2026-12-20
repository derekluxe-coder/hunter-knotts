import urllib.parse, requests, json

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

tests = [
    ("exploreuk-json", "https://exploreuk.uky.edu/catalog.json?q=" + urllib.parse.quote("Madison County Historical Records Survey inventory county archives") + "&search_field=all_fields"),
    ("exploreuk-html", "https://exploreuk.uky.edu/catalog?q=" + urllib.parse.quote("inventory of the county archives of Kentucky Madison") + "&search_field=all_fields"),
    ("hathi-catalog", "https://catalog.hathitrust.org/Search/Home?lookfor=" + urllib.parse.quote("inventory of the county archives of Kentucky Madison") + "&type=all"),
    ("hathi-fts", "https://babel.hathitrust.org/cgi/ls?q1=" + urllib.parse.quote('"Madison County" Kentucky "order book"') + ";a=srchls;anyall1=all;field1=ocr;lmt=ft;sz=10"),
    ("kdl", "https://kdl.kyvl.org/catalog?q=" + urllib.parse.quote("Madison County court order") + "&search_field=all_fields"),
    ("kdl-root", "https://kdl.kyvl.org/"),
]
for name, url in tests:
    try:
        r = requests.get(url, headers=UA, timeout=60, allow_redirects=True)
        print("=" * 70)
        print(name, r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("final:", r.url)
        print(r.text[:600].replace("\n", " "))
    except Exception as e:
        print("=" * 70); print(name, "ERROR", repr(e)[:250])
