import sys
G=r'C:\users\derek\hunter-knotts\scratch\_gedverify\_audited_59bd9eb.ged'
print('--- ged4py ---')
try:
    from ged4py import GedcomReader
    n=f=s=0
    with GedcomReader(G) as r:
        for rec in r.records0():
            if rec.tag=='INDI': n+=1
            elif rec.tag=='FAM': f+=1
            elif rec.tag=='SOUR': s+=1
    print(f'  PARSED OK  INDI={n} FAM={f} SOUR={s}')
except Exception as e:
    print('  FAILED:',type(e).__name__,e)
print('--- python-gedcom ---')
try:
    from gedcom.parser import Parser
    p=Parser(); p.parse_file(G, False)
    els=p.get_element_list()
    from gedcom.element.individual import IndividualElement
    ind=[e for e in els if isinstance(e,IndividualElement)]
    print(f'  PARSED OK  elements={len(els)} INDI={len(ind)}')
except Exception as e:
    print('  FAILED:',type(e).__name__,e)
print('--- gedcompy ---')
try:
    import gedcom as gc
    g=gc.parse(G)
    print('  PARSED OK  INDI=',len(list(g.individuals)),' FAM=',len(list(g.families)))
except Exception as e:
    print('  FAILED:',type(e).__name__,e)
