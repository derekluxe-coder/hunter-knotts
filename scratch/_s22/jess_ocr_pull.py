import re, os, json, time, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False

ID = "xt74xg9f598g"
BASE = "https://exploreuk.uky.edu/dips/%s/data/" % ID
OUT = "scratch/_s22/jess/ocr"
os.makedirs(OUT, exist_ok=True)

x = open("scratch/_s22/jess/xt74xg9f598g_mets.txt", encoding="utf-8", errors="replace").read()

# map file ID -> href
fid2href = {}
for m in re.finditer(r'<mets:file ID="([^"]+)" USE="([^"]+)"[^>]*>\s*<mets:FLocat xlink:href="([^"]+)"', x):
    fid2href[m.group(1)] = (m.group(2), m.group(3))
print("files mapped:", len(fid2href))

# structMap: each div ORDER -> fptr FILEIDs
struct = re.search(r'<mets:structMap.*?</mets:structMap>', x, re.S)
sm = struct.group(0) if struct else x
pages = []
for m in re.finditer(r'<mets:div TYPE="item" LABEL="([^"]*)" ORDER="(\d+)">(.*?)</mets:div>', sm, re.S):
    label, order, body = m.group(1), int(m.group(2)), m.group(3)
    fids = re.findall(r'<mets:fptr FILEID="([^"]+)"', body)
    ocr = None; ref = None
    for f in fids:
        use, href = fid2href.get(f, ("", ""))
        if use == "ocr":
            ocr = href
        if use == "reference image":
            ref = href
    pages.append({"order": order, "label": label, "ocr": ocr, "ref": ref})
print("pages:", len(pages), "with ocr:", sum(1 for p in pages if p["ocr"]))
json.dump(pages, open("scratch/_s22/jess/pages.json", "w"), indent=1)

ok = 0; fail = 0
for p in pages:
    if not p["ocr"]:
        continue
    dest = os.path.join(OUT, "seq%03d_%s.txt" % (p["order"], os.path.basename(p["ocr"])))
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        ok += 1; continue
    try:
        r = S.get(BASE + p["ocr"], timeout=90)
        if r.status_code == 200:
            open(dest, "w", encoding="utf-8", errors="replace").write(r.text)
            ok += 1
        else:
            fail += 1
            print("HTTP", r.status_code, p["ocr"])
    except Exception as e:
        fail += 1; print("ERR", p["order"], repr(e)[:120])
    time.sleep(0.12)
print("downloaded ok=%d fail=%d" % (ok, fail))
