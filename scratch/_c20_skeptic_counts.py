import re
h=open('deploy/main/index.html',encoding='utf-8').read()
for pat in [r'127', r'128', r'129', r'\b1\d\d (?:people|persons|cards|ancestors)']:
    ms=[(h[:m.start()].count('\n')+1, h[max(0,m.start()-90):m.start()+60].replace('\n',' | ')) for m in re.finditer(pat,h)]
    print('---',pat,len(ms))
    for ln,ctx in ms[:12]: print('   line',ln,':',ctx)
