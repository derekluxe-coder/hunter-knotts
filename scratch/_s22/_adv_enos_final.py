import json, io, collections

d = json.load(io.open("scratch/_s22/_adv_enos_delaware_jones.json", encoding="utf-8"))
docs = d["response"]["docs"]
print("Delaware Veterans' Graves, cemetery:Jones  numFound =", d["response"]["numFound"], " returned", len(docs))
c = collections.Counter((x.get("cemetery"), x.get("township")) for x in docs)
for k, v in sorted(c.items(), key=lambda t: -t[1]):
    print("   cemetery=%-20s township=%-14s n=%d" % (k[0], k[1], v))

print()
print("Surnames in that cemetery that also appear in our chart:")
watch = ["BRUNTON", "GARNER", "BLACK", "HUTSON", "KNOTTS", "MOORE", "LANE", "HUNTER"]
for x in docs:
    nf = x.get("nameFull", "") or ""
    for w in watch:
        if w in nf.upper():
            print("   %-32s d=%-24s twp=%-14s cem=%s" % (nf, x.get("dateofDeath"), x.get("township"), x.get("cemetery")))

print()
persons = json.load(io.open("record/persons.json", encoding="utf-8"))
pl = persons.get("persons", persons) if isinstance(persons, dict) else persons
for p in (pl if isinstance(pl, list) else pl.values()):
    nm = (p.get("name") or "")
    if any(s in nm for s in ["Noah", "Brunton", "Garner", "Black"]):
        print("   CHART ahn=%s  %-28s  %s" % (p.get("ahn"), nm, p.get("life_string")))
