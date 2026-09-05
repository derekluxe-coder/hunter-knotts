import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

JS = """(function(){
  try {
    var el = document.getElementById('sfs_FirstNameExactModule');
    if (!el) return 'MISSING el';
    var d = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value');
    if (!d) return 'no descriptor';
    d.set.call(el, 'Evaline');
    el.dispatchEvent(new Event('input', {bubbles:true}));
    el.dispatchEvent(new Event('change', {bubbles:true}));
    return 'value=' + el.value;
  } catch (e) {
    return 'ERROR: ' + e.message;
  }
})()"""
print(bw.evaluate(JS))
print('button:', bw.evaluate("!!document.getElementById('searchButton')"))
print('form ids:', bw.evaluate("Array.prototype.slice.call(document.querySelectorAll('form')).map(function(f){return f.id;}).join(',')"))
