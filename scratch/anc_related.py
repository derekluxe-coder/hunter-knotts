import sys, json, time
sys.path.insert(0, 'tools')
import browser_worker as bw

time.sleep(2)
js = """(function(){
  var seen = {};
  var out = [];
  document.querySelectorAll('a').forEach(function(a){
    var h = a.getAttribute('href') || '';
    var m = h.match(/\\/search\\/collections\\/(\\d+)/);
    if (m) {
      var t = (a.innerText || '').trim().replace(/\\s+/g, ' ');
      var key = m[1] + '|' + t.slice(0,60);
      if (!seen[key] && t.length > 5) { seen[key] = 1; out.push(m[1] + ' | ' + t.slice(0,95)); }
    }
  });
  return out;
})()"""
rel = bw.evaluate(js) or []
for r in rel:
    print(r)
