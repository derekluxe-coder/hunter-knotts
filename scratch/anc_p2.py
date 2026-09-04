import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def dump(url, label):
    bw.navigate(url, wait=8)
    time.sleep(2)
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    printing = False
    n = 0
    print('=====', label, '=====')
    for l in lines:
        if 'results for' in l:
            printing = True
            print('HEADER:', l)
            continue
        if printing:
            print(l[:130])
            n += 1
            if n > 70: break

dump('https://www.ancestry.com/search/collections/1222?name=william_walker&death=1908&deathplace=Jessamine', 'WILLIAM d1908 +Jessamine URL param')
