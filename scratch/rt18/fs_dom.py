# -*- coding: utf-8 -*-
"""RT0018: dump the DOM around 'Land and property' on the Jessamine catalog results."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
q = '+place:"Kentucky, Jessamine" +keywords:deed'
bw.navigate("https://www.familysearch.org/search/catalog/results?count=50&query=" + urllib.parse.quote(q), wait=8.0)
time.sleep(12)
JS = """(function(){
  var res={found:0, html:[], anchors:[]};
  var w=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
  var n;
  while(n=w.nextNode()){
    if((n.nodeValue||'').indexOf('Land and property')>-1){
      res.found++;
      var el=n.parentElement;
      for(var i=0;i<4 && el && el.parentElement;i++){ el=el.parentElement; }
      res.html.push(el.outerHTML.slice(0,2000));
      break;
    }
  }
  document.querySelectorAll('a').forEach(function(a){
    var t=(a.innerText||'').replace(/\\s+/g,' ').trim();
    if(t) res.anchors.push(t.slice(0,60)+' => '+(a.getAttribute('href')||'').slice(0,120));
  });
  return res;
})()"""
r = bw.evaluate(JS) or {}
print("found:", r.get("found"))
for h in (r.get("html") or []):
    print("--- outerHTML ---"); print(h)
print("--- anchors ---")
for a in (r.get("anchors") or [])[:40]:
    print(a)
