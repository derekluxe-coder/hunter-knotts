import html, http.cookiejar, os, re, sys, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://digital.statelib.lib.in.us/legacy/search.aspx"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36"

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", UA),
                 ("Accept", "text/html,application/xhtml+xml"),
                 ("Accept-Language", "en-US,en;q=0.9")]


def hidden(t):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', t):
        tag = m.group(0)
        n = re.search(r'name="([^"]+)"', tag)
        v = re.search(r'value="([^"]*)"', tag)
        if n:
            d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    return d


def strip(t):
    body = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    x = html.unescape(re.sub(r"(?s)<[^>]+>", "\n", body))
    x = re.sub(r"[ \t]+", " ", x)
    return re.sub(r"\n\s*\n+", "\n", x)


def search(term, rectype="All Types", save=None):
    t = op.open(BASE, timeout=90).read().decode("utf-8", "replace")
    f = hidden(t)
    f["__EVENTTARGET"] = "ctl00$ctl00$BodyHolder$BodyHolder$ctl01"
    f["__EVENTARGUMENT"] = ""
    f["ctl00$ctl00$BodyHolder$BodyHolder$ctl00"] = term
    f["ctl00$ctl00$BodyHolder$BodyHolder$RecordTypeDDL"] = rectype
    f["ctl00$ctl00$BodyHolder$BotBox"] = ""
    data = urllib.parse.urlencode(f).encode()
    req = urllib.request.Request(BASE, data=data,
                                 headers={"Content-Type": "application/x-www-form-urlencoded",
                                          "Referer": BASE})
    r = op.open(req, timeout=120)
    t2 = r.read().decode("utf-8", "replace")
    if save:
        open(os.path.join(OUT, save), "w", encoding="utf-8").write(t2)
    return t2


def report(term, t2):
    x = strip(t2)
    print("#" * 90)
    print("### QUERY: %r   URL: %s (ASP.NET postback)" % (term, BASE))
    i = x.find("Index\nResults")
    if i == -1:
        i = x.find("Fields:")
    seg = x[i:] if i != -1 else x
    j = seg.find("Indiana Legacy Resources")
    if j != -1:
        seg = seg[:j]
    lines = [l.strip() for l in seg.split("\n") if l.strip()]
    # pair index-name / count
    out = []
    k = 0
    while k < len(lines) - 1:
        if re.fullmatch(r"[\d,]+", lines[k + 1]):
            out.append((lines[k], lines[k + 1]))
            k += 2
        else:
            k += 1
    nz = [(a, b) for a, b in out if b not in ("0",)]
    print("    indexes reporting >0 hits: %s" % (nz if nz else "NONE - every one of the 24 indexes returned 0"))
    print("    (all 24 index counts: %s)" % ", ".join("%s=%s" % (a, b) for a, b in out))
    # any detail rows?
    det = seg[seg.find("Results"):]
    if len(nz):
        print("    --- raw results block ---")
        print("\n".join("      " + l for l in lines[:120]))
    print()


if __name__ == "__main__":
    TERMS = sys.argv[1:] if len(sys.argv) > 1 else ["Hutson"]
    for n, term in enumerate(TERMS):
        try:
            t2 = search(term, save="legacy_%s.html" % re.sub(r"\W+", "_", term)[:40])
            report(term, t2)
        except Exception as e:
            print("### QUERY %r ERROR %r" % (term, e))
        time.sleep(6)
