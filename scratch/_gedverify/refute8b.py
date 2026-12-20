import json, os

s = json.load(open('record/sources.json', encoding='utf-8'))
bad = [x for x in s if (not x.get('image')) or (not x.get('on_server'))]
print('count image-falsy-or-not-on-server:', len(bad))
nonmedia = [x for x in bad if not x['id'].lower().endswith(('.jpg', '.jpeg', '.png', '.pdf', '.tif', '.tiff', '.gif'))]
print('count of those whose id is NOT a filename-looking value:', len(nonmedia))
for x in bad:
    exists = any(os.path.exists(os.path.join(root, x['id']))
                 for root in ('.', 'deploy/main', 'deploy/share', 'snap/main', 'out'))
    print('  %-62s image=%-5s on_server=%-5s file_on_disk=%s'
          % (x['id'][:62], bool(x.get('image')), bool(x.get('on_server')), exists))
print()
print("'prose:card-narrative' is an id in sources.json:",
      'prose:card-narrative' in [x['id'] for x in s])
pref = {}
for x in bad:
    p = x['id'].split(':')[0] if ':' in x['id'] and not x['id'].startswith('media/') else 'media/ path'
    pref[p] = pref.get(p, 0) + 1
print('prefix breakdown of the 31:', pref)
