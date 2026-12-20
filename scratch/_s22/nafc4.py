import sys, os, re, json, time, gzip
import urllib.request, urllib.parse, http.cookiejar

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://nafclibrary.historyit.com"
AJAX = "/search-interfaces/results/newspapers/0/2"
REF = BASE + "/search-interfaces/search/newspapers/0/2/1/0/0/list"

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def g(params):
    url = BASE + AJAX + "?" + urllib.parse.urlencode(params, doseq=True)
    r = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "gzip",
        "X-Requested-With": "XMLHttpRequest", "Referer": REF})
    with op.open(r, timeout=120) as resp:
        d = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            d = gzip.decompress(d)
        return url, resp.getcode(), d.decode("utf-8", "replace")


def brief(js):
    try:
        d = json.loads(js)
    except Exception:
        return "NOTJSON " + js[:200], []
    res = d.get("results", [])
    meta = {k: v for k, v in d.items() if k != "results"}
    out = []
    for r in res:
        md = r.get("metadata", {})
        def f(key):
            for e in md.get(key, []):
                v = e.get("value")
                if isinstance(v, list):
                    return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
                if isinstance(v, dict):
                    return v.get("name", "")
                return v
            return ""
        notes = "; ".join("%s=%s" % (e.get("fieldName"), e.get("value")) for e in md.get("notes", []))
        out.append("%s | %s | %s | %s | persons=%s" % (
            r.get("date"), r.get("title"), f("publisher"), notes, f("people_mentioned")))
    return json.dumps(meta)[:300], out


if __name__ == "__main__":
    base = {"ps": 25, "pg": 0, "ip": 1}
    tests = [
        ("baseline", dict(base)),
        ("q_stephens", dict(base, **{"q": "Stephens"})),
        ("sf6_stephens", dict(base, **{"q[sf6]": "Stephens", "op[q]": "and"})),
        ("sf2_funeral", dict(base, **{"q[sf2]": "Funeral", "op[q]": "and"})),
    ]
    for tag, p in tests:
        try:
            url, code, js = g(p)
        except Exception as e:
            print("ERR", tag, repr(e)); continue
        open(os.path.join(OUT, "nafc4_%s.json" % tag), "w", encoding="utf-8").write(js)
        m, rows = brief(js)
        print("=" * 72)
        print(tag, "->", code)
        print(url)
        print("meta:", m)
        for r in rows[:15]:
            print("   ", r[:200])
        time.sleep(2)
