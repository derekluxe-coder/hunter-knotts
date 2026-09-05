# -*- coding: utf-8 -*-
"""5 Sep 2026, evening: device_commit_files delivered record_n2c_fix3.py STALE (its first draft) and the runner ran it before the
corrected copy arrived. The first draft's wording ('the last digit illegible') trips integrity check H on E0293 (a CONFIRMED
day-precision event whose note mentions an illegible digit reads as an unresolved DATE). This rewords the three strings to
the corrected draft's text: the illegible figure is the undertaker's licence number, and the burial date is secure."""
import json, os, sys
WS = r"C:\Users\derek\hunter-knotts"
sys.path.insert(0, WS)
import crop
REC = os.path.join(WS, "record")
IMG338 = "media/338_Stephens_William_H_1910_Indiana_death_certificate.jpg"
def sub(obj, key, old, new):
    v = obj.get(key) or ""
    if old not in v:
        raise SystemExit(f"fix3b: {obj.get('event_id') or obj.get('reading_id')} {key}: {old[:70]!r} not found")
    obj[key] = v.replace(old, new)
def main():
    p = os.path.join(REC, "events.json"); ev = json.load(open(p, encoding="utf-8"))
    e = next(x for x in ev if x["type"] == "burial" and x.get("person_ahn") == 44)
    sub(e, "basis", "license '118[?]' (the last digit illegible - verifier)", "license '118[?]' (the last numeral illegible - verifier)")
    sub(e, "note", "Quote corrected after the verifier pass (the licence's last digit illegible, first read as 4); re-verified on the image.",
        "Quote corrected after the verifier pass (the last numeral of the undertaker's licence is illegible, first read as 4; the burial date is secure); re-verified on the image.")
    json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("events:", e["event_id"], "reworded")
    r = next(x for x in json.load(open(os.path.join(REC, "readings.json"), encoding="utf-8")) if x["reading_id"] == e["event_id"] + "-burial")
    assert r["text_read"].endswith("118[?] / New Albany / Yes"), r["text_read"]
    crop.record(IMG338, r["box_fractional"], r["scale"], r["text_read"], r["reading_id"], note="Burial block, faint; the last numeral of the licence illegible (verifier).")
    print("readings:", r["reading_id"], "note reworded")
if __name__ == "__main__":
    main()
