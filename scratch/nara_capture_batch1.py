# -*- coding: utf-8 -*-
"""4 Sep, batch 1 (this session): NARA W.8184 page-image capture via IIIF.

Route proven this session: catalog.archives.gov IIIF serves the full native-
resolution JPEG at /iiif/3/<fileLocation>/full/max/0/default.jpg — free, no
login, plain Python. The objectPage->filename mapping is NARA's own
digitalObjects array (records_search.json, array order = objectPage), which
matches the live viewer's tile requests for objectPages 13 (00295) and
19 (00301) verified in the research browser.

Pages already on disk (not re-fetched): 00295=media/246, 00300=media/248,
00302=media/249. New captures: media/277-287.
"""
import json, hashlib, os, time, urllib.request

WS = r"C:\Users\derek\hunter-knotts"
OUT = {}

def iiif_url(fname):
    loc = ("opastorage%2Flive%2F32%2F1332%2F54133232%2Fcontent%2F23%2F"
           "M804-RevolutionaryWarPensionAppFiles%2FM804_0443%2Fimages%2F" + fname)
    return f"https://catalog.archives.gov/iiif/3/{loc}/full/max/0/default.jpg"

def fetch(fname, retries=3):
    for i in range(retries):
        try:
            req = urllib.request.Request(iiif_url(fname), headers={"User-Agent": "Mozilla/5.0 (research; hunter-knotts record)"})
            return urllib.request.urlopen(req, timeout=240).read()
        except Exception as e:
            print("  retry", i + 1, repr(e)[:120]); time.sleep(4)
    raise RuntimeError("fetch failed: " + fname)

d = json.load(open(WS + r"\scratch\nara_w8184\records_search.json"))
dobjs = d["body"]["hits"]["hits"][0]["_source"]["record"]["digitalObjects"]

# (objectPage, media number, short name)
WANT = [(15, 277, "courtcert_Tally_affidavit"), (19, 278, "Tally_affidavit_bountyland"),
        (21, 279, "VA_letter_p2_Bureau_summary"), (22, 280, "VA_letter_p3_cert5636"),
        (33, 281, "Sims_Hargrove_affidavit_p1"), (34, 282, "Sims_Hargrove_affidavit_p2"),
        (37, 283, "PensionOffice_brief"), (40, 284, "bounty_warrant_35827"),
        (46, 285, "Audrain_1865_replacement_app"), (48, 286, "Sims_Hargrove_2nd_affidavit_p1"),
        (49, 287, "Sims_Hargrove_2nd_affidavit_p2")]

from PIL import Image
manifest = {}
for page, num, short in WANT:
    o = dobjs[page - 1]
    fname = o["objectFilename"]
    assert fname.endswith(".jpg"), fname
    name = f"{num}_NARA_W8184_Neilly_Bybee_pension_page_{fname[7:12]}.jpg"
    dst = os.path.join(WS, "snap", "main", "media", name)
    if not os.path.exists(dst):
        data = fetch(fname)
        open(dst, "wb").write(data)
        time.sleep(2)
    im = Image.open(dst); im.convert("RGB").save(dst, quality=95)
    im = Image.open(dst); im.thumbnail((400, 400))
    im.convert("RGB").save(os.path.join(WS, "snap", "main", "mediacat", f"{num}_t.jpg"), quality=82)
    sha = hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]
    w, h = Image.open(dst).size
    manifest[num] = {"page": page, "file": fname, "media": "media/" + name, "sha16": sha, "w": w, "h": h}
    print(f"media/{num} <- {fname} (objectPage {page}, objectId {o['objectId']}) {w}x{h} sha16={sha}")

json.dump(manifest, open(WS + r"\scratch\nara_batch1_manifest.json", "w"), indent=1)
print("DONE capture:", len(manifest), "pages")
