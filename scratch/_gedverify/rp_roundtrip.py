import difflib, io
from gedcom.parser import Parser
GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
OUT = r"C:\users\derek\hunter-knotts\scratch\_gedverify\roundtrip_pythongedcom.ged"
p = Parser()
p.parse_file(GED, strict=True)
buf = io.StringIO()
p.save_gedcom(buf)
s = buf.getvalue()
with open(OUT, "w", encoding="utf-8", newline="") as fh:
    fh.write(s)
orig = open(GED, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
rt = s.replace("\r\n", "\n").split("\n")
while orig and orig[-1] == "": orig.pop()
while rt and rt[-1] == "": rt.pop()
print("orig lines:", len(orig), " round-trip lines:", len(rt))
d = [l for l in difflib.unified_diff(orig, rt, "original", "roundtrip", lineterm="", n=0)]
print("diff line count:", len(d))
for l in d[:60]:
    print(l[:220])
