# -*- coding: utf-8 -*-
import json, os
REC = os.path.join(r"C:\Users\derek\hunter-knotts", "record")
ev = json.load(open(os.path.join(REC, "events.json"), encoding="utf-8"))
for e in ev:
    if e["event_id"] == "E0311":
        b = e["quote"]
        e["quote"] = b.replace("FATHER Full Name Elmer L. Kilgore",
                               "FATHER Full Name El[m/n]er L. Kilgore [given name disputed on that document]")
        print("E0311 quote fixed:", b != e["quote"])
json.dump(ev, open(os.path.join(REC, "events.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
