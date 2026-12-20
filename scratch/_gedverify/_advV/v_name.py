GED = r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
print("=== python-gedcom 1.1.0 (strict) ===")
from gedcom.parser import Parser
from gedcom.element.individual import IndividualElement
p = Parser(); p.parse_file(GED, strict=True)
for e in p.get_root_child_elements():
    if isinstance(e, IndividualElement) and e.get_pointer() == '@P0194@':
        print(e.get_pointer(), '-> get_name()', e.get_name())
print()
print("=== ged4py 0.4.4 ===")
from ged4py.parser import GedcomReader
with GedcomReader(GED) as g:
    for rec in g.records0("INDI"):
        if rec.xref_id == '@P0194@':
            n = rec.sub_tag("NAME")
            print(rec.xref_id, "value=", repr(n.value))
            print("  first=", repr(rec.name.first), " surname=", repr(rec.name.surname), " maiden=", repr(rec.name.maiden))
            print("  format(default)=", repr(rec.name.format()))
