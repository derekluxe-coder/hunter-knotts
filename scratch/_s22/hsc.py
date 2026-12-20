import sys, re, json, time, urllib.parse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch import get

BASE = "https://newspapers.library.in.gov/"

def q(txq, y1="1888", m1="", d1="", y2="1888", m2="", d2="", pu="", save=None):
    params = {
        "a": "q", "hs": "1", "r": "1", "results": "1",
        "txq": txq,
        "dafdq": d1, "dafmq": m1, "dafyq": y1,
        "datdq": d2, "datmq": m2, "datyq": y2,
        "puq": pu,
        "txf": "txIN", "ssnip": "txt",
        "e": "-------en-20--1--txt-txIN----------",
    }
    url = BASE + "?" + urllib.parse.urlencode(params)
    code, data = get(url)
    h = data.decode("utf-8", "replace")
    if save:
        open(save, "w", encoding="utf-8").write(h)
    # Veridian result count
    n = None
    m = re.search(r"([\d,]+)\s*(?:matching\s*)?(?:articles|results|matches)", h, re.I)
    m2_ = re.search(r"of\s*(?:about\s*)?([\d,]+)", h, re.I)
    m3 = re.search(r'name="?totalResults"?[^>]*content="?([\d,]+)', h, re.I)
    for mm in (m3, m, m2_):
        if mm:
            n = mm.group(1)
            break
    nores = bool(re.search(r"no (?:matching )?(?:articles|results|items)|did not match|0 matching", h, re.I))
    return url, code, len(h), n, nores, h

if __name__ == "__main__":
    url, code, ln, n, nores, h = q(sys.argv[1], *(sys.argv[2:6] if len(sys.argv) > 2 else []))
    print("URL:", url)
    print("HTTP", code, "len", ln, "count:", n, "nores:", nores)
    txt = re.sub(r"<script.*?</script>", " ", h, flags=re.S | re.I)
    txt = re.sub(r"<style.*?</style>", " ", txt, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    print(txt[:3000])
