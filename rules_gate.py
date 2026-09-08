#!/usr/bin/env python3
"""rules_gate — RESUME rule 12 made executable: A RULE THAT IS ONLY PROSE IS
NOT A RULE.

Loads record/rules.json (the complete inventory of every normative rule in
record/RESUME.md and record/CONFIDENCE_POLICY.md) and refuses to pass unless:

  1. every entry carries a proof.status stamp (ENFORCED / ENFORCED-EXISTING /
     TYPE-H / UNENFORCED) with non-empty evidence or reason text;
  2. every required field is present (id, source, verbatim, plain_meaning,
     type, becomes, failure_mode, proof);
  3. no duplicate ids exist;
  4. the fixture-proven checks (R10b route, R-YAHOO claims, R10a/R5 reading
     form; and since 5 Sep 2026 identity N, review O, route-log P, reader policy Q) still FIRE on their fixtures' deliberate violations and
     PASS CLEAN on the clean variants — a check that proves itself in the
     same run, per rule 24. A check that crashes is reported as a crash,
     not a pass (rule 20).

This gate NEVER touches record data: it reads record/rules.json and the
rules/ fixtures and writes nothing.

Usage:
  python rules_gate.py [path/to/rules.json]     # default: record/rules.json
Exit 0 = every rule stamped, every fixture check proven. Exit 1 = otherwise,
with the precise entry or check named.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "record", "rules.json")
CHECKS = os.path.join(HERE, "rules", "checks")
FIXTURES = os.path.join(HERE, "rules", "fixtures")

STAMPS = ("ENFORCED", "ENFORCED-EXISTING", "TYPE-H", "UNENFORCED")
REQUIRED_FIELDS = ("id", "source", "verbatim", "plain_meaning", "type",
                   "becomes", "failure_mode")

# rule 24 in action: each check must FIRE on the fixture violation (exit 1,
# naming the offender) and PASS CLEAN on the clean variant (exit 0).
# (check, fixture arg(s) for the violation run, expected offender ids in
#  output, fixture arg(s) for the clean run)
FIXTURE_PROOFS = [
    ("check_route.py",
     [os.path.join(FIXTURES, "jobs_fixture.json")], ["J-002"],
     [os.path.join(FIXTURES, "jobs_clean.json")]),
    ("check_claims.py",
     [os.path.join(FIXTURES, "claims_fixture.jsonl"),
      os.path.join(FIXTURES, "evidence")], ["C-002"],
     [os.path.join(FIXTURES, "claims_clean.jsonl"),
      os.path.join(FIXTURES, "evidence")]),
    ("check_reading_form.py",
     [os.path.join(FIXTURES, "readings_fixture.json")], ["RD-007", "RD-102"],
     [os.path.join(FIXTURES, "readings_clean.json")]),
    # 5 Sep 2026 — "wherever there's prose, hard code it" (Derek). Four judgement
    # rules became checks with planted violations: identity blocks (N), second-
    # opinion reviews with decoys (O), route-before-open log (P), reader policy (Q).
    ("check_identity.py",
     [os.path.join(FIXTURES, "gates", "events_fixture.json"), os.path.join(FIXTURES, "gates", "identities_fixture.json"),
      os.path.join(FIXTURES, "gates", "sources_fixture.json"), os.path.join(FIXTURES, "gates", "policy_fixture.json")],
     ["E0303", "E0304"],
     [os.path.join(FIXTURES, "gates", "events_clean.json"), os.path.join(FIXTURES, "gates", "identities_clean.json"),
      os.path.join(FIXTURES, "gates", "sources_clean.json"), os.path.join(FIXTURES, "gates", "policy_fixture.json")]),
    ("check_review.py",
     [os.path.join(FIXTURES, "gates", "events_fixture.json"), os.path.join(FIXTURES, "gates", "reviews_fixture.json"),
      os.path.join(FIXTURES, "gates", "readings_fixture.json"), os.path.join(FIXTURES, "gates", "conflicts_fixture.json"),
      os.path.join(FIXTURES, "gates", "identities_fixture.json"), os.path.join(FIXTURES, "gates", "sources_fixture.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json"), HERE],
     ["RV903", "E0302", "E0304"],
     [os.path.join(FIXTURES, "gates", "events_clean.json"), os.path.join(FIXTURES, "gates", "reviews_clean.json"),
      os.path.join(FIXTURES, "gates", "readings_clean.json"), os.path.join(FIXTURES, "gates", "conflicts_fixture.json"),
      os.path.join(FIXTURES, "gates", "identities_clean.json"), os.path.join(FIXTURES, "gates", "sources_clean.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json"), HERE]),
    ("check_route_log.py",
     [os.path.join(FIXTURES, "gates", "sources_fixture.json"), os.path.join(FIXTURES, "gates", "routes_fixture.jsonl"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json")],
     ["media/403_test_no_route.jpg", "media/404_test_late_route.jpg"],
     [os.path.join(FIXTURES, "gates", "sources_clean.json"), os.path.join(FIXTURES, "gates", "routes_fixture.jsonl"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json")]),
    ("check_reader_policy.py",
     [os.path.join(FIXTURES, "gates", "readings_fixture.json"), os.path.join(FIXTURES, "gates", "runs_fixture.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json")],
     ["E0302-father", "E0304-burial", "E0305-occ", "BANNED reader claude-sonnet", "run AFTER the ban"],
     [os.path.join(FIXTURES, "gates", "readings_clean.json"), os.path.join(FIXTURES, "gates", "runs_fixture.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json")]),
    # 5 Sep 2026 (later) — the cutoffs the four gates depend on are themselves locked (L):
    # a gate artifact older than cutoffs.set_on proves the cutoff was moved to skip a gate.
    ("check_cutoff_lock.py",
     [os.path.join(FIXTURES, "gates", "policy_cutoff_moved_fixture.json"), os.path.join(FIXTURES, "gates", "identities_fixture.json"),
      os.path.join(FIXTURES, "gates", "reviews_fixture.json"), os.path.join(FIXTURES, "gates", "routes_fixture.jsonl")],
     ["ID901", "RV903", "RT9001"],
     [os.path.join(FIXTURES, "gates", "policy_cutoff_clean.json"), os.path.join(FIXTURES, "gates", "identities_clean.json"),
      os.path.join(FIXTURES, "gates", "reviews_clean.json"), os.path.join(FIXTURES, "gates", "routes_fixture.jsonl")]),
    # 5 Sep 2026 (later still) — Derek: a cheap model's wrong "nothing here" must never close a lead.
    # A negative's verdict is computed from strong controlled reads with geometry (R): the fixture
    # plants a Sonnet-only "read", a half-covered unit, a controls-failed run, a categorical claim
    # with no support, a missing reopen_when and a one-reader closing negative.
    ("check_negatives.py",
     [os.path.join(FIXTURES, "gates", "negatives_fixture.json"), os.path.join(FIXTURES, "gates", "runs_fixture.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json"), os.path.join(FIXTURES, "gates", "events_fixture.json")],
     ["N901", "N902", "claude-sonnet", "50%", "reopen_when", "closes_slot 331", "E0306"],
     [os.path.join(FIXTURES, "gates", "negatives_clean.json"), os.path.join(FIXTURES, "gates", "runs_fixture.json"),
      os.path.join(FIXTURES, "gates", "policy_fixture.json"), os.path.join(FIXTURES, "gates", "events_clean.json")]),
    ("check_exhaustion.py",
     [os.path.join(FIXTURES, "gates", "exhaustion_fixture.json")], ["E9001-name", "E9002-word"],
     [os.path.join(FIXTURES, "gates", "exhaustion_clean.json")]),
    ("check_attribution.py",
     [os.path.join(FIXTURES, "gates", "attribution_persons_fixture.json"), os.path.join(FIXTURES, "gates", "attribution_sources_fixture.json")], ["P9002"],
     [os.path.join(FIXTURES, "gates", "attribution_persons_fixture.json"), os.path.join(FIXTURES, "gates", "attribution_sources_clean.json")]),
]


def run_check(script, args):
    """Run one check; return (returncode, output). Never raises — rule 20."""
    try:
        r = subprocess.run([sys.executable, os.path.join(CHECKS, script)] + args,
                           capture_output=True, text=True, timeout=60)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # a crashed checker is not a passing checker
        return -1, f"CRASH while running {script}: {e}"


def main(rules_path=RULES):
    failures = []

    if not os.path.exists(rules_path):
        print(f"RULES GATE FAILED: {rules_path} does not exist")
        return 1

    data = json.load(open(rules_path, encoding="utf-8"))
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        print("RULES GATE FAILED: rules.json has no 'entries' list")
        return 1

    seen_ids = set()
    for i, e in enumerate(entries):
        where = f"entry[{i}]"
        if not isinstance(e, dict):
            failures.append(f"{where}: not an object")
            continue
        where = f"'{e.get('id', f'entry[{i}]')}'"
        for f in REQUIRED_FIELDS:
            if not str(e.get(f) or "").strip():
                failures.append(f"{where}: missing or empty field '{f}'")
        eid = e.get("id")
        if eid:
            if eid in seen_ids:
                failures.append(f"{where}: duplicate id (already stamped above)")
            seen_ids.add(eid)
        proof = e.get("proof")
        if not isinstance(proof, dict):
            failures.append(f"{where}: NO PROOF OBJECT — a rule with no stamp is "
                            f"prose, and prose is not a rule (RESUME rule 12)")
            continue
        status = proof.get("status")
        if not status:
            failures.append(f"{where}: proof has NO STATUS STAMP — every rule must "
                            f"be ENFORCED, ENFORCED-EXISTING, TYPE-H, or UNENFORCED "
                            f"with a stated reason (RESUME rule 12)")
        elif status not in STAMPS:
            failures.append(f"{where}: proof.status '{status}' is not one of "
                            f"{STAMPS}")
        if not str(proof.get("test") or "").strip():
            label = "reason" if status in ("UNENFORCED", "TYPE-H") else "test evidence"
            failures.append(f"{where}: stamp '{status}' carries no {label} "
                            f"(proof.test is empty)")

    print(f"RULES GATE — {len(entries)} rules loaded from {rules_path}")
    for x in failures:
        print(f"  FAIL  {x}")

    # ---- fixture proofs: fire on violation, pass clean (rule 24) ----
    print("  fixture proofs (each check must fire on its planted violation "
          "and pass clean):")
    for script, bad_args, offenders, clean_args in FIXTURE_PROOFS:
        rc_bad, out_bad = run_check(script, bad_args)
        rc_clean, out_clean = run_check(script, clean_args)
        tag = f"{script}"
        if "Traceback" in out_bad or "Traceback" in out_clean or rc_bad == -1 or rc_clean == -1:
            failures.append(f"{tag}: CRASHED — a check that crashes is not a "
                            f"check that passed (rule 20)")
        elif rc_bad != 1:
            failures.append(f"{tag}: did NOT fire on its fixture (expected exit 1, "
                            f"got {rc_bad}) — the proof is void")
        elif rc_clean != 0:
            failures.append(f"{tag}: failed its CLEAN variant (expected exit 0, "
                            f"got {rc_clean}) — the check is too strict or broken")
        else:
            missing = [o for o in offenders if o not in out_bad]
            if missing:
                failures.append(f"{tag}: fired but did not name the planted "
                                f"violations {missing}")
            else:
                print(f"    ok    {tag}: fires on {', '.join(offenders)}; clean passes")

    # ---- inventory + counts ----
    counts = {}
    for e in entries:
        st = (e.get("proof") or {}).get("status") or "(unstamped)"
        counts[st] = counts.get(st, 0) + 1
    print("\n  INVENTORY")
    for e in entries:
        st = (e.get("proof") or {}).get("status") or "(UNSTAMPED)"
        meaning = " ".join(str(e.get("plain_meaning") or "").split())
        print(f"    {e.get('id', '?'):<16} {st:<18} {meaning[:88]}")
    print("\n  COUNTS BY STAMP")
    for st in STAMPS + ("(unstamped)",):
        if st in counts:
            print(f"    {st:<18} {counts[st]}")
    total_stamped = sum(counts.get(s, 0) for s in STAMPS)
    print(f"    {'TOTAL':<18} {len(entries)} "
          f"({total_stamped} stamped, "
          f"{len(entries) - total_stamped} unstamped)")

    if failures:
        print(f"\nRULES GATE FAILED — {len(failures)} problem(s). A rule that is "
              f"only prose is not a rule; stamp it, enforce it, or state why it "
              f"cannot be checked. Nothing publishes.")
        return 1
    print("\nRULES GATE PASSED — every rule stamped; every fixture-proven check "
          "fires and passes clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RULES))
