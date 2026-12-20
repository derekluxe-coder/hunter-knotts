import os, sys, re, time
sys.path.insert(0, os.path.join("scratch", "_s22"))
import requests
from wv2 import BASE, HDRS, OUT, strip, save

s = requests.Session()

for rid, typ, page in [("12407157", "Marriage", "va_mcdetail.aspx")]:
    url = BASE + page + "?Id=" + rid
    r = s.get(url, headers=HDRS, timeout=60)
    save("detail_%s.html" % rid, r.text)
    print("URL:", url, "HTTP", r.status_code, "len", len(r.text))
    print("-" * 72)
    for rm in re.finditer(r"<tr[^>]*>(.*?)</tr>", r.text, re.S | re.I):
        cells = [strip(c.group(1)) for c in
                 re.finditer(r"<t[dh][^>]*>(.*?)</t[dh]>", rm.group(1), re.S | re.I)]
        line = " | ".join(c for c in cells if c)
        if line and "Calendar of Events" not in line and "Home |" not in line:
            print("ROW:", line)
    print("-" * 72)
    # image link
    for m in re.finditer(r'href="([^"]*(?:va_view|images\.wvculture)[^"]*)"', r.text, re.I):
        print("IMGLINK:", m.group(1))

    time.sleep(1.2)
    vurl = BASE + "va_view.aspx?Id=%s&Type=%s" % (rid, typ)
    rv = s.get(vurl, headers=HDRS, timeout=60, allow_redirects=True)
    save("view_%s.html" % rid, rv.text)
    print("\nVIEW:", vurl, "HTTP", rv.status_code, "final", rv.url, "len", len(rv.text))
    for m in re.finditer(r'(?:src|href)="([^"]*(?:\.jpg|\.jpeg|\.tif|images\.wvculture)[^"]*)"',
                         rv.text, re.I):
        print("  VIEW-IMG:", m.group(1))
    for m in re.finditer(r'https?://images\.wvculture\.org/[^\s"\'<>]+', rv.text, re.I):
        print("  ABS:", m.group(0))
