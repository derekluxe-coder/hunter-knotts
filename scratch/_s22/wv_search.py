"""Driver for archive.wvculture.org/vrr/ ASP.NET vital-records search.
Tests GET and POST. No login required. Politeness delay between requests.
"""
import re, sys, time, json, os

import requests

BASE = "https://archive.wvculture.org/vrr/"
PAGES = {"birth": "va_bcsearch.aspx", "death": "va_dcsearch.aspx",
         "marriage": "va_mcsearch.aspx"}
OUT = os.path.join("scratch", "_s22", "wv")
HDRS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research/genealogy"}


def hidden_fields(html):
    d = {}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>', html, re.I):
        tag = m.group(0)
        n = re.search(r'name="([^"]+)"', tag)
        v = re.search(r'value="([^"]*)"', tag)
        if n and n.group(1).startswith("__"):
            d[n.group(1)] = v.group(1) if v else ""
    return d


def get_form(sess, kind):
    url = BASE + PAGES[kind]
    r = sess.get(url, headers=HDRS, timeout=60)
    return r, hidden_fields(r.text)


def search(sess, kind, last, first="", county="All", year="All",
           plusminus="Exact", similar=False, numrec="RadioButton3",
           method="POST", gender=None):
    url = BASE + PAGES[kind]
    r0, hf = get_form(sess, kind)
    data = dict(hf)
    data.update({
        "LastNameTextBox": last,
        "FirstNameTextBox": first,
        "CountyDropDownList": county,
        "YearDropDownList": year,
        "PlusMinusDropDownList": plusminus,
        "SearchType": "SimilarRadioButton" if similar else "ExactMatchRadioButton",
        "NumRec": numrec,
        "SearchButton": "Search",
    })
    if gender:
        data["Gender"] = gender
    time.sleep(1.0)
    if method == "POST":
        r = sess.post(url, data=data, headers=HDRS, timeout=90)
    else:
        r = sess.get(url, params=data, headers=HDRS, timeout=90)
    return r


ROW_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.I | re.S)
CELL_RE = re.compile(r"<t[dh][^>]*>(.*?)</t[dh]>", re.I | re.S)


def strip(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", s).strip()


def parse_results(html):
    """Return (count_text, rows) where rows are lists of cells + any detail link."""
    count = ""
    m = re.search(r"(\d+)\s*(?:records?|matches|results)[^<]{0,40}", html, re.I)
    if m:
        count = strip(m.group(0))
    rows = []
    for rm in ROW_RE.finditer(html):
        inner = rm.group(1)
        cells = [strip(c) for c in CELL_RE.findall(inner)]
        links = re.findall(r'href="([^"]*(?:Detail|detail|Image|image)[^"]*)"', inner)
        if any(cells) and len(cells) >= 3:
            rows.append({"cells": cells, "links": links})
    return count, rows


def save(name, text):
    p = os.path.join(OUT, name)
    with open(p, "w", encoding="utf-8", errors="replace") as f:
        f.write(text)
    return p


if __name__ == "__main__":
    s = requests.Session()
    # 1. Does the county list contain Ohio?
    r, hf = get_form(s, "birth")
    m = re.search(r'<select name="CountyDropDownList".*?</select>', r.text, re.S | re.I)
    counties = re.findall(r'value="([^"]*)"', m.group(0))
    print("counties:", counties)
    print("OHIO PRESENT:", "Ohio" in counties)
    print("hidden fields:", list(hf.keys()))

    # 2. TEST POST
    rp = search(s, "birth", "Stephens", county="Ohio", year="All", method="POST")
    print("\nPOST status", rp.status_code, "len", len(rp.text))
    save("test_post_stephens_ohio.html", rp.text)
    c, rows = parse_results(rp.text)
    print("POST count-ish:", c, "rows:", len(rows))
    for row in rows[:8]:
        print("   ", row["cells"][:8])

    # 3. TEST GET
    s2 = requests.Session()
    rg = search(s2, "birth", "Stephens", county="Ohio", year="All", method="GET")
    print("\nGET status", rg.status_code, "len", len(rg.text))
    save("test_get_stephens_ohio.html", rg.text)
    cg, rowsg = parse_results(rg.text)
    print("GET count-ish:", cg, "rows:", len(rowsg))
    for row in rowsg[:8]:
        print("   ", row["cells"][:8])
    # look for error text
    for tag in ["ErrorLbl", "error", "Invalid", "exception"]:
        for mm in re.finditer(tag + r'[^<]{0,200}', rg.text, re.I):
            t = strip(mm.group(0))
            if len(t) > len(tag) + 3:
                print("GET-ERRTXT:", t[:200])
                break
