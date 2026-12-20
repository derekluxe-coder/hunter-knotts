import io,json,re
h = io.open("deploy/main/database.html", encoding="utf-8", errors="replace").read()
print("database.html bytes:", len(h))
pj = json.load(io.open("record/persons_joined.json", encoding="utf-8"))
tgt = [p for p in pj if p["id"] in ("P0087","P0085","P0044")]
for p in tgt:
    nm = p["name"]
    print("---", p["id"], nm, "source_ids:", len(p["source_ids"]))
    i = h.find(nm.split()[0])
    print("   name appears in database.html:", nm in h or nm.replace('"','&quot;') in h)
# do any of Jacob Bruenner's source file names appear in the html?
srcs = json.load(io.open("record/sources.json", encoding="utf-8"))
sid2 = {s["id"]: s for s in srcs} if isinstance(srcs, list) else srcs
p87 = [p for p in pj if p["id"]=="P0087"][0]
hit = sum(1 for s in p87["source_ids"] if s in h)
print("P0087 source_ids literally present in deploy/main/database.html:", hit, "of", len(p87["source_ids"]))
