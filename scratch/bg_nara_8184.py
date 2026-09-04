"""bg_nara_8184.py — background fetcher: NARA catalog W.8184 (Neilly Bybee,
NAID 54133232). Free, no login. Pulls the object list, identifies pages not
already saved (saved: 00284-00288, 00292, 00295, 00296, 00300, 00302, 00306),
and downloads the priority pages (the Sims/Hargrove affidavit = catalog
images 33-34) plus crowd transcriptions.

Writes: scratch/nara_8184/<page>.jpg and scratch/nara_8184/index.json
"""
import json, os, re, sys, time
import urllib.request

OUT = 'scratch/nara_8184'
os.makedirs(OUT, exist_ok=True)
NAID = '54133232'
HDRS = {'User-Agent': 'Mozilla/5.0 (research; hunter-knotts record)',
        'Accept': 'application/json, text/html, */*'}

def get(url, timeout=90, binary=False):
    req = urllib.request.Request(url, headers=HDRS)
    data = urllib.request.urlopen(req, timeout=timeout).read()
    return data if binary else data.decode('utf-8', 'replace')

def main():
    # 1. object list from the catalog API
    idx_path = os.path.join(OUT, 'index.json')
    try:
        api = None
        for endpoint in [
            'https://catalog.archives.gov/OpaAPI/v1/naids/%s/objects' % NAID,
            'https://catalog.archives.gov/OpaAPI/iapi/v1/naids/%s/objects' % NAID,
        ]:
            try:
                api = get(endpoint)
                if api.lstrip()[:1] in '[{':
                    break
                api = None
            except Exception:
                continue
        if not api:
            raise RuntimeError('no endpoint returned JSON')
        open(os.path.join(OUT, 'objects_api.json'), 'w').write(api)
        payload = json.loads(api)
        objs = payload.get('body', {}).get('objects', [])
        rows = []
        for o in objs:
            row = {'n': o.get('itemIndex') or o.get('index'), 'id': o.get('objectId'),
                   'desc': (o.get('description') or '')[:80]}
            rows.append(row)
        json.dump(rows, open(idx_path, 'w'), indent=1)
        print('objects listed:', len(rows))
        for r in rows[:8]:
            print(' ', r)
    except Exception as e:
        print('API FAILED:', repr(e)[:200])
        rows = json.load(open(idx_path)) if os.path.exists(idx_path) else []
        print('falling back to saved index:', len(rows))

    # 2. priority: images 33 and 34 (the affidavit) — try media endpoint patterns
    saved = {'00284', '00285', '00286', '00287', '00288', '00292', '00295',
             '00296', '00300', '00302', '00306'}
    for r in rows:
        n = r.get('n')
        oid = r.get('id')
        if n in (33, 34, '33', '34'):
            for pattern in [
                'https://catalog.archives.gov/OpaAPI/media/%s/%s/ftpx-screen.jpg' % (NAID, oid),
                'https://catalog.archives.gov/OpaAPI/media/%s/%s.jpg' % (NAID, oid),
            ]:
                try:
                    data = get(pattern, timeout=180, binary=True)
                    fn = os.path.join(OUT, 'img%03d_%s.jpg' % (int(n), oid))
                    open(fn, 'wb').write(data)
                    print('SAVED', fn, len(data), 'bytes  (catalog item', n, ')')
                    break
                except Exception as e:
                    print('pattern failed', pattern[-40:], repr(e)[:100])
            time.sleep(2)

if __name__ == '__main__':
    main()
