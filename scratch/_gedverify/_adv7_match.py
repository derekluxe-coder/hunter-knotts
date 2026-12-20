from gedcom.parser import Parser
from gedcom.element.individual import IndividualElement
p=Parser(); p.parse_file('record/hunter-knotts.ged', False)
inds={e.get_pointer():e for e in p.get_root_child_elements() if isinstance(e,IndividualElement)}
for q in ('Knott','Knotts','^Knotts$','Sherry','^Sherry$'):
    hits=[k for k,e in inds.items() if e.surname_match(q)]
    print('surname_match(%-10r) -> %s'%(q,hits))
