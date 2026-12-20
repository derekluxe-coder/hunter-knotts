import traceback, gedcom
p = gedcom.parse(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged')
n=0
for i in p.individuals:
    n+=1
    try:
        nm = i.name
    except Exception as e:
        print('CRASH on', i.id, 'raw NAME:', [t.value for t in i.child_elements if t.tag=='NAME'])
        traceback.print_exc()
        break
print('individuals seen:', n)
