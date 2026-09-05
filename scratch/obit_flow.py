import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def set1(id_, val):
    return bw.evaluate("""(function(){
      try {
        var el = document.getElementById('%s');
        if (!el) return 'MISSING';
        Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set.call(el, '%s');
        el.dispatchEvent(new Event('input', {bubbles:true}));
        el.dispatchEvent(new Event('change', {bubbles:true}));
        return el.value === '%s' ? 'ok' : 'NOVERIFY:' + el.value;
      } catch (e) { return 'ERR:' + e.message; }
    })()""" % (id_, val, val))

def submit():
    return bw.evaluate("""(function(){
      try { document.getElementById('sfs_ContentBased').requestSubmit(); return 'submitted'; }
      catch (e) {
        try { document.getElementById('searchButton').click(); return 'clicked'; }
        catch (e2) { return 'ERR:' + e2.message; }
      }
    })()""")

def rows():
    return bw.evaluate("""(function(){
      var out = [];
      document.querySelectorAll('tr, [role=row]').forEach(function(row){
        var t = (row.innerText || '').replace(/\\s+/g, ' ').trim();
        if (t.length > 20 && t.length < 230) {
          var a = row.querySelector('a[href*="/records/"]');
          if (a) out.push({text: t.slice(0, 135), href: a.getAttribute('href')});
        }
      });
      var seen = {}; var r2 = [];
      out.forEach(function(o){ if (!seen[o.href]) { seen[o.href] = 1; r2.push(o); } });
      return r2;
    })()""") or []

def do_search(first, last, year):
    bw.navigate('https://www.ancestry.com/search/collections/61843', wait=6)
    time.sleep(4)
    print(' set:', set1('sfs_FirstNameExactModule', first),
          set1('sfsLastNameExactModule', last),
          set1('sfs_SelfDeathYear', year))
    print(' submit:', submit())
    time.sleep(9)
    txt = bw.evaluate('document.body.innerText') or ''
    if 'results for' not in txt:
        print(' NO RESULTS MARKER; title:', bw.evaluate('document.title'))
        return []
    return rows()

if __name__ == '__main__':
    for r in do_search(sys.argv[1], sys.argv[2], sys.argv[3]):
        print(json.dumps(r))
