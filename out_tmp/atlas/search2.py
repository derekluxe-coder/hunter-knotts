import re, html, urllib.request, urllib.parse, time

BASE = "https://digital.library.mcgill.ca/countyatlas/searchpeople.php"

def run(data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE, data=body, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Content-Type": "application/x-www-form-urlencoded"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")

def show(t, label):
    ids = re.findall(r"PersonID=(\d+)", t)
    names = re.findall(r'PersonID=\d+"[^>]*>(?:<[^>]+>)*([^<]{2,60})<', t)
    txt = re.sub(r"<script.*?</script>", " ", t, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html.unescape(re.sub(r"\s+", " ", txt))
    m = re.search(r"(record\(s\)|records? found|Results)", txt, re.I)
    print("---", label, "--- ids:", len(set(ids)))
    print("names:", names[:40])
    tail = txt[txt.find("Occupation All"):][:1500]
    print(tail)
    print()

for data, lab in [
    (dict(LName="Knott", BirthPlace="United States", TownshipName="", TownName="", lstCounty="", Occupation="", submit="Search"), "Knott + United States"),
    (dict(LName="Knott", BirthPlace="", TownshipName="", TownName="", lstCounty="", Occupation="", submit="Search"), "Knott any"),
    (dict(LName="Knotts", BirthPlace="", TownshipName="", TownName="", lstCounty="", Occupation="", submit="Search"), "Knotts any"),
]:
    try:
        show(run(data), lab)
    except Exception as e:
        print("ERR", lab, repr(e))
    time.sleep(2)
