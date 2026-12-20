"""Read the browse hierarchy around a Jessamine will-book image already proven.

media 004818851 is the Jessamine will books F-G, captured successfully by this
project on 6 and 8 Sep. Opening it and reading the viewer's own volume selector
names the SIBLING volumes - which is how Will Book A is located without guessing
a media id.
"""
import json
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

URL = "https://www.ancestry.com/imageviewer/collections/9066/images/004818851_00489"
bw.navigate(URL, wait=12)
time.sleep(8)

out = bw.evaluate("""(function(){
  var res = {title: document.title, url: location.href, selects: [], crumbs: [], buttons: []};
  document.querySelectorAll('select').forEach(function(s){
    var opts = [];
    s.querySelectorAll('option').forEach(function(o){
      opts.push({v: o.value, t: (o.textContent||'').trim()});
    });
    res.selects.push({name: s.name || s.id || '?', n: opts.length, opts: opts.slice(0,60)});
  });
  document.querySelectorAll('[class*=readcrumb] a, [class*=readcrumb] span, nav a').forEach(function(a){
    var t=(a.textContent||'').trim(); if(t) res.crumbs.push(t);
  });
  document.querySelectorAll('button, [role=button]').forEach(function(b){
    var t=(b.textContent||'').trim();
    if (t && /browse|volume|book|collection/i.test(t)) res.buttons.push(t.slice(0,60));
  });
  return res;
})()""") or {}

print("title:", (out.get("title") or "")[:120])
print("url  :", (out.get("url") or "")[:140])
print("crumbs:", out.get("crumbs", [])[:25])
print("buttons:", out.get("buttons", [])[:15])
for s in out.get("selects", []):
    print(f"\nSELECT {s['name']}  ({s['n']} options)")
    for o in s["opts"]:
        print("   ", o["v"][:40], "|", o["t"][:90])
