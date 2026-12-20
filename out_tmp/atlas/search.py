import re, html, urllib.request, urllib.parse, sys, time

BASE = "https://digital.library.mcgill.ca/countyatlas/searchpeople.php"

def run(**kw):
    q = urllib.parse.urlencode(kw)
    url = BASE + "?" + q
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    t = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
    return t

def show(t, label):
    body = t
    txt = re.sub(r"<script.*?</script>", " ", body, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(txt)
    txt = re.sub(r"\s+", " ", txt)
    print("---", label, "---")
    print(txt[:2500])
    ids = re.findall(r"PersonID=(\d+)", body)
    print("PersonIDs:", sorted(set(ids)))
    print()

for kw, lab in [
    (dict(LName="Knott", BirthPlace="United States"), "Knott + United States"),
    (dict(LName="Knotts", BirthPlace=""), "Knotts (any)"),
    (dict(LName="Knott", BirthPlace=""), "Knott (any)"),
]:
    try:
        show(run(**kw), lab)
    except Exception as e:
        print("ERR", lab, e)
    time.sleep(2)
