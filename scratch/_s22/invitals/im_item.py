import json, os, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
H = {"User-Agent": "Mozilla/5.0 (research)"}
ROOT = "https://indianamemory.contentdm.oclc.org"


def get(url, tries=3, raw=False):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=H)
            with urllib.request.urlopen(req, timeout=120) as r:
                b = r.read().decode("utf-8", "replace")
                return b if raw else json.loads(b)
        except Exception as e:
            if i == tries - 1:
                return {"__error__": repr(e)} if not raw else ""
            time.sleep(3)


coll = sys.argv[1]
ptr = sys.argv[2]

info = get("%s/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/%s/%s/json" % (ROOT, coll, ptr))
print("=== dmGetItemInfo %s/%s" % (coll, ptr))
print(json.dumps(info, indent=1, ensure_ascii=False)[:4000])

comp = get("%s/digital/bl/dmwebservices/index.php?q=dmGetCompoundObjectInfo/%s/%s/json" % (ROOT, coll, ptr))
print("\n=== dmGetCompoundObjectInfo (page count / structure)")
s = json.dumps(comp, ensure_ascii=False)
print("len=%d" % len(s))
print(s[:2500])
open(os.path.join(OUT, "im_%s_%s_compound.json" % (coll, ptr)), "w", encoding="utf-8").write(s)
