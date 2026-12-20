import json, os, re, requests, urllib3
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36"}
S = requests.Session(); S.headers.update(UA); S.verify = False
os.makedirs("scratch/_s22/eku", exist_ok=True)

IDS = [109504, 106585, 102667, 102507, 102269, 109538, 109531, 109529, 109480, 109489]

def texts(it):
    d = {}
    for et in it.get("element_texts", []):
        d.setdefault(et["element"]["name"], []).append(et["text"])
    return d

for iid in IDS:
    it = S.get("https://digitalcollections.eku.edu/api/items/%d" % iid, timeout=90).json()
    d = texts(it)
    print("=" * 78)
    print("ITEM", iid, "->", "https://digitalcollections.eku.edu/items/show/%d" % iid)
    for k, v in d.items():
        print("   %-14s: %s" % (k, " || ".join(x[:400] for x in v)))
    fs = S.get("https://digitalcollections.eku.edu/api/files?item=%d" % iid, timeout=90).json()
    print("   FILES:", len(fs))
    for f in fs:
        urls = f.get("file_urls", {})
        print("      ", f.get("original_filename"), "| mime", f.get("mime_type"))
        print("       original:", urls.get("original"))
        fd = texts(f)
        for k, v in fd.items():
            print("         file.%s: %s" % (k, " || ".join(x[:300] for x in v)))
