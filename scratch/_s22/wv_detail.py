import re, sys, time, os
import requests

BASE = "https://archive.wvculture.org/vrr/"
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/genealogy"}
OUT = os.path.join("scratch", "_s22", "wv")


def strip(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'")
    return re.sub(r"\s+", " ", s).strip()


def fetch_detail(sess, page, rid, save_as=None):
    url = BASE + page + "?Id=" + str(rid)
    r = sess.get(url, headers=HDRS, timeout=60)
    if save_as:
        with open(os.path.join(OUT, save_as), "w", encoding="utf-8", errors="replace") as f:
            f.write(r.text)
    return r, url


def detail_fields(html):
    """Pull label/value pairs out of the detail table."""
    out = []
    # spans with ids carry the values
    for m in re.finditer(r'<span id="([A-Za-z0-9_]+)"[^>]*>(.*?)</span>', html, re.S):
        name, val = m.group(1), strip(m.group(2))
        out.append((name, val))
    return out


def detail_rows(html):
    rows = []
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, re.I | re.S):
        cells = [strip(c.group(1)) for c in re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", rm.group(1), re.I | re.S)]
        if any(cells):
            rows.append(cells)
    return rows


if __name__ == "__main__":
    s = requests.Session()
    for rid, page, tag in [("3008701", "va_bcdetail.aspx", "isaac1855"),
                           ("3007887", "va_bcdetail.aspx", "william1853")]:
        r, url = fetch_detail(s, page, rid, "detail_%s.html" % tag)
        print("=" * 70)
        print(url, "HTTP", r.status_code, "len", len(r.text))
        for cells in detail_rows(r.text):
            line = " | ".join(c for c in cells if c)
            if line and len(line) < 400 and "Home |" not in line and "Calendar of Events" not in line:
                print("   ROW:", line)
        time.sleep(1.2)
