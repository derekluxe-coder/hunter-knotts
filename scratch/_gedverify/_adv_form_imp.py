import sys,traceback
p=r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged'
# 1) ged4py
try:
    from ged4py import GedcomReader
    n=0; objs=0
    with GedcomReader(p) as r:
        for rec in r.records0('SOUR'):
            n+=1
            for sub in rec.sub_records:
                if sub.tag=='OBJE':
                    objs+=1
                    f=[s.value for s in sub.sub_records if s.tag=='FILE']
                    fm=[s.value for s in sub.sub_records if s.tag=='FORM']
                    if objs<=2: print('  ged4py OBJE FILE=',f,'FORM=',fm)
    print('ged4py: OK, SOUR=%d OBJE=%d  (no exception)'%(n,objs))
except Exception as e:
    print('ged4py RAISED:',type(e).__name__,e); traceback.print_exc()
