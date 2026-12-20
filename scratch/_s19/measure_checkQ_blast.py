#!/usr/bin/env python3
"""MEASURE ONLY - READ-ONLY. Simulate check Q with the id filter removed.

Re-implements check_reader_policy.evaluate()'s judgement EXACTLY (it imports the
real module for passing_readers / _after so there is no second copy of the law),
but with `_after` forced True for every reading, and classifies each failure by
its actual cause from the engine ledger.

Usage: python scratch/_s19/measure_checkQ_blast.py
Writes nothing. Prints counts + every failing id.
"""
import json, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "rules", "checks"))
import check_reader_policy as Q

readings = json.load(open(os.path.join(ROOT, "record", "readings.json"), encoding="utf-8"))
runs = json.load(open(os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json"), encoding="utf-8"))
policy = json.load(open(os.path.join(ROOT, "record", "policy.json"), encoding="utf-8"))

pol = policy["readers"]
cut = policy["cutoffs"]["event_id_after"]
required = list(pol["required_readers_handwriting"])
banned = set(pol.get("banned_readers") or [])
forbidden = set(pol.get("forbidden_readers_decisive") or []) | banned
hands = set(pol.get("hand_values") or [])
ok_by_target = Q.passing_readers(runs)          # {target: {readers with OK+controls_ok}}

# every reader that has ANY run on this target, whatever its status
all_by_target = collections.defaultdict(set)
status_by_target = collections.defaultdict(list)
for r in runs:
    all_by_target[r.get("target_id")].add(r.get("reader"))
    status_by_target[r.get("target_id")].append((r.get("reader"), r.get("status"), bool(r.get("controls_ok"))))

in_scope = [rd for rd in readings if Q._after(str(rd.get("reading_id", "?")).split("-")[0], cut)]
legacy = [rd for rd in readings if rd not in in_scope]
print(f"readings total            : {len(readings)}")
print(f"  judged today (in scope) : {len(in_scope)}")
print(f"  SILENTLY SKIPPED        : {len(legacy)}")

# ---- what the id shapes are
shape = collections.Counter()
for rd in legacy:
    rid = str(rd.get("reading_id", "?"))
    m = re.match(r"^([A-Za-z]+)", rid)
    shape[m.group(1) if m else "?"] += 1
print(f"  skipped id prefixes     : {dict(shape)}")

# ---------------------------------------------------------------- simulate
PASS, FAIL = [], []
causes = collections.OrderedDict((k, []) for k in [
    "A_no_hand_field",
    "B_illegal_hand_value",
    "C_handwritten_zero_targets",
    "D_target_absent_from_ledger",
    "E_target_all_runs_void",
    "F_only_one_required_family",
    "G_only_nonrequired_readers",
    "H_banned_reader_is_all_there_is",
])

def classify(t):
    """Why does target t not have both required families?"""
    got = {x for x in ok_by_target.get(t, set()) if x not in forbidden}
    have_any = all_by_target.get(t) or set()
    if not have_any:
        return "D_target_absent_from_ledger", got, have_any
    passing_any = ok_by_target.get(t) or set()
    if not passing_any:
        return "E_target_all_runs_void", got, have_any
    if got and len(got) < len(required):
        return "F_only_one_required_family", got, have_any
    if not got and (passing_any & forbidden) and not (passing_any - forbidden):
        return "H_banned_reader_is_all_there_is", got, have_any
    if not got:
        return "G_only_nonrequired_readers", got, have_any
    return "F_only_one_required_family", got, have_any

for rd in readings:
    rid = str(rd.get("reading_id", "?"))
    hand = rd.get("hand")
    if "hand" not in rd:
        causes["A_no_hand_field"].append(rid); FAIL.append(rid); continue
    if hand not in hands:
        causes["B_illegal_hand_value"].append(f"{rid} (hand={hand!r})"); FAIL.append(rid); continue
    if hand in ("typed", "printed"):
        PASS.append((rid, hand, "orchestrator + OCR")); continue
    targets = rd.get("engine_targets") or []
    if not targets:
        causes["C_handwritten_zero_targets"].append(f"{rid} ({hand})"); FAIL.append(rid); continue
    bad = False
    for t in targets:
        got = {x for x in ok_by_target.get(t, set()) if x not in forbidden}
        missing = [x for x in required if x not in got]
        if missing:
            key, got, have_any = classify(t)
            causes[key].append(f"{rid} -> target {t}: missing {missing}; passing+allowed={sorted(got) or 'none'}; any-run readers={sorted(have_any) or 'NONE'}")
            bad = True
    (FAIL if bad else PASS).append(rid if bad else (rid, hand, ",".join(targets)))

fail_ids = sorted(set(FAIL))
print()
print(f"IF THE ID FILTER WERE REMOVED (all {len(readings)} judged):")
print(f"  WOULD PASS : {len(PASS)}")
print(f"  WOULD FAIL : {len(fail_ids)} distinct readings ({sum(len(v) for v in causes.values())} error lines)")
print()
for k, v in causes.items():
    print(f"  {k}: {len(v)}")
print()
for k, v in causes.items():
    if not v:
        continue
    print(f"=== {k} ({len(v)}) ===")
    for x in sorted(v):
        print("   ", x)
    print()

# which of the failures are legacy vs already in scope
in_scope_ids = {str(rd.get("reading_id")) for rd in in_scope}
print("failing ids that are ALREADY in scope today:", sorted(i for i in fail_ids if i in in_scope_ids) or "NONE")
print()
print("ALL FAILING IDS:")
print(json.dumps(fail_ids, indent=0))

# ---- banned-reader citation errors that would appear when `cited` grows
cited_now = {t for rd in in_scope for t in (rd.get("engine_targets") or [])}
cited_all = {t for rd in readings for t in (rd.get("engine_targets") or [])}
new_banned = [f"run {r.get('run_id')}: reader {r.get('reader')} target {r.get('target_id')}"
              for r in runs if r.get("reader") in banned and r.get("target_id") in (cited_all - cited_now)]
print()
print(f"NEW banned-reader-citation errors if `cited` also widened: {len(new_banned)}")
for x in sorted(new_banned):
    print("   ", x)
