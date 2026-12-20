import json, io, os, time
import urllib.request, urllib.parse

BASE = "https://researchindiana.iara.in.gov/solr/DigitalRecords/DigitalRecords"
OUT = "scratch/_s22"

def q(params, tag):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research, human-paced)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            code = r.getcode()
            body = r.read().decode("utf-8", "replace")
    except Exception as e:
        print("[%s] ERROR %s" % (tag, e))
        return None
    p = os.path.join(OUT, "_adv_enos_%s.json" % tag)
    io.open(p, "w", encoding="utf-8").write(body)
    d = json.loads(body)
    print("[%s] HTTP %s numFound=%s  url=%s" % (tag, code, d.get("response", {}).get("numFound"), url))
    return d

def show(d, fields, limit=40):
    if not d:
        return
    for doc in d.get("response", {}).get("docs", [])[:limit]:
        row = []
        for f in fields:
            v = doc.get(f)
            if isinstance(v, list):
                v = "|".join(str(x) for x in v)
            row.append("%s=%s" % (f, v))
        print("    " + "  ".join(row))

# 1. every HUTSON in the whole index
d = q({"q": "nameLast:HUTSON", "rows": "0", "wt": "json"}, "allhutson_count")
time.sleep(2)

# 2. every Veterans' Graves card for Delaware county
d = q({"q": 'recordType:"Veterans\' Graves" AND recordSubType:Delaware AND cemetery:Jones',
       "rows": "200", "wt": "json", "fl": "nameFull,dateofDeath,township,cemetery,location,war,warRecord,lotNumber,sectionNumber,row,graveNumber,id"},
      "delaware_jones")
show(d, ["nameFull", "dateofDeath", "township", "cemetery", "sectionNumber", "lotNumber", "row", "graveNumber"], 200)
time.sleep(2)

# 3. anything named HUTSON in Veterans Graves anywhere
d = q({"q": "nameLast:HUTSON AND recordType:\"Veterans' Graves\"", "rows": "50", "wt": "json",
       "fl": "nameFull,recordSubType,dateofDeath,township,cemetery,location,warRecord,id"}, "hutson_graves")
show(d, ["nameFull", "recordSubType", "dateofDeath", "township", "cemetery", "location", "warRecord"], 50)
time.sleep(2)

# 4. free-text ENOS HUTSON across everything (catches other name fields / spellings)
d = q({"q": "ENOS HUTSON", "rows": "30", "wt": "json",
       "fl": "id,nameFull,nameLast,nameFirst,recordType,recordSubType,dateofDeath,cemetery,township,location,score"},
      "freetext_enos")
show(d, ["id", "nameFull", "nameLast", "nameFirst", "recordType", "recordSubType", "dateofDeath", "cemetery", "township", "score"], 30)
time.sleep(2)

# 5. spelling variants of the surname with first name ENOS
for var in ["HUDSON", "HUTCHISON", "HUTCHINSON", "HUTTON", "HUSTON"]:
    d = q({"q": "nameLast:%s AND nameFirst:ENOS" % var, "rows": "20", "wt": "json",
           "fl": "id,nameFull,recordType,recordSubType,dateofDeath,cemetery,township,location,warRecord"},
          "var_%s" % var)
    show(d, ["id", "nameFull", "recordType", "recordSubType", "dateofDeath", "cemetery", "township", "location"], 20)
    time.sleep(2)
