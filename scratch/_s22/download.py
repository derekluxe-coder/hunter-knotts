"""Download every page image of a NARA file unit and VERIFY each decodes.
Reports real pixel dimensions. A file that exists is not an image that decodes."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nara import fetch
from PIL import Image

P = os.path.dirname(os.path.abspath(__file__))


def grab(naid, folder):
    d, url = fetch({"naId": naid, "limit": 10}, tries=15)
    if "__error__" in d:
        print("ERROR resolving", naid, d["__error__"]); return None
    hits = d["body"]["hits"]["hits"]
    if not hits:
        print("no record", naid); return None
    rec = hits[0]["_source"]["record"]
    objs = rec.get("digitalObjects") or []
    out = os.path.join(P, folder)
    os.makedirs(out, exist_ok=True)
    print("=" * 78)
    print("NAID %s  %s" % (naid, rec.get("title")))
    print("  %d digital objects -> %s" % (len(objs), out))
    ok = bad = 0
    manifest = []
    for i, o in enumerate(objs, 1):
        ourl = o.get("objectUrl")
        if not ourl:
            continue
        ext = os.path.splitext(ourl)[1] or ".jpg"
        dest = os.path.join(out, "p%03d_%s%s" % (i, o.get("objectId"), ext))
        if not os.path.exists(dest) or os.path.getsize(dest) == 0:
            for attempt in range(4):
                subprocess.run(["curl", "-s", "-L", "--max-time", "180",
                                "-o", dest, ourl], capture_output=True)
                if os.path.exists(dest) and os.path.getsize(dest) > 1000:
                    break
                time.sleep(1.5 * (attempt + 1))
        # VERIFY decode
        try:
            with Image.open(dest) as im:
                im.load()
                size, mode = im.size, im.mode
            ok += 1
            status = "OK %sx%s %s" % (size[0], size[1], mode)
        except Exception as e:
            bad += 1
            size, mode = None, None
            status = "DECODE-FAIL %s" % e
        manifest.append({"page": i, "objectId": o.get("objectId"),
                         "url": ourl, "path": dest,
                         "bytes": os.path.getsize(dest) if os.path.exists(dest) else 0,
                         "size": size, "mode": mode, "status": status})
        if i <= 3 or bad:
            print("   p%03d %-10s %s" % (i, o.get("objectId"), status))
    print("  VERIFIED: %d decode OK, %d FAILED" % (ok, bad))
    mp = os.path.join(out, "_manifest.json")
    with open(mp, "w", encoding="utf-8") as f:
        json.dump({"naId": naid, "title": rec.get("title"),
                   "catalog_url": "https://catalog.archives.gov/id/%s" % naid,
                   "scope": rec.get("scopeAndContentNote"),
                   "ok": ok, "failed": bad, "pages": manifest}, f, indent=1)
    return {"naid": naid, "ok": ok, "bad": bad, "dir": out}


if __name__ == "__main__":
    for naid, folder in [(sys.argv[1], sys.argv[2])]:
        grab(naid, folder)
