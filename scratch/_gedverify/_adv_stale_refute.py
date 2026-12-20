import json,re,hashlib,sys
paths=['record/hunter-knotts.ged','out/hunter-knotts.ged',
       'deploy/main/record/hunter-knotts.ged','deploy/share/record/hunter-knotts.ged']
srcs=json.load(open('record/sources.json',encoding='utf-8'))
sids=[s['id'] for s in srcs]
print('record/sources.json  : %d entries, %d unique ids'%(len(srcs),len(set(sids))))
for p in paths:
    b=open(p,'rb').read(); t=b.decode('utf-8-sig')
    sour=re.findall(r'^0 @(S\d+)@ SOUR\s*$',t,re.M)
    files=re.findall(r'^2 FILE (.*)$',t,re.M)
    print('%-38s md5=%s bytes=%d lines=%d  0-level SOUR=%d  2 FILE=%d'%(
        p,hashlib.md5(b).hexdigest(),len(b),len(t.splitlines()),len(sour),len(files)))
t=open(paths[0],encoding='utf-8-sig').read()
files=set(re.findall(r'^2 FILE (.*)$',t,re.M))
# build.py emits FILE = image if present else id
want=set((s.get('image') or s['id']) for s in srcs)
print('in sources.json, NOT in the .ged:',sorted(want-files))
print('in the .ged, not in sources.json:',sorted(files-want))
print("394_Mechenried ... BAEUMLEIN_baptism.jpg present in .ged:",
      'media/394_Mechenried_baptisms_folio18-19_1752_SIGISMUND_BAEUMLEIN_baptism.jpg' in files)
for i,l in enumerate(t.splitlines(),1):
    if '394_Mechenried' in l or l=='0 @S300@ SOUR': print('  line %d: %s'%(i,l[:110]))
# GEDCOM 5.5.1 pointer integrity: every @Sn@ pointer used must resolve to a record
defined=set(re.findall(r'^0 @(S\d+)@ SOUR\s*$',t,re.M))
used=set(re.findall(r'@(S\d+)@',t))-defined
print('dangling SOUR pointers (used but not defined):',sorted(x for x in re.findall(r'^\d SOUR @(S\d+)@',t,re.M) if x not in defined))
