P = r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
from ged4py.parser import GedcomReader
with GedcomReader(P) as g:
    for rec in g.records0("INDI"):
        if rec.xref_id == '@P0194@':
            n = rec.name
            print("first=", repr(n.first), "surname=", repr(n.surname), "maiden=", repr(n.maiden))
            print("format()=", repr(n.format()))
