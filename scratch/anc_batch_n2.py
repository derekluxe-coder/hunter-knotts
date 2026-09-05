"""anc_batch_n2.py — batch full-resolution Ancestry captures through the research
browser (CDP 9333), one viewer URL after another, using scratch/anc_capture.py's
proven tile route (5 Sep 2026). Night-2 batch: the Graves/Birkinbine/Williams chain.

Usage (runner, from the repo root, with tools\\venv):
    tools\\venv\\Scripts\\python.exe scratch\\anc_batch_n2.py [only_name ...]
Writes scratch/<name>.jpg and prints one SAVED/FAILED line per item.
"""
import sys, time, json, os, traceback
sys.path.insert(0, 'tools')
sys.path.insert(0, 'scratch')
import browser_worker as bw
import anc_capture

ITEMS = [
    # (out name, viewer URL)
    ("n2_williams_margaret_1935_death_cert",
     "https://www.ancestry.com/imageviewer/collections/60716/images/45232_356172-00878?pId=1187691"),
    ("n2_miller_emma_1929_death_cert",
     "https://www.ancestry.com/imageviewer/collections/60716/images/44494_350028-00623?pId=3640920"),
    ("n2_1910_census_monroe_madison_birkinbine",
     "https://www.ancestry.com/imageviewer/collections/7884/images/31111_4328259-01079?pId=183504322"),
    ("n2_1920_census_monroe_madison_williams",
     "https://www.ancestry.com/imageviewer/collections/6061/images/4300646_00666?pId=10988824"),
    ("n2_1870_census_pipecreek_madison_graves",
     "https://www.ancestry.com/imageviewer/collections/7163/images/4263408_00502?pId=20604486"),
    ("n2_1860_census_chinquepin_davie_nc_graves",
     "https://www.ancestry.com/imageviewer/collections/7667/images/4237501_00052?pId=41223575"),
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
    print('research browser:', json.dumps(bw.status())[:300])
    for name, url in ITEMS:
        if only and name not in only:
            continue
        out = 'scratch/%s.jpg' % name
        if os.path.exists(out) and os.path.getsize(out) > 200000:
            print('SKIP (exists)', out); continue
        print('\n=== %s\n    %s' % (name, url))
        try:
            r = bw.navigate(url, wait=4.0)
            print('    title:', (r or {}).get('title'))
            urls = wait_for_descriptor(60)
            print('    descriptors seen:', len(urls.get('json') or []), 'tiles seen:', len(urls.get('tiles') or []))
            if not urls.get('json'):
                shot = bw.screenshot('n2_fail_' + name)
                print('    FAILED: no tile descriptor; screenshot', shot)
                continue
            anc_capture.OUT = name  # module-level constant, read by main()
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
