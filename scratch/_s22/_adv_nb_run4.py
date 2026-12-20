import sys
sys.path.insert(0, "scratch/_s22")
from _adv_nb_probe import fetch

for term in ["Moor", "Mooar", "More", "Muir"]:
    fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
           "q[sf3][start]": "1875-01-01", "q[sf3][end]": "1875-12-31",
           "q[sf6]": term}, "1875 variant sf6=%s" % term)

# Obituaries only, whole 1870s, surname Moore -- how many Moore obits in the decade?
fetch({"op[q]": "and", "pg": "0", "q[sf3][operator]": "within",
       "q[sf3][start]": "1870-01-01", "q[sf3][end]": "1879-12-31",
       "q[sf6]": "Moore"}, "1870s sf6=Moore")
