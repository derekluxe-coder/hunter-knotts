"""What does the FamilySearch ark viewer actually fetch for its image? Reports the
image/tile/manifest URLs the page requested, so a capture route can be built.

  tools\venv\Scripts\python.exe scratch/rt26/fs_probe.py <ark-id>
"""
import json
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

JS = """(function(){
  var out={img:[],api:[],imgs:[],canvas:document.querySelectorAll('canvas').length,
           url:location.href, title:document.title};
  performance.getEntriesByType('resource').forEach(function(e){
    var u=e.name;
    if(/\\.(jpg|jpeg|png)(\\?|$)/i.test(u)||/dist|dzi|tile|deepzoom|image/i.test(u)){
      out.img.push({u:u.slice(0,240), size:e.transferSize||0});
    } else if(/\\/service\\/|\\/api\\/|\\.json/i.test(u)) {
      out.api.push(u.slice(0,200));
    }
  });
  document.querySelectorAll('img').forEach(function(im){
    if(im.naturalWidth>300) out.imgs.push({src:(im.src||'').slice(0,240),
                                           w:im.naturalWidth,h:im.naturalHeight});
  });
  return out;
})()"""

arkid = sys.argv[1]
if arkid.startswith("ark:/61903/"):
    arkid = arkid[len("ark:/61903/"):]
bw.navigate("https://www.familysearch.org/ark:/61903/" + arkid, wait=8.0)
time.sleep(14)
r = bw.evaluate(JS) or {}
print("URL   :", r.get("url"))
print("TITLE :", r.get("title"))
print("canvas:", r.get("canvas"), " big <img>:", len(r.get("imgs") or []))
for x in (r.get("imgs") or []):
    print("  IMG", json.dumps(x))
seen = set()
print("--- image-ish requests ---")
for x in (r.get("img") or []):
    u = x["u"].split("?")[0]
    if u in seen:
        continue
    seen.add(u)
    print("  %8s  %s" % (x.get("size"), x["u"]))
print("--- api/json requests ---")
for u in (r.get("api") or [])[:30]:
    print("  ", u)
