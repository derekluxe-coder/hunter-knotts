import json, os, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
AX = "https://researchindiana.iara.in.gov/solr/axaem/Search/"


def fetch(params, save=None):
    url = AX + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research)"})
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read().decode("utf-8", "replace")
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(raw)
    return json.loads(raw), url


# what recordTypes exist in this core?
d, url = fetch({"q": "*:*", "rows": "0", "wt": "json", "facet": "true",
                "facet.field": "recordType", "facet.limit": "200"})
print("TOTAL in axaem core:", d["response"]["numFound"])
ff = d["facet_counts"]["facet_fields"]["recordType"]
print("recordType facets:", list(zip(ff[0::2], ff[1::2])))
print("URL:", url)
print()

FIELDS = ["seriesLocalId", "seriesTitle", "seriesShortTitle", "seriesDescription", "seriesScope",
          "seriesDateBegin", "seriesDateEnd", "seriesEntityName", "seriesRestriction",
          "seriesAccess", "seriesNo", "seriesLevel", "seriesArrangement", "seriesRid"]

for term in ['seriesTitle:"DEATH CERTIFICATE"', 'seriesTitle:DEATH', 'seriesTitle:MARRIAGE',
             'seriesTitle:BIRTH']:
    d, url = fetch({"q": term, "fq": "recordType:Series", "rows": "40", "wt": "json",
                    "facet": "false", "hl": "off"})
    print("### %s  -> numFound=%d" % (term, d["response"]["numFound"]))
    print("    " + url)
    for doc in d["response"]["docs"]:
        keep = {}
        for k in FIELDS:
            if k in doc:
                keep[k] = doc[k]
        if not keep:
            keep = {k: v for k, v in doc.items() if not k.endswith("All") and k not in ("_version_", "score")}
        print("    " + json.dumps(keep, ensure_ascii=False)[:900])
    print()
