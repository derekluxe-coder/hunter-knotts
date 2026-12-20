import re
import sys
import html
import json

import requests

BASE = "https://archive.wvculture.org/vrr/va_mcsearch.aspx"
HDRS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) verification-check",
}


def hidden_fields(t):
    d = {}
    for m in re.finditer(
        r'<input[^>]*type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', t
    ):
        d[m.group(1)] = html.unescape(m.group(2))
    for m in re.finditer(
        r'<input[^>]*name="([^"]+)"[^>]*type="hidden"[^>]*value="([^"]*)"', t
    ):
        d.setdefault(m.group(1), html.unescape(m.group(2)))
    return d


def rows(t):
    out = []
    for m in re.finditer(r'va_mcdetail\.aspx\?Id=(\d+)"[^>]*>(.*?)</a>', t, re.S):
        out.append((m.group(1), re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(2))).strip()))
    # also grab whole table rows for context
    trs = []
    for m in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", t):
        cells = [
            re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", m.group(1))
        ]
        if any(cells):
            trs.append(cells)
    return out, trs


def search(glast="", gfirst="", blast="", bfirst="", county="", year="", pm="", similar=False, num="RadioButton3"):
    s = requests.Session()
    r = s.get(BASE, headers=HDRS, timeout=60)
    f = hidden_fields(r.text)
    data = dict(f)
    data.update(
        {
            "GroomsLastNameTextBox": glast,
            "GroomsFirstNameTextBox": gfirst,
            "BridesLastNameTextBox": blast,
            "BridesFirstNameTextBox": bfirst,
            "CountyDropDownList": county,
            "YearDropDownList": year,
            "PlusMinusDropDownList": pm,
            "SearchType": "SimilarRadioButton" if similar else "ExactMatchRadioButton",
            "NumRec": num,
            "SearchButton": "Search",
        }
    )
    r2 = s.post(BASE, data=data, headers=HDRS, timeout=120)
    return r2


def opts(t, name):
    m = re.search(r'(?is)<select[^>]*name="%s".*?</select>' % name, t)
    if not m:
        return []
    return re.findall(r'(?is)<option[^>]*value="([^"]*)"[^>]*>(.*?)</option>', m.group(0))


if __name__ == "__main__":
    r0 = requests.get(BASE, headers=HDRS, timeout=60)
    print("form http", r0.status_code)
    print("COUNTY OPTIONS sample:", opts(r0.text, "CountyDropDownList")[:6])
    print("YEAR OPTIONS sample:", opts(r0.text, "YearDropDownList")[:6])
    print("PM OPTIONS:", opts(r0.text, "PlusMinusDropDownList"))
