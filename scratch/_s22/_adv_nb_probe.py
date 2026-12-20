import json, urllib.request, urllib.parse, sys, time

BASE = "https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2"

def fetch(params, tag):
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (verify)"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            code = r.status
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        print(tag, "HTTP", e.code)
        return None
    print("=== %s  HTTP %s  bytes %d" % (tag, code, len(body)))
    print("URL:", url)
    try:
        d = json.loads(body)
    except Exception as ex:
        print("NOT JSON:", ex)
        print(body[:400])
        return None
    print("totalResults:", d.get("totalResults"))
    for r0 in d.get("results", []):
        md = r0.get("metadata", {})
        def g(k, f=None):
            v = md.get(k)
            if not v:
                return None
            for e in v:
                if f is None or e.get("fieldName") == f:
                    return e.get("value")
            return None
        pm = g("people_mentioned")
        if isinstance(pm, dict):
            pm = pm.get("name")
        elif isinstance(pm, list):
            pm = " | ".join(x.get("name", "") for x in pm)
        date = g("date")
        title = g("title")
        page = None
        col = None
        for e in md.get("notes", []) or []:
            if e.get("fieldName") == "Page":
                page = e.get("value")
            if e.get("fieldName") == "Column":
                col = e.get("value")
        summ = None
        for e in md.get("description", []) or []:
            summ = e.get("value")
        pub = g("publisher")
        if isinstance(pub, dict):
            pub = pub.get("name")
        uid = None
        for e in md.get("unique_id", []) or []:
            uid = e.get("value")
        print("  id=%s | %s | %s | p%s c%s | PM=%s | UID=%s | summary=%r | assets=%d | pub=%s"
              % (r0.get("id"), title, date, page, col, pm, uid, summ, len(r0.get("assets") or []), pub))
    print()
    return d

if __name__ == "__main__":
    pass
