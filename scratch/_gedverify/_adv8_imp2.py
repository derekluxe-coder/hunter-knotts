from ged4py import GedcomReader
P='record/hunter-knotts.ged'
kept=0; vals=[]
with GedcomReader(P) as r:
    for rec in r.records0():
        for s in (rec.sub_records or []):
            if s.tag=='OBJE':
                fs=[x for x in (s.sub_records or []) if x.tag=='FILE']
                forms=[x for x in (s.sub_records or []) if x.tag=='FORM']
                if fs: kept+=1; vals.append(fs[0].value)
                if forms: print('unexpected +1 FORM', forms)
print('OBJE links whose FILE value survived import:',kept)
print('sample values:',vals[:3])
