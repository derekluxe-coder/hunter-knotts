# -*- coding: utf-8 -*-
"""E0061 (parentage of Anna Dorothea, 1777): its 30 Aug note says her mother 'would be ahn 331'.
C035 settled ahn 331 as Anna Bäulein on 31 Aug 2026 and the note was never updated. Append a
dated correction; leave the original sentence in place (history) and leave the quote and the
document's own parents list as the document states them."""
import json, os
REC = os.path.join(r"C:\Users\derek\hunter-knotts", "record")
p = os.path.join(REC, "events.json")
evs = json.load(open(p, encoding="utf-8"))
e = next(x for x in evs if x.get("event_id") == "E0061")
add = (" || CORRECTED 5 Sep 2026: ahn 331 is ANNA BÄULEIN (C035, settled 31 Aug 2026 on the 1776 marriage "
       "E0096; also E0070 and E0065/E0069). The mother this document names, Agnes née Heinlein, is NOT on "
       "the chart at any ahn. The name was controlled-read on 5 Sep 2026 (C035 update_5sep; readings "
       "E0060-mother-given / E0060-mother-surname): the ink says Agn- / Heinlein as far as controlled "
       "readers can take it, so the disagreement between this entry and the three other records is real "
       "and unexplained. The 'parents' list below transcribes what THIS document says, not the chart.")
assert "CORRECTED 5 Sep 2026" not in (e.get("note") or "")
e["note"] = (e.get("note") or "") + add
json.dump(evs, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("E0061 note appended")
