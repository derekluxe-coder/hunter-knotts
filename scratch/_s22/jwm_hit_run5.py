import sys, os, time, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results
from jwm_hit_lib import Q, brief, flat_meta

prime()


def papers(j):
    c = collections.Counter()
    for r in (j.get("results") or []):
        anc = r.get("ancestors")
        if isinstance(anc, dict):
            for k, v in anc.items():
                if not k.startswith("0_"):
                    c[v] += 1
    return c


print("##### COVERAGE: what is indexed for 1875 at all? #####")
u, j = Q("cov_1875", start="1875-01-01", end="1875-12-31", limit=6)
if j:
    print("   papers on page1:", dict(papers(j)))

print("##### COVERAGE: what is indexed for 1889 at all? #####")
u, j = Q("cov_1889", start="1889-01-01", end="1889-12-31", limit=6)
if j:
    print("   papers on page1:", dict(papers(j)))

print("##### COVERAGE: 1907 (son Henry O. Moore) #####")
u, j = Q("cov_1907", start="1907-01-01", end="1907-12-31", limit=4)
if j:
    print("   papers on page1:", dict(papers(j)))

print("##### TARGET A: person Moore, 1873-1877 #####")
Q("moore_73_77", person="Moore", start="1873-01-01", end="1877-12-31", limit=40)

print("##### TARGET B: person Moore, 1887-1891 (widow Harriet d.1889) #####")
Q("moore_87_91", person="Moore", start="1887-01-01", end="1891-12-31", limit=40)

print("##### TARGET C: person Barnaby, any date #####")
Q("barnaby_all", person="Barnaby", limit=40)

print("##### TARGET D: person Moore, 1905-1909 (son Henry O. Moore d.1907) #####")
Q("moore_05_09", person="Moore", start="1905-01-01", end="1909-12-31", limit=40)
