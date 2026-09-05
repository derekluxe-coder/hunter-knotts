import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate('https://www.ancestry.com/search/collections/catalog/?keyword=Kentucky%20County%20Marriage', wait=8)
time.sleep(6)
txt = bw.evaluate('document.body.innerText') or ''
for line in txt.split('\n'):
    l = line.strip()
    if l and ('Kentucky' in l or 'Marriage' in l) and len(l) < 110:
        print(l)
