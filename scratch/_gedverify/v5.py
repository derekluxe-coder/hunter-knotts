import io,sys,json
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
g=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
# every record referencing P0096 / F0056
for i,l in enumerate(g,1):
    if 'P0096' in l or 'F0056' in l: print(i,l)
print('--- P0083 record ---')
cap=False
for i,l in enumerate(g,1):
    if l.startswith('0 @P0083@'): cap=True
    elif l.startswith('0 ') and cap: break
    if cap: print(i,l)
