import html
import re

import requests

HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verification-check"}


def hidden(t):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', t):
        d[m.group(1)] = html.unescape(m.group(2))
    return d


def go(page, last, first="", county="All", year="All", gender=None):
    url = "https://archive.wvculture.org/vrr/%s.aspx" % page
    s = requests.Session()
    r = s.get(url, headers=HDRS, timeout=60)
    d = hidden(r.text)
    d.update(
        {
            "LastNameTextBox": last,
            "FirstNameTextBox": first,
            "CountyDropDownList": county,
            "YearDropDownList": year,
            "PlusMinusDropDownList": "Exact",
            "SearchType": "ExactMatchRadioButton",
            "NumRec": "RadioButton3",
            "SearchButton": "Search",
        }
    )
    if gender:
        d["Gender"] = gender
    return s.post(url, data=d, headers=HDRS, timeout=180)


def show(label, r):
    print("=" * 85)
    body = re.sub(r"<[^>]+>", " ", r.text)
    m = re.search(r"(?i)(\d+)\s+Records?\s+Found", body)
    print(label, "| http", r.status_code, "|", re.sub(r"\s+", " ", m.group(0)) if m else "NO RESULTS LINE")
    n = 0
    for mm in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", r.text):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", mm.group(1))
        ]
        if len(cells) >= 4 and any(re.search(r"\d{4}", c) for c in cells):
            print("   ", " | ".join(cells[:8]))
            n += 1
            if n > 40:
                break


for fn in ("Filinda", "Felinda", "Phelinda"):
    show("DEATHS statewide: last=Stephens first=%s" % fn, go("va_dcsearch", "Stephens", fn))
    show("DEATHS statewide: last=Stevens  first=%s" % fn, go("va_dcsearch", "Stevens", fn))
show("MARRIAGES: bride last=Johnson first=Filinda", None) if False else None
