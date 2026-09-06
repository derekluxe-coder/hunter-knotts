#!/usr/bin/env python3
"""fix_c048_subject.py - C048 (Martha's day of death) and C030 (her mother's identity) carried no
subject_ahn, so neither ever appeared on a card (generate.py shows a conflict only where
subject_ahn is on the person). 6 Sep 2026, after the audit fixes: C048 -> ahn 17, C030 -> ahn 35."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, "record", "conflicts.json")
conf = json.load(open(p, encoding="utf-8"))
done = []
for c in conf:
    if c.get("conflict_id") == "C048" and c.get("subject_ahn") is None:
        c["subject_ahn"] = 17; done.append("C048 -> 17")
    if c.get("conflict_id") == "C030" and c.get("subject_ahn") is None:
        c["subject_ahn"] = 35; done.append("C030 -> 35")
assert done, "nothing to do"
json.dump(conf, open(p, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
open(p, "a", encoding="utf-8", newline="\n").write("\n")
print("fix_c048_subject:", done)
