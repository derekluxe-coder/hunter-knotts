import re,json,os
for cand in ['out/index.html','deploy/main/index.html','record/index.html','deploy/share/index.html']:
    if os.path.exists(cand):
        h=open(cand,encoding='utf-8').read()
        print(cand,'bytes',len(h),' th-thumbnails:',h.count('class="th"'),' ev-figures:',h.count('class="ev"'))
