"""S22 scout: Hoosier State Chronicles (Veridian) search helper. Uniquely named to avoid
collision with another session's scratch files.

python scratch/_s22/s22_hsc.py search "TERMS" Y1 Y2 [start]
python scratch/_s22/s22_hsc.py facets "TERMS" Y1 Y2
python scratch/_s22/s22_hsc.py get DOCID
"""
import sys, re, html, urllib.parse, time, os
import urllib.request

BASE = "https://newspapers.library.in.gov"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                return "ERROR: %s" % e
            time.sleep(4)


def strip(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def search_url(terms, yfrom, yto, start=1):
    qq = urllib.parse.quote(terms)
    return (BASE + "/?a=q&hs=1&r=%d&results=1&txq=%s&dafdq=&dafmq=&dafyq=%s"
            "&datdq=&datmq=&datyq=%s&puq=&txf=txIN&ssnip=txt"
            "&e=-------en-20--%d--txt-txIN----------" % (start, qq, yfrom, yto, start))


def total_of(page):
    m = re.search(r"Results\s+(\d+)\s+to\s+(\d+)\s+of\s+([\d,]+)\s+for\s+([^<&]*)", page)
    if m:
        return "Results %s to %s of %s for %s" % m.groups()
    if re.search(r"No (?:matches|results|matching)", page, re.I):
        return "0 results"
    return "(total not parsed)"


def parse_results(page):
    out = []
    for li in re.split(r"<li>", page):
        m = re.search(r'href="(/\?a=d&amp;d=([^&"]+)[^"]*)"[^>]*>(.*?)</a>', li, re.S)
        if not m:
            continue
        href = html.unescape(m.group(1))
        docid = m.group(2)
        cit = ""
        m2 = re.search(r"</a></div>\s*(?:<!--.*?-->)?\s*<div>(.*?)</div>", li, re.S)
        if m2:
            cit = strip(m2.group(1))
        sn = ""
        m3 = re.search(r'class="txtsearchsnippet">(.*?)</div>', li, re.S)
        if m3:
            sn = strip(m3.group(1))
        out.append((docid, cit, sn, BASE + href))
    return out


def parse_facets(page):
    out = []
    for m in re.finditer(r'>([^<>]{2,70})<span class="visually-hidden">(\d[\d,]*) results?</span>', page):
        out.append((html.unescape(m.group(1)).strip(), m.group(2)))
    return out


def do_search(terms, yfrom, yto, start=1, quiet=False):
    url = search_url(terms, yfrom, yto, start)
    page = fetch(url)
    if page.startswith("ERROR"):
        print("QUERY_URL: %s\n  %s" % (url, page))
        return [], page
    tot = total_of(page)
    res = parse_results(page)
    if not quiet:
        print("QUERY_URL: %s" % url)
        print("TOTAL: %s" % tot)
        for i, (docid, cit, sn, full) in enumerate(res, start):
            print("%3d. %s | %s" % (i, docid, cit))
            print("     snip: %s" % sn[:200])
            print("     %s" % full)
        print("SHOWN: %d" % len(res))
    return res, tot


def do_facets(terms, yfrom, yto):
    url = search_url(terms, yfrom, yto, 1)
    page = fetch(url)
    print("QUERY_URL: %s" % url)
    if page.startswith("ERROR"):
        print(page)
        return
    print("TOTAL: %s" % total_of(page))
    for name, cnt in parse_facets(page):
        print("  %-55s %s" % (name, cnt))


def do_get(docid):
    url = BASE + "/?a=d&d=%s" % docid
    page = fetch(url)
    os.makedirs("scratch/_s22/inobits", exist_ok=True)
    fn = "scratch/_s22/inobits/%s.html" % docid.replace("/", "_")
    open(fn, "w", encoding="utf-8").write(page)
    print("URL: %s" % url)
    print("SAVED: %s (%d bytes)" % (fn, len(page)))
    for pat in [r'id="documenttext"[^>]*>(.*?)</div>\s*</div>',
                r'class="documenttextcontent"[^>]*>(.*?)</div>',
                r'<div class="texttab[^"]*">(.*?)</div>',
                r'id="printarea"[^>]*>(.*?)</div>\s*</div>']:
        m = re.search(pat, page, re.S)
        if m:
            print("---TEXT---")
            print(strip(m.group(1))[:25000])
            return
    print("(no text block matched; saved html for inspection)")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "search":
        do_search(sys.argv[2], sys.argv[3], sys.argv[4],
                  int(sys.argv[5]) if len(sys.argv) > 5 else 1)
    elif c == "facets":
        do_facets(sys.argv[2], sys.argv[3], sys.argv[4])
    elif c == "get":
        do_get(sys.argv[2])
