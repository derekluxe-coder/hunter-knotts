import json, os
root=r'C:\users\derek\hunter-knotts'
S=json.load(open(os.path.join(root,'record','sources.json'),encoding='utf-8'))
by={s['id']:s for s in S}
print('== the 2 sources where .ged drops a REAL image path ==')
for i in ['fs:1804888-Q284-LY8Z-walker-murphy-1855-marriage-index','ancestry:60716-harry-stephens-1957-death']:
    s=by[i]; im=s['image']
    print(' id   :',i)
    print(' image:',im)
    for b in ['deploy/main','deploy/share','snap/main','.']:
        print('    exists under %-14s %s' % (b, os.path.exists(os.path.join(root,b,im))))
print()
print('== the 6 media/ FILE values that do not resolve under deploy/main ==')
miss=['media/census_1950_ed3442_sh24.jpg',
 'media/251_03161_fiche03_frame0015_deathindex_machine_finding_aid.jpg',
 'media/252_03161_fiche03_frame0016_deathindex_machine_finding_aid.jpg',
 'media/253_03161_fiche03_frame0017_deathindex_machine_finding_aid.jpg',
 'media/254_03161_fiche03_frame0018_deathindex_machine_finding_aid.jpg',
 'media/255_03161_fiche03_frame0022_deathindex_machine_finding_aid.jpg']
for m in miss:
    s=by.get(m)
    print(' %s' % m)
    print('    in sources.json: %s | on_server=%r | image_pending=%r | IMAGE_NOT_YET_CAPTURED=%r'
          % (s is not None, s and s.get('on_server'), s and s.get('image_pending'), s and s.get('IMAGE_NOT_YET_CAPTURED')))
print()
# how many sources total say on_server False
print('on_server==False count:', sum(1 for s in S if s.get('on_server') is False))
print('image_pending==True count:', sum(1 for s in S if s.get('image_pending') is True))
