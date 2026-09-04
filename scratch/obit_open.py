import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

FILL = """(function(){
  function setVal(id, val) {
    var el = document.getElementById(id); if (!el) return 'MISSING ' + id;
    Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set(el, val);
    el.dispatchEvent(new Event('input', {bubbles:true}));
    el.dispatchEvent(new Event('change', {bubbles:true}));
    return document.getElementById(id).value === val ? 'ok' : 'NOVERIFY';
  }
  return [setVal('sfs_FirstNameExactModule', arguments[0]),
          setVal('sfsLastNameExactModule', arguments[1]),
          setVal('sfs_SelfDeathYear', arguments[2])].join(',');
})"""

def search_rows(first, last, dyear):
    bw.navigate('https://www.ancestry.com/search/collections/61843', wait=6)
    time.sleep(4)
    for _ in range(3):
        res = bw.evaluate(FILL + "('%s','%s','%s')" % (first, last, dyear))
        if res == 'ok,ok,ok': break
        time.sleep(3)
    bw.evaluate("document.getElementById('searchButton').click()")
    time.sleep(9)
    return bw.evaluate("""(function(){
      var out = [];
      document.querySelectorAll('tr, [role=row]').forEach(function(row){
        var t = (row.innerText || '').replace(/\\s+/g, ' ').trim();
        if (t.length > 20 && t.length < 220) {
          var a = row.querySelector('a[href*="/records/"]');
          if (a) out.push({text: t.slice(0, 130), href: a.getAttribute('href').slice(0, 120)});
        }
      });
      var seen = {}; var r2 = [];
      out.forEach(function(o){ if (!seen[o.href]) { seen[o.href] = 1; r2.push(o); } });
      return r2;
    })()""") or []

def open_record(href):
    bw.navigate('https://www.ancestry.com' + href, wait=8)
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    keep = []
    grab = False
    for l in lines:
        if l in ('Detail',) or 'How to evaluate details' in l:
            grab = True
            continue
        if grab:
            if 'These facts' in l or 'Source' == l:
                break
            keep.append(l[:130])
    npurl = bw.evaluate("""(function(){
      var as = Array.prototype.slice.call(document.querySelectorAll('a'));
      for (var i = 0; i < as.length; i++) {
        var h = as[i].getAttribute('href') || '';
        if (h.indexOf('newspapers.com/image/') >= 0) return h;
      }
      return null;
    })()""")
    return keep, npurl

if __name__ == '__main__':
    first, last, dyear = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = search_rows(first, last, dyear)
    for r in rows[:5]:
        print(json.dumps(r))
