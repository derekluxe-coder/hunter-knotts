import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_loc import loc_search, titles_for

print("#### WHICH TITLES ARE DIGITISED AT LOC FOR THE RELEVANT SLICES ####")
for state, city, year in [
    ("indiana", "new albany", None),
    ("indiana", None, 1875),
    ("kentucky", "louisville", 1875),
    ("kentucky", "louisville", 1889),
    ("indiana", None, 1889),
]:
    try:
        url, tot, c = titles_for(state, city, year)
        print("--- state=%s city=%s year=%s  total_pages=%s" % (state, city, year, tot))
        print("    ", url)
        for t, n in c.most_common(40):
            print("      %5d  %s" % (n, t))
    except Exception as e:
        print("--- state=%s city=%s year=%s  ERROR %s" % (state, city, year, repr(e)[:160]))
    time.sleep(2)
