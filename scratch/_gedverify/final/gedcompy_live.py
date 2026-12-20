import gedcom as gc, traceback
f=gc.parse(r'record/hunter-knotts.ged')
print('gedcompy parsed OK')
n=0;errs=[]
for i in f.individuals:
    n+=1
    try: _=i.name
    except Exception as e: errs.append((getattr(i,'id',None),type(e).__name__,str(e)))
print('individuals:',n,'name failures:',len(errs))
for e in errs: print('  FAIL',e)
for i in f.individuals:
    if getattr(i,'id',None) in ('@P0194@','@P0127@'):
        try: print(i.id, i.name)
        except Exception as e: print(i.id,'RAISES',type(e).__name__,e)
# round trip
orig=open(r'record/hunter-knotts.ged',encoding='utf-8').read()
rt='\n'.join(f.gedcom_lines())+'\n'
print('roundtrip identical:',rt==orig,'len',len(rt),len(orig))
