import json,re
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
n=sum(1 for p in pj if p.get('marriage'))
print('persons_joined records with a computed best MARRIAGE fact:', n)
print('...and build.py emits MARR:', 'MARR' in open('build.py',encoding='utf-8').read())
ged=open('record/hunter-knotts.ged',encoding='utf-8').read()
print('MARR occurrences anywhere in .ged:', ged.count('MARR'))
fam=re.findall(r'^0 @(F\d+)@ FAM$', ged, re.M)
print('FAM records:', len(fam))
# how many FAM have both HUSB and WIFE (a couple that a MARR would attach to)
blocks=re.split(r'(?m)^0 ', ged)
both=0
for b in blocks:
    if b.startswith('@F') and '\n1 HUSB ' in '\n'+b and '\n1 WIFE ' in '\n'+b: both+=1
print('FAM with both HUSB and WIFE:', both)
# sample lines
for i,l in enumerate(open('record/hunter-knotts.ged',encoding='utf-8').read().splitlines(),1):
    if re.match(r'^0 @F000[1-3]@ FAM',l) or (1 and False): print(i,l)
