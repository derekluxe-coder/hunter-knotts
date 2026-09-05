import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var out = [];
  var rows = document.querySelectorAll('tr, [role=row], li');
  rows.forEach(function(row){
    var t = (row.innerText || '').replace(/\\s+/g, ' ').trim();
    if (/Betty Short/.test(t) && /Jessamine/.test(t) && t.length < 220) {
      var a = row.querySelector('a[href*="/records/"], a[href*="discoveryui"]');
      if (a) out.push({text: t.slice(0, 140), href: a.getAttribute('href')});
    }
  });
  var seen = {}; var res = [];
  out.forEach(function(o){ if (!seen[o.href]) { seen[o.href] = 1; res.push(o); } });
  return res;
})()"""
rows = bw.evaluate(js) or []
for r in rows:
    print(json.dumps(r))
