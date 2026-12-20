import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_loc import loc_search

jobs = [
    # CONTROL: prove phrase + date filter behave
    ("ctl_na_1875", {"q": '"New Albany"', "dates": "1875/1875"}),
    ("ctl_jwm_nodate", {"q": '"James W. Moore"'}),
    # targets 1875
    ("jwm_1875", {"q": '"James W. Moore"', "dates": "1875/1875"}),
    ("jwm_1874_76", {"q": '"James W. Moore"', "dates": "1874/1876"}),
    ("jwm_ky_1875", {"q": '"James W. Moore"', "dates": "1874/1876",
                     "fa": "location_state:kentucky"}),
    ("jamesmoore_na_1875", {"q": '"James Moore" "New Albany"', "dates": "1875/1875"}),
    ("moore_na_died_1875", {"q": '"New Albany" Moore died', "dates": "1875/1875",
                            "fa": "location_state:kentucky"}),
    # widow 1889
    ("harriet_moore_1889", {"q": '"Harriet Moore"', "dates": "1888/1890"}),
    ("mrs_moore_na_1889", {"q": '"Mrs. Harriet Moore"', "dates": "1885/1895"}),
    ("barnaby_moore", {"q": '"Barnaby" "Moore" "New Albany"', "dates": "1860/1900"}),
    # son Henry O. Moore d.1907 New Albany - his notice may name the father
    ("henry_o_moore", {"q": '"Henry O. Moore"', "dates": "1905/1909"}),
]
for tag, p in jobs:
    loc_search(tag, p, show=12)
    print()
    time.sleep(2)
