# -*- coding: utf-8 -*-
"""Check S refused the publish: E0327 and E0328 cite Grover Knotts's 1951 marriage
licence as a source for ahn 49, but that source's own `people` list held only the groom
(P0024). The document names his PARENTS - 'Parents: Susanna Sherry, Joseph Knotts' is in
its own transcription - so the attribution belongs on it and the gate was right to stop.

This is the correct fix, not a silencing: the people list is made to match what the
document says, rather than the citation being removed to get past the check."""
import json
import os

REC = os.path.join(r"C:\Users\derek\hunter-knotts", "record")
p = os.path.join(REC, "sources.json")
d = json.load(open(p, encoding="utf-8"))

for s in d:
    if s.get("id") == "familysearch:1951-Grover-Knotts-Smith-marriage":
        have = {x.get("id") for x in s.get("people", [])}
        for pid, basis in (
            ("P0044", "named as the groom's FATHER ('Parents: Susanna Sherry, Joseph "
                      "Knotts'). INDEX ENTRY, NO IMAGE - the parentage statement cannot be "
                      "checked against a page, which both RV014 and RV015 said plainly."),
            ("P0045", "named as the groom's MOTHER, with her maiden name, as SUSANNA "
                      "SHERRY. This is the second of the two independent statements of her "
                      "maiden name behind C038's settlement, the other being her own 1871 "
                      "marriage record (image 379). INDEX ENTRY, NO IMAGE.")):
            if pid not in have:
                s["people"].append({"id": pid, "basis": basis})
        print("people now:", [x["id"] for x in s["people"]])

json.dump(d, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("sources.json written")
