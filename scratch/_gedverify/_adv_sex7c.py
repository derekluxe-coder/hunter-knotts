# -*- coding: utf-8 -*-
import json,re,sys
sys.stdout.reconfigure(encoding="utf-8")
src=json.load(open("record/sources.json",encoding="utf-8"))
ev=json.load(open("record/events.json",encoding="utf-8"))
persons=json.load(open("record/persons_joined.json",encoding="utf-8"))
byid={p["id"]:p for p in persons}
sd={s["id"]:s for s in src}
T=["P0143","P0144","P0157","P0163","P0175","P0176"]
print("### Registered sources that NAME each tier-3 person (sources.json .people basis)")
for pid in T:
    p=byid[pid]
    named=[]
    for s in src:
        for e in (s.get("people") or []):
            if e.get("id")==pid: named.append((s["id"],e.get("basis")))
    print(f"\n{pid}  {p['name']}")
    for sid,basis in named:
        s=sd[sid]
        txt=(s.get("transcription") or "") + " || " + (s.get("caption") or "")
        print(f"   SOURCE {sid}  basis={basis}")
        # sex-marked words in the transcribed/read-out text
        marks=[]
        for w in ["nata","natae","née","nee ","filia","Virgo","Virgine","pudica","widow","she","Mrs.","sisters","daughter","wife"]:
            if re.search(r"\b"+re.escape(w),txt,re.I): marks.append(w)
        print(f"      female-marked words present: {marks}")
print("\n### GED SEX substructure check: any level-2 line under a SEX line?")
L=open("record/hunter-knotts.ged",encoding="utf-8").read().split("\n")
bad=[(i+1,L[i],L[i+1]) for i in range(len(L)-1) if L[i].startswith("1 SEX ") and L[i+1].startswith("2 ")]
print("SEX lines:",sum(1 for x in L if x.startswith("1 SEX ")),"  SEX lines with a level-2 child:",len(bad))
print("distinct SEX values:",sorted({x[6:] for x in L if x.startswith("1 SEX ")}))
