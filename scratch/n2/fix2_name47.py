# -*- coding: utf-8 -*-
"""5 Sep 2026: ahn 47's name must carry the chart's 1880 spelling 'Birkenbine' - E0081 lists the parent as
'Margaret Birkenbine' and the parent-name gate matches on those two tokens."""
import json, os
REC = r"C:\Users\derek\hunter-knotts\record"
p = os.path.join(REC, "persons.json"); ps = json.load(open(p, encoding="utf-8"))
p47 = next(x for x in ps if x.get("ahn") == [47])
assert p47["name"] == "Margaret E. (Graves) Birkinbine", p47["name"]
p47["name"] = "Margaret E. (Graves) Birkenbine"
p47["notes"] = [n.replace("The chart name becomes Margaret E. (Graves) Birkinbine (maiden name in parentheses, as Felinda (Johnson) Stephens is carried);",
                          "The chart name becomes Margaret E. (Graves) Birkenbine (maiden name in parentheses, as Felinda (Johnson) Stephens is carried; the married surname keeps the chart's 1880 spelling, as Nathaniel's card does);")
                for n in p47["notes"]]
json.dump(ps, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False); print("persons: ahn 47 ->", p47["name"])
