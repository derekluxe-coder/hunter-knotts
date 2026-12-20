import re

import requests

HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verification-check"}
for page in ("va_bcsearch", "va_dcsearch"):
    url = "https://archive.wvculture.org/vrr/%s.aspx" % page
    r = requests.get(url, headers=HDRS, timeout=60)
    print("===", page, r.status_code, len(r.text))
    for m in re.finditer(r'(?i)<(input|select)[^>]*name="([A-Za-z0-9_$]+)"[^>]*>', r.text):
        n = m.group(2)
        if "VIEWSTATE" in n.upper() or "EVENTVALID" in n.upper():
            continue
        print("  ", m.group(1), n)
