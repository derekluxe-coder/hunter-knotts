import re
import sys

sys.path.insert(0, r"C:\users\derek\hunter-knotts\scratch\_s22")
from _adv_vrr_search import search, rows


def run(label, **kw):
    kw.setdefault("county", "All")
    kw.setdefault("year", "All")
    kw.setdefault("pm", "Exact")
    r = search(**kw)
    links, trs = rows(r.text)
    print("=" * 90)
    print(label, "| http", r.status_code, "| linkhits", len(links))
    body = re.sub(r"<[^>]+>", " ", r.text)
    m = re.search(r"(?i)(\d+)\s*\s+Records?\s+Found", body)
    if m:
        print("  countline:", re.sub(r"\s+", " ", m.group(0)))
    shown = 0
    for cells in trs:
        if len(cells) >= 4 and any(re.search(r"\d{4}", c) for c in cells):
            print("   ", " | ".join(cells[:7]))
            shown += 1
            if shown >= 80:
                print("    ...truncated at 80")
                break
    return len(links)


run("A) groom LAST=Stephens FIRST=William, ALL counties ALL years", glast="Stephens", gfirst="William")
run("B) groom LAST=Stevens FIRST=William, ALL counties ALL years", glast="Stevens", gfirst="William")
run("C) bride LAST=Jones FIRST=Filinda, ALL", blast="Jones", bfirst="Filinda")
run("D) bride LAST=Jones FIRST=Felinda, ALL", blast="Jones", bfirst="Felinda")
run("G) bride FIRST=Filinda any surname, ALL", bfirst="Filinda")
run("H) groom LAST=Stephens FIRST=William, Ohio county, ALL years", glast="Stephens", gfirst="William", county="Ohio")
