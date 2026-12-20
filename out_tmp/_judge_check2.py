import json, io
R = r"C:/users/derek/hunter-knotts/record/"
pp = json.load(io.open(R + "persons.json", encoding="utf-8"))
if isinstance(pp, dict):
    pp = pp.get("persons", pp)
print("type:", type(pp).__name__, "| n:", len(pp))
k0 = sorted(pp[0].keys()) if isinstance(pp, list) else None
print("keys of first row:", k0)
for p in (pp if isinstance(pp, list) else []):
    a = p.get("ahn") or p.get("ahnentafel") or p.get("slot")
    try:
        a = int(a)
    except Exception:
        continue
    if a in (48, 49, 98, 99):
        print(" ahn", a, "|", str(p.get("name") or p.get("display_name"))[:32],
              "| conf:", p.get("confidence"), "| tier:", p.get("tier"))
