import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_hit_search import prime, results, show

b = prime()
print("primed, bytes", len(b))
print()

base = {"op[q]": "and", "pg": "0"}


def q(**kw):
    p = dict(base)
    p.update(kw)
    return p


jobs = [
    ("person_moore", q(**{"q[sf6]": "Moore"})),
    ("person_jamesmoore", q(**{"q[sf6]": "James Moore"})),
    ("person_jwmoore", q(**{"q[sf6]": "James W. Moore"})),
    ("title_moore", q(**{"q[sf2]": "Moore"})),
    ("kw_moore", q(**{"q[sf5]": "Moore"})),
]
for tag, p in jobs:
    url, j = results(p, tag)
    if j is not None:
        show(j, limit=15)
    print()
    time.sleep(2)
