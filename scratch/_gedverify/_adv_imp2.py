import sys
sys.stdout.reconfigure(encoding='utf-8')
G=r"C:\users\derek\hunter-knotts\record\hunter-knotts.ged"
from ged4py.parser import GedcomReader
from ged4py.date import DateValue
with GedcomReader(G) as r:
    for i in r.records0("INDI"):
        if i.xref_id in ("@P0151@","@P0152@","@P0081@"):
            for t in ("DEAT","BIRT"):
                d=i.sub_tag(t)
                if not d: continue
                dv=d.sub_tag_value("DATE")
                print(f"  {i.xref_id} {t}: {type(dv).__name__:20} display={str(dv)!r:16} key={dv.key()!r}")
