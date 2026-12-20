import sys
sys.path.insert(0, "scratch/_s22")
from _adv_nb_probe import fetch

# How sparse is the 1875 coverage overall?  (empty query = all items in window)
fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1875-01-01", "q[sf3][end]": "1875-12-31"},
      "G: ALL items indexed for calendar 1875")

fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1875-02-05", "q[sf3][end]": "1875-02-05"},
      "H: ALL items indexed for 1875-02-05")

# Any James Moore anywhere in the index, any year?
fetch({"op[q]": "and", "pg": "0", "q[sf6]": "Moore", "q[sf1]": "James"},
      "I: sf6=Moore + sf1=James (all years)")
