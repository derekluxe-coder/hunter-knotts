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
    for i in range(3):
        try:
            with op.open(r, timeout=120) as resp:
                d = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip":
                    d = gzip.decompress(d)
                return url, resp.getcode(), d.decode("utf-8", "replace")
        except Exception as e:
            last = e
            time.sleep(4 + 4 * i)
    raise last


def fld(md, key):
    for e in md.get(key, []):
        v = e.get("value")
        if isinstance(v, list):
            return "; ".join(x.get("name", "") for x in v if isinstance(x, dict))
        if isinstance(v, dict):
            return v.get("name", "")
        return v
    return ""


def rows_of(js):
    d = json.loads(js)
    out = []
    for r in d.get("results", []):
        md = r.get("metadata", {})
        notes = "; ".join("%s=%s" % (e.get("fieldName"), e.get("value")) for e in md.get("notes", []))
        out.append({
            "id": r.get("id"),
            "date": r.get("date"),
            "title": r.get("title"),
            "paper": fld(md, "publisher"),
            "notes": notes,
            "persons": fld(md, "people_mentioned"),
            "desc": fld(md, "description"),
        })
    return d.get("totalResults"), out


def query(tag, person="", title="", desc="", kw="", d1="", d2="", ps=100, pages=1, ob="date", o="asc"):
    allrows = []
    total = None
    for pg in range(pages):
        p = {"ps": ps, "pg": pg, "ip": 1, "op[q]": "and", "ob": ob, "o": o}
        if person:
            p["q[sf6]"] = person
        if title:
            p["q[sf2]"] = title
        if desc:
            p["q[sf4]"] = desc
        if kw:
            p["q[sf5]"] = kw
        if d1 and d2:
            p["q[sf3][operator]"] = "between"
            p["q[sf3][start]"] = d1
            p["q[sf3][end]"] = d2
        url, code, js = g(p)
        t, rows = rows_of(js)
        total = t
        allrows.extend(rows)
        if len(allrows) >= (t or 0):
            break
        time.sleep(2)
    return url, total, allrows


if __name__ == "__main__":
    jobs = json.load(open(sys.argv[1], encoding="utf-8"))
    log = []
    for jb in jobs:
        tag = jb.pop("tag")
        try:
            url, total, rows = query(tag, **jb)
        except Exception as e:
            print("ERROR", tag, repr(e)); continue
        print("=" * 74)
        print("JOB:", tag, jb)
        print("URL:", url)
        print("TOTAL:", total, " shown:", len(rows))
        for r in rows[:120]:
            print("  -", r["date"], "|", r["title"], "|", r["paper"], "|", r["notes"], "| P:", r["persons"])
        log.append({"tag": tag, "job": jb, "url": url, "total": total, "rows": rows})
        time.sleep(2)
    json.dump(log, open(os.path.join(OUT, sys.argv[2]), "w", encoding="utf-8"), indent=1)
