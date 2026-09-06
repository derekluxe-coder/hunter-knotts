# -*- coding: utf-8 -*-
"""6 Sep 2026, 04:55 ET: the blind verifier (PKG001, opus) found that image 358 was PAGE 556 of the Ohio Falls history, not page 557 -
the Stephens sketch is not on it. The orchestrator had read the sketch on the lane-B subagent's download of the right page and then
re-downloaded the page for registration by JP2 index, one leaf off (the subagent's 'leaf 652' was the JP2 set's 0653). The quote
was right; the registered image was wrong. Repair: the file is replaced by leaf 0653 (page 557, fetched 04:51:57 ET, after route
RT0008), the source's citation, capture time and verification note are corrected, the reading E0305-sketch is re-recorded on the
new file, and E0305 goes back to a fresh verifier (PKG002). Record edits ONLY in record/ and the media copy."""
import json, os, sys, hashlib, shutil
from PIL import Image
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
M358 = "media/358_Ohio_Falls_Cities_1882_vII_p557_Stephens_William_H_sketch.jpg"
NEW = os.path.join(WS, "scratch", "n3", "captures", "358_p557_leaf0653.jpg")

def main():
    dst = os.path.join(WS, "snap", "main", "media", M358.split("/", 1)[1])
    shutil.copyfile(NEW, dst)
    im = Image.open(dst); t = im.copy(); t.thumbnail((400, 400)); t.save(os.path.join(WS, "snap", "main", "mediacat", "358_t.jpg"), quality=82)
    for base in ("deploy/main/media", "deploy/share/media"):
        f = os.path.join(WS, base, M358.split("/", 1)[1])
        if os.path.exists(f): shutil.copyfile(NEW, f)
    sha = hashlib.sha256(open(dst, "rb").read()).hexdigest()[:16]; print("358 replaced", im.size, sha)
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    s = next(x for x in src if x["id"] == M358)
    assert "leaf 0652" in s["citation"]
    s["citation"] = s["citation"].replace("leaf 0652 of the JP2 set", "leaf 0653 of the JP2 set")
    s["captured"] = "2026-09-06T04:51:57"
    s["verified_against_image"] += (" CORRECTED 6 Sep 2026 04:55 ET after the blind verifier's finding (review PKG001): the file first registered "
                                    "under this id was leaf 0652 = page 556, which carries no Stephens sketch; the orchestrator had read the sketch on "
                                    "the lane-B subagent's copy of page 557 and re-fetched the page for registration one JP2 leaf off. Replaced by leaf "
                                    "0653 = page 557 (fetched 04:51:57 ET, after route RT0008); the page shown here is the one transcribed; re-verified.")
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("source 358 corrected")
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    e = next(x for x in ev if x["event_id"] == "E0305")
    e["note"] = (e.get("note") or "") + (" IMAGE CORRECTED 6 Sep 2026: the verifier (PKG001) found page 556 registered as image 358; replaced by page 557, "
                                        "the page the quote comes from; re-verified on the image and sent back to a fresh verifier.")
    e["read_by"] = e["read_by"] + " Image 358 replaced after the PKG001 verifier finding (page 556 -> 557); re-verified."
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("E0305 note")
    crop.record(M358, [0.07, 0.680, 0.50, 0.840], 1.0, "William H. Stephens was born in Ireland January 11, 1829, and located in New Albany, Floyd county, Indiana, January 2, 1865. He is an enterprising citizen and a member of the city council, and looks well to the interests of his ward and city. He is general superintendent of the New Albany Rail-mill. He was raised to the iron business and has been employed in some of the largest rolling-mills in this country.", "E0305-sketch", note="The Stephens paragraph, p. 557, left column (re-recorded on the corrected image, leaf 0653).", hand="printed")
    print("reading E0305-sketch re-recorded")
    # N043 result: prose after the computed header
    p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
    n = next(x for x in ng if x.get("negative_id") == "N043")
    if n["result"].strip().endswith("]"):
        n["result"] = n["result"].rstrip() + (" Thirteen Moore burials in the block, none of them James W. Moore; the only 1875 Moore is Henry F. "
                                             "(6482, Jul 12, 1875, City Row next to R.R.). Both pages read whole by claude-opus under controls and by the orchestrator "
                                             "at native width; the transcription is derivative and the register for 1866 and early 1867 does not exist.")
    json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("N043 result prose")

if __name__ == "__main__":
    main()
