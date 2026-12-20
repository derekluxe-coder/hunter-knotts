import re, json, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
B = "https://ekuprimarysources.libraryhost.com"

def strip(h):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return " ".join(t.split())

# --- A. full container inventory of resource 4, all pages
print("#### CONTAINER INVENTORY (resource 4) ####")
for page in range(1, 9):
    r = S.get(B + "/repositories/2/resources/4/inventory", params={"page": page}, timeout=120)
    h = r.text
    # pull the archival object rows
    rows = re.findall(r'<a[^>]+href="(/repositories/2/(?:archival_objects|resources)/\d+)"[^>]*>(.*?)</a>', h, re.S)
    seen = set()
    for href, lbl in rows:
        l = strip(lbl)
        if not l or l in seen: continue
        seen.add(l)
        print("  p%d %-95s %s" % (page, l[:95], B + href))
    if "Next" not in h and page > 1:
        pass
    time.sleep(0.4)

# --- B. keyword search inside resource 4
print("\n#### KEYWORD SEARCH WITHIN THE MADISON COUNTY COURT RECORDS FINDING AID ####")
for term in ["Hunter", "guardian", "guardianship", "Renfro", "Rentfro", "orphan", "estate settlement", "wills", "apprentice"]:
    params = {"utf8": "✓", "op[]": "", "q[]": term,
              "filter_fields[]": "resource", "filter_values[]": "/repositories/2/resources/4"}
    r = S.get(B + "/search", params=params, timeout=120)
    t = strip(r.text)
    m = re.search(r"Found (\d[\d,]*) Results", t) or re.search(r"Showing Results: ([\d\s\-of]+)", t)
    print("=" * 74)
    print("TERM:", term, "->", m.group(0) if m else "(no count found)")
    # results block
    mm = re.search(r"Showing Results:(.*?)(Filtered By|Staff Interface)", t)
    if mm:
        print("   ", mm.group(1)[:1500])
    time.sleep(0.5)
