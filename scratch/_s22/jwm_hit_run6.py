import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, OP, UA, BASE, OUT
from jwm_hit_all import search_all, dump
import urllib.request

prime()

print("########## direct person-name probes ##########")
for tag, kw in [
    ("p_moore_harriet", dict(person="Moore, Harriet")),
    ("p_moore_james", dict(person="Moore, James")),
    ("p_moore_jamesw", dict(person="Moore, James W.")),
    ("p_henryo", dict(person="Moore, Henry O.")),
    ("p_mattie", dict(person="Moore, Martha")),
    ("p_mattie2", dict(person="Moore, Mattie")),
    ("p_moor", dict(person="Moor", start="1870-01-01", end="1895-12-31")),
    ("p_more", dict(person="More", start="1870-01-01", end="1895-12-31")),
]:
    tot, rows, u = search_all(tag, maxpages=8, **kw)
    dump(rows[:25])
    print()
    time.sleep(1.5)

print("########## description / summary field probes ##########")
for tag, kw in [
    ("d_moore_1875", dict(desc="Moore", start="1874-01-01", end="1876-12-31")),
    ("d_barnaby", dict(desc="Barnaby")),
    ("d_moore_1889", dict(desc="Moore", start="1888-01-01", end="1890-12-31")),
]:
    tot, rows, u = search_all(tag, maxpages=8, **kw)
    dump(rows[:25])
    print()
    time.sleep(1.5)

print("########## item view URL probe ##########")
for uid in ["945478", "1373849", "1358910", "953543"]:
    for path in ["/public-sites/view-item/newspapers/%s" % uid,
                 "/search-interfaces/view-item/newspapers/%s" % uid]:
        try:
            req = urllib.request.Request(BASE + path, headers={"User-Agent": UA["User-Agent"]})
            with OP.open(req, timeout=45) as r:
                b = r.read()
                print("  OK %-55s HTTP %s bytes %d" % (path, r.status, len(b)))
                open(os.path.join(OUT, "jwm_item_%s.html" % uid), "wb").write(b)
                break
        except Exception as e:
            print("  ER %-55s %s" % (path, repr(e)[:90]))
    time.sleep(1)
