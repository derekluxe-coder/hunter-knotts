import urllib.request, urllib.parse, os, re, html, time, sys

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://newspapers.library.in.gov/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research genealogy"}


def fetch(url, fn=None, timeout=90):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        s = r.read().decode("utf-8", "replace")
        code = r.status
    if fn:
        open(os.path.join(OUT, fn), "w", encoding="utf-8").write(s)
    return code, s


def hsc_url(txq, y1=None, y2=None):
    q = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq,
        "dafdq": "", "dafmq": "", "dafyq": str(y1) if y1 else "",
        "datdq": "", "datmq": "", "datyq": str(y2) if y2 else "",
        "puq": "", "txf": "txIN", "ssnip": "txt",
        "e": "-------en-20--1--txt-txIN----------",
    }
    return BASE + "?" + urllib.parse.urlencode(q)


def parse(s):
    """Return (header_line, [(title_line, href, snippet)])."""
    plain = re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I)
    plain = re.sub(r"<style.*?</style>", " ", plain, flags=re.S | re.I)
    hdr = ""
    m = re.search(r"<title>(.*?)</title>", s, re.S | re.I)
    if m:
        hdr = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    out = []
    # every link that opens a document view
    for mm in re.finditer(r'<a\b[^>]*href="([^"]*a=d[^"]*)"[^>]*>(.*?)</a>', plain, re.S | re.I):
        href, inner = mm.group(1), mm.group(2)
        t = html.unescape(re.sub(r"<[^>]+>", " ", inner))
        t = re.sub(r"\s+", " ", t).strip()
        if not t:
            continue
        # grab ~600 chars of following text as snippet
        tail = plain[mm.end():mm.end() + 1400]
        tail = html.unescape(re.sub(r"<[^>]+>", " ", tail))
        tail = re.sub(r"\s+", " ", tail).strip()
        out.append((t, html.unescape(href), tail))
    return hdr, out


def run(txq, y1, y2, tag, show=12):
    url = hsc_url(txq, y1, y2)
    try:
        code, s = fetch(url, "jwm_q_%s.html" % tag)
    except Exception as e:
        print("== %-24s ERROR %s" % (tag, repr(e)[:160]))
        print("   ", url)
        return url, 0, []
    hdr, res = parse(s)
    # dedupe by href
    seen, ded = set(), []
    for t, h, sn in res:
        key = re.sub(r"&e=.*$", "", h)
        if key in seen:
            continue
        seen.add(key)
        ded.append((t, h, sn))
    print("== %-24s HTTP %s | %s | doclinks=%d" % (tag, code, hdr[:90], len(ded)))
    print("    URL:", url)
    for t, h, sn in ded[:show]:
        print("   *", t[:160])
        print("     href:", h[:170])
        if sn:
            print("     snip:", sn[:260])
    return url, len(ded), ded


if __name__ == "__main__":
    jobs = [
        # CONTROLS first - prove the machinery + date filter work
        ("control_phrase_nodate", '"James W. Moore"', None, None),
        ("control_common_1875", 'Moore', 1875, 1875),
        ("control_newalbany_1875", '"New Albany"', 1875, 1875),
        # real queries
        ("jwmoore_1875", '"James W. Moore"', 1875, 1875),
        ("jwmoore_any", '"James W. Moore"', 1870, 1880),
        ("jmoore_na_1875", '"James Moore" "New Albany"', 1874, 1877),
        ("moore_na_1875", 'Moore "New Albany"', 1875, 1875),
        ("harrietmoore_any", '"Harriet Moore"', 1880, 1895),
        ("hmoore_na_1889", 'Moore "New Albany"', 1889, 1889),
        ("barnaby_any", 'Barnaby "New Albany"', 1840, 1900),
    ]
    for tag, txq, y1, y2 in jobs:
        run(txq, y1, y2, tag)
        print()
        time.sleep(2.5)
