import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
R=r"C:\users\derek\hunter-knotts\record"
pj=json.load(open(R+r"\persons_joined.json",encoding="utf-8"))
ev=json.load(open(R+r"\events.json",encoding="utf-8"))
print("names whose _given is EMPTY (would make pattern bare 'in\b' and match anything):",
      sum(1 for p in pj if (p.get("name") or "") and not (p["name"].split(",")[0].split() or [""])[-1]))
print()
print("which tier settles the 7 (tier4 = the unescaped regex):")
for p in pj:
    if p.get("id") not in ("P0010","P0044","P0045","P0175","P0176","P0193","P0196"): continue
    t=None
    if p["ahn"] and p["ahn"][0]>1: t="1-ahn-parity"
    elif p["ahn"]==[1]: t="1-root"
    if not t:
        for e in ev:
            if e.get("type")!="parentage": continue
            pr=e.get("parents") or []
            if len(pr)==2 and p["name"] in pr: t="2-parentage"; break
    if not t and ("née" in p["name"] or "nee " in p["name"]): t="3-nee"
    if not t: t="4-REGEX (the finding's path)"
    print("   %-6s %-32r ahn=%-8s tier=%s"%(p["id"],p["name"],p["ahn"],t))
print()
print("how many of all 167 reach tier 4 at all:",
      sum(1 for p in pj if not p["ahn"] and "née" not in p["name"] and "nee " not in p["name"]),
      "(upper bound, before the parentage tier)")
