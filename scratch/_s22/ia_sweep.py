import json, re, time, urllib.parse, requests
UA = {"User-Agent": "Mozilla/5.0 research/1.0"}
S = requests.Session(); S.headers.update(UA)

# --- A. discover the global FTS endpoint from the search page bundle
try:
    r = S.get("https://archive.org/search?query=test&sin=TXT", timeout=60)
    js = re.findall(r'src="([^"]+\.js[^"]*)"', r.text)
    print("search page js:", js[:6])
    paths = set()
    for u in js[:6]:
        if u.startswith("/"):
            u = "https://archive.org" + u
        try:
            b = S.get(u, timeout=90).text
            for m in re.finditer(r"[\"'](/services/search[^\"']{0,80})[\"']", b):
                paths.add(m.group(1))
            for m in re.finditer(r"[\"'](https?://[a-z0-9\.\-]*archive\.org/[^\"']{0,80}(?:search|scrape)[^\"']{0,40})[\"']", b):
                paths.add(m.group(1))
        except Exception as e:
            print("  js fetch err", repr(e)[:90])
    print("DISCOVERED SEARCH PATHS:")
    for p in sorted(paths):
        print("   ", p)
except Exception as e:
    print("bundle discovery err", repr(e)[:200])

# --- B. broad metadata sweep for Kentucky texts, open only
BASE = "https://archive.org/advancedsearch.php"
sweeps = [
    'subject:("Kentucky") AND subject:("Genealogy") AND mediatype:texts',
    'subject:("Madison County (Ky.)")',
    'subject:("Madison County (Ky.) -- Genealogy")',
    'subject:("Kentucky -- Genealogy") AND mediatype:texts',
    'subject:("Registers of births, etc.") AND Kentucky',
    'title:(Kentucky) AND title:(abstracts) AND mediatype:texts',
    'title:("Kentucky Ancestors")',
    'collection:("kentuckydigitalnewspaperprogram")',
]
found = {}
for q in sweeps:
    params = {"q": q, "fl[]": ["identifier", "title", "year"], "rows": 200, "page": 1, "output": "json"}
    url = BASE + "?" + urllib.parse.urlencode(params, doseq=True)
    try:
        j = S.get(url, timeout=90).json()
        docs = j["response"]["docs"]
        print("=" * 76)
        print("SWEEP:", q, "-> numFound", j["response"]["numFound"], "shown", len(docs))
        for d in docs:
            found[d["identifier"]] = d.get("title")
            print("   ", d["identifier"], "|", str(d.get("title"))[:105])
    except Exception as e:
        print("=" * 76); print("SWEEP:", q, "ERROR", repr(e)[:180])
    time.sleep(0.8)

with open("scratch/_s22/ia_sweep_items.json", "w", encoding="utf-8") as f:
    json.dump(found, f, indent=1)
print("\ntotal distinct items:", len(found))
