from ged4py.parser import GedcomReader
with GedcomReader(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged') as g:
    for i in g.records0("INDI"):
        if i.xref_id=='@P0194@':
            n=i.name
            print('ged4py 0.4.4  first=',repr(n.first),' surname=',repr(n.surname),' maiden=',repr(n.maiden))
            print('  format():',repr(n.format()))
