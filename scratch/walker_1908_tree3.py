import sys, time
sys.path.insert(0, 'tools')
import browser_worker as bw

js = """
(function(){
  const s = [...document.querySelectorAll('select')].find(x => [...x.options].some(o => /Death Records, 1852-1910/.test(o.textContent)));
  if (!s) return 'NO SELECT';
  const opt = [...s.options].find(o => /Death Records, 1852-1910/.test(o.textContent));
  s.value = opt.value;
  s.dispatchEvent(new Event('change', {bubbles: true}));
  return 'SET ' + opt.textContent + ' (value ' + opt.value + ')';
})()
"""
print(str(bw.evaluate_await(js)))
time.sleep(8)
js2 = """
(function(){
  return JSON.stringify([...document.querySelectorAll('select')].map(s => ({
    n: s.options.length, opts: [...s.options].slice(0,60).map(o=>o.textContent.trim())
  })));
})()
"""
print(str(bw.evaluate_await(js2))[:2200])
