import os, re, json, time, requests, urllib3
from PIL import Image
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
OUT = "scratch/_s22/jess"

TARGETS = [
    ("xt7rn872vw8p", ["58m46/58m46_1/58m46_1_19_p", "58m46/58m46_2/58m46_2_1_p"], "58m46_jessamine"),
    ("xt7sbc3svc4k", ["67m67/67m67_vf_48/67m67_vf_48_1_p"], "67m67_jess_circuit"),
]

manifest = {}
for ident, prefixes, tag in TARGETS:
    x = open(os.path.join(OUT, "p3_mets_%s.txt" % ident), encoding="utf-8", errors="replace").read()
    hrefs = re.findall(r'xlink:href="([^"]+)"', x)
    # reference images only: path .../NNNN/NNNN.jpg
    refs = sorted(set(h for h in hrefs
                      if any(h.startswith(p) for p in prefixes)
                      and re.search(r'/(\d+)/\1\.jpg$', h)))
    print("%-22s reference images: %d" % (tag, len(refs)))
    manifest[tag] = ["https://exploreuk.uky.edu/dips/%s/data/%s" % (ident, h) for h in refs]
    for h in refs[:3]:
        print("    e.g.", "https://exploreuk.uky.edu/dips/%s/data/%s" % (ident, h))

json.dump(manifest, open(os.path.join(OUT, "jess_court_image_manifest.json"), "w"), indent=1)
print("total images:", sum(len(v) for v in manifest.values()))

# download a sample of 4 from each to prove they decode
for tag, urls in manifest.items():
    d = os.path.join(OUT, "court", tag)
    os.makedirs(d, exist_ok=True)
    for u in urls[:4]:
        dest = os.path.join(d, os.path.basename(u))
        r = S.get(u, timeout=180)
        open(dest, "wb").write(r.content)
        try:
            im = Image.open(dest); im.load()
            print("  OK %-30s HTTP %s bytes=%7d size=%s mode=%s" % (os.path.basename(u), r.status_code, len(r.content), im.size, im.mode))
        except Exception as e:
            print("  DECODE FAIL", u, repr(e)[:120])
        time.sleep(0.2)
