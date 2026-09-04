import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

SET = """(function(){
  function setVal(id, val) {
    var el = document.getElementById(id);
    if (!el) return 'MISSING ' + id;
    var setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', {bubbles: true}));
    el.dispatchEvent(new Event('change', {bubbles: true}));
    return 'ok ' + id + '=' + val;
  }
  var r = [];
  r.push(setVal('sfs_FirstNameExactModule', arguments[0]));
  r.push(setVal('sfsLastNameExactModule', arguments[1]));
  if (arguments[2]) r.push(setVal('sfs_SelfDeathYear', arguments[2]));
  return r;
})"""

def fill(first, last, dyear=None):
    return bw.evaluate(SET + "('{}','{}','{}')".format(first, last, dyear or ''))

if __name__ == '__main__':
    print(fill('william', 'walker', '1908'))
    bw.evaluate("document.getElementById('searchButton').click()")
    time.sleep(8)
    print('URL:', bw.evaluate('location.href'))
    print('TITLE:', bw.evaluate('document.title'))
    txt = bw.evaluate('document.body.innerText') or ''
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    # results usually after 'results for'
    for i, l in enumerate(lines):
        print(l[:150])
        if i > 250: break
