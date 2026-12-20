import sys, re, json, time, urllib.parse, os, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

BASE = "https://newspapers.library.in.gov/"
OUT = os.path.dirname(os.path.abspath(__file__))

def strip(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return t

def build(txq, y1="1888", m1="", d1="", y2="1888", m2="", d2="", pu="", n=20):
    params = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq,
        "dafdq": d1, "dafmq": m1, "dafyq": y1,
        "datdq": d2, "datmq": m2, "datyq": y2,
        "puq": pu,
        "txf": "txIN", "ssnip": "txt",
        "e": "-------en-%d--1--txt-txIN----------" % n,
    }
    return BASE + "?" + urllib.parse.urlencode(params)

def run(txq, **kw):
    save = kw.pop("save", None)
    url = build(txq, **kw)
    code, data = get(url)
    h = data.decode("utf-8", "replace")
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(h)
    t = strip(h)
    m = re.search(r"Results\s+\d+\s+to\s+\d+\s+of\s+([\d,]+)\s+for", t)
    if m:
        cnt = int(m.group(1).replace(",", ""))
    elif re.search(r"No (?:matching )?(?:articles|results|items)|0 results|did not match", t, re.I):
        cnt = 0
    else:
        m2 = re.search(r"of\s+([\d,]+)\s+for", t)
        cnt = int(m2.group(1).replace(",", "")) if m2 else -1
    # result rows
    rows = []
    for rm in re.finditer(r'<a[^>]+href="(/\?a=d&amp;d=[^"]+)"[^>]*>(.*?)</a>', h, re.S):
        title = re.sub(r"<[^>]+>", "", rm.group(2))
        title = html.unescape(title).strip()
        title = re.sub(r"\s+", " ", title)
        if title:
            rows.append((html.unescape(rm.group(1)), title))
    seen = set(); urows = []
    for u, tt in rows:
        k = (u.split("&")[1] if "&" in u else u)
        if (u, tt) in seen:
            continue
        seen.add((u, tt))
        urows.append((u, tt))
    return url, cnt, urows, t

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    log = []
    for s in spec:
        txq = s["txq"]
        kw = {k: v for k, v in s.items() if k != "txq"}
        try:
            url, cnt, rows, t = run(txq, **kw)
        except Exception as e:
            print("ERROR", txq, repr(e))
            log.append({"txq": txq, "error": repr(e)})
            continue
        print("=" * 70)
        print("QUERY:", txq, kw)
        print("URL:", url)
        print("COUNT:", cnt)
        for u, tt in rows[:25]:
            print("   ", tt[:150])
            print("      ", "https://newspapers.library.in.gov" + u)
        log.append({"txq": txq, "kw": kw, "url": url, "count": cnt,
                    "rows": [{"u": "https://newspapers.library.in.gov" + u, "t": tt} for u, tt in rows[:25]]})
        time.sleep(2.5)
    json.dump(log, open(os.path.join(OUT, sys.argv[2]), "w", encoding="utf-8"), indent=1)
