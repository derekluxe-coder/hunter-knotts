#!/usr/bin/env python3
"""MEASURE ONLY - READ-ONLY. Second pass: break the 190 down further.

 - what the 62 that would PASS look like
 - of the 119 with no `hand` field: how many already name engine targets, and
   would those targets satisfy the two-family rule if `hand` were backfilled?
 - the NH run-id-vs-target-id defect, stated precisely
"""
import json, os, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
import check_reader_policy as Q

readings = json.load(open(os.path.join(ROOT, "record", "readings.json"), encoding="utf-8"))
runs = json.load(open(os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
policy = json.load(open(os.path.join(ROOT, "record", "policy.json"), encoding="utf-8"))
pol = policy["readers"]
required = list(pol["required_readers_handwriting"])
forbidden = set(pol.get("forbidden_readers_decisive") or []) | set(pol.get("banned_readers") or [])
ok_by_target = Q.passing_readers(runs)
run_ids = {r["run_id"] for r in runs}
all_targets = {r["target_id"] for r in runs}

def families_ok(t):
    got = {x for x in ok_by_target.get(t, set()) if x not in forbidden}
    return [x for x in required if x not in got] == []

# ---------- the 62 that would pass
hand_ct = collections.Counter()
pref = collections.Counter()
for rd in readings:
    if "hand" not in rd:
        continue
    h = rd["hand"]
    if h in ("typed", "printed"):
        hand_ct[f"PASS via {h} (no engine target needed)"] += 1
        continue
    ts = rd.get("engine_targets") or []
    if ts and all(families_ok(t) for t in ts):
        hand_ct[f"PASS via {h} + two families on every target"] += 1
print("THE WOULD-PASS 62, by route:")
for k, v in sorted(hand_ct.items()):
    print(f"   {v:3d}  {k}")

# ---------- the 119 with no hand
no_hand = [rd for rd in readings if "hand" not in rd]
print(f"\nTHE 119 WITH NO `hand` FIELD:")
b = collections.Counter()
would_still_fail = []
for rd in no_hand:
    ts = rd.get("engine_targets") or []
    if not ts:
        b["no engine_targets either - hand UNKNOWN, reads unlocatable"] += 1
    elif all(families_ok(t) for t in ts):
        b["names engine targets that DO have both families (only the label is missing)"] += 1
    else:
        b["names engine targets that do NOT have both families"] += 1
        would_still_fail.append((rd["reading_id"], ts))
for k, v in sorted(b.items()):
    print(f"   {v:3d}  {k}")
if would_still_fail:
    print("   the ones that would STILL fail after a hand backfill:")
    for rid, ts in would_still_fail:
        for t in ts:
            got = sorted({x for x in ok_by_target.get(t, set()) if x not in forbidden})
            print(f"       {rid} -> {t}: has {got or 'none'}")

# ---------- NH defect
print("\nNH READINGS - engine_targets hold RUN IDS, not TARGET IDS:")
for rd in readings:
    rid = str(rd["reading_id"])
    if not rid.startswith("NH"):
        continue
    for t in rd.get("engine_targets") or []:
        stem = t.split("__")[0]
        print(f"   {rid}: cited {t!r}")
        print(f"        is a run_id: {t in run_ids} | is a target_id: {t in all_targets}"
              f" | stem {stem!r} is a target_id: {stem in all_targets}"
              f" | stem has both families: {families_ok(stem)}")
        break

# ---------- does any reading name a target that has only ONE family, or a banned one?
print("\nEVERY reading target that is a REAL target_id but short of two families:")
bad = 0
for rd in readings:
    for t in rd.get("engine_targets") or []:
        if t in all_targets and not families_ok(t):
            got = sorted({x for x in ok_by_target.get(t, set()) if x not in forbidden})
            allr = sorted({r["reader"] for r in runs if r["target_id"] == t})
            print(f"   {rd['reading_id']} -> {t}: passing+allowed {got or 'none'}; any-run readers {allr}")
            bad += 1
print(f"   count: {bad}")

# ---------- id prefix -> pass/fail, for the report
print("\nper-id-prefix tally of the 190:")
import re
tal = collections.defaultdict(lambda: collections.Counter())
for rd in readings:
    rid = str(rd["reading_id"])
    p = (re.match(r"^([A-Za-z]+)", rid) or [None, "?"])[1] if re.match(r"^([A-Za-z]+)", rid) else "?"
    if "hand" not in rd:
        tal[p]["FAIL no hand"] += 1
    elif rd["hand"] in ("typed", "printed"):
        tal[p]["PASS typed/printed"] += 1
    elif not (rd.get("engine_targets") or []):
        tal[p]["FAIL no targets"] += 1
    elif all(families_ok(t) for t in rd["engine_targets"]):
        tal[p]["PASS two families"] += 1
    else:
        tal[p]["FAIL target short"] += 1
for p in sorted(tal):
    print(f"   {p:8s} {dict(tal[p])}")
