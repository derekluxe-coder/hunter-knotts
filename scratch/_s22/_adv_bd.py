import html
import re

import requests

HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verification-check"}


def hidden(t):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', t):
        d[m.group(1)] = html.unescape(m.group(2))
    return d


def go(page, last, first="", county="All", year="All", pm="Exact", num="RadioButton3"):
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
            "PlusMinusDropDownList": pm,
            "SearchType": "ExactMatchRadioButton",
            "NumRec": num,
            "SearchButton": "Search",
        }
    )
    if page == "va_bcsearch":
        d["Gender"] = "Both"
    r2 = s.post(url, data=d, headers=HDRS, timeout=180)
    return r2


def show(label, r, filt=None):
    print("=" * 90)
    body = re.sub(r"<[^>]+>", " ", r.text)
    m = re.search(r"(?i)(\d+)\s+Records?\s+Found", body)
    print(label, "| http", r.status_code, "|", re.sub(r"\s+", " ", m.group(0)) if m else "no count line")
    trs = []
    for mm in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", r.text):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", mm.group(1))
        ]
        if len(cells) >= 4 and any(re.search(r"\d{4}", c) for c in cells):
            line = " | ".join(cells[:9])
            if filt and not re.search(filt, line, re.I):
                continue
            trs.append(line)
    for line in trs[:120]:
        print("   ", line)
    print("   [rows shown:", len(trs[:120]), "]")


# Births in Ohio County to a Stephens parent, whole index
show("BIRTHS: surname Stephens, Ohio county, all years", go("va_bcsearch", "Stephens", county="Ohio"))
show("BIRTHS: surname Stevens, Ohio county, all years", go("va_bcsearch", "Stevens", county="Ohio"))
# Deaths
show("DEATHS: surname Stephens, Ohio county, all years", go("va_dcsearch", "Stephens", county="Ohio"))
show("DEATHS: surname Stevens, Ohio county, all years", go("va_dcsearch", "Stevens", county="Ohio"))
