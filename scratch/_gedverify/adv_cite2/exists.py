import json,re
raw=open("scratch/_gedverify/_audited_59bd9eb.ged",encoding="utf-8").read().split("\n")
files=set(l[7:] for l in raw if l.startswith("2 FILE "))
print("SOUR records emitted in snapshot:", sum(1 for l in raw if re.match(r"^0 @S\d+@ SOUR$",l)))
pj={p["id"]:p for p in json.load(open("record/persons_joined.json",encoding="utf-8"))}
for t in ("P0087","P0085","P0086"):
    got=pj[t]["source_ids"]
    print(t,"source_ids",len(got),"present as SOUR records in the audited .ged:",sum(1 for s in got if s in files))
print("P0087 ids:", pj["P0087"]["source_ids"])
