import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """
(function(){
  const sels = [...document.querySelectorAll('select')];
  const s = sels[2];
  const opt = [...s.options].find(o => /994042/.test(o.textContent));
  if (!opt) return 'NO FILM OPT';
  s.value = opt.value;
  s.dispatchEvent(new Event('change', {bubbles: true}));
  return 'SET ' + opt.textContent;
})()
"""
print(str(bw.evaluate_await(js)))
time.sleep(12)
print(str(bw.read_text("body", limit=2500))[:1800])
