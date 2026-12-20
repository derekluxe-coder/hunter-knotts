from gedcom.parser import Parser
from gedcom.element.individual import IndividualElement
p=Parser(); p.parse_file(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged', strict=True)
for e in p.get_root_child_elements():
    if isinstance(e, IndividualElement) and e.get_pointer()=='@P0194@':
        print('python-gedcom 1.1.0 get_name():', e.get_name())
        print('  surname only:', repr(e.get_name()[1]))
