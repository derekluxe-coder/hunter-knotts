import json
d=json.load(open('dna/ftdna/matches_20260904.json',encoding='utf-8'))
rows=d['matches']
def nm(r):
    return " ".join(str(r.get(k) or "") for k in ("firstName","middleName","lastName")).split()
targets=[("Goble",55,28),("Joyce","Biby",33,24),("Biby",31,25),
         ("Mingo",17),("Ryland",23),("Rutledge",9)]
for tok in ("Goble","Biby","Mingo","Ryland","Rutledge"):
    hits=[r for r in rows if tok.lower() in " ".join(nm(r)).lower()]
    print("== token",tok,"-> ",len(hits),"rows by NAME")
    for r in hits:
        print("   name=%-28s sharedDna=%-7s longestBlock=%-6s range=%s" % (
            " ".join(nm(r)), r.get("sharedDna"), r.get("longestBlock"), r.get("relationshipRange")))
