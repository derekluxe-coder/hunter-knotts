import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var out = [];
  document.querySelectorAll('a').forEach(function(a){
    var h = a.getAttribute('href') || '';
    var row = a.closest('tr, [role=row], li, .search-result');
    var t = row ? (row.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 140) : (a.innerText || '').trim().slice(0, 60);
    if (/\\/ark:\\//.test(h) || /record\\/results/.test(h) === false && /search\\?/.test(h) === false) {
      if (h.indexOf('/search/record/results') === -1 && h.length > 1 && !h.startsWith('#')) {
        out.push({href: h.slice(0, 160), row: t});
      }
    }
  });
  return out;
})()"""
rows = bw.evaluate(js) or []
seen = set()
for r in rows:
    if r['href'] in seen: continue
    seen.add(r['href'])
    print(json.dumps(r))
