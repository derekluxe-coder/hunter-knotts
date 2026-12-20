#!/usr/bin/env python3
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
R = r"C:\users\derek\hunter-knotts"
events  = json.load(open(R+r"\record\events.json", encoding="utf-8"))
E={e["event_id"]:e for e in events}
for eid in ("E0043","E0060","E0061","E0062","E0071","E0208","E0181","E0182","E0185","E0187","E0190","E0020","E0102"):
    e=E[eid]
    print("-----",eid,e.get("type"),"person_name=",repr(e.get("person_name")),"person_id=",e.get("person_id"),"person_ahn=",e.get("person_ahn"))
    print("   parents:", e.get("parents"))
    print("   quote  :", repr((e.get("quote") or "")[:400]))
    n=e.get("note")
    if n: print("   note   :", repr(n[:300]))
