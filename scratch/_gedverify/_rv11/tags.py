import re,collections
tags=collections.Counter()
for i,l in enumerate(open('record/hunter-knotts.ged',encoding='utf-8'),1):
    m=re.match(r'^(\d+) (?:@[^@]+@ )?(\w+)',l)
    if m: tags[(int(m.group(1)),m.group(2))]+=1
print('NOTE tag occurrences at any level:',[ (k,v) for k,v in tags.items() if k[1]=='NOTE'])
print('total distinct tags:',len(tags))
print(sorted(tags.items()))
