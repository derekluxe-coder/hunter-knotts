import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

url = ('https://www.familysearch.org/search/record/results?'
       'q.surname=Walker&q.givenName=William'
       '&q.marriageLikeDate.from=1855&q.marriageLikeDate.to=1855')
bw.navigate(url, wait=10)
time.sleep(4)
txt = bw.evaluate('document.body.innerText') or ''
if 'Something Went Wrong' in txt:
    bw.evaluate('location.reload()'); time.sleep(8)
    txt = bw.evaluate('document.body.innerText') or ''

# fill spouse surname too via the form
bw.evaluate("""(function(){
  function setVal(id, val){
    var el = document.getElementById(id); if(!el) return 'MISSING '+id;
    Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set(el, val);
    el.dispatchEvent(new Event('input',{bubbles:true}));
    el.dispatchEvent(new Event('change',{bubbles:true}));
    return 'ok';
  }
  return setVal('search-form-hr-surname','Walker') + ' / ' + setVal('search-form-hr-givenName','William');
})()""")
# marriage year fields — find by aria-label
bw.evaluate("""(function(){
  var ins = Array.prototype.slice.call(document.querySelectorAll('input'));
  var from = ins.filter(function(e){return /marriage year \(from\)/i.test(e.getAttribute('aria-label')||'');});
  var to = ins.filter(function(e){return /marriage year \(to\)/i.test(e.getAttribute('aria-label')||'');});
  [[from,'1855'],[to,'1855']].forEach(function(p){
    if(p[0].length){var el=p[0][0];
      Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set(el,p[1]);
      el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));}
  });
  return 'years set';
})()""")
time.sleep(1)
bw.evaluate("(function(){var b=Array.prototype.slice.call(document.querySelectorAll('button')).filter(function(x){return (x.innerText||'').trim().toUpperCase()==='SEARCH';});if(b.length){b[b.length-1].click();return 'searching';}return 'no button';})()")
time.sleep(9)
txt = bw.evaluate('document.body.innerText') or ''
lines = [l.strip() for l in txt.split('\n') if l.strip()]
printing = False
n = 0
for l in lines:
    if 'Historical Record Search Results' in l:
        printing = True
    if printing:
        print(l[:150]); n += 1
        if n > 60: break
