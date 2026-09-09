# -*- coding: utf-8 -*-
"""RT0018 step 1: find the Jessamine County, Kentucky DEED catalog entries in the research browser.
Read-only. Prints the result list and every catalog item link."""
import sys, time, json, urllib.parse
sys.path.insert(0, r"C:\Users\derek\hunter-knotts\tools")
import browser_worker as bw

LINKS = """(function(){
  var out=[], seen={};
  document.querySelectorAll('a[href*="/search/catalog/"]').forEach(function(a){
    var h=a.getAttribute('href')||'';
    var t=(a.innerText||'').replace(/\\s+/g,' ').trim();
    if(!t) return;
    var k=h+'|'+t; if(seen[k]) return; seen[k]=1;
    out.push({href:h.slice(0,120), text:t.slice(0,160)});
  });
  return out;
})()"""

def dump(url, wait=12):
    print("=" * 72)
    print("URL:", url)
    bw.navigate(url, wait=8.0)
    time.sleep(wait)
    txt = bw.evaluate("document.body.innerText") or ""
    lines = [l.strip() for l in str(txt).split("\n") if l.strip()]
    print("--- text ---")
    for l in lines[:90]:
        print(l[:160])
    print("--- catalog links ---")
    for r in (bw.evaluate(LINKS) or []):
        print(json.dumps(r, ensure_ascii=False))

q = '+place:"Kentucky, Jessamine" +keywords:deed'
dump("https://www.familysearch.org/search/catalog/results?count=50&query=" + urllib.parse.quote(q))
