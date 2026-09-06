# -*- coding: utf-8 -*-
"""6 Sep 2026, 04:40 ET, takeover after the night session stopped (last runner job 03:05 ET, no close-out).
The gate (job_100) refused the record as the night session left it: media/342-345 (Madison Co. KY Order Book E title card
and index H frames) were CAPTURED at 02:06-02:21 ET but their route RT0003 was WRITTEN at 02:26 ET - check P: 'a route named
after the fact is a rationalisation'; and N043 (the negative on those frames) had units 'scanned' only and no computed
verdict. Neither was ever published. The honest repair is WITHDRAWAL, not a re-capture that would launder the sequence:
the four sources and N043 are removed unpublished; the image files go to out/_tmp/withdrawn_night2/ (kept, not evidence);
Thomas Hunter's note loses the Order Book sentence and the four source ids. The frames can be re-opened by a later session
AFTER it writes the route (RT0003 already names them) and reads them with two strong readers under controls.
Record edits ONLY in record/ (and the media copies)."""
import json, os, shutil
WS = r"C:\Users\derek\hunter-knotts"
REC = os.path.join(WS, "record")
IDS = ["media/342_Madison_KY_Order_Book_E_1819-27_title_card_frame003.jpg",
       "media/343_Madison_KY_Order_Book_E_index_H_p1_frame017.jpg",
       "media/344_Madison_KY_Order_Book_E_index_H_p2-3_frame018.jpg",
       "media/345_Madison_KY_Order_Book_E_index_H_p4_and_I_frame019.jpg"]
OUT = os.path.join(WS, "out", "_tmp", "withdrawn_night2"); os.makedirs(OUT, exist_ok=True)

def main():
    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    before = len(src); src = [s for s in src if s["id"] not in IDS]
    assert before - len(src) == 4, (before, len(src))
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 4 withdrawn ->", len(src))
    p = os.path.join(REC, "negatives.json"); ng = json.load(open(p, encoding="utf-8"))
    n43 = [n for n in ng if n.get("negative_id") == "N043"]
    assert len(n43) == 1 and set(n43[0].get("source_ids") or []) <= set(IDS), n43
    ng = [n for n in ng if n.get("negative_id") != "N043"]
    json.dump(ng, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("negatives: N043 withdrawn ->", len(ng))
    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    th = next(x for x in ps if x.get("ahn") == [64] and x["name"] == "Thomas Hunter")
    th["source_ids"] = [s for s in th["source_ids"] if s not in IDS]
    old = "Madison Co. KY Order Book E (1819-27) clerk's index, letter H, read entire (images 343-345): NO Hunter principal (N043). "
    new = ("Madison Co. KY Order Book E (1819-27) clerk's index, letter H, was opened BEFORE its route line was written (check P) and "
           "its four frames were withdrawn unpublished at 04:40 ET; it is re-opened only after a route line, with two strong readers. ")
    hit = [i for i, n in enumerate(th["notes"]) if old in n]
    assert len(hit) == 1, hit
    th["notes"][hit[0]] = th["notes"][hit[0]].replace(old, new)
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: Thomas Hunter note and source_ids corrected")
    for sid in IDS:
        name = sid.split("/", 1)[1]
        for base in ("snap/main/media", "deploy/main/media", "deploy/share/media"):
            f = os.path.join(WS, base, name)
            if os.path.exists(f):
                shutil.move(f, os.path.join(OUT, base.replace("/", "_") + "__" + name)); print("moved", base, name)
        t = name.split("_")[0] + "_t.jpg"
        for base in ("snap/main/mediacat", "deploy/main/mediacat", "deploy/share/mediacat"):
            f = os.path.join(WS, base, t)
            if os.path.exists(f):
                shutil.move(f, os.path.join(OUT, base.replace("/", "_") + "__" + t)); print("moved", base, t)

if __name__ == "__main__":
    main()
