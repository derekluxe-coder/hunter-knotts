import sys
sys.path.insert(0, "scratch/_s22")
from _adv_nb_probe import fetch

# 1. exact replication of the claimed query
fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1875-02-05", "q[sf3][end]": "1875-02-05",
       "q[sf6]": "Moore"}, "A: claimed query, single day 1875-02-05, sf6=Moore")

# 2. same but the whole year 1875 -- how many Moore entries that year?
fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1875-01-01", "q[sf3][end]": "1875-12-31",
       "q[sf6]": "Moore"}, "B: whole year 1875, sf6=Moore")

# 3. whole year 1875, phrase "Moore, James"
fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1875-01-01", "q[sf3][end]": "1875-12-31",
       "q[sf6]": "Moore, James"}, "C: whole year 1875, sf6='Moore, James'")
