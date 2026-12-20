import json
P='record/hunter-knotts.ged'
print("### ged4py ###")
try:
    from ged4py.parser import GedcomReader
    with GedcomReader(P) as r:
        for ind in r.records0("INDI"):
            if ind.xref_id in ('@P0196@','@P0193@','@P0044@','@P0045@','@P0024@'):
                n=ind.name
                print(' ',ind.xref_id,'| format:',n.format(),'| given:',repr(n.given),'| surname:',repr(n.surname),'| maiden:',repr(getattr(n,'maiden',None)))
except Exception as e:
    print('  ERR',type(e).__name__,e)
print("### python-gedcom ###")
try:
    from gedcom.parser import Parser
    from gedcom.element.individual import IndividualElement
    p=Parser(); p.parse_file(P, False)
    for e in p.get_root_child_elements():
        if isinstance(e,IndividualElement) and e.get_pointer() in ('@P0196@','@P0193@','@P0044@','@P0045@','@P0024@'):
            print(' ',e.get_pointer(),'| get_name():',e.get_name(),'| surname_match Sherry:',e.surname_match('Sherry'),'| surname_match "[Sherry?]":',e.surname_match(r'\[Sherry\?\]'))
except Exception as e:
    print('  ERR',type(e).__name__,e)
print("### gedcompy ###")
try:
    import gedcom as gc
    f=gc.parse(P)
    for ind in f.individuals:
        if ind.id in ('@P0196@','@P0193@','@P0044@','@P0045@','@P0024@'):
            print(' ',ind.id,'| name:',ind.name)
except Exception as e:
    print('  ERR',type(e).__name__,e)
