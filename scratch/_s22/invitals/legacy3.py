import html, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
B = "https://digital.statelib.lib.in.us/legacy/search.aspx"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"

IDX = {1: "Indiana Biography Index", 2: "Indiana Marriages 1958-2022",
       3: "Indiana Marriages Through 1850", 4: "Indiana Newspaper Indexes",
       6: "IN Newspaper Microfilm Holdings", 18: "Indpls Commercial Newspaper Birth Index",
       5: "Indpls Commercial Newspaper Death Index", 22: "ISL HS/College Yearbook",
       26: "ISL City Directory", 21: "Magazine Subject Index",
       20: "Marion Co Divorce 1912-1935", 25: "Porter Co Dissolution 1900-1939",
       23: "Porter Co Military 1886", 7: "VINE Anniversary", 8: "VINE Biography",
       9: "VINE Birth", 10: "VINE Cemetery", 11: "VINE Death", 12: "VINE Divorce",
       13: "VINE Marriage", 14: "VINE Military", 15: "VINE Mortality",
       16: "VINE Obituary", 17: "VINE School Yearbook"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": B})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8", "replace")


def run(idx, term, save=None, maxrows=40):
    url = "%s?index=%d&search=%s&results=1" % (B, idx, urllib.parse.quote(term))
    try:
        t = get(url)
    except Exception as e:
        print("  idx=%-3d %-40s ERROR %r" % (idx, IDX.get(idx, "?"), e))
        return
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(t)
    rows = re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", t)
    out = []
    for r in rows:
        cs = [html.unescape(re.sub(r"(?s)<[^>]+>", " ", c)).strip()
              for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", r)]
        cs = [re.sub(r"\s+", " ", c) for c in cs if c.strip()]
        if cs:
            out.append(cs)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", " ", t))
    tm = re.search(r"Displaying\s+[\d,\-]+\s+of\s+([\d,]+)", x) or re.search(r"([\d,]+)\s+results", x, re.I)
    print("  idx=%-3d %-40s rows=%-4d total=%s" % (idx, IDX.get(idx, "?"), len(out), tm.group(1) if tm else "?"))
    print("        URL: " + url)
    for cs in out[:maxrows]:
        print("        | " + " | ".join(cs)[:360])
    time.sleep(3)


if __name__ == "__main__":
    term = sys.argv[1]
    idxs = [int(i) for i in sys.argv[2].split(",")] if len(sys.argv) > 2 else sorted(IDX)
    print("=" * 96)
    print("TERM: %r" % term)
    for i in idxs:
        run(i, term, save="legacy_i%d_%s.html" % (i, re.sub(r"\W+", "_", term)[:28]))
