# -*- coding: utf-8 -*-
"""RT0018: what does the FamilySearch film viewer actually fetch? (whole JPEG vs deepzoom tiles)"""
import sys, time, json
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
dgs = sys.argv[1] if len(sys.argv) > 1 else "008141325"
i = sys.argv[2] if len(sys.argv) > 2 else "100"
bw.navigate("https://www.familysearch.org/search/film/%s?i=%s" % (dgs, i), wait=8.0)
time.sleep(14)
JS = """(function(){
  var out={img:[],json:[],other:[]};
  performance.getEntriesByType('resource').forEach(function(e){
    var u=e.name;
    if(/\\.(jpg|jpeg|png)(\\?|$)/i.test(u) || /dist|image|dzi|tile/i.test(u)){
      if(/familysearch|fsdn|sg\\d+p\\d+/i.test(u)) out.img.push({u:u.slice(0,220), size:e.transferSize||0});
    } else if(/\\.json/i.test(u)) out.json.push(u.slice(0,180));
  });
  out.canvas = document.querySelectorAll('canvas').length;
  out.imgs = [];
  document.querySelectorAll('img').forEach(function(im){ if(im.naturalWidth>500) out.imgs.push({src:(im.src||'').slice(0,220), w:im.naturalWidth, h:im.naturalHeight}); });
  return out;
})()"""
r = bw.evaluate(JS) or {}
print("canvas elements:", r.get("canvas"), "| big <img>:", len(r.get("imgs") or []))
for x in (r.get("imgs") or []):
    print("IMG", json.dumps(x))
seen = set()
for x in (r.get("img") or []):
    u = x["u"].split("?")[0]
    if u in seen: continue
    seen.add(u); print("RES", x["size"], x["u"])
for x in (r.get("json") or [])[:15]:
    print("JSON", x)
