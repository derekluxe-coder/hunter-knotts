import json, os, time, urllib.parse, urllib.request

AX = "https://researchindiana.iara.in.gov/solr/axaem/Search/"
UA = "Mozilla/5.0 (research)"


def fetch(params):
    url = AX + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8", "replace")), url


def show(q, fq=None, rows=25, fields=None):
    p = {"q": q, "rows": str(rows), "wt": "json", "facet": "false", "hl": "off"}
    if fq:
        p["fq"] = fq
    try:
        d, url = fetch(p)
    except Exception as e:
        print("### %-58s ERROR %r" % (q[:58], e)); return
    print("### %-58s numFound=%s" % (q[:58], d["response"]["numFound"]))
    print("    " + url)
    for doc in d["response"]["docs"][:rows]:
        if fields:
            keep = {k: doc[k] for k in fields if k in doc}
        else:
            keep = {k: v for k, v in doc.items()
                    if not k.endswith("All") and k not in ("_version_", "score", "text")}
        print("    " + json.dumps(keep, ensure_ascii=False)[:700])
    print()
    time.sleep(1)


# What does IARA physically hold from the Vital Records Section / Health Dept?
show('containerSeriesEntityName:"Vital Records Section"', rows=25,
     fields=["containerSeriesTitle", "containerSeriesLocalId", "containerTitle", "containerDateBegin",
             "containerDateEnd", "containerId", "containerMediaKey"])
show('"Vital Records Section"', rows=15,
     fields=["recordType", "seriesTitle", "entityName", "containerSeriesTitle", "containerTitle"])
# County-level death record series transferred to the archives
for c in ["Floyd", "Madison", "Tipton", "Howard", "Randolph", "Rush"]:
    show('%s AND (death OR "death record")' % c, fq="recordType:Container", rows=8,
         fields=["containerSeriesTitle", "containerTitle", "containerSeriesEntityName",
                 "containerDateBegin", "containerDateEnd", "containerGeoLocation"])
