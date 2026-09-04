import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw
print(str(bw.evaluate_await("location.href")))
# probe the label of current image + try jumping via the page-input
r = str(bw.evaluate_await("""
(function(){
  const inp = document.querySelector('input[aria-label*="image" i], input[title*="image" i]');
  return inp ? JSON.stringify({found: true, val: inp.value}) : JSON.stringify({found: false});
})()"""))
print(r)
