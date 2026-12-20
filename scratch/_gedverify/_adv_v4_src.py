import json, os
root=r'C:\users\derek\hunter-knotts'
S=json.load(open(os.path.join(root,'record','sources.json'),encoding='utf-8'))
nonpath=[s for s in S if not s['id'].startswith('media/')]
print('sources whose id is NOT a media/ path:', len(nonpath))
print()
for s in nonpath[:8]:
    print('id   :', s['id'])
    print('image:', repr(s.get('image')))
    print('thumb:', repr(s.get('thumb')))
    print('onsrv:', repr(s.get('on_server')), '| img_pending:', repr(s.get('image_pending')))
    print('---')
# does image differ from id anywhere?
diff=[s for s in S if s.get('image') and s['image']!=s['id']]
print('sources where image != id:', len(diff))
for s in diff[:10]: print('   id=%r  image=%r' % (s['id'], s['image']))
