#!/usr/bin/env python3
"""ADVERSARIAL independent re-implementation of check Q's law, scope=ALL.
Written from reading rules/checks/check_reader_policy.py, NOT importing it.
No writes anywhere except stdout.
"""
import json, collections, sys

RD = json.load(open("record/readings.json", encoding="utf-8"))
RUNS = json.load(open("scratch/vision_test/engine/runs.json", encoding="utf-8"))
POL = json.load(open("record/policy.json", encoding="utf-8"))

pol = POL["readers"]
required = list(pol["required_readers_handwriting"])
banned = set(pol.get("banned_readers") or [])
forbidden = set(pol.get("forbidden_readers_decisive") or []) | banned
hands = set(pol["hand_values"])

# my own passing_readers
ok_by_target = collections.defaultdict(set)
for r in RUNS:
    if r.get("controls_ok") and r.get("status") == "OK":
        ok_by_target[r.get("target_id")].add(r.get("reader"))

all_target_ids = {r.get("target_id") for r in RUNS}
all_run_ids = {r.get("run_id") for r in RUNS}

errors = []
oks = []
cat = collections.Counter()
by_cat = collections.defaultdict(list)
fail_ids = set()

for rd in RD:
    rid = rd.get("reading_id", "?")
    hand = rd.get("hand")
    targets = rd.get("engine_targets") or []
    if hand not in hands:
        errors.append((rid, "hand-illegal-or-missing"))
        fail_ids.add(rid)
        c = "A_no_hand_key" if "hand" not in rd else "B_illegal_hand_value"
        cat[c] += 1
        by_cat[c].append(rid)
        if "hand" not in rd and targets:
            cat["A_but_HAS_targets"] += 1
            by_cat["A_but_HAS_targets"].append(rid)
        continue
    if hand in ("typed", "printed"):
        oks.append((rid, hand, "printed-route"))
        continue
    if not targets:
        errors.append((rid, "no-engine-targets"))
        fail_ids.add(rid)
        cat["C_handwritten_zero_targets"] += 1
        by_cat["C_handwritten_zero_targets"].append(rid)
        continue
    bad = False
    for t in targets:
        got = {x for x in ok_by_target.get(t, set()) if x not in forbidden}
        missing = [x for x in required if x not in got]
        if missing:
            bad = True
            errors.append((rid, f"target {t} missing {missing} got {sorted(got) or 'none'}"))
            fail_ids.add(rid)
            # classify WHY
            if t not in all_target_ids:
                if t in all_run_ids:
                    cat["D_target_is_a_RUN_ID"] += 1
                    by_cat["D_target_is_a_RUN_ID"].append(rid)
                    stem = t.split("__")[0]
                    stemgot = {x for x in ok_by_target.get(stem, set()) if x not in forbidden}
                    if all(x in stemgot for x in required):
                        cat["D_stem_WOULD_pass"] += 1
                    else:
                        cat["D_stem_would_NOT_pass"] += 1
                        by_cat["D_stem_would_NOT_pass"].append((rid, t, stem, sorted(stemgot)))
                else:
                    cat["X_target_unknown_entirely"] += 1
                    by_cat["X_target_unknown_entirely"].append((rid, t))
            else:
                # real target_id but short
                runsfor = [r for r in RUNS if r.get("target_id") == t]
                if all(r.get("status") != "OK" or not r.get("controls_ok") for r in runsfor):
                    cat["E_real_target_all_VOID"] += 1
                    by_cat["E_real_target_all_VOID"].append((rid, t))
                elif len([x for x in required if x in got]) == 1:
                    cat["F_only_ONE_required_family"] += 1
                    by_cat["F_only_ONE_required_family"].append((rid, t, sorted(got)))
                elif got and not any(x in got for x in required):
                    cat["G_only_nonrequired_readers"] += 1
                    by_cat["G_only_nonrequired_readers"].append((rid, t, sorted(got)))
                else:
                    cat["Z_real_target_short_OTHER"] += 1
                    by_cat["Z_real_target_short_OTHER"].append((rid, t, sorted(got)))
    if not bad:
        oks.append((rid, hand, "two-families"))

# banned citation gate, cited widened to ALL readings
cited_all = {t for rd in RD for t in (rd.get("engine_targets") or [])}
banned_cited = [r for r in RUNS if r.get("reader") in banned and r.get("target_id") in cited_all]

# no runs at all: readings whose targets are none of them real target_ids
no_runs = 0
no_runs_ids = []
for rd in RD:
    ts = rd.get("engine_targets") or []
    if not any(t in all_target_ids for t in ts):
        no_runs += 1
        no_runs_ids.append(rd.get("reading_id"))

print("=== INDEPENDENT scope=ALL ===")
print("total readings      :", len(RD))
print("WOULD PASS          :", len(oks))
print("ERROR LINES         :", len(errors))
print("DISTINCT FAILING IDS:", len(fail_ids))
print("readings with NO real-target run at all:", no_runs)
print()
print("CATEGORIES:")
for k, v in sorted(cat.items()):
    print("  %-34s %d" % (k, v))
print()
print("banned-reader runs whose target is cited by ANY reading:", len(banned_cited))
print()
pr = collections.Counter()
import re
for rid in fail_ids:
    m = re.match(r"([A-Za-z]+)", rid)
    pr[m.group(1) if m else "?"] += 1
print("failing id prefixes:", dict(sorted(pr.items())))
# pass routes
route = collections.Counter()
for rid, hand, how in oks:
    route[(hand, how)] += 1
print("pass routes:", dict(route))
prp = collections.Counter()
for rid, hand, how in oks:
    m = re.match(r"([A-Za-z]+)", rid)
    prp[(m.group(1) if m else "?", how)] += 1
print("pass prefixes:", dict(sorted(prp.items(), key=lambda x: str(x))))

json.dump(sorted(fail_ids), open("scratch/_s19/verify_failing_ids.json", "w"), indent=1)
json.dump({k: [str(x) for x in v] for k, v in by_cat.items()},
          open("scratch/_s19/verify_by_cat.json", "w"), indent=1)
print()
print("D detail (run-id-as-target):")
for x in by_cat["D_target_is_a_RUN_ID"][:40]:
    print("   ", x)
print("D stem would NOT pass:", by_cat["D_stem_would_NOT_pass"])
print("X unknown targets:", by_cat["X_target_unknown_entirely"])
print("C ids:", by_cat["C_handwritten_zero_targets"])
print("A_but_HAS_targets:", by_cat["A_but_HAS_targets"])
