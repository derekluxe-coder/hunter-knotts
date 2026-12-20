import sys, json, urllib.request, urllib.parse
sys.path.insert(0, "scratch/_s22")
from _adv_nb_probe import fetch, BASE

# How many entries across the WHOLE index name a person tagged "Moore, James"?
# Widen the date window to the whole run of the collection.
for start, end, lab in [("1800-01-01", "1999-12-31", "D: ALL DATES sf6=Moore"),
                        ("1860-01-01", "1890-12-31", "E: 1860-1890 sf6=Moore")]:
    fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
           "q[sf3][start]": start, "q[sf3][end]": end,
           "q[sf6]": "Moore"}, lab)

# no date filter at all
fetch({"op[q]": "and", "pg": "0", "q[sf6]": "Moore"}, "F: no date filter, sf6=Moore")
