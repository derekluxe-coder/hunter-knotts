import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """(function(){
  var as = Array.prototype.slice.call(document.querySelectorAll('a[href*="ark:"]'));
  var seen = {};
  for (var i = 0; i < as.length; i++) {
    var t = (as[i].innerText || '').trim();
    var h = as[i].getAttribute('href') || '';
    if ((t === 'Wm Walker' || t === 'William Walker' || t === 'Mary Murphy') && !seen[h]) {
      seen[h] = 1;
      return h;
    }
  }
  return 'NOT FOUND';
})()"""
print('ARK:', bw.evaluate(js))
