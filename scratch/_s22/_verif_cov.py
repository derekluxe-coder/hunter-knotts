import re, html, urllib.parse, subprocess, os, time

BASE = "https://digital.statelib.lib.in.us/legacy/search.aspx"

def fetch(params, tag):
    q = urllib.parse.urlencode(params)
    url = BASE + "?" + q
    out = "scratch/_s22/_verif_%s.html" % tag
    r = subprocess.run(["curl", "-s", "-o", out, "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    raw = open(out, encoding="utf-8", errors="replace").read()
    return url, code, raw

def rows(raw):
    res = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", raw, re.S | re.I):
        cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S | re.I)
        t = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip() for c in cells]
        if len(t) == 4 and t[0] not in ("Subject",) and not t[0].isdigit():
            res.append(t)
    return res

def total(raw):
    m = re.search(r"([\d,]+)\s*(?:results?|records?|matches)", raw, re.I)
    return m.group(1) if m else "?"

tests = [
    ("d1875", {"index":4,"search":"Death 1875 New Albany","results":1,"limit":100,"page":1}),
    ("na1875", {"index":4,"search":"1875 New Albany","results":1,"limit":100,"page":1}),
    ("jasmoore", {"index":4,"search":"Moore Jas New Albany","results":1,"limit":100,"page":1}),
    ("moorewm", {"index":4,"search":"Moore James W New Albany","results":1,"limit":100,"page":1}),
]

for tag, p in tests:
    url, code, raw = fetch(p, tag)
    rr = rows(raw)
    print("="*70)
    print("TAG", tag, "HTTP", code, "len", len(raw), "rowcount", len(rr))
    print("URL", url)
    print("TOTALHINT", total(raw))
    for t in rr[:80]:
        print("   ", " | ".join(t))
    time.sleep(1)
