"""anc_batch_n4.py - 7 Sep 2026 night run, batch N4 (the Kilgore line).
Full-resolution Ancestry tile capture through the research browser (CDP 9333),
same proven route as scratch/anc_batch_n2.py.

Usage (runner, repo root):  tools\\venv\\Scripts\\python.exe scratch\\n4\\anc_batch_n4.py
Route lines RT0014 (1910 census) and RT0015 (birth certificate) were written
2026-09-07T07:24:18, BEFORE any capture here (check P).
"""
import sys, time, json, os, traceback
sys.path.insert(0, 'tools')
sys.path.insert(0, 'scratch')
import browser_worker as bw
import anc_capture

ITEMS = [
    ("n4_1910_census_alexandria_w3_madison_kilgore",
     "https://www.ancestry.com/imageviewer/collections/7884/images/31111_4328259-01224?pId=183510698"),
    ("n4_1908_birth_cert_frederick_earle_kilgore",
     "https://www.ancestry.com/imageviewer/collections/60871/images/45385_358788-00978?pId=6069658"),
]

def wait_for_descriptor(timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        urls = anc_capture.perf_urls()
        if urls.get('json'):
            return urls
        time.sleep(2)
    return anc_capture.perf_urls()

def main():
    only = set(sys.argv[1:])
    try:
        bw.start()
    except Exception as e:
        print('start:', repr(e))
    print('research browser:', json.dumps(bw.status())[:300])
    for name, url in ITEMS:
        if only and name not in only:
            continue
        out = 'scratch/%s.jpg' % name
        if os.path.exists(out) and os.path.getsize(out) > 200000:
            print('SKIP (exists)', out); continue
        print('\n=== %s\n    %s' % (name, url))
        try:
            r = bw.navigate(url, wait=5.0)
            print('    title:', (r or {}).get('title'))
            urls = wait_for_descriptor(60)
            print('    descriptors seen:', len(urls.get('json') or []), 'tiles seen:', len(urls.get('tiles') or []))
            if not urls.get('json'):
                shot = bw.screenshot('n4_fail_' + name)
                print('    FAILED: no tile descriptor; screenshot', shot)
                continue
            anc_capture.OUT = name
            anc_capture.main()
            if os.path.exists(out):
                print('    SAVED', out, os.path.getsize(out), 'bytes')
            else:
                print('    FAILED: capture produced no file')
        except Exception as e:
            print('    FAILED:', repr(e))
            traceback.print_exc()
        time.sleep(2)
    print('\nbatch done')

if __name__ == '__main__':
    main()
