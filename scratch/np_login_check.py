import sys, json
sys.path.insert(0, 'tools')
import browser_worker as bw

bw.navigate('https://www.newspapers.com/')
js = """(function(){
  var out = {links: [], html: document.title};
  var a = Array.prototype.slice.call(document.querySelectorAll('a, button'));
  a.forEach(function(e){
    var t = (e.innerText || '').trim();
    var h = e.getAttribute('href') || '';
    if (/account|sign in|sign out|subscri|clip|user/i.test(t + ' ' + h)) {
      out.links.push(t.slice(0, 40) + ' -> ' + h.slice(0, 60));
    }
  });
  return out;
})()"""
r = bw.evaluate(js)
print(json.dumps(r, indent=1))
