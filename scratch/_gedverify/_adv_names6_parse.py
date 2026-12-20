# -*- coding: utf-8 -*-
from ged4py import GedcomReader
from collections import defaultdict
import io,sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
idx=defaultdict(list)
targets={'P0115','P0155','P0156','P0160','P0164'}
with GedcomReader('_adv_names6_copy.ged') as g:
    for i in g.records0('INDI'):
        nm=i.sub_tag('NAME'); xref=i.xref_id.strip('@')
        v = nm.value if nm else ()
        giv = v[0] if len(v)>0 else None
        sur = v[1] if len(v)>1 else None
        idx[sur].append(xref)
        if xref in targets:
            print('%-6s tuple=%r  -> GIVEN=%r  SURNAME=%r' % (xref, v, giv, sur))
print()
for s in ('Humprechtshausen','elder','shepherd','Brünner','Werb'):
    print('surname index %-18r -> %d records: %s' % (s, len(idx.get(s,[])), idx.get(s,[])))
