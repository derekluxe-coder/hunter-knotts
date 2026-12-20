import os, re, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

pdfs = [
    ("CircuitCourtInventory", "https://kdla.ky.gov/Archives-and-Reference/Documents/CircuitCourtInventory.pdf"),
    ("CourtResearchGuide", "https://kdla.ky.gov/Archives-and-Reference/Documents/ResearchGuide-Kentucky_Court_Records.pdf"),
]
for tag, u in pdfs:
    dest = os.path.join(OUT, "kdla_%s.pdf" % tag)
    try:
        r = S.get(u, timeout=300)
        open(dest, "wb").write(r.content)
        print("%-24s HTTP %s bytes=%d -> %s" % (tag, r.status_code, len(r.content), dest))
        print("   header:", r.content[:8])
    except Exception as e:
        print(tag, "ERR", repr(e)[:200])

# retry google books after the 429
time.sleep(5)
for q in ['"Jessamine County" Kentucky wills abstracts',
          '"Jessamine County" Kentucky guardian settlements']:
    try:
        r = S.get("https://www.googleapis.com/books/v1/volumes", params={"q": q, "maxResults": 20}, timeout=120)
        j = r.json()
        print("=" * 72)
        print("GB q=%s HTTP %s total=%s" % (q, r.status_code, j.get("totalItems")))
        for it in j.get("items", [])[:15]:
            v = it.get("volumeInfo", {}); a = it.get("accessInfo", {})
            print("  - %-66s | %s | view=%s" % (v.get("title", "")[:66], v.get("publishedDate"), a.get("viewability")))
    except Exception as e:
        print("GB ERR", repr(e)[:200])
    time.sleep(3)
