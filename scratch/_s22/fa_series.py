import re, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
B = "https://ekuprimarysources.libraryhost.com"

def strip(h):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return " ".join(t.split())

seen = []
for page in range(1, 20):
    params = {"utf8": "✓", "op[]": "", "q[]": "*", "limit": "archival_object",
              "filter_fields[]": "resource", "filter_values[]": "/repositories/2/resources/4",
              "page": page, "sort": "title_sort asc"}
    r = S.get(B + "/search", params=params, timeout=120)
    t = strip(r.text)
    if page == 1:
        m = re.search(r"Found ([\d,]+) Results", t)
        print("TOTAL ARCHIVAL OBJECTS IN RESOURCE 4:", m.group(1) if m else "?")
    # each result: Title  File/Series — Box N: Series M ... Folder: X
    blocks = re.findall(r"([A-Z][^&]{2,90}?)\s*&#160;(File|Series|Sub-Series|Item)\s*&mdash;([^I]{0,120})Identifier", t)
    if not blocks:
        blocks = re.findall(r"([A-Z][^ ]{2,90}?)\s*(File|Series|Sub-Series|Item)\s*—([^I]{0,120})Identifier", t)
    if not blocks:
        # fall back: raw dump once
        if page == 1:
            mm = re.search(r"Showing Results:(.*?)(Filtered By|Staff Interface)", t)
            print("RAW PAGE 1 RESULTS BLOCK:")
            print((mm.group(1) if mm else t)[:4000])
        break
    new = 0
    for ttl, lvl, loc in blocks:
        key = (ttl.strip(), loc.strip())
        if key in seen: continue
        seen.append(key); new += 1
        print("  %-8s %-62s %s" % (lvl, ttl.strip()[:62], loc.strip()[:70]))
    if new == 0:
        break
    time.sleep(0.4)
print("\nDISTINCT OBJECTS LISTED:", len(seen))
