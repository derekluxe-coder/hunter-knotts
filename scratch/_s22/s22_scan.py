"""Page through ALL HSC results for a query and report every hit whose snippet or citation
matches a filter regex. Prints the full enumerated total so absence claims are grounded.

python scratch/_s22/s22_scan.py TERM Y1 Y2 FILTER_REGEX [maxpages]
"""
import sys, os, re, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_hsc


def scan(term, y1, y2, filt, maxpages=40):
    rx = re.compile(filt, re.I) if filt else None
    start = 1
    seen = 0
    hits = []
    total_str = None
    for page_i in range(maxpages):
        url = s22_hsc.search_url(term, y1, y2, start)
        page = s22_hsc.fetch(url)
        if page.startswith("ERROR"):
            print("FETCH ERROR at start=%d: %s" % (start, page))
            break
        if total_str is None:
            total_str = s22_hsc.total_of(page)
            print("TERM=%s YEARS=%s-%s | %s" % (term, y1, y2, total_str))
            print("FIRST_URL: %s" % url)
        res = s22_hsc.parse_results(page)
        if not res:
            break
        for docid, cit, sn, full in res:
            seen += 1
            blob = cit + " || " + sn
            if rx is None or rx.search(blob):
                hits.append((docid, cit, sn, full))
        start += len(res)
        m = re.search(r"Results\s+\d+\s+to\s+(\d+)\s+of\s+([\d,]+)", page)
        if m and int(m.group(1)) >= int(m.group(2).replace(",", "")):
            break
        time.sleep(1.5)
    print("SCANNED_RESULTS: %d" % seen)
    print("FILTER_HITS: %d" % len(hits))
    for docid, cit, sn, full in hits:
        print("  * %s | %s" % (docid, cit))
        print("    snip: %s" % sn[:260])
        print("    %s" % full)
    return hits


if __name__ == "__main__":
    term = sys.argv[1]
    y1, y2 = sys.argv[2], sys.argv[3]
    filt = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    mp = int(sys.argv[5]) if len(sys.argv) > 5 else 40
    scan(term, y1, y2, filt, mp)
