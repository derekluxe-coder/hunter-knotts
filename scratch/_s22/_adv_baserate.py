import json
import re
import sys

sys.path.insert(0, r"C:\users\derek\hunter-knotts\scratch\_s22")
from _adv_vrr_search import search, rows


def run(label, **kw):
    r = search(**kw)
    links, trs = rows(r.text)
    print("=" * 90)
    print(label, "| http", r.status_code, "| hits", len(links))
    body = re.sub(r"<[^>]+>", " ", r.text)
    m = re.search(r"(?i)(\d+)\s+records?\s+(found|returned)", body)
    if m:
        print("  countline:", m.group(0))
    if "exceed" in body.lower() or "too many" in body.lower():
        mm = re.search(r"(?i)[^.]{0,120}(exceed|too many)[^.]{0,120}", body)
        print("  NOTE:", re.sub(r"\s+", " ", mm.group(0)).strip())
    seen = 0
    for cells in trs:
        if len(cells) >= 3 and any(re.search(r"\d{4}", c) for c in cells):
            print("   ", " | ".join(cells[:8]))
            seen += 1
            if seen >= 60:
                print("    ...truncated")
                break
    return len(links)


run("A) groom Stephens/William, ALL counties ALL years", glast="Stephens", gfirst="William")
run("B) groom Stevens/William, ALL counties ALL years", glast="Stevens", gfirst="William")
run("C) bride Jones / Filinda, ALL", blast="Jones", bfirst="Filinda")
run("D) bride Jones / Felinda, ALL", blast="Jones", bfirst="Felinda")
run("E) groom Stephens ANY first, Ohio county, 1850-1860", glast="Stephens", county="Ohio", year="1855", pm="5")
run("F) groom Stevens ANY first, Ohio county, 1850-1860", glast="Stevens", county="Ohio", year="1855", pm="5")
