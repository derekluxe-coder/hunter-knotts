import sys, json, time
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate("https://catalog.archives.gov/id/54133232?objectPage=19", wait=6)
time.sleep(4)
js = """
(() => {
  const nd = document.getElementById('__NEXT_DATA__');
  if (nd) return JSON.stringify({next: JSON.parse(nd.textContent)});
  return JSON.stringify({noscript: 'no __NEXT_DATA__'});
})()
"""
r = bw.evaluate_await(js)
txt = r if isinstance(r, str) else json.dumps(r)
d = json.loads(txt)
nxt = d.get('next') or {}
open('scratch/nara_w8184/next_data.json','w').write(json.dumps(nxt, indent=1))
# hunt for object/file paths
def walk(o, path=""):
    hits = []
    if isinstance(o, dict):
        for k,v in o.items(): hits += walk(v, path+"/"+str(k))
    elif isinstance(o, list):
        for i,v in enumerate(o): hits += walk(v, path+f"[{i}]")
    elif isinstance(o, str) and ('4154285_' in o or 'M804' in o or 'fileLocation' in path):
        hits.append((path, o[:160]))
    return hits
for p, v in walk(nxt)[:80]:
    print(p, '=>', v)
