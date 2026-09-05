import sys, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var out = [];
  var els = document.querySelectorAll('input, select, button');
  for (var i = 0; i < els.length && i < 50; i++) {
    var e = els[i];
    out.push(e.tagName + ' | name=' + (e.name || '') + ' | id=' + (e.id || '') +
             ' | aria=' + (e.getAttribute('aria-label') || '') +
             ' | testid=' + (e.getAttribute('data-testid') || '') +
             ' | val=' + (e.value || '').slice(0, 30));
  }
  return out;
})()"""
for x in (bw.evaluate(js) or []):
    print(x)
