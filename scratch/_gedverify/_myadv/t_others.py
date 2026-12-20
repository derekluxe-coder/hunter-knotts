P = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
print("=== python-gedcom 1.1.0 ===")
from gedcom.parser import Parser
from gedcom.element.individual import IndividualElement
p = Parser(); p.parse_file(P, strict=True)
for e in p.get_root_child_elements():
    if isinstance(e, IndividualElement) and e.get_pointer()=='@P0194@':
        print("  get_name() ->", e.get_name())
        print("  surname   ->", repr(e.get_surname()))
print("=== ged4py 0.4.4 ===")
from ged4py.parser import GedcomReader
with GedcomReader(P) as g:
    for rec in g.records0("INDI"):
        if rec.xref_id == '@P0194@':
            n = rec.name
            print("  first=", repr(n.first), " surname=", repr(n.surname), " maiden=", repr(n.maiden))
            print("  format() ->", repr(n.format()))
