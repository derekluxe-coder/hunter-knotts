"""HSC search with a precise day/month window (Veridian dafdq/dafmq/dafyq .. datdq/datmq/datyq).

python scratch/_s22/s22_win.py TERM D1 M1 Y1 D2 M2 Y2
"""
import sys, os, re, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s22_hsc

BASE = "https://newspapers.library.in.gov"


def win_url(terms, d1, m1, y1, d2, m2, y2, start=1):
    qq = urllib.parse.quote(terms)
    return (BASE + "/?a=q&hs=1&r=%d&results=1&txq=%s&dafdq=%s&dafmq=%s&dafyq=%s"
            "&datdq=%s&datmq=%s&datyq=%s&puq=&txf=txIN&ssnip=txt"
            "&e=-------en-20--%d--txt-txIN----------"
            % (start, qq, d1, m1, y1, d2, m2, y2, start))


def run(terms, d1, m1, y1, d2, m2, y2):
    url = win_url(terms, d1, m1, y1, d2, m2, y2)
    page = s22_hsc.fetch(url)
    print("QUERY_URL: %s" % url)
    if page.startswith("ERROR"):
        print(page)
        return
    print("TOTAL: %s" % s22_hsc.total_of(page))
    # confirm the window actually bound: the e-param echo shows the applied range
    m = re.search(r'name="e" type="hidden" value="([^"]*)"', page)
    if m:
        print("WINDOW_ECHO: %s" % m.group(1))
    for i, (docid, cit, sn, full) in enumerate(s22_hsc.parse_results(page), 1):
        print("%3d. %s | %s" % (i, docid, cit))
        print("     snip: %s" % sn[:220])
        print("     %s" % full)


if __name__ == "__main__":
    run(*sys.argv[2:9]) if False else run(sys.argv[1], *sys.argv[2:8])
