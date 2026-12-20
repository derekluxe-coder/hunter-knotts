import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_isl import search, parse_results, getpage

base = getpage()
print("base page bytes", len(base))

for term, tag in [("Moore", "moore"), ("Barnaby", "barnaby")]:
    out = search(term, tag, perpage=200, base_html=base)
    tot, rows = parse_results(out)
    print("     reported total:", tot, " table rows:", len(rows))
    shown = 0
    for r in rows:
        line = " | ".join(r)
        if len(line) < 12:
            continue
        print("     ", line[:260])
        shown += 1
        if shown > 80:
            print("      ... truncated")
            break
    print()
    time.sleep(3)
