# -*- coding: utf-8 -*-
"""5 Sep 2026: E0114 (Nathaniel's birth from the 1880 census age) re-expressed as the range the age implies.
The integrity check A fired on E0114 '1849' vs E0256 '1848-06-22' (his own 1912 certificate). The census age
31 on 1 Jun 1880 means born 2 Jun 1848 - 1 Jun 1849; the certificate's 22 Jun 1848 lies inside that range.
No quote is touched; the date field now states what the age supports instead of a rounded year."""
import json, os
p = os.path.join(r"C:\Users\derek\hunter-knotts", "record", "events.json")
ev = json.load(open(p, encoding="utf-8"))
e = next(x for x in ev if x["event_id"] == "E0114")
assert e["date"] == "1849" and e["date_precision"] == "year"
e["date"] = "1848/1849"
e["date_precision"] = "range"
e["basis"] = ("The 1880 census gives his age as 31 and his birthplace as Indiana. Age 31 on the census day (1 Jun 1880) "
              "means born between 2 Jun 1848 and 1 Jun 1849; the event carries that range.")
e["note"] = (e.get("note", "") + " | 5 SEP 2026: date re-expressed from the rounded year '1849' to the range the age "
             "implies, 1848/1849, after integrity check A flagged it against his own 1912 death certificate (E0256, born "
             "22 Jun 1848) - a date inside the range, so the two records agree. Quote unchanged.")
json.dump(ev, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("E0114:", e["date"], e["date_precision"])
