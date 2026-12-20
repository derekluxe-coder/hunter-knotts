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

def build(txq, y1="1888", m1="", d1="", y2="1888", m2="", d2="", pu="", n=50):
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

ROW = re.compile(
    r'<a[^>]+href="(/\?a=d&amp;d=([A-Za-z0-9_\-]+)\.[^"]*)"[^>]*>.*?</a>(.{0,2400}?)(?=<a[^>]+href="/\?a=d&amp;d=|</ol>|</ul>|$)',
    re.S)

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
    elif re.search(r"No (?:matching )?(?:articles|results|items)|did not match", t, re.I):
        cnt = 0
    else:
        cnt = -1
    rows = []
    seen = set()
    for rm in ROW.finditer(h):
        href = html.unescape(rm.group(1))
        docid = rm.group(2)
        blob = strip(rm.group(3))
        blob = re.sub(r"\s+", " ", blob).strip()
        key = href.split("&srpos")[0]
        if key in seen:
            continue
        seen.add(key)
        rows.append({"doc": docid, "url": "https://newspapers.library.in.gov" + href, "snip": blob[:700]})
    return url, cnt, rows

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    log = []
    for s in spec:
        txq = s["txq"]
        kw = {k: v for k, v in s.items() if k != "txq"}
        try:
            url, cnt, rows = run(txq, **kw)
        except Exception as e:
            print("ERROR", txq, repr(e)); log.append({"txq": txq, "error": repr(e)}); continue
        print("=" * 72)
        print("QUERY:", txq, kw)
        print("URL:", url)
        print("COUNT:", cnt)
        for r in rows[:40]:
            print("  *", r["doc"])
            print("    ", r["url"])
            print("    ", r["snip"][:500])
        log.append({"txq": txq, "kw": kw, "url": url, "count": cnt, "rows": rows})
        time.sleep(2.5)
    json.dump(log, open(os.path.join(OUT, sys.argv[2]), "w", encoding="utf-8"), indent=1)
