#!/usr/bin/env python3
"""Check for the Yahoo Rule (R-YAHOO): a claim labeled CHECKED must point at an
evidence file that exists on disk. Claims labeled NOT_SURE pass (they are
honest); claims labeled CHECKED with missing evidence are exactly the Yahoo
failure and fail.

Usage: python check_claims.py <claims.jsonl> <evidence_dir>
Exit 0 = clean. Exit 1 = at least one unsupported CHECKED claim (printed).
"""
import json, os, sys

def main(claims_path, evidence_dir):
    failures = total = 0
    with open(claims_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            c = json.loads(line)
            total += 1
            if c.get("label") == "CHECKED":
                ev = c.get("evidence", "")
                ev_path = os.path.join(evidence_dir, ev) if ev else ""
                if ev and os.path.isfile(ev_path):
                    print("OK       %s  CHECKED, evidence on disk: %s" % (c["id"], ev))
                else:
                    failures += 1
                    print("WRONG    %s  labeled CHECKED but evidence '%s' does not exist" % (c["id"], ev or "(none)"))
            elif c.get("label") == "NOT_SURE":
                print("OK       %s  NOT SURE (honest inference, labeled at the moment it was written)" % c["id"])
            else:
                failures += 1
                print("WRONG    %s  missing CHECKED/NOT_SURE label" % c["id"])
    if failures:
        print("RESULT: %d of %d claim(s) unsupported - correction owed to Derek" % (failures, total))
        return 1
    print("RESULT: all %d claim(s) in legal form" % total)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
