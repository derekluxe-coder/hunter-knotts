# -*- coding: utf-8 -*-
import sys,warnings,traceback
P=r'record/hunter-knotts.ged'
print('=== python-gedcom 1.1.0 (strict=True) ===')
try:
    from gedcom.parser import Parser
    from gedcom.element.individual import IndividualElement
    g=Parser(); g.parse_file(P, strict=True)
    root=g.get_root_child_elements()
    print('OK  level-0 records:',len(root))
    inds=[e for e in root if isinstance(e,IndividualElement)]
    print('individuals:',len(inds))
    for e in inds:
        if e.get_pointer()=='@P0194@': print('  @P0194@ get_name() ->',e.get_name())
        if e.get_pointer()=='@P0127@': print('  @P0127@ get_name() ->',e.get_name())
        if e.get_pointer()=='@P0010@': print('  @P0010@ get_name() ->',e.get_name())
        if e.get_pointer()=='@P0175@': print('  @P0175@ get_name() ->',e.get_name())
except Exception as e:
    traceback.print_exc()
print()
print('=== ged4py 0.4.4 ===')
try:
    from ged4py.parser import GedcomReader
    from ged4py.date import DateValue
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        with GedcomReader(P) as r:
            n=0; f=0
            for rec in r.records0('INDI'): n+=1
            for rec in r.records0('FAM'): f+=1
            print('OK dialect',r.dialect,'INDI',n,'FAM',f)
        print('warnings:',len(w),[str(x.message)[:90] for x in w[:5]])
    import collections
    c=collections.Counter()
    for line in open(P,encoding='utf-8'):
        line=line.rstrip('\n')
        if line.startswith('2 DATE ') or line.startswith('1 DATE '):
            d=DateValue.parse(line.split(' ',2)[2]); c[type(d).__name__]+=1
    print('DateValue classes:',dict(c))
except Exception as e:
    traceback.print_exc()
print()
print('=== gedcompy 0.2.9 ===')
try:
    import gedcom as gc
    f=gc.parse(P)
    print('OK parsed')
    n=0; errs=[]
    for i in f.individuals:
        n+=1
        try: _=i.name
        except Exception as e: errs.append((getattr(i,'id',None),type(e).__name__,str(e)))
    print('individuals:',n,'name() failures:',len(errs),errs[:3])
except Exception as e:
    traceback.print_exc()
