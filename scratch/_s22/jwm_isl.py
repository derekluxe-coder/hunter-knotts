import urllib.request, urllib.parse, os, re, html, json, time, http.cookiejar, sys

OUT = os.path.dirname(os.path.abspath(__file__))
URL = "https://digital.statelib.lib.in.us/legacy/search.aspx?index=4"
UA = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Referer": URL,
    "Origin": "https://digital.statelib.lib.in.us",
    "Content-Type": "application/x-www-form-urlencoded",
}
cj = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def hidden(s):
    d = {}
    for m in re.finditer(r'<input\b[^>]*type="hidden"[^>]*>', s, re.I):
        tag = m.group(0)
        n = re.search(r'name="([^"]*)"', tag)
        v = re.search(r'value="([^"]*)"', tag)
        if n:
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def getpage():
    req = urllib.request.Request(URL, headers={"User-Agent": UA["User-Agent"]})
    with OP.open(req, timeout=90) as r:
        return r.read().decode("utf-8", "replace")


def search(term, tag, perpage=100, page=1, base_html=None):
    s = base_html or getpage()
    d = hidden(s)
    d["ctl00$ctl00$BodyHolder$BodyHolder$IndexID"] = "4"
    d["ctl00$ctl00$BodyHolder$BodyHolder$ctl00"] = term
    d["ctl00$ctl00$BodyHolder$BodyHolder$ResultsBox"] = str(perpage)
    d["ctl00$ctl00$BodyHolder$BodyHolder$PageNumberBox"] = str(page)
    d["ctl00$ctl00$BodyHolder$BodyHolder$CurrentResultsPerPage"] = str(perpage)
    d["ctl00$ctl00$BodyHolder$BodyHolder$CurrentPageNumber"] = str(page)
    d["ctl00$ctl00$BodyHolder$BodyHolder$ctl01"] = "Search"
    d["ctl00$ctl00$KeyboardFocusMode"] = "false"
    body = urllib.parse.urlencode(d).encode()
    req = urllib.request.Request(URL, data=body, headers=UA)
    try:
        with OP.open(req, timeout=120) as r:
            out = r.read().decode("utf-8", "replace")
            code = r.status
    except Exception as e:
        print("  ERROR %s: %s" % (tag, repr(e)[:180]))
        return None
    open(os.path.join(OUT, "jwm_isl_%s.html" % tag), "w", encoding="utf-8").write(out)
    print("  == %-22s HTTP %s bytes %d" % (tag, code, len(out)))
    return out


def parse_results(s):
    """Pull the results table rows out."""
    if s is None:
        return None, []
    tot = None
    m = re.search(r'(\d[\d,]*)\s*(?:total\s*)?results?', s, re.I)
    for mm in re.finditer(r'(?:Total\s*Results?|results found|of)\D{0,12}(\d[\d,]*)', s, re.I):
        tot = mm.group(1)
        break
    if tot is None and m:
        tot = m.group(1)
    rows = []
    for tm in re.finditer(r'<tr[^>]*>(.*?)</tr>', s, re.S | re.I):
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tm.group(1), re.S | re.I)
        cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in cells]
        cells = [c for c in cells if c]
        if cells:
            rows.append(cells)
    return tot, rows
