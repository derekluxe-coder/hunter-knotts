# -*- coding: utf-8 -*-
"""tray_reconcile_v2 — FINAL disposition of the engine tray, 4 Sep 2026.

v1 (string-match) over-flagged 22 targets as UNFILED. This version records the
reviewed disposition of every one of the 35 OK targets, with the literal record
evidence verified this session. Counts are computed from runs.json; verdicts
were checked against record/ by hand on 4 Sep (evidence quoted per target).

Dispositions:
  FILED          record artifact exists (media id / reading / event / ledger)
  CONSOLIDATED   folded into a registered reading's note (E0227)
  LEAD-RECORDED  exploration outcome already bounded in negatives.json
  NO-EVIDENCE    controls passed but TARGET unresolvable at delivered render;
                 engine-logged; no record change warranted ("illegible" finding)
"""
import json, os

ROOT = r"C:\Users\derek\hunter-knotts"
ENG = os.path.join(ROOT, "scratch", "vision_test", "engine")
runs = json.load(open(os.path.join(ENG, "runs.json"), encoding="utf-8"))
ok_targets = sorted({r["target_id"] for r in runs if str(r.get("status")).upper() == "OK"})

D = {
 "audit2-E0001-field9": ("FILED", "verification_ledger audit_overrides E0001 (verified_two_ways)"),
 "audit2-E0011-windmuehle": ("NO-EVIDENCE", "FINAL: 'TARGET: unresolvable' — sub-reader had no crop tools; re-run with tight crop"),
 "audit2-E0037-mary-age": ("NO-EVIDENCE", "FINAL: 'Mary Hunter, age ?1 (4 or 5)' — tens digit unresolved; name/sex/VA readable, not a verification"),
 "audit2-E0047-hurter-hunter": ("FILED", "verification_ledger audit_overrides E0047"),
 "audit2-E0109-petrus-marriage": ("NO-EVIDENCE", "FINAL: 'unresolvable (full-page scan at thumbnail zoom)'"),
 "audit2-E0155-slevin-tipton-p185": ("FILED", "verification_ledger audit_overrides E0155"),
 "audit2-folio39-1776-entry": ("NO-EVIDENCE", "FINAL: 'unresolvable'"),
 "audit2-folio72-1801-page-content": ("NO-EVIDENCE", "FINAL: 'unresolvable' for the Werb/Brünerin entries"),
 "audit2-folio97-1777-page-content": ("NO-EVIDENCE", "FINAL: parents/godparent lines UNREADABLE at render"),
 "audit3-folio72-bride-line": ("NO-EVIDENCE", "crop is the witness clause, not the bride line ('Jacobus Buhlkeller ... et Joannes B[?]er'); C019 crop-aim context only"),
 "brunton-gilbert-1921-obit": ("FILED", "media/271, batch 8"),
 "c025-wlh-1936-birth-cert": ("FILED", "media/264, E0220, reading E0220-wlh-1936-cert, batch 6"),
 "c035-dec-08_0027-jan1779": ("NO-EVIDENCE", "FINAL: 'unresolvable' — sandbox blocked crops; C035 queue item stands (08_0027 fetched, unread)"),
 "c035-dec-08_0029-r3": ("NO-EVIDENCE", "FINAL: 'unresolvable'"),
 "c050-brunton-cert-1921": ("FILED", "Evaline Knotts 1989 cert = media/263, cited by E0091/E0093"),
 "c050a-brunton-cert-1921-own": ("FILED", "Gilbert Brunton 1921 cert = media/262, readings E0214-brunton-1921-cert, events E0214-E0217; wife-name question held on C047"),
 "c050b-may-mehling-1974-cert": ("FILED", "media/265, E0218/E0219, reading E0218-may-1974-cert, batch 6"),
 "c050c-harryN-stephens-1983-cert": ("FILED", "media/266, E0221/E0222, reading E0221-harryN-1983-cert, batch 6"),
 "e0210-anton-brnar-f45": ("LEAD-RECORDED", "negatives.json: folio-45 'Antonius der Brnar' machine-only lead, bounded; OK read ('Brnar', not Brünner) consistent — no conflict"),
 "f0215-george-mehling-stone": ("FILED", "media/256; ledger override for E0210 (George Mehling death)"),
 "f0216-margaretha-mehling-stone": ("FILED", "stone read registered (3 photos, 3 prior VOIDs)"),
 "hunter-martha-1917-obit": ("FILED", "media/269, batch 8"),
 "hunter-thomas-1840-census-q1": ("CONSOLIDATED", "E0227 note: name-column scan unresolved at capture zoom"),
 "hunter-thomas-1840-census-q2": ("CONSOLIDATED", "E0227 note (portion = tally section, no name column)"),
 "hunter-thomas-1840-namecol": ("CONSOLIDATED", "E0227 note"),
 "hunter-thomas-1840-right-names": ("CONSOLIDATED", "E0227 note: right strip = female tally columns"),
 "hunter-thomas-1840-row23-name": ("CONSOLIDATED", "E0227 note: decisive row-23 read 'Thomas Renfro'"),
 "hunter-thomas-1840-row23-tallies": ("CONSOLIDATED", "E0227 note: tally digits honestly unresolved"),
 "knotts-evaline-1989-obit": ("FILED", "media/270, batch 8"),
 "mehling-may-1974-obit": ("FILED", "media/272, batch 8"),
 "stephens-harryN-1983-obit": ("FILED", "media/273, batch 8"),
 "tg-idx-0004-right-bru": ("NO-EVIDENCE", "FINAL: 'unresolvable' — 03168 index Br- band; queue item 1's tight-crop route stands"),
 "walker-samuel-1944-cert-bottom": ("NO-EVIDENCE", "FINAL: 'unresolvable'; cert filed via top read (media/267, batch 7)"),
 "walker-samuel-1944-cert-top": ("FILED", "media/267, batch 7"),
 "walker-samuel-1944-obit": ("FILED", "media/268, batch 8"),
}

out = {"reviewed": "2026-09-04", "ok_targets": len(ok_targets),
       "counts": {}, "targets": {}}
missing = [t for t in ok_targets if t not in D]
extra = [t for t in D if t not in ok_targets]
assert not missing, f"unclassified OK targets: {missing}"
assert not extra, f"classified but not OK: {extra}"
for t in ok_targets:
    v, ev = D[t]
    out["targets"][t] = {"disposition": v, "evidence": ev}
    out["counts"][v] = out["counts"].get(v, 0) + 1

dst = os.path.join(ROOT, "scratch", "tray_reconciliation_final.json")
json.dump(out, open(dst, "w", encoding="utf-8"), indent=1)
print(f"OK targets: {out['ok_targets']}")
for k, v in sorted(out["counts"].items()):
    print(f"  {k:14} {v}")
print(f"-> {dst}")
print("\nTRAY VERDICT: nothing fileable remains; NO-EVIDENCE items need tight-crop re-runs.")
