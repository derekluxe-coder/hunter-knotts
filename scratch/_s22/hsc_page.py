import sys, os, re, html, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

BASE = "https://newspapers.library.in.gov/"


def strip(h):
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"[ \t\xa0]+", " ", t)


def run(txq, y1, m1, d1, y2, m2, d2, start):
    params = {
        "a": "q", "hs": "1", "r": str(start), "results": "1", "txq": txq,
        "dafdq": d1, "dafmq": m1, "dafyq": y1,
        "datdq": d2, "datmq": m2, "datyq": y2, "puq": "",
        "txf": "txIN", "ssnip": "txt",
        "e": "-------en-20--%d--txt-txIN----------" % start,
    }
    url = BASE + "?" + urllib.parse.urlencode(params)
    code, data = get(url)
    h = data.decode("utf-8", "replace")
    t = strip(h)
    m = re.search(r"Results\s+(\d+)\s+to\s+(\d+)\s+of\s+([\d,]+)\s+for", t)
    print("URL:", url)
    print("HDR:", m.group(0) if m else "(none)")
    rows = []
    for rm in re.finditer(
            r'<a[^>]+href="(/\?a=d&amp;d=([A-Za-z0-9_\-]+)\.[^"]*)"[^>]*>.*?</a>(.{0,2000}?)(?=<a[^>]+href="/\?a=d&amp;d=|</ol>|</ul>|$)',
            h, re.S):
        blob = re.sub(r"\s+", " ", strip(rm.group(3))).strip()
        rows.append((rm.group(2), blob[:300]))
    seen = set()
    for doc, blob in rows:
        if (doc, blob) in seen:
            continue
        seen.add((doc, blob))
        print("  *", doc, "|", blob)


if __name__ == "__main__":
    run(sys.argv[1], *sys.argv[2:8], int(sys.argv[8]))
