import sys, traceback
import gedcom
P = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
print("STEP 1: parse whole file")
try:
    g = gedcom.parse(P)
    print("  parse_file: OK, no exception")
except Exception as e:
    print("  parse_file: RAISED", type(e).__name__, e); traceback.print_exc(); sys.exit()
inds = list(g.individuals)
print("  individuals parsed:", len(inds))
print("STEP 2: iterate .name on EVERY individual")
crash=[]
for i in inds:
    try:
        n = i.name
    except Exception as e:
        crash.append((i.id, type(e).__name__, str(e)))
print("  .name crashes:", len(crash))
for c in crash: print("   ", c)
print("STEP 3: raw NAME value for @P0194@")
for i in inds:
    if i.id == '@P0194@':
        print("  raw:", [e.value for e in i.get_list("NAME")])
