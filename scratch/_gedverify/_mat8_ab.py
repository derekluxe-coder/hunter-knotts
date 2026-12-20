# -*- coding: utf-8 -*-
import io, os
SRC='scratch/_gedverify/_audited_59bd9eb.ged'
AB ='scratch/_gedverify/_mat8_withform.ged'
src=io.open(SRC,encoding='utf-8').read().split('\n')
out=[]
for l in src:
    out.append(l)
    if l.startswith('2 FILE '):
        v=l[7:]
        base=v.rsplit('/',1)[-1]
        ext=base.rsplit('.',1)[-1].lower() if '.' in base else 'jpg'  # invented for the 27
        out.append('3 FORM '+ext)
io.open(AB,'w',encoding='utf-8',newline='').write('\n'.join(out))
print("wrote A/B copy with %d FORM lines added" % sum(1 for l in out if l.startswith('3 FORM')))

def extract(path):
    from ged4py.parser import GedcomReader
    res=[]
    with GedcomReader(path) as r:
        for rec in r.records0():
            xref=rec.xref_id
            for sub in rec.sub_records:
                if sub.tag=='OBJE':
                    for s2 in sub.sub_records:
                        if s2.tag=='FILE':
                            res.append((xref,s2.value))
    return res
a=extract(SRC); b=extract(AB)
print("ged4py media links WITHOUT form: %d" % len(a))
print("ged4py media links WITH    form: %d" % len(b))
print("identical (xref,file) pairs    : %s" % (a==b))

from gedcom.parser import Parser
def pg(path):
    p=Parser(); p.parse_file(path, False)
    n=0
    def walk(e):
        nonlocal n
        if e.get_tag()=='FILE': n+=1
        for c in e.get_child_elements(): walk(c)
    for e in p.get_root_child_elements(): walk(e)
    return n
print("python-gedcom FILE count without/with FORM: %d / %d" % (pg(SRC), pg(AB)))
