import re, html, json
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


p = S.get(BASE + "va_bcsearch.aspx", timeout=60).text
data = dict(form_state(p))
data.update({
    "Terms": "Search Here...",
    "Area": "",
    "LastNameTextBox": "Stephens",
    "FirstNameTextBox": "",
    "CountyDropDownList": "Ohio",
    "YearDropDownList": "All",
    "PlusMinusDropDownList": "Exact",
    "SearchType": "SimilarRadioButton",
    "NumRec": "RadioButton3",
    "SearchButton": "Search",
})
r = S.post(BASE + "va_bcsearch.aspx", data=data, timeout=180)
print("HTTP", r.status_code, "len", len(r.text))
open("scratch/_s22/_adv_stephens_ohio.html", "w", encoding="utf-8").write(r.text)

rows = re.findall(r'(?is)<tr[^>]*>(.*?)</tr>', r.text)
recs = []
for row in rows:
    cells = re.findall(r'(?is)<t[dh][^>]*>(.*?)</t[dh]>', row)
    txt = [re.sub(r'(?is)<[^>]+>', ' ', c) for c in cells]
    txt = [html.unescape(t).strip() for t in txt]
    idm = re.search(r'Id=(\d+)', row)
    if idm and any(txt):
        recs.append({"id": idm.group(1), "cells": [t for t in txt if t]})
print("rows with Id:", len(recs))
for x in recs[:200]:
    print(x["id"], "|", " | ".join(x["cells"]))
json.dump(recs, open("scratch/_s22/_adv_stephens_ohio.json", "w"), indent=1)
