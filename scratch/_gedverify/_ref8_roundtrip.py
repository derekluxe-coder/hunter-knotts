# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from ged4py.parser import GedcomReader
P = r'C:\users\derek\hunter-knotts\scratch\_gedverify\_audited_59bd9eb.ged'
want = {'P0021','P0035','P0050','P0057','P0079','P0082','P0083','P0148','P0181','P0182','P0191',
        'P0175','P0176','P0044','P0045'}
with GedcomReader(P) as r:
    n=0
    for i in r.records0('INDI'):
        n+=1
        x = i.xref_id.strip('@')
        if x in want:
            nm = i.sub_tag('NAME')
            print(x, '| value=', repr(nm.value), '| first=', repr(i.name.first),
                  '| surname=', repr(i.name.surname), '| maiden=', repr(i.name.maiden))
    print('INDI parsed:', n)
