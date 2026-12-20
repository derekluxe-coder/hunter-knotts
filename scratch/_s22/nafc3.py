import sys, os, re, json, time, html, gzip
import urllib.request, urllib.parse, http.cookiejar

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://nafclibrary.historyit.com"
PATH = "/search-interfaces/search/newspapers/0/2/1/0/0/list"
AJAX = "/search-interfaces/results/newspapers/0/2"

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def read(r):
    d = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        d = gzip.decompress(d)
    return d.decode("utf-8", "replace")


def req(url, data=None, ajax=False, referer=None):
    hdr = {"User-Agent": UA, "Accept-Encoding": "gzip",
           "Accept": "*/*" if ajax else "text/html,application/xhtml+xml,*/*"}
    if ajax:
        hdr["X-Requested-With"] = "XMLHttpRequest"
    if referer:
        hdr["Referer"] = referer
        hdr["Origin"] = BASE
    if data is not None:
        hdr["Content-Type"] = "application/x-www-form-urlencoded"
        data = urllib.parse.urlencode(data).encode()
    r = urllib.request.Request(url, data=data, headers=hdr)
    with op.open(r, timeout=120) as resp:
        return resp.getcode(), read(resp), resp.geturl()


def tokens():
    c, h, u = req(BASE + PATH)
    ms = re.findall(r'name="_csrfToken" value="([^"]*)"', h)
    fs = re.findall(r'name="_Token\[fields\]" value="([^"]*)"', h)
    us = re.findall(r'name="_Token\[unlocked\]" value="([^"]*)"', h)
    return (html.unescape(ms[-1]) if ms else "",
            html.unescape(fs[-1]) if fs else "",
            html.unescape(us[-1]) if us else "")


def search(tag, title="", person="", desc="", kw="", d1="", d2="", op_q="and"):
    csrf, fields, unlocked = tokens()
    d = {"_csrfToken": csrf}
    for sf, val in (("sf2", title), ("sf6", person), ("sf4", desc), ("sf5", kw)):
        d["q[%s]" % sf] = val
        d["term-handling-%s" % sf] = "and"
        d["text-field-operator-%s" % sf] = "~1"
        for p in ("ra", "nu", "not", "st"):
            d["%s[%s]" % (p, sf)] = "0"
        d["op[%s]" % sf] = "~1"
    d["q[sf3][operator]"] = "between" if (d1 and d2) else ""
    d["q-sf3-start-raw"] = d1
    d["q[sf3][start]"] = d1
    d["q-sf3-end-raw"] = d2
    d["q[sf3][end]"] = d2
    d["op[q]"] = op_q
    d["pg"] = "0"
    d["_Token[fields]"] = fields
    d["_Token[unlocked]"] = unlocked
    c, h, u = req(BASE + PATH, data=d, referer=BASE + PATH)
    open(os.path.join(OUT, "nafc3_%s_post.html" % tag), "w", encoding="utf-8").write(h)
    time.sleep(1.5)
    c2, j, u2 = req(BASE + AJAX, ajax=True, referer=BASE + PATH)
    open(os.path.join(OUT, "nafc3_%s.json" % tag), "w", encoding="utf-8").write(j)
    return c, c2, j


def summarize(j, limit=60):
    try:
        d = json.loads(j)
    except Exception as e:
        return "NOT-JSON: " + j[:300]
    res = d.get("results", [])
    total = d.get("recordsFiltered", d.get("recordsTotal", d.get("total", "?")))
    lines = ["TOTAL(reported): %s   returned: %d" % (total, len(res))]
    for r in res[:limit]:
        md = r.get("metadata", {})
        def f(key, fn=None):
            for e in md.get(key, []):
                if fn is None or e.get("fieldName") == fn:
                    v = e.get("value")
                    if isinstance(v, list):
                        return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
                    if isinstance(v, dict):
                        return v.get("name", "")
                    return v
            return ""
        notes = "; ".join("%s=%s" % (e.get("fieldName"), e.get("value")) for e in md.get("notes", []))
        lines.append("  - %s | %s | paper=%s | %s | persons=%s" % (
            r.get("date"), r.get("title"), f("publisher"), notes, f("people_mentioned")))
    return "\n".join(lines)


if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    for jb in jobs:
        tag = jb.pop("tag")
        try:
            c, c2, j = search(tag, **jb)
        except Exception as e:
            print("ERROR", tag, repr(e)); continue
        print("=" * 72)
        print("JOB:", tag, jb, "post:", c, "ajax:", c2)
        print(summarize(j))
        time.sleep(3)
