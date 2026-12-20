"""Publication facets for a precise HSC day/month window - proves which titles are actually
digitised inside a window before any absence is claimed."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_hsc, s22_win

term, d1, m1, y1, d2, m2, y2 = sys.argv[1:8]
url = s22_win.win_url(term, d1, m1, y1, d2, m2, y2)
page = s22_hsc.fetch(url)
print("QUERY_URL: %s" % url)
if page.startswith("ERROR"):
    print(page)
else:
    print("TOTAL: %s" % s22_hsc.total_of(page))
    for name, cnt in s22_hsc.parse_facets(page):
        print("  %-52s %s" % (name, cnt))
