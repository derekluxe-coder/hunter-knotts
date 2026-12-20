import re, html, time, urllib.parse
import requests

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
BASE = "https://archive.wvculture.org/vrr/"


def form_state(txt):
    d = {}
    for name in ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION"):
        m = re.search(r'name="%s"[^>]*value="([^"]*)"' % name, txt)
        if m:
            d[name] = html.unescape(m.group(1))
    return d


def county_opts(txt):
    m = re.search(r'(?is)<select name="CountyDropDownList".*?</select>', txt)
    if not m:
        return []
    return re.findall(r'(?is)<option[^>]*value="([^"]*)"[^>]*>(.*?)</option>', m.group(0))


def run(page, lastname, county_val, year, pm):
    st = form_state(page)
    data = dict(st)
    data.update({
        "Terms": "Search Here...",
        "Area": "",
        "LastNameTextBox": lastname,
        "FirstNameTextBox": "",
        "CountyDropDownList": county_val,
        "YearDropDownList": year,
        "PlusMinusDropDownList": pm,
        "SearchType": "SimilarRadioButton",
        "NumRec": "RadioButton3",
        "SearchButton": "Search",
    })
    r = S.post(BASE + "va_bcsearch.aspx", data=data, timeout=90)
    return r


p = S.get(BASE + "va_bcsearch.aspx", timeout=60).text
open("scratch/_s22/_adv_form.html", "w", encoding="utf-8").write(p)
opts = county_opts(p)
ohio = [o for o in opts if "Ohio" in o[1]]
print("county option for Ohio:", ohio[:3])
ymatch = re.search(r'(?is)<select name="YearDropDownList".*?</select>', p)
yopts = re.findall(r'value="([^"]*)"', ymatch.group(0))[:6] if ymatch else []
print("first year opts:", yopts)
pmm = re.search(r'(?is)<select name="PlusMinusDropDownList".*?</select>', p)
print("pm opts:", re.findall(r'value="([^"]*)"', pmm.group(0))[:12] if pmm else None)
