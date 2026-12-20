import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jwm_loc import get, OUT

# probe one Weekly Courier-Journal issue for how to reach OCR text
iid = "https://www.loc.gov/item/sn84038560/1875-01-06/ed-1/?fo=json"
try:
    code, body = get(iid)
    j = json.loads(body.decode("utf-8", "replace"))
    open(os.path.join(OUT, "jwm_cj_issue_probe.json"), "wb").write(body)
    print("HTTP", code, "keys:", list(j.keys()))
    it = j.get("item", {})
    print("item keys:", sorted(it.keys())[:60])
    res = j.get("resources") or []
    print("n resources:", len(res))
    if res:
        r0 = res[0]
        print("resource0 keys:", sorted(r0.keys()))
        for k in ("fulltext_file", "fulltext", "files", "url", "image_url", "pdf", "caption"):
            v = r0.get(k)
            if v is not None:
                print("  ", k, "=", str(v)[:400])
        files = r0.get("files")
        if files:
            print("  n file groups:", len(files))
            print("  group0 sample:", json.dumps(files[0][:6] if isinstance(files[0], list) else files[0])[:900])
except Exception as e:
    print("ERR item:", repr(e)[:300])

time.sleep(4)
print()
print("--- try direct OCR text urls ---")
cands = [
 "https://www.loc.gov/resource/sn84038560/1875-01-06/ed-1/?sp=1&fo=json",
 "https://chroniclingamerica.loc.gov/lccn/sn84038560/1875-01-06/ed-1/seq-1/ocr.txt",
 "https://www.loc.gov/item/sn84038560/1875-01-06/ed-1/seq-1/ocr.txt",
 "https://tile.loc.gov/storage-services/service/ndnp/khi/batch_khi_ekstrom_ver01/data/sn84038560/00279522745/1875010601/0001.txt",
]
for u in cands:
    try:
        code, body = get(u, timeout=60, tries=1)
        print("OK  %s  HTTP %s  bytes %d" % (u[:110], code, len(body)))
        print("     head:", body[:180])
    except Exception as e:
        print("ERR %s  %s" % (u[:110], repr(e)[:120]))
    time.sleep(3)
