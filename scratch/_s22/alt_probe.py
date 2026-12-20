import urllib.parse, requests, ssl, urllib3
urllib3.disable_warnings()

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
      "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
      "Accept-Language": "en-US,en;q=0.9"}

tests = [
    # KDL variants (SSL cert problem earlier)
    ("kdl-noverify", "https://kdl.kyvl.org/catalog?q=" + urllib.parse.quote("Madison County order book") + "&search_field=all_fields", False),
    ("kdl-http", "http://kdl.kyvl.org/", False),
    # ExploreUK alternate hosts / paths
    ("euk-oai", "https://exploreuk.uky.edu/oai?verb=Identify", True),
    ("euk-sitemap", "https://exploreuk.uky.edu/robots.txt", True),
    ("nyx", "https://nyx.uky.edu/dips/", True),
    # HathiTrust non-cloudflare APIs
    ("ht-bib-oclc", "https://catalog.hathitrust.org/api/volumes/brief/oclc/1589116.json", True),
    ("ht-solr", "https://solr-sdr-search.hathitrust.org/", True),
    # KDLA (Kentucky Dept for Libraries & Archives)
    ("kdla", "https://kdla.ky.gov/researchers/Pages/countyrecords.aspx", True),
]
for name, url, verify in tests:
    try:
        r = requests.get(url, headers=UA, timeout=60, verify=verify, allow_redirects=True)
        print("=" * 70)
        print(name, r.status_code, r.headers.get("content-type"), "len", len(r.text))
        print("final:", r.url)
        print(r.text[:500].replace("\n", " "))
    except Exception as e:
        print("=" * 70); print(name, "ERROR", repr(e)[:220])
