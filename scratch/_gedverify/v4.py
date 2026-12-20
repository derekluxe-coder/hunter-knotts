import io,sys,re
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
g=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
for i,l in enumerate(g,1):
    if l.startswith('1 NAME'):
        m=re.search(r'/([^/]*)/',l)
        s=m.group(1) if m else ''
        # flag surnames that are not plausible surnames
        if (not s) or s[0].islower() or any(c.isdigit() for c in s) or len(l)>60:
            print(i,l)
