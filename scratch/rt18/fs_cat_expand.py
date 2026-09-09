# -*- coding: utf-8 -*-
"""RT0018 step 1b: expand the 'Land and property' subject on the Jessamine catalog results
and list the catalog items under it. Read-only."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

CLICK = """(function(){
  var hits=[];
  var els=document.querySelectorAll('a,button,[role=button],td,th,span,div');
  for(var i=0;i<els.length;i++){
    var t=(els[i].innerText||'').replace(/\\s+/g,' ').trim();
    if(t.indexOf('Land and property')===0 && t.length<40){
      els[i].click(); hits.push(t+' <'+els[i].tagName+'>'); break;
    }
  }
  return hits;
})()"""
LINKS = """(function(){
  var out=[], seen={};
  document.querySelectorAll('a').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(!/\\/search\\/catalog\\/\\d/.test(h)) return;
    var t=(a.innerText||'').replace(/\\s+/g,' ').trim();
    var k=h+'|'+t; if(seen[k])return; seen[k]=1;
    out.push({href:h, text:t.slice(0,180)});
  });
  return out;
})()"""

q = '+place:"Kentucky, Jessamine" +keywords:deed'
url = "https://www.familysearch.org/search/catalog/results?count=50&query=" + urllib.parse.quote(q)
bw.navigate(url, wait=8.0); time.sleep(10)
print("clicked:", bw.evaluate(CLICK))
time.sleep(6)
txt = str(bw.evaluate("document.body.innerText") or "")
print("--- text ---")
for l in [x.strip() for x in txt.split("\n") if x.strip()][:80]:
    print(l[:170])
print("--- catalog item links ---")
for r in (bw.evaluate(LINKS) or []):
    print(json.dumps(r, ensure_ascii=False))
