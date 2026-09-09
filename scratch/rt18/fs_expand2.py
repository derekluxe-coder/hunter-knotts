# -*- coding: utf-8 -*-
"""RT0018: expand the 'Land and property' subject via its aria-labelled expander and list items."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw
q = '+place:"Kentucky, Jessamine" +keywords:deed'
bw.navigate("https://www.familysearch.org/search/catalog/results?count=50&query=" + urllib.parse.quote(q), wait=8.0)
time.sleep(12)
print("expanders clicked:", bw.evaluate(
    "(function(){var b=document.querySelectorAll('button[aria-label=\\\"Expand this section\\\"]');"
    "for(var i=0;i<b.length;i++){b[i].click();} return b.length;})()"))
time.sleep(8)
JS = """(function(){
  var out=[];
  document.querySelectorAll('a').forEach(function(a){
    var h=a.getAttribute('href')||'';
    if(h.indexOf('/search/catalog/')!==0 && h.indexOf('/en/search/catalog/')!==0) return;
    if(/\\/search\\/catalog\\/?$/.test(h)) return;
    var t=(a.innerText||'').replace(/\\s+/g,' ').trim();
    out.push({t:t.slice(0,200), h:h.slice(0,140)});
  });
  return out;
})()"""
print("--- catalog items ---")
for r in (bw.evaluate(JS) or []):
    print(json.dumps(r, ensure_ascii=False))
txt = str(bw.evaluate("document.body.innerText") or "")
i = txt.find("Subject")
print("--- text after Subject ---")
print(txt[i:i+2500])
