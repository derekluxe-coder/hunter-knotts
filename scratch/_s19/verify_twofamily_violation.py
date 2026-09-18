"""Independently verify the adversarial verifier's refutation.

The check-Q survey claimed its 128 failures were "bookkeeping, not bad
readings" and that the feared category - readings backed by only ONE required
reader family - was EMPTY. Its verifier called that false and measured that
some of those readings back CONFIRMED events on single-reader engine reads,
several by a reader the owner BANNED.

That is the difference between a tidy-up and a live accuracy problem in the
chart, so it gets measured here rather than taken on either agent's word.

(Variable names avoid `rd`, which the project's pre-tool guard reads as the DOS
rmdir command - a trap recorded on 17 Sep and walked into again on 18 Sep.)
"""
import collections
import importlib.util
import json

READINGS = json.load(open("record/readings.json", encoding="utf-8"))
RUNS = json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))
EVENTS = json.load(open("record/events.json", encoding="utf-8"))
POLICY = json.load(open("record/policy.json", encoding="utf-8"))

pol = POLICY.get("readers", {})
banned = set(pol.get("banned_readers") or []) | set(pol.get("forbidden_readers_decisive") or [])
required = set(pol.get("required_readers_handwriting") or [])

spec = importlib.util.spec_from_file_location("ckq", "rules/checks/check_reader_policy.py")
ckq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ckq)
unjudged_ids = {i for i, _ in ckq.unjudged(READINGS, POLICY)}

readers_by_target = collections.defaultdict(set)
for run in RUNS:
    if run.get("status") == "OK":
        readers_by_target[run.get("target_id")].add(run.get("reader"))

violations = []
no_targets = []
for entry in READINGS:
    rid = str(entry.get("reading_id"))
    if rid not in unjudged_ids:
        continue
    if str(entry.get("hand", "")).lower() not in ("handwritten", "mixed"):
        continue
    targets = entry.get("engine_targets") or []
    if not targets:
        no_targets.append(rid)
        continue
    seen = set()
    for t in targets:
        seen |= readers_by_target.get(t, set())
    legitimate = seen - banned
    if not required.issubset(legitimate):
        violations.append((rid, sorted(seen), sorted(seen & banned), sorted(legitimate)))

print(f"unjudged readings (invisible to the gate)          : {len(unjudged_ids)}")
print(f"  of those, HANDWRITTEN with engine targets named  : "
      f"{len(violations) + sum(1 for e in READINGS if str(e.get('reading_id')) in unjudged_ids and str(e.get('hand','')).lower() in ('handwritten','mixed') and (e.get('engine_targets') or []) and required.issubset((set().union(*[readers_by_target.get(t,set()) for t in (e.get('engine_targets') or [])]) if (e.get('engine_targets') or []) else set()) - banned))}")
print(f"  HANDWRITTEN but naming NO engine target at all   : {len(no_targets)}")
print()
print(f"*** FAIL THE TWO-READER RULE ON THE LEDGER          : {len(violations)}")
only_banned = [v for v in violations if v[2] and not v[3]]
one_family = [v for v in violations if v[3] and len(v[3]) == 1]
none_at_all = [v for v in violations if not v[1]]
print(f"      read ONLY by a BANNED reader                  : {len(only_banned)}")
print(f"      read by exactly ONE legitimate reader         : {len(one_family)}")
print(f"      no OK engine run on the ledger at all         : {len(none_at_all)}")

cited = collections.defaultdict(list)
for ev in EVENTS:
    ids = [str(ev.get("reading_id"))] + [str(x) for x in (ev.get("reading_ids") or [])]
    for rid, _, _, _ in violations:
        if rid in ids:
            cited[rid].append((ev.get("event_id"),
                               str(ev.get("confidence") or ev.get("grade") or "?")))

n_events = sum(len(v) for v in cited.values())
confirmed = [(r, e) for r, v in cited.items() for e, c in v if c.upper() == "CONFIRMED"]
print()
print(f"*** EVENTS RESTING ON THOSE READINGS                : {n_events}")
print(f"      graded CONFIRMED                              : {len(confirmed)}")
print()
print("the readings, who actually read them, and what rests on them:")
for rid, seen, ban, legit in violations[:14]:
    evs = cited.get(rid) or []
    print(f"  {rid:30}")
    print(f"      read by   : {seen or 'NOBODY (no OK run)'}")
    if ban:
        print(f"      BANNED    : {ban}")
    print(f"      legitimate: {legit or 'NONE'}")
    if evs:
        print(f"      backs     : {evs}")
