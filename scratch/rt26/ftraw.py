"""Dump the RAW shape of a FamilySearch full-text response so the snippet and the
image/page id can be located. Section 20 left this undone: 'the hits come back
without snippets, so turning a hit list into a named page still needs each ark
opened one at a time.'

  tools\venv\Scripts\python.exe scratch/rt26/ftraw.py "<query>" [count] [place]
"""
import json
import sys
import urllib.parse

sys.path.insert(0, "tools")
import browser_worker as bw


def search(q, count=10, place=None, extra=""):
    bw.connect_to("familysearch.org")
    url = ("https://www.familysearch.org/service/search/fulltext/search"
           "?count=%d&m.defaultFacets=on&m.queryRequireDefault=on&offset=0&q.text=%s"
           % (count, urllib.parse.quote(q)))
    if place:
        url += "&q.place=" + urllib.parse.quote(place)
    url += extra
    js = ("fetch(%s,{credentials:'include',headers:{'Accept':'application/json'}})"
          ".then(function(r){return r.text();})" % json.dumps(url))
    raw = bw.evaluate_await(js, timeout=120)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        print("NOT JSON:", str(raw)[:500])
        return None


def shape(o, path="", depth=0, out=None):
    """Print the key skeleton with short value samples."""
    if out is None:
        out = []
    if depth > 6:
        return out
    if isinstance(o, dict):
        for k, v in o.items():
            p = path + "." + k
            if isinstance(v, (dict, list)):
                if isinstance(v, list):
                    out.append("%s[] len=%d" % (p, len(v)))
                    if v:
                        shape(v[0], p + "[0]", depth + 1, out)
                else:
                    shape(v, p, depth + 1, out)
            else:
                s = str(v)
                if len(s) > 120:
                    s = s[:120] + "..."
                out.append("%s = %s" % (p, s))
    elif isinstance(o, list):
        out.append("%s[] len=%d" % (path, len(o)))
        if o:
            shape(o[0], path + "[0]", depth + 1, out)
    return out


if __name__ == "__main__":
    q = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    place = sys.argv[3] if len(sys.argv) > 3 else None
    d = search(q, n, place)
    if d is None:
        sys.exit(1)
    print("TOP-LEVEL KEYS:", list(d.keys()))
    for line in shape(d):
        print(" ", line)
