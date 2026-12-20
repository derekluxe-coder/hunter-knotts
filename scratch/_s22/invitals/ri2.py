import json, os, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))


def fetch(base, params, save=None):
    url = base + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            raw = r.read().decode("utf-8", "replace")
    except Exception as e:
        return {"__error__": repr(e)}, url
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(raw)
    try:
        return json.loads(raw), url
    except Exception:
        return {"__raw__": raw[:2000]}, url


AX = "https://researchindiana.iara.in.gov/solr/axaem/Search/"

for term in ["death", "\"death certificate\"", "\"death record\"", "vital", "\"birth certificate\"",
             "marriage", "\"health officer\"", "\"board of health\""]:
    d, url = fetch(AX, {"q": term, "rows": "12", "wt": "json", "facet": "false", "hl": "off"})
    if "__error__" in d or "__raw__" in d:
        print("### %-24s ERROR %s" % (term, str(d)[:300]))
        print("    " + url)
        continue
    n = d["response"]["numFound"]
    print("### %-24s numFound=%d" % (term, n))
    print("    " + url)
    for doc in d["response"]["docs"][:12]:
        keep = {k: v for k, v in doc.items()
                if k not in ("All", "AllWords", "_version_", "score", "searchSuggest",
                             "searchSuggestNgram", "searchSuggestEdge", "text")}
        s = json.dumps(keep, ensure_ascii=False)
        print("    " + (s[:700]))
    print()
