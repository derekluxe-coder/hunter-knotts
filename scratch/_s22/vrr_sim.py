import re, sys, urllib.parse, urllib.request, html, io

BASE = "https://archive.wvculture.org/vrr/va_dcsearch.aspx"

def get(url, data=None):
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
        headers={"User-Agent":"Mozilla/5.0","Content-Type":"application/x-www-form-urlencoded",
                 "Referer":BASE})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.read().decode("utf-8","replace")

st, form = get(BASE)
print("form page", st)

def hid(name, t):
    m = re.search(r'name="%s"[^>]*value="([^"]*)"' % name, t)
    return html.unescape(m.group(1)) if m else ""

# show full year list once
years = re.findall(r'<option[^>]*value="(\d{4})"', form)
print("YEARS AVAILABLE (death index):", sorted(set(years))[:40])

county = sys.argv[1] if len(sys.argv) > 1 else "Ohio"
year   = sys.argv[2] if len(sys.argv) > 2 else "1853"
pm     = sys.argv[3] if len(sys.argv) > 3 else "5"
last   = sys.argv[4] if len(sys.argv) > 4 else "Jones"

payload = {
    "__VIEWSTATE": hid("__VIEWSTATE", form),
    "__VIEWSTATEGENERATOR": hid("__VIEWSTATEGENERATOR", form),
    "__EVENTVALIDATION": hid("__EVENTVALIDATION", form),
    "LastNameTextBox": last,
    "FirstNameTextBox": "",
    "CountyDropDownList": county,
    "YearDropDownList": year,
    "PlusMinusDropDownList": pm,
    "SearchType": "SimilarRadioButton",
    "NumRec": "RadioButton3",
    "SearchButton": "Search",
}
st, res = get(BASE, urllib.parse.urlencode(payload).encode())
print("search POST status", st, "len", len(res))
open("scratch/_s22/results_%s_%s_%s_%s.html" % (last, county, year, pm), "w",
     encoding="utf-8").write(res)

rows = re.findall(r'va_dcdetail\.aspx\?Id=(\d+)', res)
print("DETAIL IDS FOUND:", len(rows))

# strip to a text table
t = re.sub(r'(?s)<script.*?</script>', '', res)
t = re.sub(r'(?s)<style.*?</style>', '', t)
t = re.sub(r'</t[dh]>', ' | ', t)
t = re.sub(r'</tr>', '\n', t)
t = re.sub(r'<[^>]+>', '', t)
t = html.unescape(t)
lines = [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n')]
lines = [l for l in lines if l and l.strip(' |')]
start = False
for l in lines:
    if 'Name' in l and 'Date' in l:
        start = True
    if start:
        print(l)
