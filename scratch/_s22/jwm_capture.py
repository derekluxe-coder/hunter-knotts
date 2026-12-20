import sys, os, time, json, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, OP, UA, BASE, OUT
from jwm_hit_lib import flat_meta

NB = os.path.join(OUT, "nb1875")
os.makedirs(NB, exist_ok=True)
prime()


def fetch(params, tag):
    url = BASE + "/search-interfaces/results/newspapers/0/2?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with OP.open(req, timeout=90) as r:
        body = r.read()
    j = json.loads(body.decode("utf-8", "replace"))
    open(os.path.join(NB, "%s.json" % tag), "wb").write(body)
    return url, j


def report(tag, params, want_item=None):
    url, j = fetch(params, tag)
    print("### %s" % tag)
    print("    RETRIEVABLE URL: %s" % url)
    print("    totalResults=%s" % j.get("totalResults"))
    for r in (j.get("results") or []):
        if want_item and str(r.get("id")) != str(want_item):
            continue
        m = flat_meta(r)
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            anc = " / ".join(v for k, v in anc.items() if not k.startswith("0_"))
        print("    ---- record itemId=%s ----" % r.get("id"))
        print("      container : %s" % anc)
        for k in ("Newspaper", "Article Title", "Date", "Day of Issue", "Page", "Section",
                  "Column", "Persons Mentioned", "Summary", "Subjects", "Unique ID"):
            if k in m:
                print("      %-18s: %s" % (k, m[k]))
        for k, v in m.items():
            if k not in ("Newspaper", "Article Title", "Date", "Day of Issue", "Page", "Section",
                         "Column", "Persons Mentioned", "Summary", "Subjects", "Unique ID"):
                print("      %-18s: %s" % (k, v))
        print("      assets    : %s" % json.dumps(r.get("assets"))[:120])
    print()
    time.sleep(1.5)
    return url, j


B = {"op[q]": "and", "pg": "0"}


def dq(d1, d2, **extra):
    p = dict(B)
    p["q[sf3][operator]"] = "within"
    p["q[sf3][start]"] = d1
    p["q[sf3][end]"] = d2
    p.update(extra)
    return p


print("========== CANDIDATE 1: the 1875 obituary card ==========")
report("c1_jamesmoore_obit_1875_02_05",
       dq("1875-02-05", "1875-02-05", **{"q[sf6]": "Moore"}))

print("========== everything indexed in that issue (context) ==========")
report("c1_context_1875_02_05", dq("1875-02-05", "1875-02-05"))

print("========== CANDIDATE 2: Harriet Moore burial permit 1889 ==========")
report("c2_harriet_burialpermit_1889_08_01",
       dq("1889-08-01", "1889-08-01", **{"q[sf6]": "Moore"}))

print("========== CANDIDATE 3: Henry O. Moore obituary 1907 ==========")
report("c3_henryo_moore_obit_1907_04_25",
       dq("1907-04-25", "1907-04-25", **{"q[sf6]": "Moore"}))

print("========== CANDIDATE 4: War of 1812 veterans list naming Henry Barnaby ==========")
report("c4_barnaby_1812_veterans_1871_03_24",
       dq("1871-03-24", "1871-03-24", **{"q[sf6]": "Barnaby"}))

print("========== CANDIDATE 5: Barnaby runaway notice 1837 ==========")
report("c5_barnaby_runaway_1837_02_24",
       dq("1837-02-24", "1837-02-24", **{"q[sf6]": "Barnaby"}))

print("========== CANDIDATE 6: Barnaby marriage licence notice 1882 ==========")
report("c6_barnaby_marriagelicense_1882_03_22",
       dq("1882-03-22", "1882-03-22", **{"q[sf6]": "Barnaby"}))
