import gedcom
p = gedcom.parse(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged')
crash=[]; ok=0
for i in p.individuals:
    try:
        i.name; ok+=1
    except Exception as e:
        crash.append((i.id, [t.value for t in i.child_elements if t.tag=='NAME'], type(e).__name__, str(e)))
print('ok:', ok, 'crashes:', len(crash))
for c in crash: print(c)
