import urllib.request, urllib.parse, os, re, html, time, json, sys

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://newspapers.library.in.gov/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research genealogy"}

def hsc(txq, y1, y2, tag, phrase=True):
    q = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq,
        "dafdq": "", "dafmq": "", "dafyq": str(y1),
        "datdq": "", "datmq": "", "datyq": str(y2),
        "puq": "", "txf": "txIN", "ssnip": "txt",
        "e": "-------en-20--1--txt-txIN----------",
    }
    url = BASE + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            s = r.read().decode("utf-8", "replace")
            code = r.status
    except Exception as e:
        print("ERROR", tag, repr(e)[:200])
        return url, None, None
    fn = os.path.join(OUT, "jwm_hsc_%s.html" % tag)
    open(fn, "w", encoding="utf-8").write(s)
    # Veridian result count
    m = re.search(r'(\d[\d,]*)\s*(?:matching\s*)?(?:articles|results|matches)', s, re.I)
    cnt = None
    m2 = re.search(r'of\s*(?:about\s*)?<?[^>]*?>?\s*(\d[\d,]*)\s*(?:results|articles|matches)', s, re.I)
    for mm in (m2, m):
        if mm:
            cnt = mm.group(1)
            break
    # "No matching" check
    nores = bool(re.search(r'(no (?:matching )?(?:results|articles|items)|0 results|did not match)', s, re.I))
    print("== %s  HTTP %s  len %d  count=%s  nores=%s" % (tag, code, len(s), cnt, nores))
    print("   ", url)
    return url, s, cnt

def snips(s, tag, limit=25):
    if not s:
        return
    # Veridian result blocks
    blocks = re.findall(r'<div[^>]*class="[^"]*veridian-result[^"]*"[^>]*>(.*?)</div>\s*</div>', s, re.S | re.I)
    if not blocks:
        blocks = re.findall(r'<li[^>]*class="[^"]*result[^"]*"[^>]*>(.*?)</li>', s, re.S | re.I)
    print("   blocks:", len(blocks))
    for b in blocks[:limit]:
        txt = html.unescape(re.sub(r"<[^>]+>", " ", b))
        txt = re.sub(r"\s+", " ", txt).strip()
        href = re.search(r'href="([^"]*a=d[^"]*)"', b)
        print("   *", txt[:300])
        if href:
            print("     ->", html.unescape(href.group(1))[:200])

if __name__ == "__main__":
    jobs = [
        ('"James W. Moore"', 1875, 1875, "jwm_1875"),
        ('"James W. Moore"', 1874, 1876, "jwm_1874_76"),
        ('Moore "New Albany" died', 1875, 1875, "moore_na_died_1875"),
        ('"Harriet Moore"', 1888, 1890, "harriet_1888_90"),
        ('"Mrs. Harriet Moore"', 1885, 1892, "mrsharriet"),
    ]
    for txq, y1, y2, tag in jobs:
        url, s, cnt = hsc(txq, y1, y2, tag)
        snips(s, tag)
        time.sleep(3)
