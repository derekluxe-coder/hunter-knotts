"""S22 scout: LOC Chronicling America JSON search helper.

python scratch/_s22/s22_loc.py search "QUERY" [start_date] [end_date] [state]
python scratch/_s22/s22_loc.py ocr <item_url_or_id>
"""
import sys, json, time, urllib.parse, urllib.request, re, os

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
BASE = "https://www.loc.gov/collections/chronicling-america/"


def fetch(url, tries=6, raw=False):
    """Throttled + backoff. LOC returns 429/503 under load; those are ERRORS, never absences."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                b = r.read()
                time.sleep(6)
                return b if raw else b.decode("utf-8", "replace")
        except Exception as e:
            code = getattr(e, "code", None)
            if i == tries - 1:
                return None if raw else ("ERROR: %s" % e)
            time.sleep(20 if code in (429, 503) else 8)


def build(query, d1=None, d2=None, state="indiana", c=25, sp=1):
    p = {"q": query, "fo": "json", "c": str(c), "sp": str(sp),
         "at": "results,pagination"}
    fa = []
    if state:
        fa.append("location_state:%s" % state)
    if fa:
        p["fa"] = "|".join(fa)
    if d1 and d2:
        p["start_date"] = "%s-01-01" % d1
        p["end_date"] = "%s-12-31" % d2
        p["dates"] = "%s/%s" % (d1, d2)
        p["searchType"] = "advanced"
    return BASE + "?" + urllib.parse.urlencode(p)


def search(query, d1=None, d2=None, state="indiana", c=25, sp=1, quiet=False):
    url = build(query, d1, d2, state, c, sp)
    txt = fetch(url)
    if txt is None or txt.startswith("ERROR"):
        print("QUERY_URL: %s\n  %s" % (url, txt))
        return []
    try:
        d = json.loads(txt)
    except Exception as e:
        print("QUERY_URL: %s\n  JSON parse fail: %s (len %d)" % (url, e, len(txt)))
        return []
    res = d.get("results", [])
    pg = d.get("pagination", {}) or {}
    print("QUERY_URL: %s" % url)
    print("TOTAL: of=%s results_on_page=%s" % (pg.get("of"), len(res)))
    out = []
    for i, r in enumerate(res, 1):
        title = (r.get("title") or "")[:90]
        date = r.get("date", "")
        loc = [x for x in (r.get("composite_location") or []) if x.startswith("3/")]
        place = loc[0].split("/", 1)[1] if loc else ""
        rid = r.get("id", "")
        out.append((rid, date, title, place))
        if not quiet:
            print("%3d. %s | %s | %s" % (i, date, title, place))
            print("     %s" % rid)
    return out


def ocr(item_id):
    """item_id like http://www.loc.gov/item/sn12345/1906-03-17/ed-1/seq-1/"""
    base = item_id.replace("http://", "https://").rstrip("/")
    for suffix in ["/ocr.txt", ".txt", "/fulltext.txt"]:
        u = base + suffix
        t = fetch(u)
        if t and not t.startswith("ERROR") and len(t) > 200 and "<html" not in t[:300].lower():
            return u, t
    # try the json for fulltext link
    u = base + "/?fo=json"
    t = fetch(u)
    if t and not t.startswith("ERROR"):
        try:
            d = json.loads(t)
            ft = d.get("resources", [{}])
            return u, json.dumps(d)[:4000]
        except Exception:
            pass
    return None, None


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "search":
        q = sys.argv[2]
        d1 = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
        d2 = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
        st = sys.argv[5] if len(sys.argv) > 5 else "indiana"
        if st == "-":
            st = None
        search(q, d1, d2, st)
    elif c == "ocr":
        u, t = ocr(sys.argv[2])
        print("OCR_URL:", u)
        print(t[:20000] if t else "(none)")
