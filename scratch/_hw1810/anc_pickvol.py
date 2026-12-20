"""Switch the viewer to the Jessamine Vol A-C volume and report where it lands."""
import sys
import time

sys.path.insert(0, "tools")
import browser_worker as bw

TARGET = "Probate Records, Vol A-C, 1799-1826"

res = bw.evaluate("""(function(){
  var want = %r;
  var hit = null;
  document.querySelectorAll('select').forEach(function(s){
    s.querySelectorAll('option').forEach(function(o){
      if (o.value === want || o.textContent.trim() === want) hit = {s: s, o: o};
    });
  });
  if (!hit) return {ok: false, why: 'option not found'};
  hit.s.value = hit.o.value;
  hit.s.dispatchEvent(new Event('input', {bubbles: true}));
  hit.s.dispatchEvent(new Event('change', {bubbles: true}));
  return {ok: true, value: hit.s.value};
})()""" % TARGET) or {}
print("select:", res)

time.sleep(12)
print("url now:", bw.evaluate("location.href"))
print("crumbs :", bw.evaluate("""(function(){
  var o=[]; document.querySelectorAll('[class*=readcrumb] a, [class*=readcrumb] span, nav a')
   .forEach(function(a){var t=(a.textContent||'').trim(); if(t) o.push(t);});
  return o.slice(0,12);})()"""))
