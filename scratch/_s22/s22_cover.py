"""Enumerate LOC Chronicling America Indiana coverage (titles + counties) for a year."""
import sys, json, urllib.parse, urllib.request, time

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0 Safari/537.36"


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                return None
            time.sleep(5)


def cover(year):
    p = {"q": "a", "fo": "json", "c": "5", "at": "facets",
         "fa": "location_state:indiana",
         "start_date": "%s-01-01" % year, "end_date": "%s-12-31" % year,
         "dates": "%s/%s" % (year, year), "searchType": "advanced"}
    url = "https://www.loc.gov/collections/chronicling-america/?" + urllib.parse.urlencode(p)
    t = fetch(url)
    print("COVERAGE_URL(%s): %s" % (year, url))
    if not t:
        print("  FETCH FAILED")
        return
    d = json.loads(t)
    for f in d.get("facets", []):
        ty = f.get("type")
        if ty in ("partof_title", "location_county", "location_city"):
            print("  == %s ==" % ty)
            for fl in f.get("filters", []):
                print("     %-58s %s" % (fl.get("title"), fl.get("count")))


if __name__ == "__main__":
    for y in sys.argv[1:]:
        cover(y)
        print()
