"""List every image id on a FamilySearch film by repeating the viewer's own film-data request (captured 2 Oct
from the viewer's XHR). usage: fs_film_list.py <dgs9> <out.json>"""
import sys, json, re, time
sys.path.insert(0, "tools")
import browser_worker as bw
dgs, out = sys.argv[1], sys.argv[2]
bw.navigate("https://www.familysearch.org/search/film/%s?i=0&cat=71057" % dgs, wait=8)
time.sleep(3)
js = """(function(){
  var sid = (document.cookie.match(/fssessionid=([^;]+)/)||[])[1] || '';
  var body = JSON.stringify({type:'film-data', loggedIn:true, sessionId:sid,
     args:{dgsNum:%s, state:{cc:'71057', imageOrFilmUrl:'/search/film/'+%s, collectionContext:'71057', viewMode:'g'}, locale:'en'}});
  return fetch('/search/filmdatainfo/film-data',{method:'POST',credentials:'include',headers:{'Content-Type':'application/json'},body:body})
    .then(function(r){return r.text();});
})()""" % (json.dumps(dgs), json.dumps(dgs))
txt = bw.evaluate_await(js, timeout=120)
d = json.loads(txt)
print("top-level keys:", sorted(d.keys()))
imgs = d.get("images") or []
print("images:", len(imgs), "| first:", imgs[:2])
arks = []
for u in imgs:
    m = re.search(r"(3:1:[A-Z0-9-]+)", u)
    arks.append(m.group(1) if m else None)
json.dump({"dgs": dgs, "arks": arks}, open(out, "w"), indent=0)
print("saved", out, "| image 444 ->", arks[443] if len(arks) > 443 else None)
