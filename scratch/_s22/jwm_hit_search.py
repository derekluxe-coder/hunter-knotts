import urllib.request, urllib.parse, os, json, time, http.cookiejar, re, html, sys

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://nafclibrary.historyit.com"
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": BASE + "/search-interfaces/search/newspapers/0/2/1/0/0/list",
}
cj = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def prime():
    req = urllib.request.Request(BASE + "/search-interfaces/search/newspapers/0/2/1/0/0/list",
                                 headers={"User-Agent": UA["User-Agent"]})
    with OP.open(req, timeout=60) as r:
        return r.read()


def results(params, tag, timeout=90):
    url = BASE + "/search-interfaces/results/newspapers/0/2?" + urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(url, headers=UA)
    try:
        with OP.open(req, timeout=timeout) as r:
            body = r.read()
            code = r.status
    except Exception as e:
        print("== %-26s ERROR %s" % (tag, repr(e)[:200]))
        print("    URL:", url)
        return url, None
    open(os.path.join(OUT, "jwm_hit_%s.json" % tag), "wb").write(body)
    print("== %-26s HTTP %s bytes %d" % (tag, code, len(body)))
    print("    URL:", url)
    try:
        j = json.loads(body.decode("utf-8", "replace"))
    except Exception:
        print("    (not json) head:", body[:300])
        return url, None
    return url, j


def show(j, limit=40):
    if not isinstance(j, dict):
        print("    top-level not dict:", type(j))
        return
    print("    keys:", list(j.keys())[:20])
    for k in ("total", "totalResults", "count", "recordsTotal", "resultCount"):
        if k in j:
            print("    %s = %s" % (k, j[k]))
    res = j.get("results")
    if res is None:
        print("    json head:", json.dumps(j)[:800])
        return
    print("    n results:", len(res))
    if res:
        print("    result0 keys:", sorted(res[0].keys())[:40])
    for r in res[:limit]:
        def g(*ks):
            for k in ks:
                v = r.get(k)
                if v:
                    return v
            return ""
        t = g("title", "Title", "name")
        d = g("date", "Date", "displayDate")
        print("   *", str(d)[:24], "|", str(t)[:150])
        for k, v in r.items():
            if k.lower() in ("title", "date"):
                continue
            sv = json.dumps(v) if not isinstance(v, str) else v
            if sv and sv not in ("null", "[]", '""', "0"):
                print("        %s: %s" % (k, sv[:220]))
