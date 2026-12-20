import json,re
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
L=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
husb=set(re.findall(r'^1 HUSB @(\S+)@',"\n".join(L),re.M))
wife=set(re.findall(r'^1 WIFE @(\S+)@',"\n".join(L),re.M))
parity=[p for p in P if not p.get('living') and p.get('ahn') and (p['ahn'][0]>1 or p['ahn']==[1])]
m=[p for p in parity if p['ahn']==[1] or p['ahn'][0]%2==0]
f=[p for p in parity if p['ahn']!=[1] and p['ahn'][0]%2==1]
agree=sum(1 for p in m if p['id'] in husb)+sum(1 for p in f if p['id'] in wife)
contra=sum(1 for p in m if p['id'] in wife)+sum(1 for p in f if p['id'] in husb)
neither=sum(1 for p in parity if p['id'] not in husb and p['id'] not in wife)
print('parity-assigned people:',len(parity))
print('  also named by 1 HUSB/1 WIFE in a FAM, consistent with the SEX value:',agree)
print('  named by HUSB/WIFE contradicting the SEX value                     :',contra)
print('  in no FAM as a spouse (SEX is the only sex assertion for them)     :',neither)
