import sys, os, re, json, time, html, gzip
import urllib.request, urllib.parse, http.cookiejar

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://nafclibrary.historyit.com"
PATH = "/search-interfaces/search/newspapers/0/2/1/0/0/list"

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", UA), ("Accept", "text/html,*/*"), ("Accept-Encoding", "gzip")]


def read(r):
    d = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        d = gzip.decompress(d)
    return d.decode("utf-8", "replace")


def get_form():
    with op.open(BASE + PATH, timeout=90) as r:
        h = read(r)
    tok = {}
    for n in ("_csrfToken",):
        m = re.search(r'name="%s" value="([^"]*)"' % n, h)
        tok[n] = html.unescape(m.group(1)) if m else ""
    ms = re.findall(r'name="_Token\[fields\]" value="([^"]*)"', h)
    mu = re.findall(r'name="_Token\[unlocked\]" value="([^"]*)"', h)
    # take the ones belonging to SearchForm (the second block)
    tok["_Token[fields]"] = html.unescape(ms[-1]) if ms else ""
    tok["_Token[unlocked]"] = html.unescape(mu[-1]) if mu else ""
    return tok, h


def strip(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t


def search(title="", person="", desc="", kw="", d1="", d2="", tag="x"):
    tok, _ = get_form()
    data = {
        "_csrfToken": tok["_csrfToken"],
        "q[sf2]": title, "term-handling-sf2": "and", "text-field-operator-sf2": "~1",
        "ra[sf2]": "0", "nu[sf2]": "0", "not[sf2]": "0", "st[sf2]": "0", "op[sf2]": "~1",
        "q[sf3][operator]": ("between" if (d1 and d2) else ""),
        "q-sf3-start-raw": d1, "q[sf3][start]": d1,
        "q-sf3-end-raw": d2, "q[sf3][end]": d2,
        "q[sf6]": person, "term-handling-sf6": "and", "text-field-operator-sf6": "~1",
        "ra[sf6]": "0", "nu[sf6]": "0", "not[sf6]": "0", "st[sf6]": "0", "op[sf6]": "~1",
        "q[sf4]": desc, "term-handling-sf4": "and", "text-field-operator-sf4": "~1",
        "ra[sf4]": "0", "nu[sf4]": "0", "not[sf4]": "0", "st[sf4]": "0", "op[sf4]": "~1",
        "q[sf5]": kw, "term-handling-sf5": "and", "text-field-operator-sf5": "~1",
        "ra[sf5]": "0", "nu[sf5]": "0", "not[sf5]": "0", "st[sf5]": "0", "op[sf5]": "~1",
        "op[q]": "and", "pg": "0",
        "_Token[fields]": tok["_Token[fields]"],
        "_Token[unlocked]": tok["_Token[unlocked]"],
    }
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + PATH, data=body, headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": BASE + PATH,
        "Origin": BASE,
    })
    with op.open(req, timeout=120) as r:
        h = read(r)
        final = r.geturl()
    open(os.path.join(OUT, "nafc_res_%s.html" % tag), "w", encoding="utf-8").write(h)
    t = strip(h)
    m = re.search(r"Showing\s+(\d+)\s+to\s+(\d+)\s+of\s+([\d,]+)\s+entries", t)
    return final, (m.group(3) if m else "NO-COUNT"), t


if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    for j in jobs:
        tag = j.pop("tag")
        try:
            final, cnt, t = search(tag=tag, **j)
        except Exception as e:
            print("ERROR", tag, repr(e)); continue
        print("=" * 72)
        print("JOB:", tag, j)
        print("final url:", final)
        print("COUNT:", cnt)
        i = t.find("Showing")
        print(t[max(0, i - 4000):i + 200] if i > 0 else t[:3000])
        time.sleep(4)
