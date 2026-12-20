import re, html, time, os
import urllib.parse, urllib.request

OUT = os.path.join(r"C:\users\derek\hunter-knotts", "scratch", "_s22", "_adv_cty")
os.makedirs(OUT, exist_ok=True)

BASE = "https://newspapers.library.in.gov/"

def fetch(txq, tag):
    q = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq, "txf": "txIN", "ssnip": "txt",
        "e": "-------en-20--1--txt-txIN----------",
    }
    url = BASE + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; genealogy verification)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode("utf-8", "replace")
        code = r.status
    open(os.path.join(OUT, tag + ".html"), "w", encoding="utf-8").write(raw)
    t = re.sub(r"(?is)<script.*?</script>", " ", raw)
    t = re.sub(r"(?is)<style.*?</style>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    m = re.search(r"(?i)Results\s+\d+\s+to\s+\d+\s+of\s+(\d+)\s+for", t)
    n = m.group(1) if m else ("0" if re.search(r"(?i)no (results|matches)", t) else "?")
    snips = []
    for mm in re.finditer(r"\.\.\.[^\n]{0,300}?\.\.\.", t):
        s = mm.group(0)
        if "ilman" in s or "Gilman" in s:
            snips.append(re.sub(r"\s+", " ", s).strip())
    return code, url, n, snips[:6]


counties = ["Delaware", "Madison", "Tipton", "Howard", "Grant", "Randolph",
            "Henry", "Blackford", "Jay", "Hamilton", "Wells"]

rows = []
for c in counties:
    txq = '"Gilman, %s county"' % c
    try:
        code, url, n, sn = fetch(txq, "cty_" + c)
    except Exception as ex:
        code, url, n, sn = "ERR", "", str(ex), []
    print("%-12s HTTP=%s HITS=%s" % (c, code, n))
    for s in sn:
        print("      ", s[:260])
    rows.append((c, n))
    time.sleep(3)

print()
print("SUMMARY  'Gilman, <county> county' hit counts")
for c, n in rows:
    print("   %-12s %s" % (c, n))
