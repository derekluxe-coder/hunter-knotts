import sys
sys.stdout.reconfigure(encoding='utf-8')
G=r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
print("=== ged4py on the REAL file, P0151/P0152 DEAT ===")
from ged4py.parser import GedcomReader
from ged4py.date import DateValue
with GedcomReader(G) as r:
    for i in r.records0("INDI"):
        if i.xref_id in ("@P0151@","@P0152@"):
            d=i.sub_tag("DEAT")
            dv=d.sub_tag_value("DATE")
            print(" ",i.xref_id,"raw DATE =",repr(dv))
            p=DateValue.parse(dv)
            print("      parsed:",type(p).__name__,"| display:",str(p),"| sort key:",p.key())
