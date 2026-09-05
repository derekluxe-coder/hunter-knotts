import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var out = [];
  var rows = document.querySelectorAll('tr, [role=row], .resultRow, li');
  rows.forEach(function(row){
    var t = (row.innerText || '').replace(/\\s+/g, ' ').trim();
    if (/walker/i.test(t) && t.length < 200) {
      var a = row.querySelector('a[href*="/discoveryui"], a[href*="record"], a[href*="view"]');
      if (a) out.push({text: t.slice(0, 120), href: (a.getAttribute('href') || '').slice(0, 160)});
    }
  });
  // dedupe
  var seen = {}; var res = [];
  out.forEach(function(o){ if (!seen[o.href]) { seen[o.href] = 1; res.push(o); } });
  return res;
})()"""
rows = bw.evaluate(js) or []
for r in rows:
    print(json.dumps(r))
print('COUNT', len(rows))
