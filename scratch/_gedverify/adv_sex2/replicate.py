import json, re, os
REC = r"C:\users\derek\hunter-knotts\record"
persons = json.load(open(os.path.join(REC,"persons_joined.json"), encoding="utf-8"))
events  = json.load(open(os.path.join(REC,"events.json"), encoding="utf-8"))
print("persons(joined):", len(persons), " events:", len(events))

# --- claim 1: _given == last token before first comma == ged_name surname token
def ged_surn(n):
    t=(n or "").split()
    return t[-1] if len(t)>1 else n
n_multi=0; n_eq=0; mism=[]
withcomma=[]
for p in persons:
    nm=p["name"]
    g = nm.split(",")[0].split()[-1] if nm else ""
    if "," in nm: withcomma.append(nm)
    if len(nm.split())>1:
        n_multi+=1
        if g==ged_surn(nm): n_eq+=1
        else: mism.append((nm,g,ged_surn(nm)))
print("names containing a comma:", len(withcomma), withcomma[:5])
print("multi-token names:", n_multi, " _given == ged_name SURN token:", n_eq)
print("mismatches:", mism[:10])
single=[p["name"] for p in persons if len(p["name"].split())==1]
print("single-token names:", len(single), single[:10])
