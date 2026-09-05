import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

# find the row containing 'Polly Murphy' and click its Name cell
clicked = bw.evaluate("""(function(){
  var rows = Array.prototype.slice.call(document.querySelectorAll('tr, [role=row]'));
  for (var i = 0; i < rows.length; i++) {
    var t = (rows[i].innerText || '');
    if (t.indexOf('Polly Murphy') >= 0) {
      var link = rows[i].querySelector('a') || rows[i].querySelector('[role=button], button, td');
      if (link) { link.click(); return 'clicked row: ' + t.replace(/\\s+/g,' ').slice(0,120); }
      rows[i].click();
      return 'row clicked (no link): ' + t.replace(/\\s+/g,' ').slice(0,120);
    }
  }
  return 'ROW NOT FOUND';
})()""")
print(clicked)
time.sleep(6)
txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
for l in lines[:100]:
    print(l[:160])
