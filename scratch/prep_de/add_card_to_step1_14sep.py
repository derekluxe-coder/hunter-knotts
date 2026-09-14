#!/usr/bin/env python
"""Add the new same-hand control to step 1's pool and clear the stale
eye-confirmation left by the voided card.

Pool becomes:
  c1 ctrl_20260913_175857_01  expect Ibidem    (216_folio97_1777, unchanged;
                                                both families have read it
                                                correctly on every run)
  c2 ctrl_20260914_194511_00  expect Dominico  (03160_08_0027, same hand,
                                                name-shaped, ink-only expect)
"""
import json

STEPS = "scratch/prep_de/certify_steps.json"
PROG = "scratch/prep_de/certify_progress.json"
NEW = {"card": "ctrl_20260914_194511_00", "expect": "Dominico"}
VOIDED = "ctrl_20260913_194702_03"

d = json.load(open(STEPS, encoding="utf-8"))
s = d["1"]
if any(c["card"] == NEW["card"] for c in s["controls"]):
    raise SystemExit("REFUSED: card already in the pool")
s["controls"].append(NEW)
json.dump(d, open(STEPS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("step 1 pool:", [(c["card"], c["expect"]) for c in s["controls"]])

p = json.load(open(PROG, encoding="utf-8"))
st = p.setdefault("1", {})
before = list(st.get("eye_confirmed", []))
st["eye_confirmed"] = [c for c in before if c != VOIDED]
st["eye_note"] = (
    "14 Sep: the voided parocho card's eye-confirmation is REMOVED, not left "
    "dangling - a stale eye-confirmed name is what let a run stage half its "
    "calibration on 13 Sep (22.14(9)). The replacement is eye-confirmed "
    "separately via certify.py eye."
)
json.dump(p, open(PROG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"eye_confirmed: {before} -> {st['eye_confirmed']}")
