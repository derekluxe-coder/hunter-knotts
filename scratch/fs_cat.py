import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ('https://www.familysearch.org/search/catalog/results?'
       'count=20&query=%2Bplace%3A%22Kentucky%2C%20Jessamine%22%20%2Bkeywords%3Adeath')
bw.navigate(url, wait=10)
time.sleep(3)
txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
for l in lines[:70]:
    print(l[:150])
