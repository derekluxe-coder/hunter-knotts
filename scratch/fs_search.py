import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

def fill(id_, val):
    return bw.evaluate("""(function(){
      var el = document.getElementById(arguments[0]);
      if (!el) return 'MISSING ' + arguments[0];
      var proto = el.tagName === 'SELECT' ? window.HTMLSelectElement.prototype : window.HTMLInputElement.prototype;
      var setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
      setter.call(el, arguments[1]);
      el.dispatchEvent(new Event('input', {bubbles: true}));
      el.dispatchEvent(new Event('change', {bubbles: true}));
      return 'ok';
    })""", ) if False else bw.evaluate(
        "(function(){var el=document.getElementById('%s');if(!el)return 'MISSING %s';"
        "var p=el.tagName==='SELECT'?window.HTMLSelectElement.prototype:window.HTMLInputElement.prototype;"
        "Object.getOwnPropertyDescriptor(p,'value').set.call(el,'%s');"
        "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));return 'ok';})()"
        % (id_, id_, val))

def run_search(first, last, d_from=None, d_to=None, place=None):
    print(fill('search-form-hr-givenName', first))
    print(fill('search-form-hr-surname', last))
    if d_from:
        # death year inputs have random ids; find by aria-label
        bw.evaluate("""(function(){
          var ins = document.querySelectorAll('input[aria-label="Death year (from)"], input[aria-label="Death year (to)"]');
          var vals = arguments;
          ins.forEach(function(el, i){
            Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set.call(el, vals[i]);
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
          });
          return 'death years set: ' + ins.length;
        })""", ) if False else None
        # do it via aria selectors one at a time
        bw.evaluate("(function(){var el=document.querySelector('input[aria-label=\"Death year (from)\"]');"
                    "if(!el)return 'MISSING from';"
                    "Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(el,'%s');"
                    "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));return 'ok';})()" % d_from)
        if d_to:
            bw.evaluate("(function(){var el=document.querySelector('input[aria-label=\"Death year (to)\"]');"
                        "if(!el)return 'MISSING to';"
                        "Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(el,'%s');"
                        "el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));return 'ok';})()" % d_to)
    if place:
        print(fill('search-form-hr-deathLikePlace', place))
        time.sleep(3)
        # accept first autocomplete suggestion if any
        bw.evaluate("(function(){var o=document.querySelectorAll('[role=option]');if(o.length){o[0].click();return 'picked '+o[0].innerText;}return 'no options';})()")
        time.sleep(1)
    bw.evaluate("(function(){var b=Array.prototype.slice.call(document.querySelectorAll('button')).filter(function(x){return (x.innerText||'').trim().toUpperCase()==='SEARCH';});if(b.length){b[b.length-1].click();return 'search clicked';}return 'no button';})()")
    time.sleep(9)
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    printing = False
    n = 0
    for l in lines:
        if 'Historical Record Search Results' in l or 'Results (' in l:
            printing = True
        if printing:
            print(l[:150])
            n += 1
            if n > 90: break

if __name__ == '__main__':
    run_search('William', 'Walker', '1908', '1908', 'Jessamine, Kentucky, United States')
