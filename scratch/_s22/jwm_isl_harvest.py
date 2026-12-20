import sys, os, time, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_isl_get import harvest

jobs = [
    ("MOORE", "moore_all"),
    ("BARNABY", "barnaby_all"),
]
for search, tag in jobs:
    tot, rows, u = harvest(search, tag, limit=100, maxpages=30)
    # show only rows whose CITY is New Albany
    na = [r for r in rows if r[-1].strip().lower() == "new albany"]
    print("   New Albany rows: %d" % len(na))
    for r in na:
        print("     ", " | ".join(r)[:300])
    print()
    time.sleep(2)
