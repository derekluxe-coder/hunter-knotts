import re, html, sys, time
import urllib.request, urllib.parse

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
BASE = "https://digital.statelib.lib.in.us/legacy/search.aspx"


def fetch(term, page=1, limit=100, index=4):
    q = {"index": index, "search": term, "results": 1, "limit": limit, "page": page}
    url = BASE + "?" + urllib.parse.urlencode(q)
    r = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(r, timeout=120) as resp:
        return url, resp.getcode(), resp.read().decode("utf-8", "replace")


def rows(doc):
    t = re.sub(r"<script.*?</script>", "", doc, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S | re.I)
    tot = None
    m = re.search(r"Search Results Found:\s*</?[^>]*>?\s*([\d,]+)", t)
    if not m:
        m = re.search(r"Search Results Found:[^\d]{0,80}([\d,]+)", re.sub(r"<[^>]+>", " ", t))
    if m:
        tot = m.group(1)
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, flags=re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
        cells = [html.unescape(re.sub(r"<[^>]+>", " ", c)).strip() for c in cells]
        cells = [re.sub(r"\s+", " ", c) for c in cells]
        if len(cells) >= 4 and any(cells):
            out.append(cells)
    return tot, out


if __name__ == "__main__":
    term = sys.argv[1]
    allrows = []
    tot = None
    for pg in range(1, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 2):
        url, code, doc = fetch(term, page=pg)
        t, rs = rows(doc)
        if pg == 1:
            tot = t
            print("URL:", url)
            print("HTTP:", code, " TOTAL REPORTED:", t)
        if not rs:
            break
        allrows.extend(rs)
        time.sleep(2)
    print("ROWS COLLECTED:", len(allrows))
    na = [r for r in allrows if len(r) >= 4 and r[3].strip().lower() == "new albany"]
    print("NEW ALBANY ROWS:", len(na))
    for r in na:
        print("  |", " || ".join(r[:4]))
