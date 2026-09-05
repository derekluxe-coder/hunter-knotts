import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate('https://www.ancestry.com/search/collections/1222?name=william_walker&death=1908', wait=8)
time.sleep(3)

SET = """(function(){
  function setVal(id, val) {
    var el = document.getElementById(id);
    if (!el) return 'MISSING ' + id;
    var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
    return 'ok';
  }
  setVal('sfs__SelfDeathPlace', arguments[0]);
  return 'done';
})"""

# death location autocomplete: type then pick suggestion
def set_death_place(place):
    el = "document.getElementById('sfs__SelfDeathPlace')"
    bw.evaluate("""(function(){
      var el = document.getElementById('sfs__SelfDeathPlace');
      if (!el) return 'MISSING';
      var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
      setter.call(el, '%s');
      el.dispatchEvent(new Event('input', {bubbles: true}));
      return 'typed';
    })()""" % place)
    time.sleep(3)
    # pick the first autocomplete suggestion
    picked = bw.evaluate("""(function(){
      var opts = document.querySelectorAll('[role=option], [role=listbox] li, .css-1n7p4kj, [id*=react-select]');
      var all = Array.prototype.slice.call(document.querySelectorAll('div,span,li')).filter(function(e){
        var t=(e.childElementCount===0?(e.innerText||'').trim():'');
        return t.indexOf('%s')>=0 && t.length<60;
      });
      if (all.length) { all[0].click(); return 'clicked: ' + (all[0].innerText||'').trim(); }
      return 'no suggestion found';
    })()""" % place)
    return picked

print('place:', set_death_place('Jessamine, Kentucky, USA'))
time.sleep(2)
bw.evaluate("document.getElementById('searchButton').click()")
time.sleep(8)
print('URL:', bw.evaluate('location.href'))
txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
start = False
for l in lines:
    if 'results for' in l or 'of ' in l[:12]:
        start = True
    if start:
        print(l[:150])
