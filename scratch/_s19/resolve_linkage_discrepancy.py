"""Resolve a disagreement between two measurements before trusting either.

My structured check said 7 unjudged readings fail the two-reader rule, all
because no engine run exists, backing ZERO events. The adversarial verifier
said 19 failing readings back 26 events, 22 of them CONFIRMED, with seven
targets read ONLY by a banned reader.

Both cannot be right, and the difference is the LINKAGE:
  * I matched events to readings through the structured reading_id /
    reading_ids fields.
  * It matched through PROSE - an event's read_by text naming engine targets.

If events cite their reads only in prose, then the structured pointer is
missing and my check is blind to exactly the cases that matter - which is the
same dangling-pointer defect found on 17 Sep, where one event of 332 pointed at
a reading id that existed nowhere.

So: measure the prose channel directly, and check the engine targets it names
against the ledger.
"""
import collections
import json
import re

EVENTS = json.load(open("record/events.json", encoding="utf-8"))
RUNS = json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))
POLICY = json.load(open("record/policy.json", encoding="utf-8"))

pol = POLICY.get("readers", {})
banned = set(pol.get("banned_readers") or []) | set(pol.get("forbidden_readers_decisive") or [])
required = set(pol.get("required_readers_handwriting") or [])

readers_by_target = collections.defaultdict(set)
for run in RUNS:
    if run.get("status") == "OK":
        readers_by_target[run.get("target_id")].add(run.get("reader"))
known_targets = set(readers_by_target)

# which fields on an event carry prose about who read it
prose_fields = collections.Counter()
for ev in EVENTS:
    for k, v in ev.items():
        if isinstance(v, str) and re.search(r"cowork-|claude-|blind read|read by", v, re.I):
            prose_fields[k] += 1
print("event fields carrying reader prose (field: how many events):")
for k, n in prose_fields.most_common(12):
    print(f"   {k:24} {n}")

has_ptr = sum(1 for ev in EVENTS if ev.get("reading_id") or ev.get("reading_ids"))
print(f"\nevents WITH a structured reading pointer : {has_ptr} of {len(EVENTS)}")
print(f"events WITHOUT one                       : {len(EVENTS) - has_ptr}")

# Find engine target ids named in ANY string field of an event, and judge them.
# Target ids look like m321-father-name / s1880-band4 / am-1900-q1.
bad_events = []
for ev in EVENTS:
    blob = " ".join(v for v in ev.values() if isinstance(v, str))
    named = {t for t in known_targets if t and t in blob}
    if not named:
        continue
    offending = []
    for t in named:
        seen = readers_by_target.get(t, set())
        legit = seen - banned
        if not required.issubset(legit):
            offending.append((t, sorted(seen), sorted(seen & banned)))
    if offending:
        bad_events.append((ev.get("event_id"),
                           str(ev.get("confidence") or ev.get("grade") or "?"),
                           bool(ev.get("reading_id") or ev.get("reading_ids")),
                           offending))

print(f"\n*** EVENTS naming an engine target that FAILS the two-reader rule: {len(bad_events)}")
conf = [b for b in bad_events if b[1].upper() == "CONFIRMED"]
print(f"      graded CONFIRMED                     : {len(conf)}")
noptr = [b for b in bad_events if not b[2]]
print(f"      with NO structured reading pointer    : {len(noptr)}  <- invisible to a structured check")
onlyban = [b for b in bad_events for t, seen, ban in b[3] if ban and not (set(seen) - banned)]
print(f"      naming a target read ONLY by a BANNED reader: {len(onlyban)}")

print("\nthe events, most concerning first:")
for eid, grade, ptr, off in sorted(bad_events, key=lambda x: (x[1].upper() != "CONFIRMED", x[0]))[:16]:
    print(f"  {eid}  grade={grade}  structured_pointer={ptr}")
    for t, seen, ban in off[:4]:
        tag = "  *** BANNED-ONLY" if ban and not (set(seen) - banned) else ""
        print(f"      target {t:24} read_by={seen or 'NOBODY'}{tag}")
