import sys, os, time, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_isl import search, parse_results, getpage, OUT

base = getpage()


def totals(out):
    if not out:
        return None
    for pat in [r'Total\s*Results?\s*[:=]?\s*</?[^>]*>?\s*(\d[\d,]*)',
                r'CurrentTotalResults"\s*value="(\d+)"',
                r'CurrentTotalPages"\s*value="(\d+)"']:
        m = re.search(pat, out, re.I)
        if m:
            return m.group(1)
    return None


def run(term, tag):
    out = search(term, tag, perpage=200, base_html=base)
    if not out:
        return
    mtot = re.search(r'CurrentTotalResults"\s*value="(\d+)"', out)
    mpag = re.search(r'CurrentTotalPages"\s*value="(\d+)"', out)
    print("     CurrentTotalResults=%s CurrentTotalPages=%s" % (
        mtot.group(1) if mtot else "?", mpag.group(1) if mpag else "?"))
    tot, rows = parse_results(out)
    # only keep rows that have a City column value
    cities = {}
    keep = []
    for r in rows:
        if len(r) >= 4:
            cities[r[-1]] = cities.get(r[-1], 0) + 1
            keep.append(r)
    print("     rows with city:", len(keep), " city counts:", cities)
    for r in keep:
        if "albany" in " ".join(r).lower():
            print("      NA> ", " | ".join(r)[:300])
    time.sleep(2)
    return out


print("### search: New Albany ###")
run("New Albany", "newalbany")
print()
print("### search: Moore New Albany ###")
run("Moore New Albany", "moore_na")
print()
print("### search: Ledger ###")
run("Ledger", "ledger")
