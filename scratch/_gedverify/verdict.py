import os, re, json, fitz
ROOT = r"C:\users\derek\hunter-knotts"
G = os.path.join(ROOT,"scratch","_gedverify","audited.ged")   # == git 8b5437c4, md5 59bd9ebf
L = open(G, encoding="utf-8").read().split("\n")[:-1]
files = [(i+1, l[7:]) for i,l in enumerate(L) if l.startswith("2 FILE ")]
nonpath = [(n,v) for n,v in files if not v.startswith("media/")]

print("A. FINDING'S COUNTS ---------------------------------------")
print("   FILE values:", len(files), "| non-media/ values:", len(nonpath), "(finding says 27)")

print("\nB. DOES 5.5.1 REQUIRE A REGISTERED URI SCHEME? ------------")
spec = fitz.open(r"C:\Users\derek\.claude\projects\C--users-derek-hunter-knotts\c491f378-7ae0-45c9-b7af-7c28bbc1da56\tool-results\webfetch-1789961498801-s9zoni.pdf")
full = "\n".join(spec[i].get_text() for i in range(spec.page_count))
j = full.find("MULTIMEDIA_FILE_REFERENCE:=")
print("   spec p.54 primitive, VERBATIM:")
print("   " + full[j:j+230].replace("\n","\n   "))
for pat in ("URI","RFC","IANA","URL","http://","scheme"):
    hits = [full[m.start()-10:m.start()+10].replace("\n"," ") for m in re.finditer(re.escape(pat), full)]
    print(f"   '{pat}' occurrences in whole 5.5.1 spec: {len(hits)}  {hits[:4]}")

print("\nC. THE 6 'FILES THAT DO NOT EXIST' ------------------------")
idx = {}
for dp,dn,fn in os.walk(ROOT):
    if os.sep+".git" in dp: continue
    for f in fn: idx.setdefault(f,[]).append(os.path.relpath(dp,ROOT))
unres = [(n,v) for n,v in files if v.startswith("media/")
         and not os.path.exists(os.path.join(ROOT,"deploy/main",v))]
for n,v in unres:
    print(f"   line {n}: {os.path.basename(v)[:46]:46s} -> {idx.get(os.path.basename(v),'NOWHERE')}")

print("\nD. WHAT THE 27 ACTUALLY ARE (record/sources.json) ---------")
S = json.load(open(os.path.join(ROOT,"record","sources.json"),encoding="utf-8"))
if isinstance(S,dict): S=S.get("sources",S)
byid={s["id"]:s for s in S}
print("   of the 27, how many have image==None AND on_server==False:",
      sum(1 for n,v in nonpath if byid[v].get("image") is None and byid[v].get("on_server") is False))
print("   of the 27, how many carry a full TITL citation in the .ged:",
      sum(1 for n,v in nonpath if any(L[k].startswith('1 TITL ') for k in range(n-3,n-1))))

print("\nE. THE SPEC VIOLATION THIS FINDING MISSED -----------------")
print("   grammar: +1 FILE {1:M} / +2 FORM <MULTIMEDIA_FORMAT> {1:1}  <-- FORM is MANDATORY")
print("   '1 OBJE' blocks:", sum(1 for l in L if l=="1 OBJE"),
      "| subordinate '3 FORM' lines:", sum(1 for l in L if l.startswith("3 FORM")))
ln=[len(v) for n,v in files]
print("   {Size=1:30} cap: values over 30 chars:", sum(1 for x in ln if x>30), "of", len(ln), "| max len", max(ln))
