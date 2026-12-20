import sys, os, time, json, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_loc import loc_search, get, CA, OUT

print("### A. does q= honour a quoted phrase? verify by reading OCR of a top hit ###")
url, tot, res = loc_search("phr_test", {"q": '"James W. Moore"', "dates": "1875/1875"}, show=3)
if res:
    rid = res[0].get("id")
    # OCR text endpoint
    for suffix in ["ocr.txt", "ocr/"]:
        u = rid.rstrip("/") + "/" + suffix if not rid.endswith("/") else rid + suffix
    # build from resource url: http://www.loc.gov/resource/sn.../1875-02-10/ed-1/?sp=3
    print("   testing OCR fetch for", rid)

print()
print("### B. controls inside Kentucky 1875 ###")
for tag, p in [
    ("ky1875_newalbany", {"q": '"New Albany"', "dates": "1875/1875", "fa": "location_state:kentucky"}),
    ("ky1875_moore", {"q": 'Moore', "dates": "1875/1875", "fa": "location_state:kentucky"}),
    ("ky1875_died", {"q": 'died', "dates": "1875/1875", "fa": "location_state:kentucky"}),
    ("ky1875_na_moore", {"q": '"New Albany" Moore', "dates": "1875/1875", "fa": "location_state:kentucky"}),
    ("ky1875_na_jwmoore", {"q": '"New Albany" "James W. Moore"', "dates": "1875/1875", "fa": "location_state:kentucky"}),
]:
    loc_search(tag, p, show=6)
    print()
    time.sleep(2)

print()
print("### C. how many Louisville Courier-Journal pages exist at LOC for 1875 / 1889 ###")
for tag, p in [
    ("cj_daily_1875", {"fa": "partof_title:the courier-journal (louisville [ky.]) 1869-current",
                       "dates": "1875/1875"}),
    ("cj_weekly_1875", {"fa": "partof_title:weekly courier-journal (louisville [ky.]) 1874-1917",
                        "dates": "1875/1875"}),
    ("cj_weekly_1889", {"fa": "partof_title:weekly courier-journal (louisville [ky.]) 1874-1917",
                        "dates": "1889/1889"}),
    ("ohiofalls_1889", {"fa": "partof_title:the ohio falls express (louisville, ky.) 1878-19??",
                        "dates": "1889/1889"}),
]:
    loc_search(tag, p, show=5)
    print()
    time.sleep(2)
