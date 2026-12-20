import re, html, time, os
import urllib.parse, urllib.request

OUT = os.path.join(r"C:\users\derek\hunter-knotts", "scratch", "_s22", "_adv_rr")
os.makedirs(OUT, exist_ok=True)
BASE = "https://newspapers.library.in.gov/"


def fetch(txq, tag, y1="", y2=""):
    q = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq, "txf": "txIN", "ssnip": "txt",
        "dafyq": y1, "datyq": y2,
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
    n = m.group(1) if m else "0"
    snips = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r"\.\.\.[^\n]{0,320}?\.\.\.", t)]
    return code, n, snips[:10], url


tests = [
    ('"Gilman" "L. E. & W"', "rr_lew", "", ""),
    ('"Gilman, Ind"', "gilman_ind", "", ""),
    ('"Hutson" "Gilman"', "hutson_gilman", "", ""),
    ('"Gilman" "Delaware county"', "gil_del_loose", "", ""),
    ('"Enos Hutson"', "enos_hutson", "", ""),
    ('"Wolcott" "Hutson"', "wolcott_hutson", "", ""),
]

for txq, tag, y1, y2 in tests:
    try:
        code, n, sn, url = fetch(txq, tag, y1, y2)
    except Exception as ex:
        print(tag, "ERR", ex)
        continue
    print("=" * 70)
    print("QUERY %-28s HTTP=%s HITS=%s" % (txq, code, n))
    print("URL:", url)
    for s in sn:
        print("   ", s[:300])
    time.sleep(3)
