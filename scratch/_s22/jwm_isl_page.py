import sys, os, time, re, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_isl import search, parse_results, getpage, OUT

base = getpage()


def allpages(term, tag, maxpages=40):
    rows_all = []
    tot = None
    pages = None
    for pg in range(1, maxpages + 1):
        out = search(term, "%s_p%d" % (tag, pg), perpage=20, page=pg, base_html=base)
        if not out:
            break
        if tot is None:
            m = re.search(r'CurrentTotalResults"\s*value="(\d+)"', out)
            mp = re.search(r'CurrentTotalPages"\s*value="(\d+)"', out)
            tot = m.group(1) if m else "?"
            pages = int(mp.group(1)) if mp else 1
            print("   total=%s pages=%s" % (tot, pages))
        _, rows = parse_results(out)
        got = [r for r in rows if len(r) >= 4 and r[0] not in ("Subject",)]
        rows_all += got
        if pages and pg >= pages:
            break
        time.sleep(2)
    # dedupe
    seen, ded = set(), []
    for r in rows_all:
        k = " | ".join(r)
        if k in seen:
            continue
        seen.add(k)
        ded.append(r)
    return tot, ded


if __name__ == "__main__":
    term = sys.argv[1]
    tag = sys.argv[2]
    tot, rows = allpages(term, tag)
    print("== %s : total=%s collected=%d" % (term, tot, len(rows)))
    fn = os.path.join(OUT, "nb1875", "isl_%s.txt" % tag)
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    with open(fn, "w", encoding="utf-8") as f:
        for r in rows:
            line = " | ".join(r)
            f.write(line + "\n")
            print("   ", line[:300])
    print("saved ->", fn)
