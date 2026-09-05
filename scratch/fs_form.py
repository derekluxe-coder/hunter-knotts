import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var out = [];
  document.querySelectorAll('input, select').forEach(function(e){
    out.push(e.tagName + ' | id=' + (e.id || '') + ' | name=' + (e.name || '') +
             ' | aria=' + (e.getAttribute('aria-label') || '') +
             ' | testid=' + (e.getAttribute('data-testid') || ''));
  });
  return out;
})()"""
for x in (bw.evaluate(js) or []):
    print(x)
