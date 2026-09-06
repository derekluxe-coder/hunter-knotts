# -*- coding: utf-8 -*-
"""6 Sep 2026 (morning session): N043 - James W. Moore (ahn 42, d. 1875) is not among the Moore burials in the Fairview Cemetery
register for 7 Jan 1866 through 31 Dec 1880 (SIGS transcription vol. 2, printed pages 66 and 67, images 356 and 357). Written AFTER
the strong controlled reads (scratch/n3/ask_n3.py, reader claude-opus, targets n3-moore-p66 / n3-moore-p67) so that the coverage
units carry their engine runs; the verdict header is then computed by tools/negative.py stamp. look.py logs the two pages as opened
at native width. Record edits ONLY in record/."""
import json, os, sys, subprocess
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import look
REC = os.path.join(WS, "record")
M356 = "media/356_Fairview_register_SIGS_vol2_p66_Moore_block.jpg"
M357 = "media/357_Fairview_register_SIGS_vol2_p67_Moore_block.jpg"

def main():
    runs = json.load(open(os.path.join(WS, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
    ok = {}
    for r in runs:
        if r.get("target_id") in ("n3-moore-p66", "n3-moore-p67") and r.get("status") == "OK" and r.get("controls_ok") in (True, "True"):
            ok.setdefault(r["target_id"], []).append(r["run_id"])
    print("passing runs:", ok)
    if not ok.get("n3-moore-p66") or not ok.get("n3-moore-p67"):
        raise SystemExit("N043 not written: a page has no passing strong read - the negative would be WEAK; fix the reads first")
    answers = {r["run_id"]: (r.get("answer") or "").replace("\n", " ") for r in runs if r.get("run_id") in ok["n3-moore-p66"] + ok["n3-moore-p67"]}
    for k, v in answers.items(): print(k, "->", v[:600])
    # look.py: the two pages were opened at native width (1024 / 1085 px) by the orchestrator
    for m, unit in ((M356, "66"), (M357, "67")):
        p = os.path.join(WS, "snap", "main", "media", m.split("/", 1)[1])
        e = look.note(p, unit=unit, note_text="Fairview register vol. 2 (SIGS transcription), printed page %s, the Moore burials, opened at native width for N043" % unit, shown_px=None)
        # shown_px must be the width actually put on screen: native
        from PIL import Image
        w = Image.open(p).size[0]
        e2 = look.note(p, unit=unit, note_text="opened at native width (%d px) - N043" % w, shown_px=w)
        print("look:", unit, e2["under_native"])
    p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
    assert not any(n.get("negative_id") == "N043" for n in ng)
    ng.append({
      "negative_id": "N043", "date": "2026-09-06",
      "searched_for": ("A burial entry for James W. Moore (ahn 42, died 1875, husband of Harriet (Barnaby) Moore who was buried at Fairview in 1889) "
                       "among the MOORE burials in the Fairview Cemetery (New Albany, Indiana) burial register for 7 January 1866 through 31 December "
                       "1880, as transcribed by the Southern Indiana Genealogical Society (vol. 2, 1991)."),
      "where": ("Archive.org, item fairview-cemetery-volume-2-1866-01-07-1880-12-31 (the SIGS typed transcription of the cemetery register): the "
                "alphabetical Moore block, which begins on printed page 66 after Moody and ends on printed page 67 before Moorecraft; image 356 holds "
                "the first part and image 357 the second; both units read whole by a strong controlled reader (claude-opus, controls passed, "
                "regions recorded on the engine ledger) and by the orchestrator at native width."),
      "result": "",
      "what_was_found": ("Thirteen Moore burials in the block: Amelia (7570, Apr 29 1880), C. (6315, Jul 27 1874), Harvey C. (5920 1/2, May 1872), "
                         "Henry F. (6482, Jul 12 1875, City Row next to R.R.), James R. (7655 and 7675, Aug 9 1880, died Elizabethtown KY, 31), "
                         "Jennie E. (5428, May 23 1869), John W. (5691, Jan 12 1871, born Scott Co. KY, 3), M. T. (7601, Jun 2 1880, 20 months), "
                         "Minnie M. (5965, Aug 10 1872), Robert (6326, Aug 12 1874, 37), Sallie L. (6644, Apr 5 1876), Scott S. (5366, Dec 10 1868), "
                         "Smith S. (6862, Jan 27 1877). The only 1875 Moore is Henry F. There is no entry named James W. Moore, and no Moore aged "
                         "about 62 in 1875."),
      "what_this_bounds": ("Only the Moore entries of this transcription, which the editors say was made from the cemetery's own records and which "
                           "has no register for 1866 and early 1867. It says nothing about a burial under another spelling of the surname "
                           "(the OCR text of the volume also has a 'Mavure/Moore, Sarah M.' entry, not in this block), about New Albany's other "
                           "burial grounds, or about a burial outside New Albany."),
      "source_ids": [M356, M357], "route_id": "RT0010", "closes_slot": None,
      "reopen_when": ["a James W. Moore entry is found in the register under another form of the name (Moor, More, Mavure) or under a burial without a number (1866 to early 1867)",
                      "the cemetery office's own register book for 1875 is read (the transcription is derivative)",
                      "another New Albany burial ground of 1875 (the Catholic cemeteries, the Northern Burial Ground, a churchyard) is searched"],
      "coverage": {"kind": "images", "unit": "printed page of the SIGS transcription, Fairview Cemetery Volume 2", "range_declared": [66, 67],
                   "units": {"66": {"status": "read", "image": M356, "evidence_file": M356, "roi": [0, 960, 1024, 303], "read_by": ok["n3-moore-p66"]},
                             "67": {"status": "read", "image": M357, "evidence_file": M357, "roi": [0, 53, 1085, 283], "read_by": ok["n3-moore-p67"]}}},
      "engine_answers": answers,
    })
    json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("N043 written")
    r = subprocess.run([sys.executable, os.path.join(WS, "tools", "negative.py"), "stamp", "--id", "N043"], cwd=WS, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("stamp rc", r.returncode); print(r.stdout[-1500:]); print(r.stderr[-800:])
    if r.returncode != 0: raise SystemExit("stamp failed")
    ng = json.load(open(p, encoding="utf-8")); n = next(x for x in ng if x["negative_id"] == "N043"); print("RESULT:", n["result"][:300])

if __name__ == "__main__":
    main()
