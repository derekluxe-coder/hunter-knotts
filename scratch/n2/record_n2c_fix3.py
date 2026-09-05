# -*- coding: utf-8 -*-
"""5 Sep 2026, evening, after the d2064ee publish: three leftovers of the verifier pass on media/338 that the orchestrator's
fold-in (record_n2c_fix.py) missed, found by scanning the record for the withdrawn readings:
  - E0293 (burial) still quoted 'No. OF LICENSE 118[4]' - the verifier found the last digit illegible: '118[?]' (event quote,
    basis, and the reading E0293-burial);
  - the source citation for media/338 still said 'certificate of death no. 5157 [as read] ... 5 Oct 1910' - the registered
    number is illegible but a final 7, and the day digit is unreadable;
  - ahn 89's first note still said 'James per the orchestrator' - the orchestrator's [J]ames is withdrawn.
Record edits ONLY in record/."""
import json, os, sys
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
IMG338 = "media/338_Stephens_William_H_1910_Indiana_death_certificate.jpg"

def sub(obj, key, old, new):
    v = obj.get(key) or ""
    if old not in v:
        raise SystemExit(f"fix3: {obj.get('id') or obj.get('event_id') or obj.get('ahn')} {key}: {old[:70]!r} not found")
    obj[key] = v.replace(old, new)

def main():
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    e = next(x for x in ev if x["type"] == "burial" and x.get("person_ahn") == 44)
    sub(e, "quote", "No. OF LICENSE 118[4]", "No. OF LICENSE 118[?]")
    sub(e, "basis", "license '118[4]'", "license '118[?]' (the last digit illegible - verifier)")
    assert "re-verified" in (e.get("read_by") or ""), "E0293 read_by lacks the verifier text"
    e["note"] = ((e.get("note") or "") + " Quote corrected after the verifier pass (the licence's last digit illegible, first read as 4); re-verified on the image.").strip()
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events:", e["event_id"], "licence digit withdrawn")
    r = next(x for x in json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8")) if x["reading_id"] == e["event_id"] + "-burial")
    crop.record(IMG338, r["box_fractional"], r["scale"], "Fairview / Oct 7 [19]10 / [S]ellick Bros[?] / 118[?] / New Albany / Yes", r["reading_id"],
                note="Burial block, faint; the licence's last digit illegible (verifier).")
    print("readings:", r["reading_id"], "re-recorded")

    p = os.path.join(REC, "sources.json"); src = json.load(open(p, encoding="utf-8"))
    s = next(x for x in src if x["id"] == IMG338)
    sub(s, "citation", "certificate of death no. 5157 [as read], William H. Stephens, New Albany, Floyd Co., 5 Oct 1910;",
        "certificate of death, registered number illegible (final digit 7), William H. Stephens, New Albany, Floyd Co., Oct 1910 (the day digit unreadable; indexed 5 Oct by Ancestry, 4 Oct by the WPA index of the city register - C056);")
    json.dump(src, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("sources: 338 citation corrected")

    p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
    q = next(x for x in ps if x.get("ahn") == [89])
    old = ("MAIDEN NAME OF MOTHER 'Elizabeth [J]ames', born England, on her son William H. Stephens's own 1910 Indiana death certificate (image 338) - "
           "the surname faint: James per the orchestrator and Ancestry's indexer, unresolved by the blind reader; carried PROBABLE.")
    new = ("MAIDEN NAME OF MOTHER 'Elizabeth [surname illegible]', born England, on her son William H. Stephens's own 1910 Indiana death certificate "
           "(image 338) - the surname a faint x-height word with a terminal s: 'James' is Ancestry's indexer's reading (the orchestrator's first '[J]ames' "
           "is withdrawn after the verifier pass), unresolved by the blind reader; carried in brackets, PROBABLE at best.")
    assert any(old in n for n in q["notes"]), "p89 first note not found"
    q["notes"] = [n.replace(old, new) for n in q["notes"]]
    json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: 89 first note corrected")

if __name__ == "__main__":
    main()
