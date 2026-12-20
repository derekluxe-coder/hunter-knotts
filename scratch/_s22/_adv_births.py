import html
import re
import time

import requests

HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verification-check"}


def hidden(t):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', t):
        d[m.group(1)] = html.unescape(m.group(2))
    return d


url = "https://archive.wvculture.org/vrr/va_bcsearch.aspx"
s = requests.Session()
r = s.get(url, headers=HDRS, timeout=60)
d = hidden(r.text)
d.update(
    {
        "LastNameTextBox": "Stephens",
        "FirstNameTextBox": "",
        "CountyDropDownList": "Ohio",
        "YearDropDownList": "All",
        "PlusMinusDropDownList": "Exact",
        "SearchType": "ExactMatchRadioButton",
        "NumRec": "RadioButton3",
        "Gender": "Both",
        "SearchButton": "Search",
    }
)
r2 = s.post(url, data=d, headers=HDRS, timeout=180)

ids = []
for mm in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", r2.text):
    blk = mm.group(1)
    m = re.search(r"va_bcdetail\.aspx\?Id=(\d+)", blk)
    if not m:
        continue
    cells = [
        re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
        for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", blk)
    ]
    y = None
    for c in cells:
        ym = re.search(r"(1[89]\d\d)", c)
        if ym:
            y = int(ym.group(1))
            break
    if y and 1850 <= y <= 1880:
        key = (m.group(1), y, " | ".join(cells[:4]))
        if key not in ids:
            ids.append(key)

print("birth ids 1850-1880:", len(ids))


def fields(t):
    t2 = re.sub(r"(?is)<script.*?</script>", "", t)
    t2 = re.sub(r"(?is)<style.*?</style>", "", t2)
    rows = []
    for mm in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", t2):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", mm.group(1))
        ]
        cells = [c for c in cells if c]
        if cells:
            rows.append(cells)
    return rows


seen = set()
for bid, y, lab in ids:
    if bid in seen:
        continue
    seen.add(bid)
    u = "https://archive.wvculture.org/vrr/va_bcdetail.aspx?Id=%s" % bid
    rr = requests.get(u, headers=HDRS, timeout=60)
    rows = fields(rr.text)
    keep = [
        " :: ".join(c)
        for c in rows
        if re.search(r"(?i)^(name|birth date|birth place|sex|father|mother|county)", c[0] or "")
    ]
    print("-" * 80)
    print("Id", bid, "| year", y, "|", lab, "| http", rr.status_code)
    for k in keep:
        print("   ", k)
    time.sleep(1.2)
