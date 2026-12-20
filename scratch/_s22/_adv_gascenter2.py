import re, html, time, os
import urllib.parse, urllib.request

OUT = os.path.join(r"C:\users\derek\hunter-knotts", "scratch", "_s22", "_adv_gas2")
os.makedirs(OUT, exist_ok=True)
BASE = "https://newspapers.library.in.gov/"


def fetch(txq, tag):
    q = {"a": "q", "hs": "1", "r": "1", "results": "1", "txq": txq,
         "txf": "txIN", "ssnip": "txt",
         "e": "-------en-20--1--txt-txIN----------"}
    url = BASE + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research; genealogy verification)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode("utf-8", "replace")
    open(os.path.join(OUT, tag + ".html"), "w", encoding="utf-8").write(raw)
    t = re.sub(r"(?is)<script.*?</script>", " ", raw)
    t = re.sub(r"(?is)<style.*?</style>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t]+", " ", t)
    m = re.search(r"(?i)Results\s+\d+\s+to\s+\d+\s+of\s+(\d+)\s+for", t)
    n = m.group(1) if m else "0"
    snips = [re.sub(r"\s+", " ", x).strip() for x in re.findall(r"\.\.\.[^\n]{0,360}?\.\.\.", t)]
    return n, snips[:12], url


for txq, tag in [
    ('"Gas Center" "Gilman"', "gc_gil"),
    ('"Gilman" "Delaware county" "post office"', "gil_del_po"),
    ('"Gilman station"', "gil_station"),
    ('"Gilman" "Boone township"', "gil_boone"),
    ('"Hutson" "Gilman" "Madison"', "hut_gil_mad"),
]:
    try:
        n, sn, url = fetch(txq, tag)
    except Exception as ex:
        print(tag, "ERR", ex)
        continue
    print("=" * 70)
    print("QUERY %-40s HITS=%s" % (txq, n))
    for s in sn:
        print("   ", s[:340])
    time.sleep(3)
