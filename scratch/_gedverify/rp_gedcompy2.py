import traceback
import gedcom as gedcompy
GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
f = gedcompy.parse(GED)
for i in f.individuals:
    try:
        i.name
    except Exception as e:
        raw = [c.value for c in i.child_elements if c.tag == "NAME"]
        print("CRASH on", i.id, "NAME value(s):", raw, "->", type(e).__name__, e)
        traceback.print_exc()
# round trip using gedcompy's own serializer
out = r"C:\users\derek\hunter-knotts\scratch\_gedverify\roundtrip_gedcompy.ged"
with open(out, "w", encoding="utf-8", newline="\n") as fh:
    for line in f.gedcom_lines():
        fh.write(line + "\n")
print("round-trip written to", out)
