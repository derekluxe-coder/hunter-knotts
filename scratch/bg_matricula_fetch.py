"""bg_matricula_fetch.py — background fetcher: Matricula frame pulls for
Track G (German depth) + Queue 4 (folio verification crops).

Pure urllib (the standing Matricula recipe); NO browser needed.

Usage: python scratch/bg_matricula_fetch.py <volume> <frame> [<frame> ...]
Saves to scratch/matricula/<volume>_<frame>.jpg and logs every fetch to
scratch/matricula/fetch_log.jsonl (append-only).
"""
import base64, json, os, sys, time
import urllib.request

MAPS = {v: 'record/archives/matricula_%s_frames.json' % v
        for v in ('03158', '03159', '03160', '03161', '03168')}
OUT = 'scratch/matricula'
os.makedirs(OUT, exist_ok=True)

def fetch(volume, frame, tries=3):
    m = json.load(open(MAPS[volume]))
    if frame not in m:
        return {'ok': False, 'err': 'frame %s not in map for %s' % (frame, volume)}
    url = base64.urlsafe_b64decode(m[frame] + '==').decode()
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            data = urllib.request.urlopen(req, timeout=180).read()
            fn = os.path.join(OUT, '%s_%s.jpg' % (volume, frame))
            open(fn, 'wb').write(data)
            rec = {'ok': True, 'volume': volume, 'frame': frame, 'file': fn,
                   'bytes': len(data), 'ts': time.strftime('%Y-%m-%dT%H:%M:%S')}
            with open(os.path.join(OUT, 'fetch_log.jsonl'), 'a') as f:
                f.write(json.dumps(rec) + '\n')
            return rec
        except Exception as e:
            if i == tries - 1:
                rec = {'ok': False, 'volume': volume, 'frame': frame, 'err': repr(e)[:200]}
                with open(os.path.join(OUT, 'fetch_log.jsonl'), 'a') as f:
                    f.write(json.dumps(rec) + '\n')
                return rec
            time.sleep(4)

if __name__ == '__main__':
    volume = sys.argv[1]
    for frame in sys.argv[2:]:
        r = fetch(volume, frame)
        print(json.dumps(r))
        time.sleep(2.5)  # human pace; Matricula is a free church archive
