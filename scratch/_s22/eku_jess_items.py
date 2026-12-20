import os, re, json, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

def parse(ident, path):
    x = open(path, encoding="utf-8", errors="replace").read()
    fid = {}
    for m in re.finditer(r'<mets:file ID="([^"]+)" USE="([^"]+)"[^>]*>\s*<mets:FLocat xlink:href="([^"]+)"', x):
        fid[m.group(1)] = (m.group(2), m.group(3))
    # dmdSec blocks with titles
    dmds = {}
    for m in re.finditer(r'<mets:dmdSec ID="([^"]+)">(.*?)</mets:dmdSec>', x, re.S):
        t = re.search(r'<dc:title[^>]*>(.*?)</dc:title>', m.group(2), re.S)
        d = re.search(r'<dc:description[^>]*>(.*?)</dc:description>', m.group(2), re.S)
        dt = re.search(r'<dc:date[^>]*>(.*?)</dc:date>', m.group(2), re.S)
        dmds[m.group(1)] = (
            " ".join(t.group(1).split()) if t else "",
            " ".join(d.group(1).split())[:400] if d else "",
            " ".join(dt.group(1).split()) if dt else "",
        )
    print("### %s  files=%d dmdSec=%d" % (ident, len(fid), len(dmds)))
    return x, fid, dmds

for ident in ("xt7sbc3svc4k", "xt7rn872vw8p"):
    p = os.path.join(OUT, "p3_mets_%s.txt" % ident)
    x, fid, dmds = parse(ident, p)
    # print dmd titles mentioning Jessamine or Hunter
    for k, (t, d, dt) in dmds.items():
        blob = (t + " " + d).lower()
        if "jessamine" in blob or "hunter" in blob:
            print("  [%s] %s | date=%s" % (k, t[:120], dt))
            if d:
                print("      desc:", d[:300])
    # ocr files available?
    ocrs = [h for (u, h) in fid.values() if u == "ocr"]
    print("  ocr files:", len(ocrs), ocrs[:3])
    print("-" * 72)
